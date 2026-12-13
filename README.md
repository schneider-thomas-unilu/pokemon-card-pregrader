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

##  Business Case

### Customer and User

- **User:** Shop staff who assess cards for buying, selling, grading or bundling collections.
- **Payer:** The shop owner. In small shops, the owner is often also the user.
- **Decision maker:** The shop owner.
- **Secondary customer segment:** Independent professional resellers who require occasional or regular card evaluations.

### Segment and Size

- **Served market (Luxembourg, floor estimate):** Approximately six shops that sell trading cards, based on a Google Maps search for Luxembourg trading card and game shops in December 2026. Three are card specialists, and three are game or toy shops that may purchase collections. This is a count of visible listings rather than a comprehensive census.
- **Potential served market revenue:** Revenue depends on the subscription plans selected by customers.

| Scenario | Monthly revenue | Annual revenue |
|---|---:|---:|
| Six Basic subscriptions | €120 | €1,440 |
| Six Professional subscriptions | €300 | €3,600 |
| Six 10K subscriptions | €600 | €7,200 |
| Three Basic, two Professional and one 10K subscription | €260 | €3,120 |

These scenarios assume complete penetration of the identified Luxembourg market and represent hypothetical revenue rather than forecasts.

- **Implication:** Luxembourg represents a suitable starting point for customer validation and pilot testing. However, sustainable growth would require expansion into neighbouring markets, particularly Belgium, Germany and France. These markets have not yet been sized.

### Business Model

**Revenue model.** A-Eye proposes a hybrid revenue model combining monthly subscriptions, customised business contracts and a pay-as-you-go option. The pricing structure is designed to accommodate businesses with different usage requirements, ranging from occasional card evaluations to high-volume professional reselling.

| Plan | Price | Usage |
|---|---|---|
| Basic | €20/month | 500 monthly card evaluations for small businesses and occasional resellers. |
| Professional | €50/month | 2,000 monthly card evaluations for businesses with regular evaluation needs. |
| 10K | €100/month | 10,000 monthly card evaluations for high-volume businesses. |
| Enterprise | Custom pricing | Customised business contracts for businesses requiring more than 10,000 monthly evaluations. |
| Pay-as-you-go | €0.20/evaluation | Customers purchase prepaid evaluation credits without committing to a monthly subscription. |

All plans include card condition assessments, preliminary grade estimations and market price benchmarks.

This flexible pricing model allows customers to select a plan based on their evaluation frequency and business requirements. The pay-as-you-go option provides a lower barrier to entry, while monthly subscriptions and Enterprise contracts generate predictable recurring revenue.

The service is intended for professional and business use, in accordance with the applicable Gemini API terms.

### Price and Evidence

- **Price:** The proposed subscription prices and evaluation allowances are based on estimated operating costs, expected usage and competitor pricing. These remain assumptions, as no business has agreed to these prices and no customer interviews have validated willingness to pay.
- **Evidence (current alternative cost):** SnapGradeAI's Collector pack costs $12 for eight pre-grades, equivalent to $1.50 per evaluation (checked on 13 December 2026 on snapgradeai.com). At 40 evaluations per month, this amounts to $60. In comparison, A-Eye's pay-as-you-go option would cost €8, approximately $9.20 at an assumed exchange rate of €1 = $1.15.

| Product / Plan | Cost per evaluation at full usage |
|---|---:|
| SnapGradeAI Collector | ≈ €1.30 |
| A-Eye Pay-as-you-go | €0.20 |
| A-Eye Basic | €0.040 |
| A-Eye Professional | €0.025 |
| A-Eye 10K | €0.010 |

At 40 evaluations per month, A-Eye's pay-as-you-go option would be approximately 84.7% cheaper than the identified alternative.

The two products differ in functionality, evaluation methodology and potentially assessment accuracy. Therefore, this comparison considers pricing only and does not establish equivalence in product quality.

### Unit Economics

**Usage assumption:** Subscription customers are assumed to consume their entire monthly evaluation allowance for the purpose of calculating a conservative contribution margin. Actual usage may be lower, resulting in higher contribution margins.

**Unit:** One active business subscription for one month.

**AI cost per evaluation (Gemini 3.8 Flash, paid tier, Google AI pricing page, checked 13 December 2026):**

- Measured on one successful evaluation: 3,248 input tokens and 447 output tokens.
- Current input price: $0.75 per million tokens.
- Current output price: $3.75 per million tokens.
- Current cost per evaluation: (3,248 × 0.75 + 447 × 3.75) ÷ 1,000,000 ≈ $0.0041.
- From 1 January 2027: input price of $1.50 and output price of $7.50 per million tokens.
- Projected cost per evaluation: approximately $0.0082, equivalent to €0.00713 at an assumed exchange rate of €1 = $1.15.

