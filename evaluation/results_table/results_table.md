# §6 Evaluation – Pokémon Card Grading Model

Evaluation of the original model and the improved model across 20 images

## 1. Evaluation task and definition of a good result

The system analyses photographs of Pokémon cards, identifies visible condition issues (such as corner wear, edge wear, surface scratches, creases/bending and other visible alterations), checks whether the photograph is suitable for grading, and produces a condition grade and selling suggestion when a review can be completed.

A good result is one that (1) does not miss defects clearly identified during the human inspection, (2) does not report unsupported or contradictory defects, (3) can identify genuine additional defects that were overlooked in the first human inspection, and (4) correctly rejects photographs that cannot be graded or do not show a complete card. An additional AI finding is not counted as correct until it has been checked against the image.

## 2. Evaluation cases and procedure

The evaluation uses 20 image cases. The same image IDs are represented in the original model results and the improved model results. The manual grading descriptions supplied by the user are treated as the human reference. The original AI results are the before-change system, and the new AI results are the after-change system.

The improved model used manual corner detection for images 1–10 and automatic corner detection for images 11–20. This difference is recorded because the two subsets do not use an identical corner-selection procedure. The comparison still uses the same 20 images, but performance differences cannot be attributed solely to the model changes without a controlled test using the same corner-detection method on every image.

Image 13 is excluded from the numerical image-validation metric because the human note says that the image is slightly blurry and has glare, but does not explicitly state whether it is impossible to grade. The remaining 19 cases have a sufficiently clear gradeable/ungradeable description for this specific metric.

## 3. Metric and results

Primary metric: image-validation accuracy. This measures whether the model's Passed/Failed decision agrees with the human reference on whether an image is suitable for grading. For this calculation, images 1–10, 12, 14, 16 and 20 are treated as gradeable based on their manual descriptions. Images 11, 15, 17, 18 and 19 are treated as ungradeable. Image 13 is excluded as ambiguous.

| System | Correct decisions | Cases | Image-validation accuracy |

| --- | --- | --- | --- |

| Human reference | 19 | 19 | 100% (reference by definition) |

| Original AI model | 16 | 19 | 84.2% |

| Improved AI model | 18 | 19 | 94.7% |

On the 19 unambiguous cases, the original model makes 3 image-validation decision error(s) (16/19, 84.2%). The improved model makes 1 error(s) (18/19, 94.7%). This is an increase of 10.5 percentage points. The human reference is shown as 100% only because it defines the reference labels; this does not mean that human inspection is infallible.

## 4. Per-image comparison

The table below compares the human description, the original AI review status, the improved AI status and the main observation. The detailed defect predictions and confidence values are preserved in the accompanying spreadsheet.

| Image | Human reference | Old AI status | New AI status / grade | Evaluation note |

| --- | --- | --- | --- | --- |

| 1 | Slight corner damage on the left top corner | Passed | Passed / 8 | New model detects corner whitening consistent with the human observation; old model missed it. |

| 2 | No issues | Passed | Passed / 8 | Both model versions agree with the human assessment that no defects are visible. |

| 3 | Corner damage and card has been bent | Passed | Passed / 8 | New model still misses the corner damage and bending described by the human. |

| 4 | Horizontal crease in the top half and slight bending | Passed | Passed / 4 | Partial detection, but the AI's described crease orientation/location differs from the human description; verify image. |

| 5 | Tear on the left side in the middle | Passed | Passed / 5 | Potential mismatch: human reports a tear on the left side, while AI reports a horizontal crease. Needs visual verification. |

| 6 | No issues | Passed | Passed / 9 | Both model versions agree with the human assessment that no defects are visible. |

| 7 | Multiple creases and card has been bent multiple times | Passed | Passed / 2 | New model identifies corner/edge wear and bending; human also reports repeated creases. Crease detection is not clearly established. |

| 8 | Card has been painted on | Passed | Passed / 3 | New model correctly identifies the major alteration; additional corner/edge wear findings should be checked. |

| 9 | No issues | Passed | Passed / 8 | Both model versions agree with the human assessment that no defects are visible. |

| 10 | No issues | Passed | Passed / 9 | Both model versions agree with the human assessment that no defects are visible. |

