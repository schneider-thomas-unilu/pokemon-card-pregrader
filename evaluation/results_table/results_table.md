# PokéView evaluation

## Headline result — visible defect detection

| App | Found (TP) | Unsupported (FP) | Missed (FN) | Precision | Recall |
| --- | --- | --- | --- | --- | --- |
| Before | 20 | 6 | 3 | 76.9% | 87.0% |
| After | 21 | 7 | 2 | 75.0% | 91.3% |

Found means a positive app result against a reference-positive defect category. Unsupported means a positive against a reference-negative category. The unit is one photo and one category. The scores do not measure localization, severity, or individual marks.

## Defects by category

| App | Category | Found (TP) | Unsupported (FP) | Missed (FN) | Precision | Recall |
| --- | --- | --- | --- | --- | --- | --- |
| Before | Corner wear | 4 | 2 | 2 | 66.7% | 66.7% |
| Before | Edge wear | 4 | 2 | 0 | 66.7% | 100.0% |
| Before | Surface scratches | 4 | 0 | 0 | 100.0% | 100.0% |
| Before | Bending or creases | 5 | 1 | 1 | 83.3% | 83.3% |
| Before | Other visible issue | 3 | 1 | 0 | 75.0% | 100.0% |
| After | Corner wear | 6 | 4 | 0 | 60.0% | 100.0% |
| After | Edge wear | 4 | 2 | 0 | 66.7% | 100.0% |
| After | Surface scratches | 4 | 0 | 0 | 100.0% | 100.0% |
| After | Bending or creases | 4 | 1 | 2 | 80.0% | 66.7% |
| After | Other visible issue | 3 | 0 | 0 | 100.0% | 100.0% |

## How we ran the comparison

We set the initial labels from the team inspection notes and a visual review of the photos. Uncertain and inapplicable pairs were excluded. The labels still need a second independent review. Known positives count as missed when the app returns no defect review. [20-photo reference](../reference_labels.csv)

We rescored the saved app responses against reference labels revised after the replay.

Both runs used identical submitted JPEGs and automatic starting landmarks. We normalized EXIF orientation where needed, disabled pricing and model fallback, and allowed up to three provider attempts for transient HTTP errors.

Both runs used `gemini-3.1-flash-lite`. The baseline revision is `d345a2ad4d62`. The backend fingerprint for the saved after run is `working-tree:c4f7bd93f74f8306c3247cc9177e45f0e3cf08f5e5f762da8408393cfc939cb7`.

## Photo acceptance, time and cost

| App | Reviews returned | Execution errors | Gate agreement | Median seconds | Estimated Gemini cost |
| --- | --- | --- | --- | --- | --- |
| Before | 20 | 0 | 16/20 | 5.69 | $0.01414 (20/20 with estimates) |
| After | 16 | 0 | 20/20 | 3.93 | $0.02567 (20/20 with estimates) |

Photo acceptance is secondary and uses cases with definite usability labels. Time includes the application request and Gemini network time. The estimates use returned input, output and thinking tokens at [Standard rates](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.1-flash-lite). Missing usage remains unknown.

## Verbatim output on failure cases

Our reference for card 3 records corner wear and bending. The excerpts below preserve response wording for that card, unsupported findings, and requests that returned no review. A category hit can still describe the wrong location or type of damage.

**Before · photo 3 · Corner wear · present = false.**

> The corners appear sharp and show no visible signs of whitening or fraying.

**Before · photo 3 · Bending or creases · present = false.**

> No visible creases or folds are present. Note: A single front photo cannot rule out hidden bends or warping.

**Before · photo 8 · Corner wear · unsupported finding.**

> Visible whitening and rounding on the bottom left and top left corners.

**Before · photo 8 · Edge wear · unsupported finding.**

> Significant edge wear and paint chipping along the top and right edges of the card.

**Before · photo 14 · Bending or creases · unsupported finding.**

> A prominent vertical crease is visible running down the right side of the card. A single front photo cannot rule out additional hidden bends.

**Before · photo 16 · Other visible issue · unsupported finding.**

> General surface degradation and loss of finish across the card surface.

**Before · photo 20 · Corner wear · unsupported finding.**

> Visible whitening is present on the bottom left and bottom right corners.

**Before · photo 20 · Edge wear · unsupported finding.**

> Minor edge whitening is visible along the bottom edge and the lower portion of the left edge.

**After · photo 3 · Corner wear · present = true.**

> Minor whitening visible on the top-left and bottom-left corners.

**After · photo 3 · Bending or creases · present = false.**

> `"evidence": ""`

**After · photo 8 · Corner wear · unsupported finding.**

> The card has been heavily altered with paint, obscuring original corners and creating thick, uneven layers of pigment.

**After · photo 8 · Edge wear · unsupported finding.**

> Extensive hand-painting covers the edges, resulting in uneven texture and paint buildup along the entire perimeter.

**After · photo 9 · Corner wear · unsupported finding.**

> Minor whitening visible on the bottom-left and bottom-right corners.

**After · photo 11 · HTTP 422.**

> The card looks blurry or its details are unclear. Hold the camera steady and focus on the card.

**After · photo 13 · Corner wear · unsupported finding.**

> Minor whitening visible on the bottom left and bottom right corners.

**After · photo 14 · Bending or creases · unsupported finding.**

> A prominent vertical crease is visible running down the right side of the card.

**After · photo 15 · HTTP 422.**

> The full card outline could not be verified. Keep every edge and corner visible against a contrasting background, and check the selected corners.

**After · photo 17 · HTTP 422.**

> The full card outline could not be verified. Keep every edge and corner visible against a contrasting background, and check the selected corners.
> The card looks blurry or its details are unclear. Hold the camera steady and focus on the card.

**After · photo 19 · HTTP 422.**

> The full card outline could not be verified. Keep every edge and corner visible against a contrasting background, and check the selected corners.
> The card looks blurry or its details are unclear. Hold the camera steady and focus on the card.

**After · photo 20 · Corner wear · unsupported finding.**

> Minor whitening visible on the bottom-left and bottom-right corners.

**After · photo 20 · Edge wear · unsupported finding.**

> Minor edge whitening along the bottom edge.

## Reproduction and customer evidence

See the [evaluation instructions](../README.md) for reproduction and the raw records. The [per-photo results](per_image_results.csv) and [metric summary](metric_summary.csv) are generated from those records.

The [reseller pilot](../reseller-pilot.md) still requires sessions with real resellers. Photo replay provides technical evidence only.
