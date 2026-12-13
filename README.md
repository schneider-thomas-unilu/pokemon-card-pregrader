# A-Eye Pokémon Card PreGrader

## What it does

A-Eye is a prototype AI-powered application that helps trading card shops assess the condition of Pokémon cards. Users upload photos of a card to analyse centering and identify visible defects, such as corner wear, scratches and bending. The application combines these findings into an experimental grade from 1 to 10. Optional market price lookups provide raw and graded price benchmarks to support buying and selling decisions. A-Eye provides preliminary assessments and does not replace professional grading.

## Users and value proposition

**Customers:** Our primary target customers are trading card shops that regularly buy, sell or evaluate Pokémon cards.

Shop employees are the main users of the application. They can use A-Eye to obtain preliminary condition assessments and consult market price benchmarks when evaluating cards.

Shop owners are the paying customers and decision-makers. The application is intended to help them improve the efficiency of their card evaluation process and provide their staff with an additional assessment tool.

Individual collectors and resellers may also find the application useful. However, the initial business model focuses on subscriptions sold to trading card shops.


**Value:** A-Eye aims to make preliminary Pokémon card condition assessments more accessible and efficient for trading card shops.

By uploading photographs of a Pokémon card, users can obtain an experimental grade between 1 and 10, an explanation of the assessment and observations about visible defects. The application also provides optional raw and professionally graded market price benchmarks.

This information can help shop employees identify potential issues before purchasing, selling or submitting cards for professional grading.

Rather than replacing experienced staff or professional grading services, A-Eye serves as a decision-support tool. Its purpose is to reduce the time required for preliminary assessments and provide additional information to support human judgement.

Ultimately, our goal is to help trading card shops evaluate Pokémon cards more efficiently while making the assessment process more consistent and accessible.


## How to run it

