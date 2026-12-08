"""Replay the same photos and landmarks through a selected revision's FastAPI app."""

import argparse
import asyncio
import base64
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.error
import urllib.request
from unittest.mock import patch

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
LABELS = ROOT / "evaluation/reference_labels.csv"
MODEL = "gemini-3.1-flash-lite"
# Standard USD per million image/text input and output tokens, including thinking.
INPUT_RATE = 0.25
OUTPUT_RATE = 1.50

LANDMARK_SCRIPT = """
import { pathToFileURL } from 'node:url';
const { detectBorders, seedBorders } = await import(pathToFileURL(process.argv[1]));
let input = '';
for await (const chunk of process.stdin) input += chunk;
const { width, height, data } = JSON.parse(input);
const borders = detectBorders({ width, height, data: Buffer.from(data, 'base64') });
console.log(JSON.stringify(borders.outer.length ? borders : seedBorders(width, height)));
"""


def load_cases():
    with (ROOT / "evaluation/cases.csv").open(newline="", encoding="utf-8-sig") as source:
        cases = list(csv.DictReader(source))
    with LABELS.open(newline="", encoding="utf-8-sig") as source:
        labels = list(csv.DictReader(source))
    if len(cases) != 20 or {row["image_id"] for row in cases} != {row["image_id"] for row in labels}:
        raise ValueError("The manifest and frozen reference labels must cover the same 20 images.")
    return cases


def landmarks(photo):
    with Image.open(io.BytesIO(photo)) as source:
        image = ImageOps.exif_transpose(source).convert("RGBA")
    original_width, original_height = image.size
    image.thumbnail((480, 480), Image.Resampling.BILINEAR)
    sample = json.dumps({
        "width": image.width, "height": image.height,
        "data": base64.b64encode(image.tobytes()).decode("ascii"),
    })
    result = subprocess.run(
        ["node", "--input-type=module", "-e", LANDMARK_SCRIPT,
         str(ROOT / "app/frontend/src/borderDetection.js")],
        input=sample, text=True, capture_output=True, check=True,
    )
    borders = json.loads(result.stdout)
    return {
        key: [[x * original_width / image.width, y * original_height / image.height] for x, y in borders[key]]
        for key in ("outer", "inner")
    }


def orient_photo(photo):
    with Image.open(io.BytesIO(photo)) as source:
        if source.getexif().get(274, 1) == 1:
            return photo
        image = ImageOps.exif_transpose(source).convert("RGB")
        output = io.BytesIO()
        image.save(output, format="JPEG", quality=96, subsampling=0)
        return output.getvalue()


async def submit(app, filename, photo, borders):
    boundary = "a-eye-evaluation-form"
    parts = []
    for name, value in {
        "card_corners": json.dumps(borders["outer"]),
        "inner_corners": json.dumps(borders["inner"]),
        "include_ai": "true",  # Required to enable Gemini in the historical app.
    }.items():
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode())
    parts.extend((
        f'--{boundary}\r\nContent-Disposition: form-data; name="image_file"; filename="{filename}"\r\n'
        'Content-Type: image/jpeg\r\n\r\n'.encode(),
        photo, f'\r\n--{boundary}--\r\n'.encode(),
    ))
    body = b"".join(parts)
    messages = []
    sent = False

    async def receive():
        nonlocal sent
        if sent:
            return {"type": "http.disconnect"}
        sent = True
        return {"type": "http.request", "body": body, "more_body": False}

    async def send(message):
        messages.append(message)

    await app({
        "type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1",
        "method": "POST", "scheme": "http", "path": "/api/analyze",
        "raw_path": b"/api/analyze", "query_string": b"", "root_path": "",
        "headers": [(b"content-type", f"multipart/form-data; boundary={boundary}".encode())],
        "client": ("127.0.0.1", 1), "server": ("evaluation", 80),
    }, receive, send)
    status = next(message["status"] for message in messages if message["type"] == "http.response.start")
    raw = b"".join(message.get("body", b"") for message in messages if message["type"] == "http.response.body")
    return status, raw.decode("utf-8", errors="replace")


