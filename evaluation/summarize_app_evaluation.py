"""Generate GitHub Markdown and CSVs from recorded app responses."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
LABELS = ROOT / "reference_labels.csv"
OUTPUT = ROOT / "results_table"
DEFECTS = {
    "corner_wear": "Corner wear", "edge_wear": "Edge wear", "surface_scratch": "Surface scratches",
    "card_bending": "Bending or creases", "other_visible_issue": "Other visible issue",
}
COUNTS = ("Found (TP)", "Unsupported (FP)", "Missed (FN)")


def load_run(version, labels, diagnostic):
    rows = [json.loads(line) for line in (ROOT / f"runs/{version}.jsonl").read_text(encoding="utf-8").splitlines()]
    records = {row["image_id"]: row for row in rows}
    if len(rows) != len(records) or not records.keys() <= labels.keys():
        raise ValueError(f"{version} contains duplicate or unknown cases")
    if not diagnostic and records.keys() != labels.keys():
        raise ValueError(f"{version} must contain exactly one response for every reference case")
    return records


def reference_was_revised(path, runs, rescore):
    recorded = {row["reference_sha256"] for run in runs for row in run.values()}
    if len(recorded) != 1:
        raise ValueError("The saved responses must share one reference checksum.")
    digest = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    revised = recorded != {digest}
    if revised and not rescore:
        raise ValueError("Reference labels changed after the run. Use --rescore to score the saved responses against the updated labels.")
    return revised


def detections(row):
    if row["status"] != 200:
        return {}
    return json.loads(row["raw_response"])["vision"]["defects"]


def table(headers, rows):
    return "\n".join("| " + " | ".join(str(cell).replace("|", "&#124;") for cell in row) + " |"
                     for row in (headers, ["---"] * len(headers), *rows))


def write_csv(name, headers, rows):
    with (OUTPUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(headers)
        writer.writerows(rows)


def metrics(tp, fp, fn):
    return [tp, fp, fn, f"{tp / (tp + fp):.1%}" if tp + fp else "—",
            f"{tp / (tp + fn):.1%}" if tp + fn else "—"]


def quote(text):
    return "\n".join(f"> {line}" for line in text.splitlines())


def failure(row):
    try:
        detail = json.loads(row["raw_response"]).get("detail", row["raw_response"])
    except ValueError:
        return row["raw_response"]
    if isinstance(detail, dict) and "retake_reasons" in detail:
        return "\n".join(detail["retake_reasons"])
    return detail if isinstance(detail, str) else json.dumps(detail, ensure_ascii=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--diagnostic", action="store_true", help="Report only overlapping saved cases and label them preliminary.")
    parser.add_argument("--rescore", action="store_true", help="Score saved responses against revised reference labels.")
    args = parser.parse_args()
    with LABELS.open(encoding="utf-8", newline="") as file:
        labels = {row["image_id"]: row for row in csv.DictReader(file)}
    before, after = (load_run(version, labels, args.diagnostic) for version in ("before", "after"))
    revised = reference_was_revised(LABELS, (before, after), args.rescore)
    if args.diagnostic:
        labels = {i: row for i, row in labels.items() if i in before and i in after}
        before, after = ({i: run[i] for i in labels} for run in (before, after))
    if not labels:
        raise ValueError("No matching cases to report")
    for i in labels:
        for field in ("image_sha256", "landmarks", "model"):
            if before[i][field] != after[i][field]:
                raise ValueError(f"Case {i} differs between runs in {field}")

    totals, category_rows, performance, excerpts = [], [], [], []
    case_rows = {i: [i, label["inspection_note"]] for i, label in labels.items()}
    for version, run in (("Before", before), ("After", after)):
        category = {key: Counter() for key in DEFECTS}
        for i, label in labels.items():
            row = run[i]
            output = detections(row)
            counts = Counter()
            for key, name in DEFECTS.items():
                item = output.get(key, {})
                positive = item.get("present") is True
                outcome = ("TP" if positive else "FN") if label[key] == "yes" else (
                    "FP" if label[key] == "no" and positive else None
                )
                if outcome:
                    counts[outcome] += 1
                    category[key][outcome] += 1
                if outcome == "FP" or (i == "3" and key in ("corner_wear", "card_bending") and item):
                    kind = "unsupported finding" if outcome == "FP" else f'present = {str(positive).lower()}'
                    evidence = item["evidence"] or '`"evidence": ""`'
                    excerpts.append(f"**{version} · photo {i} · {name} · {kind}.**\n\n" + quote(evidence))
            if row["status"] != 200:
                excerpts.append(f"**{version} · photo {i} · HTTP {row['status']}.**\n\n" + quote(failure(row)))
            case_rows[i].extend([row["status"], counts["TP"], counts["FP"], counts["FN"],
                                 row["seconds"], row["estimated_cost_usd"]])

        aggregate = Counter()
        for key, counts in category.items():
            aggregate.update(counts)
            category_rows.append([version, DEFECTS[key], *metrics(*(counts[k] for k in ("TP", "FP", "FN")))])
        totals.append([version, *metrics(*(aggregate[k] for k in ("TP", "FP", "FN")))])
        usable = [i for i in labels if labels[i]["gradeable"] in {"yes", "no"}]
        agreement = sum(run[i]["status"] == (200 if labels[i]["gradeable"] == "yes" else 422) for i in usable)
        costs = [row["estimated_cost_usd"] for row in run.values() if row["estimated_cost_usd"] is not None]
        performance.append([
            version, sum(row["status"] == 200 for row in run.values()),
            sum(row["status"] not in (200, 422) for row in run.values()),
            f"{agreement}/{len(usable)}", f'{median(row["seconds"] for row in run.values()):.2f}',
            "$%.5f (%d/%d with estimates)" % (sum(costs), len(costs), len(labels)),
        ])

    columns = [*COUNTS, "Precision", "Recall"]
    write_csv("metric_summary", ["App", "Category", *columns],
              [[v, "All defects", *values] for v, *values in totals] + category_rows)
    write_csv("per_image_results", ["image_id", "inspection_note", *[
        f"{v}_{field}" for v in ("before", "after")
        for field in ("status", "tp", "fp", "fn", "seconds", "estimated_cost_usd")
    ]], case_rows.values())
    write_csv("methodology_and_notes", ["Item", "Description"], [
        ("Scope", f"{len(labels)} paired cases. " + ("Preliminary replay." if args.diagnostic else "Full replay.")),
        ("Reference", "We froze our initial visible-defect labels before replay. Uncertain and inapplicable pairs are unscored."),
        *([("Rescore", "We scored the original responses against reference labels revised after the replay.")] if revised else []),
        ("Defect metrics", "One decision per photo and category. Unsupported means a positive against a negative reference."),
        ("Rejected photos", "Known visible defects count as missed when the application returns no defect review."),
        ("Comparison", "Same photo bytes, automatic starting landmarks and Gemini model in both app revisions."),
        ("Costs", "Estimates use returned Gemini token counts. Missing usage is unknown. Pricing integrations were disabled."),
    ])
    run_method = (
        "The diagnostic run used the original uploads and one provider attempt. Several baseline requests "
        "were rejected because the historical backend interpreted EXIF orientation differently. "
        "The saved after responses predate the new edge close-up. The final replay normalizes photo "
        "orientation and uses the revised backend. It is still pending."
        if args.diagnostic else
        "Both runs used identical submitted JPEGs and automatic starting landmarks. "
        "We normalized EXIF orientation where needed, disabled pricing and model fallback, "
        "and allowed up to three provider attempts for transient HTTP errors."
    )
    first = next(iter(labels))
    notes = [
        "# PokéView evaluation",
        *([f"**Preliminary results for {len(labels)} paired photos.** The 20-photo reference is complete. "
            "The final before-and-after run is pending."] if args.diagnostic else []),
        "## Headline result — visible defect detection",
        table(["App", *columns], totals),
        "Found means a positive app result against a reference-positive defect category. Unsupported means a positive against a reference-negative category. The unit is one photo and one category. The scores do not measure localization, severity, or individual marks.",
        "## Defects by category",
        table(["App", "Category", *columns], category_rows),
        "## How we ran the comparison",
        "We set the initial labels from the team inspection notes and a visual review of the photos. "
        "Uncertain and inapplicable pairs were excluded. The labels still need a second independent review. "
        "Known positives count as missed when the app returns no defect review. "
        "[20-photo reference](../reference_labels.csv)",
        *(["We rescored the saved app responses against reference labels revised after the replay."] if revised else []),
        run_method,
        f"Both runs used `{before[first]['model']}`. The baseline revision is `{before[first]['revision'][:12]}`. "
        f"The backend fingerprint for the saved after run is `{after[first]['revision']}`.",
        "## Photo acceptance, time and cost",
        table(["App", "Reviews returned", "Execution errors", "Gate agreement", "Median seconds", "Estimated Gemini cost"], performance),
        "Photo acceptance is secondary and uses cases with definite usability labels. Time includes the application request and Gemini network time. The estimates use returned input, output and thinking tokens at [Standard rates](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.1-flash-lite). Missing usage remains unknown.",
        "## Verbatim output on failure cases",
        "Our reference for card 3 records corner wear and bending. The excerpts below preserve response wording for that card, unsupported findings, and requests that returned no review. A category hit can still describe the wrong location or type of damage.",
        *excerpts,
        "## Reproduction and customer evidence",
        "See the [evaluation instructions](../README.md) for reproduction and the raw records. The [per-photo results](per_image_results.csv) and [metric summary](metric_summary.csv) are generated from those records.",
        "The [reseller pilot](../reseller-pilot.md) still requires sessions with real resellers. Photo replay provides technical evidence only.",
    ]
    (OUTPUT / "results_table.md").write_text("\n\n".join(notes) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