1. Install Docker Desktop and start it. On Windows, use the WSL 2 backend.
2. Clone the repository or download it with **Code → Download ZIP**.
3. In `app/`, copy `.env.example` to `.env` and set `GEMINI_API_KEY`. The pricing API keys are optional.
4. Run `.\start.ps1` from `app/` in PowerShell, then open [http://localhost:8080](http://localhost:8080).

See [app/README.md](app/README.md) for details, including the phone address and troubleshooting.

## Architecture

![A-Eye System Architecture](docs/architecture.svg)

A-Eye is a web-based application that follows a client-server architecture, separating the user interface, backend processing and external API integrations.

**3.1 Frontend**

The frontend is developed using ReactJS and Vite and runs directly in the user's browser.

It provides the interface through which users can upload or capture photographs of their Pokémon cards, manually adjust detected card corners and visualise the evaluation results.

Communication with the backend is handled through REST API endpoints.

**3.2 Backend**

The backend is implemented in Python using the FastAPI framework.

It is responsible for processing incoming requests, coordinating the card evaluation process, communicating with external APIs and returning structured results to the frontend.

For the AI-assisted evaluation, the backend sends the submitted photographs to the Gemini API together with predefined prompts and a structured response schema. This ensures that the returned information follows an expected format, facilitating further processing and presentation within the application.

The primary AI model is Gemini 3.8 Flash, with Gemini 3.1 Flash Lite configured as a fallback model. Both model identifiers are configurable through environment variables in the application's `.env` file, allowing the models to be changed without modifying the application code.

Each card review is processed through a single AI request containing all submitted photographs.

The front photograph is used for eligibility checks and card identification. Additional back and side photographs are used to support defect observations.

**3.3 External API Integrations**

The application integrates several external APIs to support its evaluation and market analysis:

- **Gemini API:** Performs eligibility checks, card identification and visible defect analysis.
- **PokéWallet API:** Retrieves raw market prices for ungraded Pokémon cards, including TCGplayer prices in USD and Cardmarket prices in EUR.
- **Pokémon Price Tracker API:** Retrieves market information based on historical sales of professionally graded cards.

By combining AI-assisted condition assessments with external market information, the backend returns a preliminary grade, defect observations and optional price benchmarks.

## AI components

- **Gemini 3.8 Flash** (primary) and **Gemini 3.1 Flash Lite** (fallback) handle photo eligibility, card identification, and defect observations. Configured in `app/.env` as `GEMINI_MODEL` and `GEMINI_FALLBACK_MODEL`.
- **Prompt and response schema:** `app/backend/services/gemini_contract.py`. The `GEMINI_PROMPT` constant holds the instructions, and `gemini_review_prompt()` adds the optional back and side views. The same file defines the structured response schema.
- **One request per review:** all submitted photos are sent to Gemini together in a single request. The front photo alone determines eligibility and card identification. Back and side photos inform defect observations only.
- **PokéWallet API:** raw market prices (TCGplayer in USD, Cardmarket in EUR).
- **Pokémon Price Tracker API:** median graded sale prices.
- **Data sources:** user-submitted photos, sent to Gemini at review time and not stored by the app. The front photo is used for centering. Card identity returned by Gemini is used for price lookups. The experiment uses 10 permissioned photos with reference labels.

## Evaluation

**Task**

The objective of our evaluation is to assess the reliability and effectiveness of A-Eye in detecting visible defects on Pokémon cards and to determine whether the improvements introduced during development positively affected the application's performance.

Additionally, we evaluate whether providing back and side pictures alongside the front picture improves defect detection, particularly for defects that are difficult to identify from a single perspective, such as card bending.

The evaluation focuses on five defect categories:

- Corner wear
- Edge wear
- Surface scratches
- Bending or creases
- Other visible issues

Image quality validation, execution time and estimated API costs are also evaluated as secondary metrics.

**Test Cases**

For the initial evaluation, we created a dataset consisting of 20 photographs representing different card conditions and image qualities. The dataset also includes two photographs that do not contain a card, allowing us to evaluate the application's ability to reject unsuitable inputs.

Reference labels were established through manual inspection, existing card inspection notes and a visual review of the submitted photographs. Each photograph was evaluated against the five defect categories.

Uncertain and inapplicable defect categories were excluded from the calculations to avoid introducing unsupported assumptions into the evaluation. Known defects were counted as missed when the application did not return a defect review.

A separate follow-up experiment was conducted using 10 cards to evaluate the impact of providing additional perspectives. Each card was evaluated twice:

- Using only the front picture.
- Using the front, back and right-side pictures.

Both conditions used identical front pictures, corner landmarks, backend implementations and Gemini models to ensure comparability.

**Evaluation Metrics**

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

**Baseline**

The baseline implementation corresponds to Git revision `d345a2ad4d62`, which represents an earlier version of the application.

The revised implementation introduces improvements to several components of the evaluation pipeline, including:

- Image eligibility and quality validation.
- Gemini evaluation prompts.
- Supporting edge imagery.
- Structured response validation.

To ensure a fair comparison, both implementations were evaluated using identical submitted images and automatic starting corner landmarks. EXIF orientation was normalised where necessary.

Both implementations used the same Gemini model, `gemini-3.1-flash-lite`. Model fallback and market pricing were disabled to isolate the defect evaluation process and avoid introducing additional variables.

The evaluation was performed through an automated Python script that invokes the application's FastAPI endpoint and records the original responses, HTTP status codes, execution times, token consumption and estimated API costs.

**Before and After Results**

**Overall Defect Detection**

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

**Performance by Defect Category**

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

**Image Validation, Execution Time and Cost**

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

**Multi-View Evaluation**

To investigate the limitations of evaluating cards from a single perspective, we conducted a separate experiment using 10 Pokémon cards.

The objective was to determine whether providing additional back and right-side pictures improves the application's ability to detect defects, particularly bending and creases.

**Overall Defect Detection**

| Metric          | Front Only | Front, Back and Side | Difference |
| --------------- | ---------: | -------------------: | ---------: |
| True Positives  |         10 |                   11 |         +1 |
| False Positives |          1 |                    3 |         +2 |
| False Negatives |          3 |                    2 |         −1 |
| Precision       |      90.9% |                78.6% |   −12.3 pp |
| Recall          |      76.9% |                84.6% |    +7.7 pp |

Providing additional pictures increased overall recall from 76.9% to 84.6%, allowing the application to identify more existing defects.

However, the additional visual information also introduced more unsupported findings, resulting in a decrease in precision.

**Bending and Crease Detection**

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

**Execution Time and Cost**

| Metric                | Front Only | Front, Back and Side | Difference |
| --------------------- | ---------: | -------------------: | ---------: |
| Reviews returned      |      10/10 |                10/10 |          0 |
| Execution errors      |          0 |                    0 |          0 |
| Median execution time |     4.37 s |               7.87 s |     +80.1% |
| Estimated Gemini cost |   $0.01532 |             $0.02208 |     +44.1% |

Providing additional pictures increases both execution time and API costs due to the additional visual information that must be processed by Gemini.

This represents a trade-off between the completeness of the evaluation and the resources required to perform it.

The results support our decision to make back and side pictures optional, allowing users to choose between a faster preliminary evaluation and a more comprehensive assessment.

**Failure Case Analysis**

Despite the improvements introduced during development, several limitations remain. The following failure cases were extracted from the original application responses and are quoted verbatim.

**Failure Case 1 — Undetected Corner Wear**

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

**Failure Case 2 — Undetected Card Bending**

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

**Failure Case 3 — Unsupported Corner Wear Detection**

**Test case:** Photo 20

**Implementation:** Revised

**Expected result:** No corner wear detected.

**Actual result:** Corner wear detected.

**Original response:**

> Minor whitening visible on the bottom-left and bottom-right corners.

According to the reference labels, the reported corner wear was unsupported, resulting in a false positive.

The baseline implementation also reported unsupported corner wear for this photograph, indicating that the introduced improvements did not resolve this particular issue.

**Failure Case 4 — Unsupported Crease Detection**

**Test case:** Photo 14

**Implementation:** Revised

**Expected result:** No bending or creases detected.

**Actual result:** Bending or creases detected.

**Original response:**

> A prominent vertical crease is visible running down the right side of the card.

The application reported a crease that was not supported by the reference labels.

This demonstrates that the model can produce convincing and specific descriptions of defects even when those findings are not supported by the available reference information.

**Limitations**

Although the evaluation demonstrates improvements in several areas, the results must be interpreted within the limitations of the experimental setup.

The initial dataset consists of only 20 photographs, while the multi-view evaluation consists of 10 cards. A larger and more diverse dataset would be necessary to establish the application's reliability across different card designs, conditions and lighting environments.

Furthermore, the reference labels were established through manual inspection by the project team and have not yet undergone a second independent review. Some reference labels were also revised after the initial replay, and the saved application responses were subsequently rescored.

The evaluation measures defect detection at the category level and does not independently validate the accuracy of defect localisation, severity estimation or the final preliminary grade.

Both experiments were conducted using `gemini-3.1-flash-lite`. Consequently, the measured results cannot automatically be generalised to the application's configured primary model, `gemini-3.8-flash`.

Additionally, the market pricing and financial recommendation components were excluded from the experiments. Their accuracy and effectiveness therefore remain outside the scope of this evaluation.

Finally, while the experiments provide technical evidence, further testing with actual collectors and resellers would be necessary to evaluate the application's effectiveness in real purchasing and grading decisions.

**Conclusion**

The evaluation demonstrates that the improvements introduced during the development of A-Eye increased overall defect recall, improved image quality validation and reduced median execution time.

However, the revised implementation also introduced additional false positives and increased API costs, demonstrating that improving one aspect of the evaluation process does not necessarily improve all performance metrics.

The multi-view evaluation provides particularly promising results for bending and crease detection, where providing additional pictures increased recall from 50.0% to 100.0% without introducing additional false positives within the evaluated dataset.

These findings support the design of A-Eye as a preliminary evaluation and decision-support tool rather than a replacement for professional card grading.

Future improvements should focus on reducing unsupported defect detections, expanding the evaluation dataset, independently validating reference labels and assessing the accuracy of the final grade estimation.

## Limitations, risks, privacy and ethics

**Limitations**

- The evaluation covers 20 photos for the app comparison and 10 cases for the back and right-side follow-up. This sample is too small to support general conclusions.
- The evaluation used `gemini-3.1-flash-lite`, the app's fallback model. It did not test the primary model, `gemini-3.8-flash`, so results may differ with the primary model.
- The revised app rejected 4 of the 20 photos with HTTP 422 errors, citing outline or focus problems. These photos were excluded from the defect-detection results.
- The evaluation measures defect categories only. It does not measure defect location, severity or grading accuracy.
- A front-only review cannot reveal hidden bends or back-side damage. Optional back and right-side photos improved bending detection in the follow-up, but do not remove this limitation.
- The grade is a prototype heuristic, not an official grade or a calculation of potential profit.
- The app does not authenticate cards or guarantee their resale value.
- The team's API key uses the Gemini free tier, which has per-minute and per-day request limits. The evaluation runs received no rate-limit (HTTP 429) responses. During development, `gemini-3.8-flash` exceeded its daily limit of 20 requests. The app falls back to `gemini-3.1-flash-lite` when the primary model is unavailable, returns a retryable error or times out. However, some reviews may still fail when the service is busy or limits are reached.
- Gemini may be overloaded or unavailable, delaying or preventing analysis.

**Risks**

- Users may rely too heavily on the estimated grade or price guidance when making buying and selling decisions.
- Repeated photo rejections may frustrate users, prevent them from obtaining an assessment and increase the time needed to review a card.

**Privacy**

- The app sends the front photo and any optional back and side photos to Google's Gemini API in one request. The app does not store these photos.
- The team's API key uses the Gemini free tier. Under the [Gemini API Additional Terms](https://aistudio.google.com/docs/terms), Google may use content submitted through the free tier to provide, improve and develop its products and machine learning technologies.
- Photos may contain personal information, such as a name on a card or a face in the background. Google's terms advise users not to submit personal information through the free tier.
- Price lookups use the card identity returned by Gemini, not the photos.

**Ethics**

- Use only photos you have permission to use, both in the app and in the evaluation. All evaluation photos were taken by us and are used with our permission.
- The evaluation's reference labels were assigned by us and have not yet been independently verified by a second reviewer.
- The evaluation's cost estimates use paid API rates. The team's API key uses the free tier, so the actual API charges for these evaluation runs were $0.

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

## AI tools the team used

- **GitHub Copilot:** Used through the IDE during application development to generate and modify code, implement features, debug errors and improve the application.
- **OpenAI Codex:** Used through the IDE during application development to generate and modify code, implement features, debug errors and improve the application.
- **ChatGPT:** Used through the browser for coding assistance, market research, understanding technical concepts, reviewing project documentation and general project support.
- **Claude:** Used through the browser for coding assistance, market research, understanding technical concepts, reviewing project documentation and general project support.

Development prompts for the IDE-based AI tools are documented in [prompts.md](prompts.md). AI-generated code and text were reviewed, tested and edited by us. We are responsible for the final design, implementation decisions, evaluation methods and reported results.

## Who did what

| Name | Role | Contributions |
|---|---|---|
| Mauro Pires Quintas | Backend development | Backend development, repository structure and organisation, and architecture diagram. |
| Thomas Schneider | Frontend development | Frontend design and development, user-facing quality-of-life improvements, and application testing across different devices. |

Both team members also contributed collaboratively through discussions, code reviews, testing, feedback and joint problem-solving. Responsibilities were not always strictly separated, and both contributed to the development and overall direction of the application.