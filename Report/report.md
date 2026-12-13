# PokéView

### AI-Pokémon card grading

---

## Team

**Team Name:** A-Eye

| Name                | Student ID | Role         |
| ------------------- | ---------- | ------------ |
| Pires Quintas Mauro | 024066930A | Co-Developer |
| Schneider Thomas    | 0247017738 | Co-Developer |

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

All AI-assisted content was reviewed by the authors, who take full responsibility for the accuracy, originality and integrity of the final report.

# 1) Problem, Customer and Value Proposition

## Problem

Over the past few years, Pokémon cards have experienced a significant increase in popularity and demand. Beyond collecting, many people purchase, grade and resell cards with the intention of making a profit. However, the growing popularity of the hobby also introduces challenges, particularly for inexperienced collectors and resellers.

One of the main challenges is accurately evaluating the condition of a card before purchasing it or submitting it for professional grading. Beginners often struggle to identify defects that experienced collectors and resellers can recognise and evaluate. Consequently, they may purchase cards believing them to be in good condition, only to receive a lower-than-expected grade after investing additional time and money in the grading process.

Professional grading involves both financial costs and considerable waiting times, making the submission of cards a potentially risky investment. The experience required to accurately evaluate cards creates a significant barrier to entry, as acquiring this knowledge can take years of practice and costly mistakes.

## Customer

Our primary target customers are beginner and inexperienced Pokémon card collectors and resellers who lack the expertise required to accurately assess card conditions.

The application can also benefit experienced collectors and resellers who want to simplify and accelerate their card evaluation process before making purchasing or grading decisions.

## Value Proposition

Our application aims to bridge the gap between inexperienced and experienced collectors by making preliminary card condition assessments more accessible.

By taking pictures of a Pokémon card, users can obtain an evaluation of its condition, identify potential defects and receive an estimated preliminary grade. This information supports users in making more informed decisions when purchasing, grading or reselling cards.

Rather than replacing professional grading services, our application serves as a decision-support tool that helps users reduce financial risks, avoid unnecessary grading expenses and save time.

Ultimately, our goal is to lower the barrier to entry into the Pokémon card hobby by making card condition evaluation more accessible, allowing newcomers to participate with greater confidence.

# 2) The Product

PokéView is a web-based application accessible directly through a browser. It provides an intuitive user interface that allows users to evaluate the condition of their Pokémon cards without requiring previous grading experience.

## 2.1 Image Submission

The application prompts the user to upload front, back and side pictures of the card they wish to evaluate. While the front picture is mandatory, the back and side pictures are optional. Providing these additional pictures enables a more comprehensive assessment of potential defects, such as card bending and damage on the back of the card, which are also considered during professional grading.

![PokéView main interface](./PokêViewFrontpage.png)
_Figure 1 – PokéView main interface_

## 2.2 Card Detection and Evaluation

For the front picture, the application uses Computer Vision techniques to automatically detect the corners of the card and accurately calculate its centering. If the automatically detected corners are inaccurate, the user can manually adjust their positions until they correctly align with the card. It works best with a high contrasting background. For dark cards, use a lighter background, for lighter cards use a dark background.

Accurate corner detection is particularly important because centering is one of the main criteria considered during professional card grading.

The application also uses Computer Vision to verify whether the submitted front picture actually depicts the front of a Pokémon card rather than its back.

![Card corner detection](./PokéViewCorners.png)
_Figure 2 – Automatic corner detection and manual adjustment_

Before proceeding with the evaluation, the submitted images must pass several quality checks. These checks identify potential issues, such as glare and reflections, that could negatively affect the accuracy of the assessment.

## 2.3 Grading Results and Market Analysis

Once the submitted images have passed the quality checks, the application evaluates the condition of the card and returns a preliminary grade accompanied by an explanation.

Detected defects are visually highlighted on the submitted images, and confidence scores are provided to help users understand the reliability of the assessment. This makes the evaluation process more transparent and helps users understand the factors influencing the estimated grade.

Furthermore, the application integrates external APIs to retrieve market information and estimate the current value of the card. By combining the condition assessment with market data, PokéView provides a recommendation on whether grading the card or selling it ungraded may be more financially beneficial.

This allows users to make more informed decisions without immediately committing to the costs and waiting times associated with professional grading.

![Card grading and suggestion](./PokéViewGrade.png)
_Figure 3 – Card grade, suggestion and market comparison_

![Card defects visualization](./PokéViewDefects.png)
_Figure 4 – Card defect visualization_

# 3) Architecture diagram

![PokéView System Architecture](../docs/architecture.svg)

PokéView is a web-based application that follows a client-server architecture, separating the user interface, backend processing and external API integrations.

## 3.1) Frontend

