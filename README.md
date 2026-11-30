# Pokémon Card PreGrader — A-Eye

**GitHub repository:** [schneider-thomas-unilu/pokemon-card-pregrader](https://github.com/schneider-thomas-unilu/pokemon-card-pregrader)

An AI-assisted prototype exploring how computer vision and image analysis can help Pokémon card collectors and resellers identify possible visible defects and decide whether professional grading may be worthwhile.

## Problem

Assessing card condition takes time, and professional grading costs money. This project explores whether vision AI can provide useful preliminary observations about:

- Centering
- Corner wear
- Edge wear
- Surface scratches
- Visible bending and creases
- Other visible issues, including stains and print defects

The goal is to support preliminary assessment, not replace professional grading.

## Project status

The project currently contains two related components:

**1. A-Eye application MVP**

A React + Vite frontend and FastAPI backend provide an interactive card-analysis workflow.

- Users upload a card photo or take one using their camera.
- The application checks card resolution, focus, pixelation, glare, lighting, and outline visibility and provides retake guidance.
- The app preselects four outer and four inner corners for upright and sideways cards. Users can drag all eight handles to refine perspective-corrected centering.
- Submitting a review sends the photo to Gemini for eligibility, card identification, and visible defect observations. The app marks suspected defects and combines them with centering to produce an experimental grade.
- Selling suggestions show raw Cardmarket (EUR) and TCGplayer (USD) benchmarks via PokéWallet, with an explicit notice when prices come from an English-language fallback. Optional graded sale medians come from Pokémon Price Tracker.

The application has successfully returned real AI-generated condition observations from card photos. This demonstrates a working AI integration, not validated grading accuracy.

**2. Separate AI experiment**

The committed Gemini API metrics cover ten photos and five defect categories. Across 47 evaluated photo–defect pairs, they report 7 true positives, 4 false positives, and 7 false negatives (63.6% precision and 50.0% recall). Three reference pairs were uncertain. The repository has the aggregate metrics and a header-only predictions file. See the [experiment report](experiment/experiment_report.md).

The [baseline](evaluation/baseline_results.csv) and [rerun](evaluation/new_results.csv) each cover 20 cases. The review gate passed 13 baseline cases and 16 rerun cases. Cases 13, 16, 18, and 20 moved from fail to pass, while case 17 moved from pass to fail. The counts measure photo acceptance, not grading accuracy.

A manual one-card pilot matched two reference labels but also reported two extra categories, giving 50% precision and 100% recall under one-person labels. This small pilot is not evidence of general accuracy.

## Repository structure

- [`app/`](app/README.md) — React + FastAPI application, Docker setup, and usage instructions.
- [`experiment/`](experiment/README.md) — separate AI experiment, reference labels, predictions, and evaluation instructions.
- [`docs/`](docs/README.md) — project documentation, architecture, decisions, costs, and submission information.

## Main documentation

- [Submission summary](docs/submission-summary.md)
- [Approach comparison](docs/approach-comparison.md)
- [Architecture overview](docs/architecture.md)
- [Earlier application architecture diagram (SVG)](docs/architecture-diagram.svg)
- [Editable source for the earlier diagram (Mermaid)](docs/architecture-diagram.mmd)
- [Cost estimate](docs/cost-estimate.md)
- [Decision and MVP plan](docs/decision-and-mvp-plan.md)

![Earlier A-Eye application architecture diagram](docs/architecture-diagram.svg)

## Running the application

The recommended setup uses Docker Compose.

See **[app/README.md](app/README.md)** for:

- Windows and Docker Desktop prerequisites
- Installation and startup instructions
- Gemini API configuration
- Local development setup
- Application features and limitations

The application runs at `http://localhost:8080` by default.

The Docker setup has been successfully tested on a separate Windows laptop, including application startup, photo-quality checks, and centering analysis. Gemini API analysis on that laptop has not yet been independently verified.

## Running the separate experiment

The experiment is independent of the application and is not included in the app's Docker build or runtime.

From the repository root, install its dependencies:

```powershell
py -m pip install -r requirements.txt
```

Confirm that `experiment/cases.csv` lists the intended photos and `experiment/reference_defects.csv` contains reviewed reference labels.

Put your Gemini key in the ignored root `.env` file:

```text
API_KEY=your-gemini-api-key
```

Then run:

```powershell
py experiment/measure_centering.py --manifest experiment/cases.csv

py experiment/run_experiment.py --manifest experiment/cases.csv --references experiment/reference_defects.csv --centering-measurements experiment/centering_measurements.csv --overwrite
```

The centering tool asks the user to mark the four card corners and four visible inner-border corners. It rectifies perspective and calculates left:right and top:bottom border ratios without using AI.

The API runner saves progress after each card to `experiment/gemini_predictions.csv`. Per-category metrics are saved to `experiment/gemini_predictions_metrics.csv`.

The experiment also calculates a prototype condition score and produces a recommendation using fixed thresholds. This is an experimental heuristic, not an official grade or profit calculation.

For key setup, reruns, troubleshooting, and metric definitions, see the [detailed experiment instructions](experiment/README.md).

The notebook was developed in Google Colab. Its earlier manual ChatGPT-interface result was not an API experiment.

## Known limitations

- The manual pilot used one card and reference labels created by one person.
- The ten-photo API experiment is a small pilot with uncertain reference pairs.
- Automatic and manually adjusted corner placement can both affect centering measurements.
- Gemini 3.8 Flash can be overloaded or temporarily unavailable, preventing or delaying AI analysis.
- Photo quality, lighting, glare, and viewing angle can affect defect observations.
- AI observations and confidence values are not validated grading assessments.
- A single front-facing photo cannot reveal all defects, particularly on the reverse side of a card.
- The application does not authenticate cards or guarantee resale value.

For more details, see the [application README](app/README.md).

## Next steps

- Interview resellers and record their decision thresholds.
- Gather permissioned card photos and independently agree reference labels.
- Review disagreements from the API experiment and investigate changes in photo acceptance.
- Validate automatic corner placement and the experimental grade on independently reviewed photos.
- Assess whether market benchmarks and marked-up results help resellers make decisions.
- Follow the [named-owner MVP plan](docs/decision-and-mvp-plan.md) for target dates.

## Disclaimer

This project provides preliminary educational experimentation only. It does not provide official grading, authentication, or financial guarantees.