The following calculations use the projected January 2027 prices, as these are more relevant to a potential commercial deployment.

These estimates are based on token consumption from one successful evaluation. Actual costs may vary depending on the number of submitted photographs, image content, response length and repeated API requests.

**Other variable costs per subscription per month:**

- Payment processing: assumed 2.9% of the transaction amount plus €0.25.
- Customer support: assumed 15 minutes per customer at €25 per hour, equivalent to €6.25 per month.

**Monthly unit economics at full subscription utilisation:**

| Metric | Basic | Professional | 10K |
|---|---:|---:|---:|
| Monthly revenue | €20.00 | €50.00 | €100.00 |
| Monthly evaluations | 500 | 2,000 | 10,000 |
| Gemini API cost | €3.57 | €14.26 | €71.30 |
| Payment processing | €0.83 | €1.70 | €3.15 |
| Customer support | €6.25 | €6.25 | €6.25 |
| **Total variable costs** | **€10.65** | **€22.21** | **€80.70** |
| **Monthly contribution** | **€9.35** | **€27.79** | **€19.30** |
| **Contribution margin** | **46.8%** | **55.6%** | **19.3%** |

All three subscription plans generate a positive contribution under the stated assumptions, even when customers consume their entire evaluation allowance.

However, the 10K plan generates a lower contribution margin due to its significantly reduced price per evaluation. Its profitability is therefore more sensitive to increases in API costs and customer support requirements.

**Pay-as-you-go economics:**

To avoid disproportionate payment processing fees on individual €0.20 transactions, customers purchase prepaid evaluation credits.

For example, a customer purchasing 50 evaluation credits:

| Metric | Amount |
|---|---:|
| Revenue | €10.00 |
| Gemini API cost | €0.36 |
| Payment processing | €0.54 |
| **Contribution before customer support** | **€9.10** |
| **Contribution margin before customer support** | **91.0%** |

Enterprise contracts are individually negotiated according to expected evaluation volumes, operating costs and customer requirements.

Hosting and market data subscriptions are treated as fixed monthly costs for the initial deployment. Higher usage volumes may require additional infrastructure or API subscriptions.

### Fixed Costs and Break-even

| Item | Monthly cost | Basis |
|---|---:|---|
| Pokémon Price Tracker API plan | €8.69 | $9.99 plan, converted at an assumed €1 = $1.15. |
| Hosting | €4.99 | Hetzner Cloud pricing page, checked 13 December 2026, excluding VAT. |
| Domain (.com) | €1.23 | Namecheap renewal price of €14.77 per year, checked 13 December 2026. |
| Accounting and legal basics | €150.00 | Estimate, not quoted. To be replaced with a firm's published or written price. |
| **Total** | **€164.91** | |

The number of customers required to reach operating break-even depends on the distribution of subscription plans and their actual utilisation.

Assuming full subscription utilisation:

| Subscription plan | Monthly contribution | Customers required for break-even |
|---|---:|---:|
| Basic | €9.35 | 18 |
| Professional | €27.79 | 6 |
| 10K | €19.30 | 9 |

**Example mixed-customer scenario:**

| Plan | Customers | Monthly revenue | Monthly contribution |
|---|---:|---:|---:|
| Basic | 5 | €100.00 | €46.75 |
| Professional | 4 | €200.00 | €111.16 |
| 10K | 1 | €100.00 | €19.30 |
| **Total** | **10** | **€400.00** | **€177.21** |

**Monthly operating result:** €177.21 − €164.91 = **€12.30**.

Under this hypothetical customer distribution, A-Eye would reach operating break-even with ten paying subscription customers, even when all customers fully utilise their monthly evaluation allowances.

Revenue from pay-as-you-go customers and Enterprise contracts is excluded from this scenario.

Founder time outside the allocated customer support allowance, insurance, marketing, taxes, initial development expenditure and potential additional infrastructure or API subscription costs are not included.

Operating break-even does not imply recovery of the initial investment.

### Cold Start

- **Product usefulness:** The application provides value from the first submitted photograph. It does not require existing customer data to function, and market price benchmarks are retrieved from PokéWallet and Pokémon Price Tracker.
- **First customers:** Luxembourg has approximately six identified prospects. Initial customer acquisition would focus on these businesses before expanding into neighbouring markets. Reaching the first 100 customers would require international expansion, which has not yet been validated.
- **First data:** The initial application evaluation contains 20 photographs, with an additional multi-view experiment involving 10 cards. Photographs provided by participating businesses could extend the evaluation dataset, subject to appropriate permission and data protection requirements.
- **Entry barrier:** The pay-as-you-go option allows businesses to evaluate the product without committing to a recurring subscription.

