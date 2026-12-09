# Back and right-side photo evaluation

## Defects found across all 10 cases

| Input | Found | Unsupported | Missed | Precision | Recall |
| --- | --- | --- | --- | --- | --- |
| Front only | 10 | 1 | 3 | 90.9% | 76.9% |
| Front, back and right side | 11 | 3 | 2 | 78.6% | 84.6% |

A finding is one positive result for a reference-positive category on one card. An unsupported finding is a positive against a reference-negative category. Uncertain categories are excluded. A known positive counts as missed if the app returns no review.

## Bending and creases

| Input | Found | Unsupported | Missed | Precision | Recall |
| --- | --- | --- | --- | --- | --- |
| Front only | 2 | 0 | 2 | 100.0% | 50.0% |
| Front, back and right side | 4 | 0 | 0 | 100.0% | 100.0% |

| Case | Bending reference | Front only | All views | Back markers | Right-side markers |
| --- | --- | --- | --- | --- | --- |
| 1 | no | Not seen | Not seen | 0 | 0 |
| 2 | no | Not seen | Not seen | 3 | 0 |
| 3 | yes | Not seen | Found | 0 | 1 |
| 4 | yes | Not seen | Found | 3 | 1 |
| 5 | yes | Found | Found | 1 | 0 |
| 6 | no | Not seen | Not seen | 0 | 0 |
| 7 | yes | Found | Found | 0 | 1 |
| 8 | no | Not seen | Not seen | 0 | 0 |
| 9 | no | Not seen | Not seen | 0 | 0 |
| 10 | no | Not seen | Not seen | 0 | 0 |

Marker counts are the locations returned by the app. We did not independently verify their placement.

Both conditions returned reviews on 10 of 10 cases.

## Time and estimated Gemini cost

| Input | Reviews returned | Execution errors | Median seconds | Estimated token cost |
| --- | --- | --- | --- | --- |
| Front only | 10 | 0 | 4.37 | $0.01532 (10/10 cases with estimates) |
| Front, back and right side | 10 | 0 | 7.87 | $0.02208 (10/10 cases with estimates) |

## Card 3 — verbatim evidence

**Front only · HTTP 200**

**Corner wear · present = true**

> Minor whitening visible on the top-left and bottom-left corners.

**Bending or creases · present = false**

> `"evidence": ""`

**Front, back and right side · HTTP 200**

**Corner wear · present = false**

> `"evidence": ""`

**Bending or creases · present = true**

> The right-edge profile view shows a clear, non-flat curvature of the card.

## Unsupported findings — verbatim evidence

**Front only · case 9 · Corner wear**

> Minor whitening visible on the bottom-left and bottom-right corners.

**Front, back and right side · case 2 · Corner wear**

> Visible whitening on the bottom-left and bottom-right corners on the back of the card.

**Front, back and right side · case 4 · Corner wear**

> Minor whitening visible on the bottom-left and bottom-right corners on the back of the card.

**Front, back and right side · case 4 · Edge wear**

> Minor edge whitening visible along the bottom edge on the back of the card.

## Method

Both conditions used the same front image bytes, corner landmarks, backend, and Gemini model. The second condition added the back and right edge of the same card. The runner alternated order between cases and disabled market pricing and model fallback. This is a separate 10-card follow-up to the original 20-photo benchmark.

Model `gemini-3.1-flash-lite` · backend `working-tree:c4f7bd93f74f8306c3247cc9177e45f0e3cf08f5e5f762da8408393cfc939cb7`.

We set the initial combined-view labels before the run, using the earlier team inspection notes and a visual check of the new photos. Case 2 uses the corrected reverse photo. The small reference set still needs a second independent review. This run measures the app's defect categories, including its response to the extra inputs. It does not validate grading accuracy.

The raw records include original responses, latency, and usage-based cost estimates. Attempts without usage data have unknown costs. [Raw runs](../runs/view-comparison.jsonl) · [Scoring reference](../multiview_reference.csv) · [Evaluation instructions](../README.md)
