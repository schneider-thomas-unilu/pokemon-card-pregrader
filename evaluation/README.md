# M4 evaluation: scoring rules

These rules were written before the baseline run on commit 208b4df (tag m4-baseline).

## What is tested
- The web app's /analyze endpoint, with include_ai set to true.
- The 20 photos in evaluation/images, listed in evaluation/cases.csv.
- Labels in evaluation/reference_defects.csv. Cards 1 to 10 start from the M2 reference file (experiment/reference_defects.csv). Changes are logged in PROJECT_LOG.md.

## Defect scoring (cards 1 to 10, 12, 13, 14, 16, 20)
- Each card has five rows: corner_wear, edge_wear, surface_scratch, card_bending, other_visible_issue.
- A true row is a visible defect. A false row is a clean category.
- Rows marked uncertain are excluded from recall and false-alarm counts.
- Recall = correct detections of true rows / total true rows.
- False-alarm rate = rows the app marks present on a false row / total false rows.
- Paint, tape, and tears that are not on a corner or edge count as other_visible_issue.
- Holographic patterns and glare are not defects.

## Photo-check cases (cards 11, 15, 17, 18, 19)
- These are not scored for defects. The expected outcome is recorded for each:
  - 11 (dark, blurry): retake
  - 15 (half-framed): retake
  - 17 (blank photo): no card
  - 18 (glare): glare warning
  - 19 (Post-it note): no card
- Record what the app actually returns for each, and whether it matches the expected outcome.

## Other metrics
- Failed requests (errors and their messages)
- Median and worst-case response time
- Cost per card, from the provider's price list and the token counts returned, if available