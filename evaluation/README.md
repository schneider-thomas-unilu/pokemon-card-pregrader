# PokéView evaluation

The [evaluation report](results_table/results_table.md) compares visible defect detection in the original app and the revised app. The separate `experiment/` directory contains the earlier Gemini-only experiment.

## Reference and scope

We recorded five defect labels for each of the [20 photos](cases.csv) in [reference_labels.csv](reference_labels.csv) before the replay. The reference combines our existing card inspection notes and a visual review of the photos. An uncertain label marks a defect the photo or notes could not establish. Two cases show no card, so their defect labels are inapplicable. These provisional labels need an independent second review.

The baseline is Git revision `d345a2a`, which introduced the original 20-photo dataset. Both versions use the current browser detector's starting landmarks to control for corner placement. The runner normalizes EXIF orientation where needed so that both backends receive identical upright JPEGs and usable coordinates. The original and submitted image hashes are saved in the raw records. The benchmark measures the combined app changes, including the gate, Gemini prompt, supporting edge image, and response validation.

## Reproduce the comparison

Run from the repository root with Python 3.12+, Node.js, Git, and a Gemini key. To pass the key to both processes, the commands below load the ignored `app/.env` file.

```powershell
python -m pip install -r app/backend/requirements.txt
python -m dotenv -f app/.env run -- python evaluation/run_app_evaluation.py --revision d345a2a --output evaluation/runs/before.jsonl
python -m dotenv -f app/.env run -- python evaluation/run_app_evaluation.py --output evaluation/runs/after.jsonl
python evaluation/summarize_app_evaluation.py
```

The runner creates a new file and refuses to overwrite an existing one. Move the previous run pair before regenerating these files. Each row records the HTTP status, verbatim response body, elapsed time, token usage by Gemini attempt, and estimated USD cost from returned usage. Failed attempts without usage have an unknown cost. The runner calls the real FastAPI route in process and disables pricing and model fallback so both runs use the same Gemini model, `gemini-3.1-flash-lite`. It allows up to three Gemini attempts on transient HTTP responses. The published Standard rates used are $0.25 per million image/text input tokens and $1.50 per million output tokens, including thinking. [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.1-flash-lite)

The checked-in preliminary report was generated with `python evaluation/summarize_app_evaluation.py --diagnostic`. That mode uses only paired records and labels the results as preliminary. The final report command requires a response for every case in each run.

- [Baseline raw responses](runs/before.jsonl)
- [Revised raw responses](runs/after.jsonl)
- [Generated per-photo results](results_table/per_image_results.csv)
- [Generated metric summary](results_table/metric_summary.csv)

`baseline_results.csv` and `new_results.csv` are historical transcriptions. The automated comparison uses the new raw runs and the frozen labels. Photo acceptance is a secondary metric. It does not measure whether the app found defects.

## Back and right-side photo follow-up

The [multi-view reference](multiview_reference.csv) pairs cases 1–10 with their verified back and right-side photos. The follow-up runs the current backend twice per case with the same model, front photo, and landmarks. The front-only request serves as the control for the request with all three views. The original 20-photo benchmark remains a separate experiment.

```powershell
python -m dotenv -f app/.env run -- python evaluation/run_app_evaluation.py --multi-view --output evaluation/runs/view-comparison.jsonl
python evaluation/summarize_view_evaluation.py
```

The [multi-view report](results_table/view_comparison.md) compares defect counts, bending detections, marker counts, time, and estimated token cost using the [recorded responses](runs/view-comparison.jsonl).

When a reference label is corrected after a run, pass `--rescore` to the corresponding summarizer. It recalculates the report from the saved responses and records that the scoring labels were revised.
