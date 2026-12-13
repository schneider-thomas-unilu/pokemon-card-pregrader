# A-Eye

### AI-Powered Pokémon Card Pre-Grading

---

## Team

**Team Name:** A-Eye

| Name                | Student ID | Role         |
| ------------------- | ---------- | ------------ |
| Mauro Pires Quintas | 024066930A | Co-Developer |
| Thomas Schneider | 0247017738 | Co-Developer |

---

## Project Resources

| Resource               | Link                                                                                                       |
| ---------------------- | ---------------------------------------------------------------------------------------------------------- |
| Source Code Repository | [GitHub Repository](https://github.com/schneider-thomas-unilu/pokemon-card-pregrader)                      |
| Final Submission Tag   | [final-submission](https://github.com/schneider-thomas-unilu/pokemon-card-pregrader/releases/tag/final-submission) |
| Backup Demo Video      | [Watch Demo](https://www.youtube.com/watch?v=ue7XiQvQ1hY)                                                               |

---

**University of Luxembourg**  
Bachelor in Applied Information Technology  
Academic Year 2026–2027  
Digital Transformation

**Submission Date:** 13 December 2026

# 0) AI Usage Declaration

Generative artificial intelligence (ChatGPT by OpenAI) was used during the preparation of this report to assist with proofreading, grammar and spelling corrections, paraphrasing, structural improvements, and enhancing the clarity, readability, professional tone of the written content and condensing content to fit the constraints.

The tool was also used to provide constructive feedback on the presentation and organisation of the authors' ideas. The underlying concepts, project decisions and technical contributions remain the work of the authors.

Other AI tools were used during software development and project work. These are described in Section 8.

All AI-assisted content was reviewed by the authors, who take responsibility for the accuracy, originality and integrity of the final report.

# 1) Problem, Customer and Value Proposition

## Problem

Over the past few years, Pokémon cards have experienced a significant increase in popularity and demand. Beyond collecting, many people purchase, evaluate and resell cards. Trading card shops also regularly assess cards when buying collections, accepting trade-ins or preparing cards for resale.

Accurately evaluating a card's condition can be difficult, particularly for people who do not have extensive grading experience. Small defects, such as corner whitening, edge wear, scratches and bending, can significantly influence a card's condition and potential professional grade.

For trading card shops, assessing large numbers of cards can require considerable time and experience. Inexperienced staff may overlook defects, while even experienced employees may benefit from a tool that helps standardise preliminary assessments.

Professional grading services introduce additional costs and waiting times. Submitting a card without first assessing its condition can therefore create unnecessary expenses, especially when the expected grade does not justify the cost of grading.

The challenge is consequently to make preliminary card condition assessments faster and more accessible while providing useful market information to support business decisions.

## Customer

Our primary target customers are trading card shops that regularly buy, sell or evaluate Pokémon cards.

Shop employees are the main users of the application. They can use A-Eye to obtain preliminary condition assessments and consult market price benchmarks when evaluating cards.

Shop owners are the paying customers and decision-makers. The application is intended to help them improve the efficiency of their card evaluation process and provide their staff with an additional assessment tool.

Individual collectors and resellers may also find the application useful. However, the initial business model focuses on subscriptions sold to trading card shops.

## Value Proposition

A-Eye aims to make preliminary Pokémon card condition assessments more accessible and efficient for trading card shops.

By uploading photographs of a Pokémon card, users can obtain an experimental grade between 1 and 10, an explanation of the assessment and observations about visible defects. The application also provides optional raw and professionally graded market price benchmarks.

This information can help shop employees identify potential issues before purchasing, selling or submitting cards for professional grading.

Rather than replacing experienced staff or professional grading services, A-Eye serves as a decision-support tool. Its purpose is to reduce the time required for preliminary assessments and provide additional information to support human judgement.

Ultimately, our goal is to help trading card shops evaluate Pokémon cards more efficiently while making the assessment process more consistent and accessible.

# 2) The Product

A-Eye is a web-based application accessible directly through a browser. It provides an interface through which trading card shop staff can submit photographs of Pokémon cards and receive preliminary condition assessments.

The application combines Computer Vision techniques with AI-assisted image analysis and external market data.

## 2.1) Image Submission

The application allows users to upload photographs of the card they wish to evaluate.

A front photograph is mandatory, while back and side photographs are optional. Providing additional perspectives can help the AI identify defects that may not be visible from the front, such as bending, creases and damage on the back of the card.

The front photograph is used to determine whether the submitted image is suitable for evaluation and to identify the card. Additional photographs provide supporting visual information for defect observations.

![A-Eye main interface](./PokêViewFrontpage.png)

*Figure 1 – A-Eye main interface*

## 2.2) Card Detection and Evaluation

For the front photograph, the application uses Computer Vision techniques to automatically detect the corners of the card and calculate its centering.

If the automatically detected corners are inaccurate, the user can manually adjust their positions until they correctly align with the card.

The corner detection process works best with a high-contrast background. For dark cards, a lighter background is recommended, while lighter cards are easier to detect against a darker background.

Accurate corner detection is particularly important because centering is one of the criteria considered during professional card grading.

The application also performs checks to determine whether the submitted front photograph is suitable for evaluation and depicts the front of a Pokémon card.

![Card corner detection](./PokéViewCorners.png)

*Figure 2 – Automatic corner detection and manual adjustment*

Before proceeding with the evaluation, submitted images must pass several quality checks. These checks identify potential issues, such as blur, glare and reflections, that could negatively affect the reliability of the assessment.

The front photograph determines eligibility and card identification. Back and side photographs are used to provide additional visual information for defect observations.

## 2.3) Grading Results and Market Analysis

Once the submitted images have passed the quality checks, the application evaluates the condition of the card and returns an experimental grade between 1 and 10, accompanied by an explanation.

The AI analyses visible defects such as corner wear, scratches and bending. Detected defects can be visually highlighted on the submitted images, helping users understand the observations made during the assessment.

The application also integrates external APIs to retrieve market information. These integrations provide raw, ungraded card prices and market information for professionally graded cards.

By presenting condition assessments alongside market price benchmarks, A-Eye gives shop employees additional information when evaluating cards and considering whether professional grading may be worthwhile.

The application does not guarantee resale values or calculate potential profit. Its estimated grade and market information should be treated as preliminary references rather than definitive financial recommendations.

![Card grading and suggestion](./PokéViewGrade.png)

*Figure 3 – Card grade, suggestion and market comparison*

![Card defects visualization](./PokéViewDefects.png)

*Figure 4 – Card defect visualization*

# 3) Architecture Diagram

![A-Eye System Architecture](../docs/architecture.svg)

A-Eye is a web-based application that follows a client-server architecture, separating the user interface, backend processing and external API integrations.

## 3.1) Frontend

The frontend is developed using ReactJS and Vite and runs directly in the user's browser.

It provides the interface through which users can upload or capture photographs of their Pokémon cards, manually adjust detected card corners and visualise the evaluation results.

Communication with the backend is handled through REST API endpoints.

## 3.2) Backend

The backend is implemented in Python using the FastAPI framework.

It is responsible for processing incoming requests, coordinating the card evaluation process, communicating with external APIs and returning structured results to the frontend.

For the AI-assisted evaluation, the backend sends the submitted photographs to the Gemini API together with predefined prompts and a structured response schema. This ensures that the returned information follows an expected format, facilitating further processing and presentation within the application.

The primary AI model is Gemini 3.8 Flash, with Gemini 3.1 Flash Lite configured as a fallback model. Both model identifiers are configurable through environment variables in the application's `.env` file, allowing the models to be changed without modifying the application code.

Each card review is processed through a single AI request containing all submitted photographs.

The front photograph is used for eligibility checks and card identification. Additional back and side photographs are used to support defect observations.

## 3.3) External API Integrations

The application integrates several external APIs to support its evaluation and market analysis:

- **Gemini API:** Performs eligibility checks, card identification and visible defect analysis.
- **PokéWallet API:** Retrieves raw market prices for ungraded Pokémon cards, including TCGplayer prices in USD and Cardmarket prices in EUR.
- **Pokémon Price Tracker API:** Retrieves market information based on historical sales of professionally graded cards.

By combining AI-assisted condition assessments with external market information, the backend returns a preliminary grade, defect observations and optional price benchmarks.

# 4) Evaluation

## 4.1) Task

The evaluation assesses A-Eye's ability to detect visible Pokémon card defects, the impact of development improvements and whether additional viewing perspectives improve detection, particularly for bending.

Five defect categories are evaluated: corner wear, edge wear, surface scratches, bending or creases, and other visible issues. Secondary metrics include image validation, execution time and estimated API costs.

## 4.2) Test Cases

The initial dataset consists of 20 photographs with varying card conditions and image qualities, including two photographs without cards.

Reference labels were established through manual inspection, existing inspection notes and photograph reviews. Uncertain and inapplicable categories were excluded, while known defects were counted as missed when no review was returned.

A separate experiment involving 10 cards compares front-only evaluations against evaluations using front, back and right-side photographs. Both conditions use identical front photographs, corner landmarks, backend implementations and Gemini models.

## 4.3) Evaluation Metrics

| Metric | Description |
|---|---|
| True Positives (TP) | Correctly identified defect categories. |
| False Positives (FP) | Unsupported defect detections. |
| False Negatives (FN) | Missed defect categories. |
| Precision | TP / (TP + FP) |
| Recall | TP / (TP + FN) |
| Gate agreement | Agreement with reference image usability labels. |
| Median execution time | Median request processing time. |
| Estimated API cost | Gemini cost based on token consumption. |

These metrics assess category-level defect detection, not defect localisation, severity or final grading accuracy.

## 4.4) Baseline

The baseline corresponds to Git revision `d345a2ad4d62`. The revised implementation improves image validation, Gemini prompts, supporting edge imagery and structured response validation.

Both implementations use identical photographs, automatic starting corner landmarks, normalised EXIF orientation and the `gemini-3.1-flash-lite` model. Model fallback and market pricing are disabled to isolate defect evaluation.

An automated Python script invokes the FastAPI endpoint and records responses, HTTP status codes, execution times, token consumption and estimated costs.

## 4.5) Before and After Results

### 4.5.1) Overall Defect Detection

| Metric | Baseline | Revised | Difference |
|---|---:|---:|---:|
| True Positives | 20 | 21 | +1 |
| False Positives | 6 | 7 | +1 |
| False Negatives | 3 | 2 | −1 |
| Precision | 76.9% | 75.0% | −1.9 pp |
| Recall | 87.0% | 91.3% | +4.3 pp |

The revised implementation identified 21 of 23 reference-positive defect categories, compared with 20 previously. Recall improved at the expense of slightly lower precision, demonstrating a trade-off between missed and unsupported defect detections.

### 4.5.2) Performance by Defect Category

| Defect category | Precision before | Precision after | Recall before | Recall after |
|---|---:|---:|---:|---:|
| Corner wear | 66.7% | 60.0% | 66.7% | 100.0% |
| Edge wear | 66.7% | 66.7% | 100.0% | 100.0% |
| Surface scratches | 100.0% | 100.0% | 100.0% | 100.0% |
| Bending or creases | 83.3% | 80.0% | 83.3% | 66.7% |
| Other visible issues | 75.0% | 100.0% | 100.0% | 100.0% |

Corner wear recall improved significantly, while edge wear and scratch detection remained unchanged. Other visible issues improved in precision. Bending detection deteriorated, motivating the subsequent multi-view experiment.

### 4.5.3) Image Validation, Execution Time and Cost

| Metric | Baseline | Revised | Difference |
|---|---:|---:|---:|
| Reviews returned | 20/20 | 16/20 | −4 |
| Execution errors | 0 | 0 | 0 |
| Gate agreement | 80.0% | 100.0% | +20 pp |
| Median execution time | 5.69 s | 3.93 s | −30.9% |
| Estimated Gemini cost | $0.01414 | $0.02567 | +81.5% |

The revised implementation correctly rejected four unsuitable inputs, achieving 100% agreement with reference usability labels. Median execution time decreased by 30.9%, while estimated API costs increased by 81.5%.

Execution time and cost measurements cover the complete request pipeline, including rejected requests.

Appendix A examines individual cases from this benchmark. Appendix B reports the separate multi-view experiment. Appendix C links to the data and reproduction instructions.

# 5) Business Case

## 5.1) Customer and User

A-Eye targets trading card shops and professional resellers. Shop staff are the primary users, while shop owners are the payers and decision-makers.

## 5.2) Segment and Size

Approximately six potential shops were identified through a Google Maps search in Luxembourg (December 2026). At full market penetration, potential annual subscription revenue ranges from 6 × €20 × 12 = €1,440 to 6 × €100 × 12 = €7,200. Sustainable growth requires expansion into neighbouring markets, which have not yet been sized.

## 5.3) Business Model

A-Eye combines monthly business subscriptions, Enterprise contracts and prepaid evaluation credits.

| Plan | Price | Usage |
|---|---|---|
| Basic | €20/month | 500 evaluations |
| Professional | €50/month | 2,000 evaluations |
| 10K | €100/month | 10,000 evaluations |
| Enterprise | Custom pricing | More than 10,000 monthly evaluations |
| Pay-as-you-go | €0.20/evaluation | Prepaid credits |

All plans include preliminary grading, defect assessments and market price benchmarks.

## 5.4) Price and Evidence

SnapGradeAI's Collector pack costs $12 for eight evaluations (snapgradeai.com, 13 December 2026). At 40 evaluations, SnapGradeAI costs $60, compared with A-Eye's €8 ($9.20, assuming €1 = $1.15), approximately 84.7% less. This compares prices, not assessment quality.

Customer willingness to pay remains unvalidated.

## 5.5) Unit Economics

**Unit:** One active monthly business subscription, assuming full utilisation.

**AI cost:** One measured Gemini 3.8 Flash evaluation consumed 3,248 input and 447 output tokens. According to Google's pricing page (13 December 2026), projected January 2027 prices are $1.50 and $7.50 per million input and output tokens, respectively.

Cost per evaluation:

(3,248 × $1.50 + 447 × $7.50) ÷ 1,000,000 ≈ $0.0082 ≈ €0.00713.

**Other variable costs:** Payment processing (2.9% + €0.25 per transaction) and customer support (15 minutes × €25/hour = €6.25/month). Hosting is treated as a fixed cost; no persistent photograph storage is required.

| Metric | Basic | Professional | 10K |
|---|---:|---:|---:|
| Revenue | €20.00 | €50.00 | €100.00 |
| AI cost | €3.57 | €14.26 | €71.30 |
| Payment processing | €0.83 | €1.70 | €3.15 |
| Support | €6.25 | €6.25 | €6.25 |
| **Variable costs** | **€10.65** | **€22.21** | **€80.70** |
| **Contribution** | **€9.35** | **€27.79** | **€19.30** |
| **Margin** | **46.8%** | **55.6%** | **19.3%** |

Contribution equals revenue minus variable costs; margin equals contribution divided by revenue.

Pay-as-you-go credits are purchased in batches to minimise transaction fees. For example, 50 evaluations generate €10 − €0.36 (AI) − €0.54 (payment) = €9.10 contribution before support.

## 5.6) Fixed Costs and Break-even

| Monthly expense | Cost |
|---|---:|
| Pokémon Price Tracker API | €8.69 |
| Hetzner hosting | €4.99 |
| Domain registration | €1.23 |
| Accounting and legal expenses (estimate) | €150.00 |
| **Total** | **€164.91** |

Break-even at full utilisation, rounded up:

- Basic: €164.91 ÷ €9.35 = 18 customers.
- Professional: €164.91 ÷ €27.79 = 6 customers.
- 10K: €164.91 ÷ €19.30 = 9 customers.

A mixed distribution of five Basic, four Professional and one 10K subscription generates €400 in revenue and €177.21 in contribution, leaving €12.30 after fixed costs.

Taxes, marketing, insurance, additional infrastructure and initial investment recovery are excluded.

## 5.7) Cold Start

A-Eye requires no existing customer data and retrieves market prices through PokéWallet and Pokémon Price Tracker. The initial evaluation uses 20 photographs and a separate multi-view experiment involving 10 cards. Commercial pilots could expand the dataset with appropriate permissions.

## 5.8) Competition

| Alternative | A-Eye's differentiation |
|---|---|
| Manual inspection (status quo) | Structured assessments and visual defect explanations. |
| SnapGradeAI ($1.50/evaluation) | Lower proposed pricing and integrated market benchmarks. |
| PSA ($39.99, Value service) | Fast preliminary assessment before committing to professional grading. |

A-Eye does not replace professional grading or authentication.

## 5.9) Go-to-Market

The first 100 customers would be targeted through direct shop outreach, Discord, Facebook and trading card events in Luxembourg, Belgium, Germany and France.

Estimated acquisition cost: two hours of founder time × €25/hour = €50 per customer. This remains unvalidated.

## 5.10) Risks

- **API costs and availability:** Price increases, rate limits and outages may reduce profitability, particularly for the 10K plan.
- **Data rights:** Evaluation photographs are owned by the team or used with permission. Customer photographs require appropriate usage permissions and retention policies.
- **Regulation:** GDPR and applicable EU AI Act transparency obligations must be considered. A-Eye is likely a non-high-risk AI system.
- **Dependencies:** Both AI models rely on Google Gemini. PokéWallet and Pokémon Price Tracker may change their prices, quotas or terms.
- **Commercial uncertainty:** Pricing, customer demand, API capacity and acquisition costs remain unvalidated.

## 5.11) Next Steps

Proposed three-month allocation of €50,000:

| Item | Budget |
|---|---:|
| API billing, legal and data protection | €5,000 |
| Independent labelling of 100 photographs | €3,000 |
| Interviews and pilots involving at least 15 shops | €15,000 |
| Accounts, payments, usage tracking and deployment | €20,000 |
| Contingency | €7,000 |
| **Total** | **€50,000** |

The objective is to acquire ten paying subscription customers, validate pricing and usage assumptions, and reach estimated monthly operating break-even.

**A more detailed version of the business case, including financial calculations, sources, assumptions and risk analysis, is available in the project's [README on GitHub](https://github.com/schneider-thomas-unilu/pokemon-card-pregrader/blob/main/README.md).**

# 6) Privacy, Risk and Ethics

## 6.1) Privacy

Users voluntarily upload photographs of Pokémon cards, which may unintentionally contain personal information, such as names or faces. Photographs are transmitted to Google's Gemini API for processing and are not persistently stored by A-Eye. Google's retention and processing practices are governed by its applicable API terms.

Users should avoid submitting photographs containing personal information. All evaluation photographs are owned by the team or used with permission.

Commercial deployment would require further assessment of GDPR obligations, data retention policies and agreements with external service providers.

## 6.2) Risk and Bias

Inaccurate defect detection, AI hallucinations, incorrect grade estimations and outdated market prices may lead to financial losses. External service outages and API rate limits may also interrupt evaluations.

Potential model bias may result in inconsistent assessments across different card languages, designs, editions, lighting conditions and image qualities. Furthermore, the limited evaluation dataset and lack of independently verified reference labels may introduce evaluation bias.

## 6.3) Ethics and EU AI Act

A-Eye promotes responsible AI usage by presenting grades as preliminary assessments, providing explanations and visually highlighting detected defects. The application does not authenticate cards, guarantee resale values or replace human judgement.

Under the EU AI Act, a commercially deployed A-Eye would likely qualify as a non-high-risk AI system, given its intended purpose of assessing collectible cards. Applicable transparency obligations, particularly under Article 50, must be considered.

Users are informed that assessments are AI-generated. Further regulatory assessment would be required before commercial deployment.

# 7) Limitations and Known Bugs

## 7.1) Limitations

- **Limited evaluation dataset:** The evaluation consists of 20 photographs for the application comparison and 10 cases for the multi-view evaluation. This sample size is insufficient to generalise the results to a wider range of Pokémon cards and imaging conditions.

- **Model-specific evaluation:** Both experiments were conducted using `gemini-3.1-flash-lite`, the application's fallback model. The primary model, `gemini-3.8-flash`, was not evaluated and may produce different results.

- **Image rejection:** The revised application rejected 4 out of 20 photographs with HTTP 422 responses due to blur or unverified card outlines. Consequently, no defect assessments were generated for these photographs.

- **Evaluation scope:** The evaluation measures defect detection at the category level. It does not assess the accuracy of defect localisation, severity estimation or final grade estimation.

- **Limited visual information:** Front-only evaluations cannot reliably identify hidden bends or damage on the back of a card. Although optional back and right-side photographs improved bending detection, they do not entirely eliminate these limitations.

- **Preliminary grading:** The estimated grade is based on a prototype grading heuristic and does not constitute an official professional grade or a reliable calculation of potential profit.

- **Card authenticity and market value:** The application does not authenticate Pokémon cards or guarantee their resale value.

- **API rate limits:** The project currently relies on the free tier of the Gemini API, which imposes per-minute and daily request limits. Although no HTTP 429 responses occurred during the evaluation, the primary model exceeded its daily limit of 20 requests during development. The application automatically switches to `gemini-3.1-flash-lite` when the primary model is unavailable, encounters a retryable error or times out. Nevertheless, evaluations may still fail during periods of high usage.

- **External service dependency:** The application relies on external APIs. Service outages, model overload, increased response times or unavailable market data may delay, interrupt or prevent evaluations.

## 7.2) Known Bugs

- **Limited pricing data for non-English cards:** Graded market prices are not always available for non-English Pokémon cards. To address this issue, the application falls back to the corresponding English card's pricing data and displays a disclaimer informing the user of the language discrepancy. However, market values may differ between language variants.

- **Inconsistent bending detection:** Card bending remains difficult to identify reliably, particularly when only a front-facing photograph is provided. Although additional side photographs improve detection, some cases may still go undetected.

- **Inaccurate automatic corner detection:** The automatic corner detection algorithm occasionally struggles to identify the correct card boundaries, particularly under poor lighting conditions or when there is insufficient contrast between the card and its background. To mitigate this issue, users can manually adjust the detected corners before proceeding with the evaluation.

# 8) AI

## AI Tools the Team Used

- **GitHub Copilot:** Used through the IDE during application development to generate and modify code, implement features, debug errors and improve the application.
- **OpenAI Codex:** Used through the IDE during application development to generate and modify code, implement features, debug errors and improve the application.
- **ChatGPT:** Used through the browser for coding assistance, market research, understanding technical concepts, reviewing project documentation and general project support.
- **Claude:** Used through the browser for coding assistance, market research, understanding technical concepts, reviewing project documentation and general project support.

Development prompts for the IDE-based AI tools are documented in [prompts.md](../prompts.md). AI-generated code and text were reviewed, tested and edited by us. We are responsible for the final design, implementation decisions, evaluation methods and reported results.

# 9) Individual Contributions

## 9.1) Mauro Pires Quintas

- Backend development.
- Repository structure and organisation.
- Architecture diagram.

## 9.2) Thomas Schneider

- Frontend design and development.
- User-facing quality-of-life improvements.
- Cross-device application testing.

## 9.3) Collaborative Work

Although each team member had primary responsibilities, most of the project was developed collaboratively through late-night Discord sessions, mutual code reviews, technical discussions and joint problem-solving.

Both members continuously exchanged feedback and contributed to technical and design decisions. Consequently, the final product reflects our combined efforts rather than a strict separation of individual contributions.

# 10) Appendices

## Appendix A — Selected cases from the 20-photo benchmark

The [per-photo results](../evaluation/results_table/per_image_results.csv) show how the changes in Section 4 affected individual photographs. The cases below illustrate the difference between rejecting an unsuitable photograph and missing a defect in a photograph accepted for review.

| Photo | Reference observation | Outcome |
|---|---|---|
| 1 | Whitening on the upper-left corner | The baseline missed the wear. The revised app detected it. |
| 3 | Corner wear and bending | The baseline missed both categories. The revised app detected corner wear but missed bending. |
| 4 | Crease in the upper half and slight bending | The revised app returned a review but missed the bending or crease category. |
| 11 | Dark, blurred photograph | The revised app rejected the photograph. |
| 15 | Only part of the card visible | The revised app rejected the photograph. |
| 17 and 19 | No visible card face | The revised app rejected both photographs. |

Photos 3 and 4 account for both remaining false negatives in the revised benchmark. They also illustrate why agreement on image usability alone cannot establish that the review is complete.

## Appendix B — Effect of additional views

We reviewed the same ten cards twice, once with the front photograph alone and once with the back and right-side photographs added together. We alternated the order of the two conditions between cards. Both conditions returned all ten reviews.

| Measure | Front only | Front, back and right side |
|---|---:|---:|
| Reference-positive categories detected | 10 of 13 | 11 of 13 |
| Unsupported findings | 1 | 3 |
| Overall precision | 90.9% | 78.6% |
| Overall recall | 76.9% | 84.6% |
| Cards with bending or creases detected | 2 of 4 | 4 of 4 |
| Unsupported bending or crease findings | 0 | 0 |
| Median time per request | 4.37 s | 7.87 s |
| Estimated Gemini cost for ten requests | $0.01532 | $0.02208 |

With the front photograph alone, A-Eye detected bending or creases on cards 5 and 7. With all three views, it also detected them on cards 3 and 4. Across the other defect categories, correct detections fell from eight to seven. This explains why two additional bending detections produced a net gain of one correct finding overall.

Only four cards had confirmed bending or creases in our reference set. The [case-by-case comparison](../evaluation/results_table/view_comparison.md) supports testing additional views on a larger sample. Because we added both photographs together, we cannot tell how much each view contributed.

## Appendix C — Checking the reported results

The saved responses allow readers to check the figures without making new Gemini requests.

| Analysis | Reference data | Recorded responses | Results |
|---|---|---|---|
| Section 4 and Appendix A | [Photo list](../evaluation/cases.csv) and [defect labels](../evaluation/reference_labels.csv) | [Baseline](../evaluation/runs/before.jsonl) and [revised](../evaluation/runs/after.jsonl) | [Metrics by category](../evaluation/results_table/metric_summary.csv) |
| Appendix B | [Paired photographs and labels](../evaluation/multiview_reference.csv) | [Both viewing conditions](../evaluation/runs/view-comparison.jsonl) | [Multi-view results](../evaluation/results_table/view_comparison.md) |

For example, summing the revised app’s `after_tp`, `after_fp` and `after_fn` columns in the per-photo results gives 21 correct findings, seven unsupported findings and two misses. Precision is 21 / 28 = 75.0%. Recall is 21 / 23 = 91.3%.

The [evaluation guide](../evaluation/README.md) explains how to regenerate the summaries or repeat the requests. A fresh run requires a Gemini API key and may incur charges. The reference labels reflect our team's inspections and still need independent review.
