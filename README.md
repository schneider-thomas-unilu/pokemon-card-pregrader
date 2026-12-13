# A-Eye Pokémon Card PreGrader

## What it does

A-Eye is a prototype web app that reviews Pokémon card photos. The user uploads or photographs the front of a card, which is required. They can optionally add a back photo and a photo of the long side. On the front photo, the user adjusts the outside corners and the inner printed-border corners. The app checks photo quality, estimates centering from the selected geometry, and sends the photos to Gemini to identify visible defects such as corner wear, edge wear, surface scratches, bending, and other visible issues. These findings are combined into an experimental 1–10 grade. Optional price lookups then show raw and graded market benchmarks with a selling suggestion. Results are preliminary and do not replace professional grading.

## Users and value proposition

**Users:** Beginner and inexperienced Pokémon card collectors and resellers who find card condition hard to judge. Experienced collectors and resellers may also use it to speed up their own checks.

**Value:** A quick, preliminary condition check on card photos, with possible defects and an estimated grade. It is meant to support buying, grading, and selling decisions before users pay for professional grading. It does not replace professional grading.


## How to run it

1. Install Docker Desktop and start it. On Windows, use the WSL 2 backend.
2. Clone the repository or download it with **Code → Download ZIP**.
3. In `app/`, copy `.env.example` to `.env` and set `GEMINI_API_KEY`. The pricing keys are optional.
4. Run `.\start.ps1` from `app/` in PowerShell, then open [http://localhost:8080](http://localhost:8080).

See [app/README.md](app/README.md) for details, including the phone address and troubleshooting.

## Architecture

![PokéView System Architecture](../docs/architecture.svg)

PokéView is a web-based application that follows a client-server architecture, separating the user interface, backend processing and external API integrations.

## AI components

- **Gemini 3.8 Flash** (primary) and **Gemini 3.1 Flash Lite** (fallback) handle photo eligibility, card identification, and defect observations. Configured in `app/.env` as `GEMINI_MODEL` and `GEMINI_FALLBACK_MODEL`.
- **Prompt and response schema:** `app/backend/services/gemini_contract.py`. The `GEMINI_PROMPT` constant holds the instructions, and `gemini_review_prompt()` adds the optional back and side views. The same file defines the structured response schema.
- **One request per review:** all submitted photos are sent to Gemini together in a single request. The front photo alone determines eligibility and card identification. Back and side photos inform defect observations only.
- **PokéWallet API:** raw market prices (TCGplayer in USD, Cardmarket in EUR).
- **Pokémon Price Tracker API:** median graded sale prices.
- **Data sources:** user-submitted photos, sent to Gemini at review time and not stored by the app. The front photo is used for centering. Card identity returned by Gemini is used for price lookups. The experiment uses 10 permissioned photos with reference labels agreed by two people.

## Evaluation

**Question:** Does the app's review detect visible defects in card photos, and does adding back and right-side photos change the results?

**Method:** We recorded five defect labels for each of 20 photos before the replay, using team inspection notes and a visual review. These labels are provisional and have not yet had an independent second review. Two versions of the app were run on the same JPEGs with the same automatic starting corners, using `gemini-3.1-flash-lite`. Pricing and model fallback were disabled. Each photo and category counts as one decision. Uncertain and inapplicable labels are excluded. A known defect on a photo the app rejected counts as missed. Full details are in the [evaluation README](evaluation/README.md).

**Results: app revision comparison (20 photos)**

| App | Found (TP) | Unsupported (FP) | Missed (FN) | Precision | Recall |
| --- | --- | --- | --- | --- | --- |
| Before | 20 | 6 | 3 | 76.9% | 87.0% |
| After | 21 | 7 | 2 | 75.0% | 91.3% |

The revised app returned 16 reviews out of 20 photos. The original returned 20. Median time fell from 5.69 to 3.93 seconds. Estimated Gemini cost rose from $0.01414 to $0.02567 for the full set.

**Results: back and right-side photos (10 cases)**

| Input | Found | Unsupported | Missed | Precision | Recall |
| --- | --- | --- | --- | --- | --- |
| Front only | 10 | 1 | 3 | 90.9% | 76.9% |
| Front, back and right side | 11 | 3 | 2 | 78.6% | 84.6% |

On bending and creases, the extra views raised recall from 50.0% to 100.0% with no additional unsupported findings. Median time rose from 4.37 to 7.87 seconds.

**Failure cases**

- **Rejected photos.** The revised app rejected four photos with HTTP 422, citing an unverified outline or blur. Those photos were not reviewed, and any known defects on them count as missed.
- **Unsupported corner wear.** On several photos the app reported whitening that the reference did not record. Corner wear had the most unsupported findings in the revised app: 4 out of 10 positives.
- **Heavy alteration.** On one hand-painted card, the app described paint buildup as edge wear and corner wear.
- **Missed bending.** A single front photo could not show a crease that was visible in other views.

**Limitations**

- The sample is 20 photos for the app comparison and 10 cases for the view follow-up.
- The labels have one reviewer so far.
- The results measure defect categories only. They do not measure location, severity, or grading accuracy.
- Results come from `gemini-3.1-flash-lite`. They may differ with other models.

**Earlier experiment.** A separate Gemini-only test on 10 photos, using a different prompt and no app pipeline, gave 63.6% precision and 50.0% recall across 47 scored photo–defect pairs. Its results do not describe the app. See [experiment/README.md](experiment/README.md).

## Limitations, risks, privacy and ethics

**Limitations**

- The evaluation covers 20 photos for the app comparison and 10 cases for the back and right-side follow-up. This is too small to generalize.
- The evaluation ran on `gemini-3.1-flash-lite`, the app's fallback model. It did not test the primary model, `gemini-3.8-flash`, so results for the primary model may differ.
- The revised app rejected 4 of 20 photos with HTTP 422 errors, citing outline or focus problems. Those photos were not reviewed, so the results do not cover them.
- The evaluation measures defect categories only. It does not measure location, severity, or grading accuracy.
- A front-only review cannot show hidden bends or back-side damage. Optional back and right-side photos improved bending detection in the follow-up, but they do not remove this limit.
- The grade is a prototype heuristic, not an official grade or a profit calculation.
- The app does not authenticate cards or guarantee resale value.
- The team's API key is on the Gemini free tier, which has per-minute and per-day request limits. The evaluation runs received no rate-limit (HTTP 429) responses. During development, `gemini-3.8-flash` exceeded its daily limit of 20 requests. The app falls back to `gemini-3.1-flash-lite` when the primary model is unavailable, returns a retryable error, or times out, but on busy days some reviews may still fail.
- Gemini may be overloaded or unavailable, which delays or prevents analysis.

**Risks**

- Users may rely too heavily on the estimated grade or price guidance.
- Repeated photo rejections may frustrate users who cannot get a review. Rejections also add to the time users spend on each card.

**Privacy**

- The app sends the front photo and any optional back and side photos to Google's Gemini API in one request. The app does not store them.
- The team's API key uses the Gemini free tier. Under the [Gemini API Additional Terms](https://aistudio.google.com/docs/terms), Google uses content submitted on the free tier to provide, improve, and develop its products and machine learning technologies.
- Photos may show personal information, such as a name on a card or a face in the background. The terms ask users not to submit personal information to the free tier.
- Price lookups use the card identity returned by Gemini, not the photos.

**Ethics**

- Use only photos you have permission to use, both in the app and in the evaluation. All evaluation photos were taken by us and are used with our permission.
- The evaluation's reference labels were set by us.
- The evaluation's cost estimates use paid rates. The team's API key is on the free tier, so actual charges were $0.

## Business case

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

**Risks.**
- Demand from shops is unproven, and the shop count is unknown.
- Free competitors make it hard to charge a subscription.
- Gemini's terms restrict consumer use and reliance on the service for financial advice. The app should present its output as decision support, not advice.
- The free Gemini tier uses submitted content to improve Google's products, so billing must be on a paid tier before any customer uses the app.
- Pricing data depends on third-party APIs whose terms can change.

## AI tools the team used

- **Claude (chat):** [ADD: specific uses, e.g., drafting and restructuring documentation, reviewing code]
- **ChatGPT:** [ADD: specific uses, e.g., generating or debugging code, drafting text]
- **GitHub Copilot:** [ADD: specific uses, e.g., inline code completion in the editor]
- **OpenAI Codex:** [ADD: specific uses, e.g., generating code or tests from task descriptions]

All AI-generated code and text was reviewed, tested, and edited us. We are responsible for the final design, the evaluation methods, and the reported results.

## Who did what

| Name | Role | Contributions |
|---|---|---|
| [ADD] | [ADD] | [ADD] |

## Further reading

- [Submission summary](docs/submission-summary.md)
- [Approach comparison](docs/approach-comparison.md)
- [Architecture overview](docs/architecture.md)
- [Cost estimate](docs/cost-estimate.md)
- [Decision and MVP plan](docs/decision-and-mvp-plan.md)
- [Application README](app/README.md)
- [Experiment README](experiment/README.md)