### Competition

- **Status quo:** Experienced shop staff assess card conditions manually. This requires no additional software expenditure and can be fast, but assessments may be subjective, inconsistent or undocumented.
- **SnapGradeAI:** Offers a free initial grade, followed by paid evaluations at $1.50 per pre-grade through its Collector pack. A-Eye aims to differentiate itself through visual defect localisation, explanations, integrated market price benchmarks and flexible business-oriented pricing.
- **Professional grading services (PSA):** The identified Value service costs $39.99 and has an estimated turnaround time of 70–100 business days. A-Eye provides a fast preliminary assessment before businesses commit to professional grading expenses. It is not intended to replace professional grading or authentication services.

A-Eye's proposed competitive advantage combines preliminary card assessment, visual explanations and market price information within a single application.

### Go-to-Market

- **First customers:** Directly approach trading card shops in Luxembourg to demonstrate the application, gather feedback and validate willingness to pay.
- **First 100 customers:** Expand customer acquisition through trading card communities on Discord and Facebook, direct business outreach and in-person trading card events in neighbouring countries.
- **Customer acquisition cost (assumption):** €50 per acquired business, equivalent to approximately two hours of founder time at €25 per hour. No paid advertising expenditure is included in this estimate.
- **Customer conversion:** Encourage businesses to initially use prepaid evaluation credits before transitioning to monthly subscriptions based on their evaluation requirements.
- **Customer retention:** Provide consistent evaluations, transparent explanations, market price benchmarks and subscription plans adapted to different business sizes.

The proposed acquisition channels, acquisition costs and conversion strategy have not yet been validated through commercial deployment.

### Risks

- **Model pricing and availability:** Gemini input and output prices are projected to double from 1 January 2027. Although the proposed subscription plans account for this increase, further price increases could reduce profitability, particularly for the 10K plan.
- **API rate limits and outages:** During development, the primary Gemini model reached its free-tier daily request limit. The evaluation also recorded three HTTP 503 responses before a successful request. Commercial deployment would require an appropriate paid API tier, while remaining subject to applicable service quotas and availability.
- **Customer usage:** Actual evaluation volumes and token consumption may differ from the assumptions used in the financial model. Multi-view evaluations and repeated requests may increase operating costs.
- **Data rights:** The team owns the evaluation photographs or has permission to use them. Photographs provided by businesses would require appropriate usage permissions and a defined deletion policy.
- **Regulation:** GDPR applies where personal data is processed. Under the EU AI Act, A-Eye would likely qualify as a non-high-risk AI system given its intended purpose of assessing collectible cards. Applicable transparency and data protection obligations require further assessment before commercial deployment.
- **Single-provider dependency:** Both the primary and fallback Gemini models are provided by Google. No alternative AI provider has been tested.
- **Market data providers:** PokéWallet and Pokémon Price Tracker may modify their pricing, request limits or terms of service. Higher evaluation volumes may require more expensive API subscriptions.
- **Terms of use:** The application must comply with applicable Gemini API terms and present its evaluations and market recommendations as decision support rather than guaranteed financial outcomes.
- **Commercial validation:** The proposed subscription prices, customer acquisition costs and willingness to pay have not yet been validated through customer interviews or commercial pilots.

### Next Steps (Three Months, €50,000, Assumed Allocation)

| Item | Budget | Expected outcome |
|---|---:|---|
| Paid Gemini billing, legal and data protection review | €5,000 | Appropriate service agreements, data processing arrangements and deletion policies. |
| Independent labelling of 100 card photographs by a second reviewer | €3,000 | Expanded evaluation dataset with independently verified reference labels. |
| Pilot with shops in Luxembourg, Belgium, Germany and France | €15,000 | Customer interviews, pricing validation and pilot offers involving at least 15 shops. |
| Product development: accounts, payments, usage tracking and hosting | €20,000 | Commercially deployable application with subscription management, prepaid credits, evaluation limits and billing. |
| Contingency | €7,000 | Reserve for unexpected technical, operational or commercial expenses. |
| **Total** | **€50,000** | |

**Target at the end of three months:** Acquire at least ten paying subscription customers and validate whether the proposed pricing structure aligns with actual customer requirements.

An illustrative customer distribution of five Basic, four Professional and one 10K subscription would generate €400 in monthly recurring revenue and an estimated monthly contribution of €177.21, exceeding the estimated fixed monthly operating costs of €164.91.

Additional objectives include validating customer willingness to pay, measuring actual evaluation consumption, assessing customer acquisition costs and verifying that external API subscriptions can support commercial usage.

The proposed budget, customer acquisition targets and financial projections remain assumptions. Without independent evaluation labels, customer interviews and commercial pilot results, the available evidence remains limited.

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