def replay(app, cases, destination, revision):
    original_urlopen = urllib.request.urlopen
    labels_hash = hashlib.sha256(LABELS.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("x", encoding="utf-8") as output:
        for case in cases:
            original = (ROOT / "evaluation" / case["image_path"]).read_bytes()
            photo = orient_photo(original)
            borders = landmarks(photo)
            calls = []

            def observe(request, *args, **kwargs):
                if not request.full_url.startswith("https://generativelanguage.googleapis.com/"):
                    return original_urlopen(request, *args, **kwargs)
                for retry in range(3):
                    attempt = {"model": MODEL, "usage": None}
                    calls.append(attempt)
                    try:
                        with original_urlopen(request, *args, **kwargs) as response:
                            raw = response.read()
                            attempt["status"] = response.status
                    except urllib.error.HTTPError as error:
                        attempt["status"] = error.code
                        if error.code not in {429, 500, 502, 503, 504} or retry == 2:
                            raise
                        error.close()
                        time.sleep(2 ** retry)
                        continue
                    attempt["usage"] = json.loads(raw).get("usageMetadata")
                    return io.BytesIO(raw)

            start = time.perf_counter()
            try:
                with patch("urllib.request.urlopen", side_effect=observe):
                    status, raw = asyncio.run(submit(app, Path(case["image_path"]).name, photo, borders))
            except Exception as error:
                status, raw = None, f"{type(error).__name__}: {error}"
            elapsed = time.perf_counter() - start
            usages = [call["usage"] for call in calls if call["usage"] is not None]
            input_tokens = sum(usage.get("promptTokenCount", 0) for usage in usages)
            output_tokens = sum(usage.get("candidatesTokenCount", 0) + usage.get("thoughtsTokenCount", 0)
                                for usage in usages)
            cost = (input_tokens * INPUT_RATE + output_tokens * OUTPUT_RATE) / 1_000_000
            fingerprint = hashlib.sha256(photo).hexdigest()
            print(json.dumps({
                "image_id": case["image_id"], "image_sha256": fingerprint, "landmarks": borders,
                "original_sha256": hashlib.sha256(original).hexdigest(),
                "revision": revision, "reference_sha256": labels_hash, "model": MODEL,
                "status": status, "raw_response": raw, "seconds": round(elapsed, 6),
                "estimated_cost_usd": round(cost, 9) if usages or not calls else None,
                "gemini_calls": calls,
            }, ensure_ascii=False), file=output, flush=True)
            print(f"Case {case['image_id']}: HTTP {status}, {elapsed:.2f} s", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", default="working-tree", help="Git revision or working-tree")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cases = load_cases()
    if not os.getenv("GEMINI_API_KEY"):
        parser.error("Set GEMINI_API_KEY in the process environment before running.")
    os.environ.update(GEMINI_MODEL=MODEL, GEMINI_FALLBACK_MODEL="", GEMINI_MAX_ATTEMPTS="1",
                      API_TIMEOUT_SECONDS="45", CARD_PRICING_KEY="", CARD_PRICING_KEY0="",
                      GRADED_PRICING_API_KEY="")
    with tempfile.TemporaryDirectory() as temporary:
        source = ROOT
        revision = args.revision
        if revision != "working-tree":
            revision = subprocess.check_output(
                ["git", "rev-parse", "--verify", f"{revision}^{{commit}}"], cwd=ROOT, text=True,
            ).strip()
            archive = subprocess.check_output(["git", "archive", revision, "app/backend"], cwd=ROOT)
            with tarfile.open(fileobj=io.BytesIO(archive)) as files:
                files.extractall(temporary, filter="data")
            source = Path(temporary)
        else:
            backend_hash = hashlib.sha256()
            for path in sorted((ROOT / "app/backend").rglob("*.py")):
                backend_hash.update(path.relative_to(ROOT).as_posix().encode())
                backend_hash.update(path.read_bytes())
            revision = f"working-tree:{backend_hash.hexdigest()}"
        sys.path.insert(0, str(source / "app"))
        from backend.main.app import app

        replay(app, cases, args.output, revision)


if __name__ == "__main__":
    main()
