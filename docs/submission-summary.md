# Pokémon Card PreGrader — Project Summary

## Problem and target user

Pokémon card resellers must decide whether an ungraded card is worth buying or submitting for professional grading. Fees, shipping, time, and uncertain condition can turn a poor decision into a loss. The proposed tool is for resellers and collectors who want a transparent preliminary inspection and a grading-versus-raw-sale calculation.

## Customer discovery and alternatives

We have no completed reseller sessions on record. Customer needs, willingness to pay, and decision thresholds remain hypotheses. The [reseller pilot](../evaluation/reseller-pilot.md) specifies how we will test the tool and record evidence with three active resellers.

Alternatives include manual inspection, direct professional grading, and existing card-scanning tools. A-Eye combines a marked-up photo, geometry-based centering, and selling suggestions informed by raw and graded market benchmarks. This workflow still needs validation with users.

## Candidate approaches and current decision

The team compared a hosted vision API with a custom computer-vision model. For the MVP, the provisional choice is Gemini 3.8 Flash for qualitative surface/corner/edge observations, visible card bends or creases, and other visible issues such as stains or print defects, while code measures centering from image geometry. “Other visible issue” excludes ordinary card design and the named categories. A single front photo cannot rule out hidden bending. A provider adapter limits lock-in. A larger labeled set and user interviews may change this choice.

## Experiment status and evidence

The existing manual ChatGPT-interface pilot used one card and two reference defects. The recorded response identified both, but it also reported centering and edge wear absent from the reference. Counting those unlisted categories as negatives gives 2 true positives and 2 false positives: 50% precision and 100% recall on one card. Reference labels were made by one person, so this is not reliable accuracy evidence.

The [committed Gemini API metrics](../experiment/gemini_predictions_metrics.csv) cover ten photos and five categories. Across 47 evaluated pairs, they report 7 true positives, 4 false positives, and 7 false negatives (63.6% precision and 50.0% recall). The committed predictions file contains only a header, so these aggregates cannot be audited against per-photo API outputs from the repository alone.

The [app rerun](../evaluation/new_results.csv) covers all 20 [baseline cases](../evaluation/baseline_results.csv). Review-gate passes increased from 13 to 16. Cases 13, 16, 18, and 20 gained a pass. Case 17 lost its pass.

On cases 1–10, which passed in both runs, the number of images flagged for possible corner wear rose from 2 to 3, while surface-scratch flags fell from 1 to 0. Edge wear (2), bending (3), and other visible issues (1) retained the same counts. These are counts of flags and do not measure accuracy or case-level agreement.

## Current architecture

After photo upload or capture, the app places draggable corner handles. Submission runs photo checks, perspective-corrected centering, and Gemini eligibility and defect analysis. The review shows marked defects, an experimental grade, and selling suggestions with available raw and graded price benchmarks. See the [architecture](architecture.md) for provider and data flows.

## First cost estimate

As checked 29 October 2026, Gemini 3.8 Flash standard paid rates are $0.75 per million input tokens and $3.75 per million output tokens through 31 December 2026. Assuming 2,000 input tokens and 500 output tokens, one action is estimated at $0.003375. The experiment will record actual token use; photo tokenization and output size can differ from the planning assumptions.

## Limitations and next steps

1. Glare, blur, cropping, and viewing angle can obscure defects.
2. Current reference labels and pilot evidence are too small and subjective to establish accuracy.
3. Image analysis cannot guarantee an official grade or resale profit.

Next, review disputed labels, investigate changed photo-acceptance outcomes, and test the review and selling workflow with resellers. Use the resulting reliability, cost, latency, privacy, and user feedback to revisit the approach.

## Proposed task ownership and dates

Assignments are proposed, not accepted or completed. See the [MVP plan](decision-and-mvp-plan.md) for named owners and target dates from 3–27 November 2026.