The frontend is developed using ReactJS and Vite and runs directly in the user's browser. It provides the interface through which users can upload or capture pictures of their Pokémon cards, manually adjust detected card corners and visualise the evaluation results.

Communication with the backend is handled through REST API endpoints.

## 3.2) Backend

The backend is implemented in Python using the FastAPI framework. It is responsible for processing incoming requests, coordinating the card evaluation process, communicating with external APIs and returning structured results to the frontend.

For the AI-assisted evaluation, the backend sends the submitted pictures to the Gemini API together with predefined prompts and a structured response schema. This ensures that the returned information follows an expected format, facilitating further processing and presentation within the application.

The Gemini model used for evaluation is configurable through an environment variable defined in the .env file, allowing the model to be changed without modifying the application code.

## 3.3) External API Integrations

The application integrates several external APIs to support its evaluation and market analysis:

Gemini API: Performs eligibility checks, card identification and defect detection.

PokéWallet API: Retrieves market prices for raw, ungraded Pokémon cards.

Pokémon Price Tracker API: Retrieves historical sales and pricing information for professionally graded cards.

By combining card condition assessments with external market data, the backend generates a preliminary grade and a recommendation on whether grading or selling the card ungraded may be more beneficial.

# 4) Evaluation

## 4.1) Task

The objective of our evaluation is to assess the reliability and effectiveness of PokéView in detecting visible defects on Pokémon cards and to determine whether the improvements introduced during development positively affected the application's performance.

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

$$
Precision = \frac{TP}{TP + FP}
$$

$$
Recall = \frac{TP}{TP + FN}
$$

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

The evaluation demonstrates that the improvements introduced during the development of PokéView increased overall defect recall, improved image quality validation and reduced median execution time.

However, the revised implementation also introduced additional false positives and increased API costs, demonstrating that improving one aspect of the evaluation process does not necessarily improve all performance metrics.

The multi-view evaluation provides particularly promising results for bending and crease detection, where providing additional pictures increased recall from 50.0% to 100.0% without introducing additional false positives within the evaluated dataset.

These findings support the design of PokéView as a preliminary evaluation and decision-support tool rather than a replacement for professional card grading.

Future improvements should focus on reducing unsupported defect detections, expanding the evaluation dataset, independently validating reference labels and assessing the accuracy of the final grade estimation.

# 5) Business Case

**Market.** The global trading card games market was USD 10.4 billion in 2026 and is forecast to reach USD 19.4 billion by 2036 at a 6.5% CAGR (Future Market Insights). This figure covers new sealed product only. In North America, the market was USD 3.0 billion in 2026, and the secondary market was USD 0.8 billion in 2025, growing at 8.6% a year (Global Market Insights). Grading demand is high: major grading companies graded 3.80 million cards in November 2026, up 70% year over year (GemRate). Volume dipped in the most recent 30 days (GemRate, 12 December 2026).

**Customers.** Independent card shops in Luxembourg that buy and sell collections. A-Eye is sold to businesses only. The number of such shops in Luxembourg has not been established.

**Problem.** Shops and collectors must judge card condition before buying or submitting cards for grading. PSA's October 2026 update set Value at USD 39.99 and Standard at USD 59.99 per card, with estimated turnaround of 70–100 business days for those tiers. Grading a low-value card may cost more than it adds to its value.

**Offer.** A preliminary condition check with an experimental grade, visible defect evidence, and raw and graded price benchmarks, delivered as a web app. It supports decisions about buying, grading, or selling. It does not replace professional grading and does not authenticate cards.

**Revenue model.** Monthly subscription for business use at €100 for unlimited tokens. Business-only use follows the Gemini API terms, which limit the service to professional or business purposes.

**Costs.**

- Gemini API (paid tier, required before selling): about USD 0.004 per review now, about USD 0.008 from 1 January 2027. Based on a measured review of 3,248 input and 447 output tokens.
- Pokémon Price Tracker: the API plan costs USD 9.99 a month and covers the graded-sales lookups the app uses. The free plan allows about 50 lookups a day, which is enough for a pilot only.
- PokéWallet: free plan covers current calls, with a limit of 1,000 requests a day.
- Hosting: none while the app runs on the team's laptop. A hosted version needs a server.

**Competition.** Several free or low-cost apps already predict PSA grades from photos, including SnapGradeAI, CardGrading.app, GradePokemon, CardGrade, and Binder AI. Most do not publish independent accuracy results. A-Eye's possible advantages are its front, back, and side inputs, its visible evidence, and its published evaluation. These advantages have not been tested with customers.

**Validation status.** Three Luxembourg trading card shops were contacted by email. None replied. Customer demand is therefore untested.

# 6) Privacy, Risk and Ethics

## 6.1) Privacy

Users voluntarily upload photographs of their Pokémon cards for evaluation. However, these photographs may unintentionally contain personal or sensitive information in the background.

