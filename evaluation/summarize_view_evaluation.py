"""Compare front-only and multi-view runs against a shared frozen reference."""

import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
from statistics import median

from summarize_app_evaluation import DEFECTS, detections, failure, metrics, quote, reference_was_revised, table

ROOT = Path(__file__).resolve().parent
REFERENCE = ROOT / "multiview_reference.csv"
MODES = {"front_only": "Front only", "all_views": "Front, back and right side"}
METRIC_HEADERS = ["Found", "Unsupported", "Missed", "Precision", "Recall"]


def load_comparison(path, reference):
    results = {mode: {} for mode in MODES}
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        run = results[row["mode"]]
        image_id = row["image_id"]
        if image_id in run:
            raise ValueError(f"Duplicate {row['mode']} record for case {image_id}")
        run[image_id] = row
    front, multi = (results[mode] for mode in MODES)
    if front.keys() != reference.keys() or multi.keys() != reference.keys():
        raise ValueError("Both inputs must have one recorded outcome for every case.")
    for image_id, case in reference.items():
        for field in ("revision", "model", "image_sha256", "landmarks"):
            if front[image_id][field] != multi[image_id][field]:
                raise ValueError(f"Case {image_id} differs between conditions in {field}.")
        expected = {
            f"{view}_image_file": hashlib.sha256((ROOT / case[f"{view}_image_path"]).read_bytes()).hexdigest()
            for view in ("back", "side")
        }
        if front[image_id]["supplemental_sha256"] or multi[image_id]["supplemental_sha256"] != expected:
            raise ValueError(f"Case {image_id} has unexpected supplemental photo hashes.")
    return results


def score(reference, run, defect_types=DEFECTS):
    counts = Counter()
    for image_id, case in reference.items():
        findings = detections(run[image_id])
        for defect in defect_types:
            found = findings.get(defect, {}).get("present") is True
            if case[defect] == "yes":
                counts["tp" if found else "fn"] += 1
            elif case[defect] == "no" and found:
                counts["fp"] += 1
    return metrics(counts["tp"], counts["fp"], counts["fn"])


def bending_result(row):
    if row["status"] != 200:
        return f"HTTP {row['status']}"
    return "Found" if detections(row).get("card_bending", {}).get("present") else "Not seen"


def marker_count(row, view):
    return sum(
        point.get("view", "front") == view
        for defect in detections(row).values() if defect.get("present")
        for point in defect.get("locations", [])
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "runs/view-comparison.jsonl")
    parser.add_argument("--output", type=Path, default=ROOT / "results_table/view_comparison.md")
    parser.add_argument("--rescore", action="store_true", help="Score saved responses against revised reference labels.")
    args = parser.parse_args()
    with REFERENCE.open(encoding="utf-8", newline="") as file:
        reference = {row["image_id"]: row for row in csv.DictReader(file)}
    runs = load_comparison(args.input, reference)
    revised = reference_was_revised(REFERENCE, runs.values(), args.rescore)
    paired_success = {
        image_id: case for image_id, case in reference.items()
        if all(run[image_id]["status"] == 200 for run in runs.values())
    }

    performance = []
    for mode, run in runs.items():
        costs = [row["estimated_cost_usd"] for row in run.values() if row["estimated_cost_usd"] is not None]
        performance.append([
            MODES[mode], sum(row["status"] == 200 for row in run.values()),
            sum(row["status"] not in (200, 422) for row in run.values()),
            f'{median(row["seconds"] for row in run.values()):.2f}',
            "$%.5f (%d/%d cases with estimates)" % (sum(costs), len(costs), len(run)),
        ])

    first = next(iter(reference))
    metadata = runs["front_only"][first]
    contents = [
        "# Back and right-side photo evaluation",
        "## Defects found across all 10 cases",
        table(["Input", *METRIC_HEADERS], [[MODES[mode], *score(reference, run)] for mode, run in runs.items()]),
        "A finding is one positive result for a reference-positive category on one card. "
        "An unsupported finding is a positive against a reference-negative category. "
        "Uncertain categories are excluded. A known positive counts as missed if the app returns no review.",
        "## Bending and creases",
        table(["Input", *METRIC_HEADERS], [
            [MODES[mode], *score(reference, run, ("card_bending",))] for mode, run in runs.items()
        ]),
        table(["Case", "Bending reference", "Front only", "All views", "Back markers", "Right-side markers"], [
            [image_id, case["card_bending"], bending_result(runs["front_only"][image_id]),
             bending_result(runs["all_views"][image_id]), marker_count(runs["all_views"][image_id], "back"),
             marker_count(runs["all_views"][image_id], "side")]
            for image_id, case in reference.items()
        ]),
        "Marker counts are the locations returned by the app. We did not independently verify their placement.",
        f"Both conditions returned reviews on {len(paired_success)} of {len(reference)} cases.",
        *(["## Paired completed reviews", table(["Input", *METRIC_HEADERS], [
            [MODES[mode], *score(paired_success, run)] for mode, run in runs.items()
        ])] if len(paired_success) != len(reference) else []),
        "## Time and estimated Gemini cost",
        table(["Input", "Reviews returned", "Execution errors", "Median seconds", "Estimated token cost"], performance),
        "## Card 3 — verbatim evidence",
    ]
    for mode, run in runs.items():
        row = run["3"]
        contents.append(f"**{MODES[mode]} · HTTP {row['status']}**")
        if row["status"] != 200:
            contents.append(quote(failure(row)))
            continue
        for defect in ("corner_wear", "card_bending"):
            item = detections(row)[defect]
            evidence = item["evidence"] or '`"evidence": ""`'
            contents.append(f"**{DEFECTS[defect]} · present = {str(item['present']).lower()}**\n\n" + quote(evidence))

    failures = [
        f"**{MODES[mode]} · case {image_id} · HTTP {row['status']}**\n\n" + quote(failure(row))
        for mode, run in runs.items() for image_id, row in run.items() if row["status"] != 200
    ]
    if failures:
        contents.extend(["## Requests that returned no review", *failures])

    unsupported = []
    for mode, run in runs.items():
        for image_id, row in run.items():
            for defect, item in detections(row).items():
                if reference[image_id][defect] == "no" and item["present"]:
                    evidence = item["evidence"] or '`"evidence": ""`'
                    unsupported.append(
                        f"**{MODES[mode]} · case {image_id} · {DEFECTS[defect]}**\n\n" + quote(evidence)
                    )
    if unsupported:
        contents.extend(["## Unsupported findings — verbatim evidence", *unsupported])

    contents += [
        "## Method",
        "Both conditions used the same front image bytes, corner landmarks, backend, and Gemini model. "
        "The second condition added the back and right edge of the same card. The runner alternated order "
        "between cases and disabled market pricing and model fallback. This is a separate 10-card "
        "follow-up to the original 20-photo benchmark.",
        f"Model `{metadata['model']}` · backend `{metadata['revision']}`.",
        "We set the initial combined-view labels before the run, using the earlier team inspection notes "
        "and a visual check of the new photos. Case 2 uses the corrected reverse photo. "
        "The small reference set still needs a second independent review. This run measures the app's "
        "defect categories, including its response to the extra inputs. It does not validate grading accuracy.",
        *(["We rescored the saved app responses against reference labels revised after the run."] if revised else []),
        "The raw records include original responses, latency, and usage-based cost estimates. "
        "Attempts without usage data have unknown costs. [Raw runs](../runs/view-comparison.jsonl) · "
        "[Scoring reference](../multiview_reference.csv) · [Evaluation instructions](../README.md)",
    ]
    args.output.write_text("\n\n".join(contents) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
