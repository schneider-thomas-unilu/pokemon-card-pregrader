# A-Eye evaluation

## Headline result — visible defect detection

| App | Found (TP) | Unsupported (FP) | Missed (FN) | Precision | Recall |
| --- | --- | --- | --- | --- | --- |
| Before | 14 | 4 | 4 | 77.8% | 77.8% |
| After | 10 | 4 | 8 | 71.4% | 55.6% |

Found means a positive app result against a reference-positive defect category. Unsupported means a positive against a reference-negative category. The unit is one photo and one category. The scores do not measure localization, severity, or individual marks.

## Defects by category

| App | Category | Found (TP) | Unsupported (FP) | Missed (FN) | Precision | Recall |
| --- | --- | --- | --- | --- | --- | --- |
| Before | Corner wear | 3 | 1 | 2 | 75.0% | 60.0% |
| Before | Edge wear | 3 | 1 | 0 | 75.0% | 100.0% |
| Before | Surface scratches | 2 | 0 | 0 | 100.0% | 100.0% |
| Before | Bending or creases | 4 | 1 | 1 | 80.0% | 80.0% |
| Before | Other visible issue | 2 | 1 | 1 | 66.7% | 66.7% |
| After | Corner wear | 3 | 2 | 2 | 60.0% | 60.0% |
| After | Edge wear | 2 | 1 | 1 | 66.7% | 66.7% |
| After | Surface scratches | 1 | 0 | 1 | 100.0% | 50.0% |
| After | Bending or creases | 3 | 1 | 2 | 75.0% | 60.0% |
| After | Other visible issue | 1 | 0 | 2 | 100.0% | 33.3% |

## How we ran the comparison

We froze [the 20-photo reference](../reference_labels.csv) before sending any evaluation request, using the team inspection notes and a visual review of the photos. Uncertain and inapplicable pairs were excluded. The labels still need a second independent review. Known positives count as missed when the app returns no defect review.

Both runs used identical submitted JPEGs and automatic starting landmarks. We normalized EXIF orientation where needed, disabled pricing and model fallback, and allowed up to three provider attempts for transient HTTP errors.

Both runs used `gemini-3.1-flash-lite`. The baseline revision is `d345a2ad4d62`. The backend fingerprint for the saved after run is `working-tree:c342465f6ad1bfdd1f3363f24461b85b40a886ee89434819d2087af51a9937d7`.

## Photo acceptance, time and cost

| App | Reviews returned | Execution errors | Gate agreement | Median seconds | Estimated Gemini cost |
| --- | --- | --- | --- | --- | --- |
| Before | 19 | 1 | 14/19 | 3.89 | $0.01342 (19/20 with estimates) |
| After | 13 | 2 | 15/19 | 3.74 | $0.02366 (19/20 with estimates) |

Photo acceptance is secondary and uses cases with definite usability labels. Time includes the application request and Gemini network time. The estimates use returned input, output and thinking tokens at [Standard rates](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.1-flash-lite). Missing usage remains unknown.

## Verbatim output on failure cases

Our reference for card 3 records corner wear and bending. The excerpts below preserve response wording for that card, unsupported findings, and requests that returned no review. A category hit can still describe the wrong location or type of damage.

**Before · photo 3 · Corner wear · present = false.**

> The corners appear sharp and show no visible whitening or fraying in the provided image.

**Before · photo 3 · Bending or creases · present = false.**

> No visible creases or folds are apparent. Note: A single front photo cannot rule out hidden bends or warping.

**Before · photo 5 · Bending or creases · unsupported finding.**

> There is a clear, horizontal crease visible on the left side of the card, extending from the edge into the text area.

**Before · photo 13 · HTTP 502.**

> Vision provider request failed or timed out.

**Before · photo 16 · Other visible issue · unsupported finding.**

> General surface degradation and loss of finish across the card surface.

**Before · photo 20 · Corner wear · unsupported finding.**

> Visible whitening is present on the bottom left and bottom right corners.

**Before · photo 20 · Edge wear · unsupported finding.**

> Minor edge whitening is visible along the bottom edge and the lower portion of the left edge.

**After · photo 3 · Corner wear · present = false.**

> `"evidence": ""`

**After · photo 3 · Bending or creases · present = false.**

> `"evidence": ""`

**After · photo 5 · Bending or creases · unsupported finding.**

> A prominent horizontal crease is visible across the middle of the card, extending from the left edge.

**After · photo 8 · HTTP 422.**

> The card has been heavily altered with paint, obscuring the original artwork and text, making it ineligible for a standard condition review.

**After · photo 9 · HTTP 503.**

> AI analysis is temporarily unavailable. Please try again in a few moments.

**After · photo 11 · HTTP 422.**

> The card looks blurry or its details are unclear. Hold the camera steady and focus on the card.

**After · photo 12 · HTTP 502.**

> The AI service returned an invalid analysis. Please try again.

**After · photo 13 · Corner wear · unsupported finding.**

> Minor whitening visible on the bottom-left and bottom-right corners.

**After · photo 15 · HTTP 422.**

> The full card outline could not be verified. Keep every edge and corner visible against a contrasting background, and check the selected corners.

**After · photo 17 · HTTP 422.**

> The full card outline could not be verified. Keep every edge and corner visible against a contrasting background, and check the selected corners.
> The card looks blurry or its details are unclear. Hold the camera steady and focus on the card.

**After · photo 19 · HTTP 422.**

> The full card outline could not be verified. Keep every edge and corner visible against a contrasting background, and check the selected corners.
> The card looks blurry or its details are unclear. Hold the camera steady and focus on the card.

**After · photo 20 · Corner wear · unsupported finding.**

> Visible whitening on the bottom left and bottom right corners.

**After · photo 20 · Edge wear · unsupported finding.**

> Minor edge whitening visible along the bottom edge.

## Reproduction and customer evidence

See the [evaluation instructions](../README.md) for reproduction and the raw records. The [per-photo results](per_image_results.csv) and [metric summary](metric_summary.csv) are generated from those records.

The [reseller pilot](../reseller-pilot.md) still requires sessions with real resellers. Photo replay provides technical evidence only.