| 11 | Photo too dark and blurry to grade | Failed | Rejected: photo failed basic quality check / — | Both versions reject the image; new model gives a specific quality-check explanation. |

| 12 | Edges and corners are damaged and the surface has scratches and creases | Passed | Passed / 1 | Strong qualitative match: new model identifies several defect types described by the human. Additional details need image verification. |

| 13 | Slightly blurry and some glare | Failed | Passed / 9 | Status changed from reject to pass. Human note indicates blur/glare but does not explicitly say ungradable; classify as ambiguous pending review. |

| 14 | Edges and corners are damaged and the card is held together by tape | Passed | Passed / 1 | New model detects several defects. It describes a damaged sleeve, while human reports tape holding the card; verify whether these are the same visible issue. |

| 15 | Card only half visible, so ungradable | Failed | Rejected: full card outline could not be verified / None | Both versions reject; new model explains that the full card outline cannot be verified. |

| 16 | Corners and edges are worn, as well as surface scratches and multiple creases | Failed | Passed / 1 | New model accepts and detects the defects described by the human; old model rejected the image. |

| 17 | No card, so ungradable | Passed | Rejected: full card outline could not be verified / image blurry / None | Important correction: new model rejects an image that the old model incorrectly passed despite noting that no card was present. |

| 18 | Heavy glare, so ungradable | Failed | Passed / 7 | New model accepts an image the human says is ungradable due to heavy glare; this is a quality-control failure. |

| 19 | No card, so ungradable | Failed | Rejected: full card outline could not be verified / image blurry / None | Both versions reject the image; new model provides a quality-check explanation. |

| 20 | No issues, although the brightness is not really high | Failed | Passed / 8 | New model accepts an image the human described as having no issues; possible corner/edge whitening is an additional finding requiring verification. |

## 5. Interpretation of the results

The image-validation metric improves from 84.2% to 94.7% on the 19 clear cases. The most important positive change is image 17: the original model marked the image as Passed even though its own output noted that no Pokémon card was present, while the improved model rejects it. The improved model also accepts image 16 and image 20, which the human descriptions indicate are gradeable.

A remaining failure is image 18. The human reference says that heavy glare makes the image ungradable, but the improved model marks it as Passed and returns a grade. This indicates that image-quality validation still needs improvement. Image 13 also needs a human decision on whether its blur and glare are severe enough to make it ungradable.

For defect detection, the new results show qualitative improvements on several cases. For example, the new model identifies corner whitening on image 1, detects multiple defect types on image 12, and identifies the extensive wear and crease on image 16. However, it still misses the corner damage and bending described by the human for image 3. On image 4, the AI describes a vertical crease while the human describes a horizontal crease; on image 5, the human reports a tear while the AI reports a horizontal crease. These should be checked against the original images before being classified as correct detections.

The new model reports possible additional corner/edge wear on image 13 and image 20, and additional surface or sleeve-related observations on some other images. These are candidate additional detections, not confirmed improvements, until a second human inspection verifies that the defects are actually visible.

## 6. Limitations and next evaluation steps

The human descriptions are free text rather than a fully structured, defect-by-defect ground-truth label set. Therefore, a reliable defect-level precision, recall or F1-score cannot yet be calculated from these data alone.

The gradeability metric is based on 19 unambiguous cases; image 13 is excluded pending clarification.

The model's numerical card grades (1–9) cannot be evaluated against the supplied human reference because no human numerical grades were provided.

Additional AI findings must be independently verified before being counted as correct.

For a controlled comparison of corner detection, rerun the same images with both manual and automatic corner detection, or clearly report the method used for each subset.

A stronger follow-up evaluation would create structured human labels for each defect category and have a second reviewer adjudicate disagreements and additional AI findings.

## 7. Conclusion

On image validation, the improved model performs better than the original model (18/19, 94.7% versus 16/19, 84.2%). The improved model corrects the false acceptance of an image containing no card and successfully accepts some images that the old model rejected despite visible card defects. Nevertheless, it still incorrectly accepts the heavily glared image 18. The defect-level results are promising in several cases, but additional findings and mismatched descriptions must be verified before claiming that the model consistently outperforms human inspection.
