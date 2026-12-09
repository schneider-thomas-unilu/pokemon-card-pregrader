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
VIEW_LABELS = ROOT / "evaluation/multiview_reference.csv"
EXTRA_VIEWS = ("back", "side")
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


def load_cases(multiview=False):
    with (ROOT / "evaluation/cases.csv").open(newline="", encoding="utf-8-sig") as source:
        cases = list(csv.DictReader(source))
    with LABELS.open(newline="", encoding="utf-8-sig") as source:
        labels = list(csv.DictReader(source))
    if len(cases) != 20 or {row["image_id"] for row in cases} != {row["image_id"] for row in labels}:
        raise ValueError("The manifest and frozen reference labels must cover the same 20 images.")
    if multiview:
        with VIEW_LABELS.open(newline="", encoding="utf-8-sig") as source:
            rows = list(csv.DictReader(source))
        by_id = {row["image_id"]: row for row in rows}
        by_case = {case["image_id"]: case for case in cases}
        if not by_id or len(rows) != len(by_id) or not by_id.keys() <= by_case.keys():
            raise ValueError("Multi-view references must identify existing cases without duplicates.")
        cases = [{**by_case[image_id], **row} for image_id, row in by_id.items()]
        for case in cases:
            for view in EXTRA_VIEWS:
                path = case.get(f"{view}_image_path")
                if not path or not (ROOT / "evaluation" / path).is_file():
                    raise ValueError(f"Case {case['image_id']} is missing its {view} photo.")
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


async def submit(app, filename, photo, borders, extra_photos=None):
    boundary = "a-eye-evaluation-form"
    parts = []
    for name, value in {
        "card_corners": json.dumps(borders["outer"]),
        "inner_corners": json.dumps(borders["inner"]),
        "include_ai": "true",  # Required to enable Gemini in the historical app.
    }.items():
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode())
    files = {"image_file": (filename, photo), **(extra_photos or {})}
    for field, (image_name, image_bytes) in files.items():
        parts.extend((
            f'--{boundary}\r\nContent-Disposition: form-data; name="{field}"; filename="{image_name}"\r\n'
            'Content-Type: image/jpeg\r\n\r\n'.encode(),
            image_bytes, b"\r\n",
        ))
    parts.append(f"--{boundary}--\r\n".encode())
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


def replay(app, cases, destination, revision, multiview=False):
    reference = VIEW_LABELS if multiview else LABELS
    labels_hash = hashlib.sha256(reference.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("x", encoding="utf-8") as output:
        for index, case in enumerate(cases):
            original = (ROOT / "evaluation" / case["image_path"]).read_bytes()
            photo = orient_photo(original)
            borders = landmarks(photo)
            extras = {}
            if multiview:
                extras = {
                    f"{view}_image_file": (
                        Path(case[f"{view}_image_path"]).name,
                        (ROOT / "evaluation" / case[f"{view}_image_path"]).read_bytes(),
                    )
                    for view in EXTRA_VIEWS
                }
            submissions = [("front_only", {}), ("all_views", extras)] if multiview else [("front_only", {})]
            if index % 2:
                submissions.reverse()
            for mode, supplied_extras in submissions:
                row = replay_request(app, Path(case["image_path"]).name, photo, borders, supplied_extras)
                print(json.dumps({
                    "image_id": case["image_id"], "image_sha256": hashlib.sha256(photo).hexdigest(),
                    "original_sha256": hashlib.sha256(original).hexdigest(), "landmarks": borders,
                    "revision": revision, "reference_sha256": labels_hash, "model": MODEL,
                    **({"mode": mode, "supplemental_sha256": {
                        field: hashlib.sha256(content).hexdigest()
                        for field, (_, content) in supplied_extras.items()
                    }} if multiview else {}),
                    **row,
                }, ensure_ascii=False), file=output, flush=True)
                print(f"Case {case['image_id']} ({mode}): HTTP {row['status']}, {row['seconds']:.2f} s", flush=True)


def replay_request(app, filename, photo, borders, extra_photos):
    original_urlopen = urllib.request.urlopen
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
            status, raw = asyncio.run(submit(app, filename, photo, borders, extra_photos))
    except Exception as error:
        status, raw = None, f"{type(error).__name__}: {error}"
    elapsed = time.perf_counter() - start
    usages = [call["usage"] for call in calls if call["usage"] is not None]
    input_tokens = sum(usage.get("promptTokenCount", 0) for usage in usages)
    output_tokens = sum(usage.get("candidatesTokenCount", 0) + usage.get("thoughtsTokenCount", 0)
                        for usage in usages)
    cost = (input_tokens * INPUT_RATE + output_tokens * OUTPUT_RATE) / 1_000_000
    return {
        "status": status, "raw_response": raw, "seconds": round(elapsed, 6),
        "estimated_cost_usd": round(cost, 9) if usages or not calls else None,
        "gemini_calls": calls,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", default="working-tree", help="Git revision or working-tree")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--multi-view", action="store_true", help="Compare front-only and all views on the same app revision.")
    args = parser.parse_args()
    cases = load_cases(multiview=args.multi_view)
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

        if args.multi_view:
            schema = app.openapi()
            body = schema["paths"]["/api/analyze"]["post"]["requestBody"]["content"]["multipart/form-data"]
            ref = body["schema"]["$ref"].split("/")[-1]
            fields = schema["components"]["schemas"][ref]["properties"]
            if not all(f"{view}_image_file" in fields for view in EXTRA_VIEWS):
                parser.error("The selected backend revision does not accept optional photo views.")
        replay(app, cases, args.output, revision, multiview=args.multi_view)


if __name__ == "__main__":
    main()