As PokéView currently uses the free tier of Google's Gemini API, submitted images and associated data may be used by Google to improve its services and train future AI models. Consequently, users should avoid including personal or sensitive information in their photographs.

The primary privacy concern associated with our application is therefore the potential unintentional disclosure of personal information through submitted images.

## 6.2) Risk

The main risk associated with PokéView is inaccurate card evaluation, which could lead to financial losses if users rely on incorrect assessments when purchasing, grading or reselling cards.

Potential inaccuracies include false positive and false negative defect detections, AI hallucinations and incorrect grade estimations. Furthermore, outdated market information retrieved from external APIs may result in unreliable financial recommendations.

These limitations must be considered when interpreting the application's results.

## 6.3) Ethics

To promote responsible AI usage, PokéView provides disclaimers informing users that the estimated grades are preliminary assessments rather than official professional grades.

The application also provides explanations of how grades are determined, alongside visual representations of detected defects and confidence scores.

Our objective is to remain as transparent as possible, avoid misleading users and support informed decision-making rather than replace human judgement or professional grading services.

## 6.4) Other

You can find a more detailed view in our README of the project.

# 7) Limitations and known bugs

## 7.1) Limitations

- **Limited evaluation dataset:** The evaluation consists of 20 photographs for the application comparison and 10 cases for the multi-view evaluation. This sample size is insufficient to generalise the results to a wider range of Pokémon cards and imaging conditions.
- **Model-specific evaluation:** Both experiments were conducted using `gemini-3.1-flash-lite`, the application's fallback model. The primary model, `gemini-3.8-flash`, was not evaluated and may produce different results.
- **Image rejection:** The revised application rejected 4 out of 20 photographs with HTTP 422 responses due to outline detection or focus issues. Consequently, no defect assessments were generated for these photographs.
- **Evaluation scope:** The evaluation measures defect detection at the category level. It does not assess the accuracy of defect localisation, severity estimation or final grade estimation.
- **Limited visual information:** Front-only evaluations cannot reliably identify hidden bends or damage on the back of a card. Although optional back and right-side photographs improved bending detection, they do not entirely eliminate these limitations.
- **Preliminary grading:** The estimated grade is based on a prototype grading heuristic and does not constitute an official professional grade or a reliable calculation of potential profit.
- **Card authenticity and market value:** The application does not authenticate Pokémon cards or guarantee their resale value.
- **API rate limits:** The project currently relies on the free tier of the Gemini API, which imposes per-minute and daily request limits. Although no HTTP 429 responses occurred during the evaluation, the primary model exceeded its daily limit of 20 requests during development. The application automatically switches to `gemini-3.1-flash-lite` when the primary model is unavailable, encounters a retryable error or times out. Nevertheless, evaluations may still fail during periods of high usage.
- **External service dependency:** The application relies on external APIs. Service outages, model overload, increased response times or unavailable market data may delay, interrupt or prevent evaluations.

## 7.2) Known Bugs

- **Limited pricing data for non-English cards:** Graded market prices are not always available for non-English Pokémon cards. To address this issue, the application falls back to the corresponding English card's pricing data and displays a disclaimer informing the user of the language discrepancy. However, market values may differ between language variants.

- **Inconsistent bending detection:** Card bending remains difficult to identify reliably, particularly when only a front-facing photograph is provided. Although additional side photographs improve detection accuracy, some cases may still go undetected.

- **Inaccurate automatic corner detection:** The automatic corner detection algorithm occasionally struggles to identify the correct card boundaries, particularly under poor lighting conditions or when there is insufficient contrast between the card and its background. To mitigate this issue, users can manually adjust the detected corners before proceeding with the evaluation.

# 8) AI

## AI tools the team used

- **Claude (chat)**
- **ChatGPT**
- **GitHub Copilot**
- **OpenAI Codex**

All AI-generated code and text was reviewed, tested, and edited by us. We are responsible for the final design, the evaluation methods, and the reported results. A list of prompts was provided in the prompts.md of the project.

# 9) Individual Contributions

## 9.1) Mauro Pires Quintas

- Backend development
- Repository structure and organisation
- Architecture diagram

## 9.2) Thomas Schneider

- Frontend design and development
- User-facing quality-of-life improvements
- Application testing across different devices

## 9.3) Collaborative Work

Although the responsibilities listed above represent our primary areas of contribution, it is difficult to establish a strict separation of individual contributions, as the majority of the project was developed collaboratively.

Much of our work was carried out during late-night Discord sessions, involving continuous communication, mutual code reviews, technical discussions and joint problem-solving.

Throughout the development process, we regularly reviewed each other's progress, exchanged feedback and sought each other's advice and opinions on both technical and design decisions.

Consequently, the final product reflects our combined efforts, with both team members actively contributing to its development, improvement and overall direction.
