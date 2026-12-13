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
| Final Submission Tag   | [final-submission](https://github.com/schneider-thomas-unilu/pokemon-card-pregrader/releases/tag/M4-final) |
| Backup Demo Video      | [Watch Demo](https://example.com/demo-video)                                                               |

---

**University of Luxembourg**  
Bachelor in Applied Information Technology  
Academic Year 2026–2027  
Digital Transformation

**Submission Date:** 13 December 2026

# 0) AI Usage Declaration

Generative artificial intelligence (ChatGPT by OpenAI) was used during the preparation of this report to assist with proofreading, grammar and spelling corrections, paraphrasing, structural improvements, and enhancing the clarity, readability and professional tone of the written content.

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

## 2.1 Image Submission

The application allows users to upload photographs of the card they wish to evaluate.

A front photograph is mandatory, while back and side photographs are optional. Providing additional perspectives can help the AI identify defects that may not be visible from the front, such as bending, creases and damage on the back of the card.

The front photograph is used to determine whether the submitted image is suitable for evaluation and to identify the card. Additional photographs provide supporting visual information for defect observations.

![A-Eye main interface](./PokêViewFrontpage.png)

*Figure 1 – A-Eye main interface*

## 2.2 Card Detection and Evaluation

For the front photograph, the application uses Computer Vision techniques to automatically detect the corners of the card and calculate its centering.

If the automatically detected corners are inaccurate, the user can manually adjust their positions until they correctly align with the card.

The corner detection process works best with a high-contrast background. For dark cards, a lighter background is recommended, while lighter cards are easier to detect against a darker background.

Accurate corner detection is particularly important because centering is one of the criteria considered during professional card grading.

The application also performs checks to determine whether the submitted front photograph is suitable for evaluation and depicts the front of a Pokémon card.

![Card corner detection](./PokéViewCorners.png)

*Figure 2 – Automatic corner detection and manual adjustment*

Before proceeding with the evaluation, submitted images must pass several quality checks. These checks identify potential issues, such as blur, glare and reflections, that could negatively affect the reliability of the assessment.

The front photograph determines eligibility and card identification. Back and side photographs are used to provide additional visual information for defect observations.

## 2.3 Grading Results and Market Analysis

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

## 3.1 Frontend

The frontend is developed using ReactJS and Vite and runs directly in the user's browser.

It provides the interface through which users can upload or capture photographs of their Pokémon cards, manually adjust detected card corners and visualise the evaluation results.

Communication with the backend is handled through REST API endpoints.

## 3.2 Backend

The backend is implemented in Python using the FastAPI framework.

It is responsible for processing incoming requests, coordinating the card evaluation process, communicating with external APIs and returning structured results to the frontend.

For the AI-assisted evaluation, the backend sends the submitted photographs to the Gemini API together with predefined prompts and a structured response schema. This ensures that the returned information follows an expected format, facilitating further processing and presentation within the application.

The primary AI model is Gemini 3.8 Flash, with Gemini 3.1 Flash Lite configured as a fallback model. Both model identifiers are configurable through environment variables in the application's `.env` file, allowing the models to be changed without modifying the application code.

Each card review is processed through a single AI request containing all submitted photographs.

The front photograph is used for eligibility checks and card identification. Additional back and side photographs are used to support defect observations.

## 3.3 External API Integrations

The application integrates several external APIs to support its evaluation and market analysis:

- **Gemini API:** Performs eligibility checks, card identification and visible defect analysis.
- **PokéWallet API:** Retrieves raw market prices for ungraded Pokémon cards, including TCGplayer prices in USD and Cardmarket prices in EUR.
- **Pokémon Price Tracker API:** Retrieves market information based on historical sales of professionally graded cards.

By combining AI-assisted condition assessments with external market information, the backend returns a preliminary grade, defect observations and optional price benchmarks.

# 4) Evaluation

## 4.1) Task

The objective of our evaluation is to assess the reliability and effectiveness of A-Eye in detecting visible defects on Pokémon cards and to determine whether the improvements introduced during development positively affected the application's performance.

Additionally, we evaluate whether providing back and side pictures alongside the front picture improves defect detection, particularly for defects that are difficult to identify from a single perspective, such as card bending.

The evaluation focuses on five defect categories:

- Corner wear
- Edge wear
- Surface scratches
- Bending or creases
- Other visible issues

Image quality validation, execution time and estimated API costs are also evaluated as secondary metrics.

## 4.2) Test Cases

For the initial evaluation, we created a dataset consisting of 20 photographs representing different card conditions and image qualities. The dataset also includes two photographs that do not contain a card, allowing us to evaluate the application's ability to reject unsuitable inputs.

Reference labels were established through manual inspection, existing card inspection notes and a visual review of the submitted photographs. Each photograph was evaluated against the five defect categories.

Uncertain and inapplicable defect categories were excluded from the calculations to avoid introducing unsupported assumptions into the evaluation. Known defects were counted as missed when the application did not return a defect review.

A separate follow-up experiment was conducted using 10 cards to evaluate the impact of providing additional perspectives. Each card was evaluated twice:

- Using only the front picture.
- Using the front, back and right-side pictures.

Both conditions used identical front pictures, corner landmarks, backend implementations and Gemini models to ensure comparability.

## 4.3) Evaluation Metrics

To evaluate the performance of our application, we use the following metrics:

| Metric                | Description                                                                                       |
| --------------------- | ------------------------------------------------------------------------------------------------- |
| True Positives (TP)   | Defect categories correctly identified by the application.                                        |
| False Positives (FP)  | Defect categories reported by the application but not supported by the reference labels.          |
| False Negatives (FN)  | Existing defect categories that the application failed to identify.                               |
| Precision             | Proportion of reported defect categories that were correctly identified.                          |
| Recall                | Proportion of existing defect categories successfully identified.                                 |
| Gate Agreement        | Agreement between the application's image acceptance decision and the reference usability labels. |
| Median Execution Time | Median time required to process an evaluation request, including communication with Gemini.       |
| Estimated API Cost    | Estimated Gemini API cost based on the reported token consumption.                                |

Precision and recall are calculated using the following formulas:

**Precision** = TP / (TP + FP)

**Recall** = TP / (TP + FN)

The evaluation measures defect detection at the category level rather than individual defects. Consequently, these metrics do not measure the accuracy of defect localisation, severity estimation or the final estimated card grade.

## 4.4) Baseline

The baseline implementation corresponds to Git revision `d345a2ad4d62`, which represents an earlier version of the application.

The revised implementation introduces improvements to several components of the evaluation pipeline, including:

- Image eligibility and quality validation.
- Gemini evaluation prompts.
- Supporting edge imagery.
- Structured response validation.

To ensure a fair comparison, both implementations were evaluated using identical submitted images and automatic starting corner landmarks. EXIF orientation was normalised where necessary.

Both implementations used the same Gemini model, `gemini-3.1-flash-lite`. Model fallback and market pricing were disabled to isolate the defect evaluation process and avoid introducing additional variables.

The evaluation was performed through an automated Python script that invokes the application's FastAPI endpoint and records the original responses, HTTP status codes, execution times, token consumption and estimated API costs.

## 4.5) Before and After Results

### 4.5.1) Overall Defect Detection

| Metric          | Baseline | Revised | Difference |
| --------------- | -------: | ------: | ---------: |
| True Positives  |       20 |      21 |         +1 |
| False Positives |        6 |       7 |         +1 |
| False Negatives |        3 |       2 |         −1 |
| Precision       |    76.9% |   75.0% |    −1.9 pp |
| Recall          |    87.0% |   91.3% |    +4.3 pp |

The revised implementation successfully identified 21 out of 23 reference-positive defect categories, compared to 20 in the baseline implementation.

Recall increased from 87.0% to 91.3%, indicating that the revised application missed fewer existing defects. However, precision decreased slightly from 76.9% to 75.0%, meaning that the improvement in recall came at the expense of an additional unsupported defect detection.

This represents a trade-off between identifying as many existing defects as possible and avoiding incorrect defect detections.

### 4.5.2) Performance by Defect Category

| Defect Category      | Baseline Precision | Revised Precision | Baseline Recall | Revised Recall |
| -------------------- | -----------------: | ----------------: | --------------: | -------------: |
| Corner wear          |              66.7% |             60.0% |           66.7% |         100.0% |
| Edge wear            |              66.7% |             66.7% |          100.0% |         100.0% |
| Surface scratches    |             100.0% |            100.0% |          100.0% |         100.0% |
| Bending or creases   |              83.3% |             80.0% |           83.3% |          66.7% |
| Other visible issues |              75.0% |            100.0% |          100.0% |         100.0% |

The most significant improvement was observed in corner wear detection, where recall increased from 66.7% to 100.0%. However, this also introduced additional false positives, reducing precision.

Surface scratch and edge wear detection remained unchanged, while the detection of other visible issues improved in precision.

Bending and crease detection experienced a decrease in both precision and recall. This limitation was investigated further through the multi-view evaluation.

### 4.5.3) Image Validation, Execution Time and Cost

| Metric                | Baseline |  Revised | Difference |
| --------------------- | -------: | -------: | ---------: |
| Reviews returned      |    20/20 |    16/20 |         −4 |
| Execution errors      |        0 |        0 |          0 |
| Gate agreement        |    80.0% |   100.0% |     +20 pp |
| Median execution time |   5.69 s |   3.93 s |     −30.9% |
| Estimated Gemini cost | $0.01414 | $0.02567 |     +81.5% |

One of the most significant improvements was observed in the image quality validation process. While the baseline implementation agreed with 16 out of 20 reference usability labels, the revised implementation achieved agreement across all 20 test cases.

The revised implementation rejected four unsuitable inputs instead of returning potentially unreliable evaluations. This demonstrates the importance of validating submitted images before performing defect detection.

Furthermore, the median execution time decreased by approximately 30.9%, improving the responsiveness of the application.

However, the estimated Gemini API cost increased by approximately 81.5%. Although the absolute cost remains low within this experiment, this increase represents a trade-off that should be considered when scaling the application.

The execution time and cost comparison covers the complete request pipeline, including rejected requests, rather than exclusively successful defect reviews.

## 4.6) Multi-View Evaluation

To investigate the limitations of evaluating cards from a single perspective, we conducted a separate experiment using 10 Pokémon cards.

The objective was to determine whether providing additional back and right-side pictures improves the application's ability to detect defects, particularly bending and creases.

### 4.6.1) Overall Defect Detection

| Metric          | Front Only | Front, Back and Side | Difference |
| --------------- | ---------: | -------------------: | ---------: |
| True Positives  |         10 |                   11 |         +1 |
| False Positives |          1 |                    3 |         +2 |
| False Negatives |          3 |                    2 |         −1 |
| Precision       |      90.9% |                78.6% |   −12.3 pp |
| Recall          |      76.9% |                84.6% |    +7.7 pp |

Providing additional pictures increased overall recall from 76.9% to 84.6%, allowing the application to identify more existing defects.

However, the additional visual information also introduced more unsupported findings, resulting in a decrease in precision.

### 4.6.2) Bending and Crease Detection

| Metric          | Front Only | Front, Back and Side |
| --------------- | ---------: | -------------------: |
| True Positives  |          2 |                    4 |
| False Positives |          0 |                    0 |
| False Negatives |          2 |                    0 |
| Precision       |     100.0% |               100.0% |
| Recall          |      50.0% |               100.0% |

The most significant improvement was observed in bending and crease detection.

When using only the front picture, the application successfully identified two out of four cards with bending or creases. When additional pictures were provided, all four affected cards were correctly identified without introducing additional false positives.

These results demonstrate the value of providing additional perspectives when evaluating the physical condition of a Pokémon card, particularly for defects that cannot be reliably identified from a front-facing picture.

### 4.6.3) Execution Time and Cost

| Metric                | Front Only | Front, Back and Side | Difference |
| --------------------- | ---------: | -------------------: | ---------: |
| Reviews returned      |      10/10 |                10/10 |          0 |
| Execution errors      |          0 |                    0 |          0 |
| Median execution time |     4.37 s |               7.87 s |     +80.1% |
| Estimated Gemini cost |   $0.01532 |             $0.02208 |     +44.1% |

Providing additional pictures increases both execution time and API costs due to the additional visual information that must be processed by Gemini.

This represents a trade-off between the completeness of the evaluation and the resources required to perform it.

The results support our decision to make back and side pictures optional, allowing users to choose between a faster preliminary evaluation and a more comprehensive assessment.

## 4.7) Failure Case Analysis

Despite the improvements introduced during development, several limitations remain. The following failure cases were extracted from the original application responses and are quoted verbatim.

### Failure Case 1 — Undetected Corner Wear

**Test case:** Photo 3

**Implementation:** Baseline

**Expected result:** Corner wear detected.

**Actual result:** Corner wear not detected.

**Original response:**

> The corners appear sharp and show no visible signs of whitening or fraying.

The application failed to identify existing corner wear, resulting in a false negative.

After the improvements were introduced, the revised implementation returned the following response for the same photograph:

> Minor whitening visible on the top-left and bottom-left corners.

The revised implementation successfully identified the defect category that was previously missed.

### Failure Case 2 — Undetected Card Bending

**Test case:** Card 3

**Implementation:** Revised, front-only evaluation.

**Expected result:** Bending detected.

**Actual result:** Bending not detected.

**Original response excerpt:**

> `"evidence": ""`

The application failed to identify the existing bending when provided with only the front picture.

When the front, back and right-side pictures were submitted, the application returned the following response:

> The right-edge profile view shows a clear, non-flat curvature of the card.

This demonstrates how additional perspectives can provide visual information that is unavailable in a single front-facing picture.

### Failure Case 3 — Unsupported Corner Wear Detection

**Test case:** Photo 20

**Implementation:** Revised

**Expected result:** No corner wear detected.

**Actual result:** Corner wear detected.

**Original response:**

> Minor whitening visible on the bottom-left and bottom-right corners.

According to the reference labels, the reported corner wear was unsupported, resulting in a false positive.

The baseline implementation also reported unsupported corner wear for this photograph, indicating that the introduced improvements did not resolve this particular issue.

### Failure Case 4 — Unsupported Crease Detection

**Test case:** Photo 14

**Implementation:** Revised

**Expected result:** No bending or creases detected.

**Actual result:** Bending or creases detected.

**Original response:**

> A prominent vertical crease is visible running down the right side of the card.

The application reported a crease that was not supported by the reference labels.

This demonstrates that the model can produce convincing and specific descriptions of defects even when those findings are not supported by the available reference information.

## 4.8) Limitations

Although the evaluation demonstrates improvements in several areas, the results must be interpreted within the limitations of the experimental setup.

The initial dataset consists of only 20 photographs, while the multi-view evaluation consists of 10 cards. A larger and more diverse dataset would be necessary to establish the application's reliability across different card designs, conditions and lighting environments.

Furthermore, the reference labels were established through manual inspection by the project team and have not yet undergone a second independent review. Some reference labels were also revised after the initial replay, and the saved application responses were subsequently rescored.

The evaluation measures defect detection at the category level and does not independently validate the accuracy of defect localisation, severity estimation or the final preliminary grade.

Both experiments were conducted using `gemini-3.1-flash-lite`. Consequently, the measured results cannot automatically be generalised to the application's configured primary model, `gemini-3.8-flash`.

Additionally, the market pricing and financial recommendation components were excluded from the experiments. Their accuracy and effectiveness therefore remain outside the scope of this evaluation.

Finally, while the experiments provide technical evidence, further testing with actual collectors and resellers would be necessary to evaluate the application's effectiveness in real purchasing and grading decisions.

## 4.9) Conclusion

The evaluation demonstrates that the improvements introduced during the development of A-Eye increased overall defect recall, improved image quality validation and reduced median execution time.

However, the revised implementation also introduced additional false positives and increased API costs, demonstrating that improving one aspect of the evaluation process does not necessarily improve all performance metrics.

The multi-view evaluation provides particularly promising results for bending and crease detection, where providing additional pictures increased recall from 50.0% to 100.0% without introducing additional false positives within the evaluated dataset.

These findings support the design of A-Eye as a preliminary evaluation and decision-support tool rather than a replacement for professional card grading.

Future improvements should focus on reducing unsupported defect detections, expanding the evaluation dataset, independently validating reference labels and assessing the accuracy of the final grade estimation.

## Business case

### 1. Customer and user

- **User:** shop staff who assess cards for buying, selling, or bundling collections.
- **Payer:** the shop owner. In small shops, the owner is often also the user.
- **Decision maker:** the shop owner.

### 2. Segment and size

- **Served market (Luxembourg, floor estimate):** about six shops that sell trading cards, based on a Google Maps search for Luxembourg trading card and game shops, December 2026. Three are card specialists, and three are game or toy shops that may buy collections. This is a count of visible listings, not a census.
- **Served market revenue:** 6 shops × €29 × 12 months = €2,088 a year, at the maximum share.
- **Implication:** Luxembourg alone cannot reach break-even at this price. Growth needs neighbouring markets, which are not sized here.

### 3. Business model

Monthly subscription for businesses. The shop pays one fee per month for unlimited card reviews, with price benchmarks included. Billing is monthly. The product is sold to businesses only, because the Gemini API terms restrict use to professional or business purposes.

### 4. Price and evidence

- **Price:** €29 per shop per month. This is an assumption. No shop has agreed to this price, and no interview has tested it.
- **Evidence (current alternative cost):** SnapGradeAI's Collector pack costs $12 for 8 pre-grades, which is $1.50 per pre-grade (checked 13 December 2026 on snapgradeai.com). At 40 reviews a month, that is $60. A-Eye at €29 is about €0.73 per review at the same volume (≈ $0.84 at an assumed rate of €1 = $1.15). The two products differ in features, so this compares price only.

### 5. Unit economics

**Usage assumption:** The subscription includes unlimited reviews, but the cost model assumes an average of 40 reviews per shop per month. Actual costs will depend on usage. This assumption needs to be tested during the pilot.

**Unit:** one active shop subscription for one month, with 40 card reviews per shop per month (assumption).

**AI cost per review (Gemini 3.8 Flash, paid tier, Google AI pricing page, checked 13 December 2026):**
- Measured on one successful review: 3,248 input tokens and 447 output tokens.
- Current input price: $0.75 per million. Output: $3.75 per million.
- Cost per review: (3,248 × 0.75 + 447 × 3.75) ÷ 1,000,000 = $0.0041.
- From 1 January 2027: input $1.50, output $7.50. Cost per review: $0.0082.

These estimates are based on token usage from one successful review. Actual costs may vary with photo count, image content and response length. The 2027 estimate uses the projected prices stated above and should be rechecked before launch.

**Per shop per month (40 reviews):**
- AI cost now: 40 × $0.0041 = $0.16, about €0.14.
- AI cost from 2027: 40 × $0.0082 = $0.33, about €0.29.

**Other variable costs per shop per month:**
- Payment processing: assumed 2.9% + €0.25 = €1.09. Verify with the payment provider.
- Support: assumed 15 minutes at €25 an hour = €6.25.

**Total variable cost (now):** €0.14 + €1.09 + €6.25 = €7.48.

**Contribution per shop per month:** €29.00 − €7.48 = **€21.52**, a **74.2%** margin.

Without the support allowance, variable cost is €1.23, contribution €27.77, and margin 95.8%.

Hosting is treated as a fixed monthly cost rather than a per-review variable cost. The model assumes the listed hosting plan can support the expected pilot usage.

### 6. Fixed costs and break-even

| Item | Monthly cost | Basis |
|---|---|---|
| Pokémon Price Tracker API plan | €8.69 | $9.99 plan, converted at an assumed €1 = $1.15 |
| Hosting (Hetzner Cloud, shared regular performance, 1 vCPU, 20 TB traffic) | €4.99 | Hetzner Cloud pricing page, checked 13 December 2026, excluding VAT.|
| Domain (.com, renewal price, Namecheap, checked 13 December 2026) | €1.23 | €14.77 a year ÷ 12 |
| Accounting and legal basics | €150.00 | Estimate, not quoted. To be replaced with a firm's published or written price. |
| **Total** | **€164.91** | |

**Break-even:** €164.91 ÷ €21.52 per shop = 7.7, so **8 paying shops**.

Founder time is not included. Insurance, marketing, and the paid Gemini tier's fixed charges, if any, are also not included.

### 7. Cold start

- **Product usefulness:** the app works from the first photo. It needs no customer data to be useful, and the price benchmarks come from PokéWallet and Pokémon Price Tracker.
- **First customers:** Luxembourg has about six prospects, so the first 100 shops must come from neighbouring markets. This needs a separate market size and is not yet tested.
- **First data:** the evaluation has 20 team photos. Shop photos could extend it, but only with the owners' written permission.

### 8. Competition

- **Status quo:** experienced staff judge condition by eye. It is free and fast, but not recorded or comparable.
- **SnapGradeAI:** free first grade, then $1.50 per pre-grade on the Collector pack, with sub-grade breakdowns behind paid credits. A-Eye differs by showing defect locations, visible evidence, and price benchmarks.
- **PSA pre-grade with professional grading:** Value at $39.99 and 70–100 business days. A-Eye is a fast first check before this cost, not a replacement for it.

### 9. Go-to-market

- **First 100 shops:** trading card communities on Discord and Facebook, plus in-person card events in neighbouring countries. Luxembourg shops alone cannot supply 100 customers.
- **Cost per acquired shop (guess):** €50, equal to about two hours of founder time at €25 an hour. No paid advertising is assumed.

### 10. Risks

- **Model price and availability:** Gemini input and output prices roughly double from 1 January 2027, which doubles the AI cost per review but leaves it under €0.30 a shop per month. The evaluation logged three HTTP 503 responses before one success, and the primary model reached its free-tier daily limit during development. A paid tier removes the daily limit.
- **Data rights:** the team owns its evaluation photos. Shop photos need written permission and a deletion policy.
- **Regulation:** GDPR applies to any personal data in photos, such as names on documents. Google's Data Processing Addendum covers paid-tier processing, according to the Gemini terms. The EU AI Act is assumed not to apply to card condition scoring, but this needs checking.
- **Single dependency:** the Gemini API. The fallback model is also from Google, and no second provider has been tested.
- **Data providers:** PokéWallet and Pokémon Price Tracker terms can change, and the free tiers have daily limits.
- **Terms of use:** the Gemini terms restrict consumer use and reliance on the service for financial advice. The app must present its output as decision support.

### 11. Next steps (three months, €50,000, assumed allocation)

| Item | Budget | Outcome |
|---|---|---|
| Paid Gemini billing, legal and data-protection review | €5,000 | Compliant terms, deletion policy, and data processing agreement in place |
| Independent labelling of 100 card photos by a second reviewer | €3,000 | Evaluation with independent labels |
| Pilot with shops in Belgium, Germany, and France | €15,000 | Interviews and a pilot offer with at least 15 shops |
| Product work: accounts, payments, and hosting | €20,000 | Subscription sign-up and billing live |
| Contingency | €7,000 | Reserve |

**Target at the end of three months:** at least 9 paying shops. The calculated break-even point is 8 shops, so the ninth shop provides a small buffer. Without an independent label review and shop interviews, the evidence stays limited.

# 6) Privacy, Risk and Ethics

## 6.1 Privacy

Users voluntarily upload photographs of their Pokémon cards for evaluation. However, these photographs may unintentionally contain personal information, such as names or faces, in the background.

A-Eye sends submitted photographs to the Gemini API for processing during a review. The application does not persistently store the submitted photographs.

As A-Eye currently uses the free tier of Google's Gemini API, Google may use submitted content to provide, improve and develop its products and machine learning technologies.

Consequently, users should avoid submitting photographs containing personal information.

The team took and owns the photographs used in the evaluation or has permission to use them. Evaluation labels were assigned by the project team and have not yet been independently verified.

If A-Eye were deployed commercially, further work would be required to review the applicable data protection requirements, including GDPR obligations and the need for appropriate agreements with external service providers.

## 6.2 Risk

The main risk associated with A-Eye is inaccurate card evaluation, which could lead to financial losses if users rely on incorrect assessments when purchasing, selling or submitting cards for professional grading.

Potential inaccuracies include:

- False positive defect detections.
- False negative defect detections.
- AI-generated observations that are not supported by the photographs.
- Incorrect preliminary grade estimations.
- Outdated or unavailable market price information.

The application also depends on external services, particularly the Gemini API and market data providers.

During development, the primary Gemini model reached its free daily request limit of 20 requests. The application is configured to fall back to Gemini 3.1 Flash Lite when the primary model is unavailable, encounters a retryable error or times out.

However, external service outages, API rate limits and changes to service terms may still interrupt evaluations.

These limitations must be considered when interpreting the application's results.

## 6.3 Ethics

To promote responsible AI usage, A-Eye presents its grades as preliminary assessments rather than official professional grades.

The application provides explanations and visual representations of detected defects to help users understand the observations made by the AI.

The purpose of these explanations is to make the assessment process more transparent and to encourage users to review the results rather than accept them without question.

A-Eye does not authenticate Pokémon cards, guarantee resale values or replace human judgement.

Our objective is to support informed decision-making while avoiding misleading users about the reliability and authority of AI-generated assessments.

## 6.4 Other

Further technical, business and implementation details are available in the project's README.

# 7) Limitations and Known Bugs

## 7.1 Limitations

- **Limited evaluation dataset:** The evaluation consists of 20 photographs for the application comparison and 10 cases for the multi-view evaluation. This sample size is insufficient to generalise the results to a wider range of Pokémon cards and imaging conditions.

- **Model-specific evaluation:** Both experiments were conducted using `gemini-3.1-flash-lite`, the application's fallback model. The primary model, `gemini-3.8-flash`, was not evaluated and may produce different results.

- **Image rejection:** The revised application rejected 4 out of 20 photographs with HTTP 422 responses due to blur or unverified card outlines. Consequently, no defect assessments were generated for these photographs.

- **Evaluation scope:** The evaluation measures defect detection at the category level. It does not assess the accuracy of defect localisation, severity estimation or final grade estimation.

- **Limited visual information:** Front-only evaluations cannot reliably identify hidden bends or damage on the back of a card. Although optional back and right-side photographs improved bending detection, they do not entirely eliminate these limitations.

- **Preliminary grading:** The estimated grade is based on a prototype grading heuristic and does not constitute an official professional grade or a reliable calculation of potential profit.

- **Card authenticity and market value:** The application does not authenticate Pokémon cards or guarantee their resale value.

- **API rate limits:** The project currently relies on the free tier of the Gemini API, which imposes per-minute and daily request limits. Although no HTTP 429 responses occurred during the evaluation, the primary model exceeded its daily limit of 20 requests during development. The application automatically switches to `gemini-3.1-flash-lite` when the primary model is unavailable, encounters a retryable error or times out. Nevertheless, evaluations may still fail during periods of high usage.

- **External service dependency:** The application relies on external APIs. Service outages, model overload, increased response times or unavailable market data may delay, interrupt or prevent evaluations.

## 7.2 Known Bugs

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

## 9.1 Mauro Pires Quintas

- Backend development.
- Repository structure and organisation.
- Architecture diagram.

## 9.2 Thomas Schneider

- Frontend design and development.
- User-facing quality-of-life improvements.
- Application testing across different devices.

## 9.3 Collaborative Work

Although the responsibilities listed above represent our primary areas of contribution, it is difficult to establish a strict separation of individual contributions, as the majority of the project was developed collaboratively.

Much of our work was carried out during late-night Discord sessions, involving continuous communication, mutual code reviews, technical discussions and joint problem-solving.

Throughout the development process, we regularly reviewed each other's progress, exchanged feedback and sought each other's advice and opinions on both technical and design decisions.

Consequently, the final product reflects our combined efforts, with both team members actively contributing to its development, improvement and overall direction.