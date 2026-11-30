# Pokémon Card PreGrader — Experiment Report

## Existing manual pilot

The repository's initial pilot used one Pokémon card photo and manually recorded two reference defects: corner wear and surface scratches. The recorded ChatGPT vision response marked four categories present: corner wear, surface scratches, centering, and edge wear. Card bending was not assessed in that older pilot.

| Category | Reference | Response | TP | FP | FN |
|---|---:|---:|---:|---:|---:|
| Corner wear | 1 | 1 | 1 | 0 | 0 |
| Surface scratch | 1 | 1 | 1 | 0 | 0 |
| Centering | 0 | 1 | 0 | 1 | 0 |
| Edge wear | 0 | 1 | 0 | 1 | 0 |
| **All four categories** | **2** | **4** | **2** | **2** | **0** |

**One-card precision:** 2 ÷ (2 + 2) = **50%**.
**One-card recall:** 2 ÷ (2 + 0) = **100%**.

The calculation assumes that a category omitted from the manual reference is absent. Both extra labels are therefore counted as false positives for this pilot, but the labels were created by one person and need independent review. This is not a controlled API experiment or evidence of general accuracy. Centering should be measured with geometry, not a vision-language model.

## Reproducible API experiment

A standard-library Python script is available at `run_experiment.py`. It calls Gemini on each image, records five qualitative defect decisions, token usage, and latency, then produces per-category TP/FP/FN, precision, and recall.

Ten photos and their reference labels are available in [cases.csv](cases.csv) and [reference_defects.csv](reference_defects.csv). The [committed metrics](gemini_predictions_metrics.csv) report these results.

| Category | Evaluated pairs | TP | FP | FN | Precision | Recall |
|---|---:|---:|---:|---:|---:|---:|
| Corner wear | 10 | 1 | 0 | 2 | 100.0% | 33.3% |
| Edge wear | 10 | 1 | 2 | 2 | 33.3% | 33.3% |
| Surface scratches | 7 | 1 | 0 | 2 | 100.0% | 33.3% |
| Card bending | 10 | 1 | 2 | 1 | 33.3% | 50.0% |
| Other visible issue | 10 | 3 | 0 | 0 | 100.0% | 100.0% |
| **All categories** | **47** | **7** | **4** | **7** | **63.6%** | **50.0%** |

Three surface-scratch reference pairs were uncertain and excluded from scoring. The committed predictions file contains only a header, so the aggregate results cannot be checked against per-photo predictions, token counts, or latency in this checkout.

## Interpretation

Report the number of cases and reference positives alongside each metric. The 10–20-case evaluation is a pilot for finding obvious failure modes, not a statistically conclusive performance guarantee. Treat self-reported model confidence as uncalibrated. Report disagreements and image-quality problems rather than silently excluding difficult cases.
