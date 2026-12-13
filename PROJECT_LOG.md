# Digital Transformation: A-Eye

## 2026-10-12 — Milestone 1: Problem and customer validation
1) ### Problem Statement:

   Professional trading card resellers must make rapid purchasing decisions, often under pressure and with limited information about a card’s condition. Misjudgments, distractions, or lack of grading expertise can lead to costly mistakes, as submitting a card for professional grading requires both significant financial investment and time. An inaccurate assessment can reduce profit margins or turn a promising purchase into a loss.  
   Our application addresses this challenge by allowing users to scan trading cards and receive a consistent, AI-assisted pre-grading estimate. By suggesting a potential grade and helping assess whether professional grading is financially worthwhile, the application supports faster, more informed purchasing decisions and reduces the risk of costly miscalculations.  
   Furthermore, it lowers the barrier to entry for less experienced resellers, enabling them to evaluate potential purchases more confidently and compete more effectively in the trading card market.  
   Cost Table:  
   

| Company | Service Tier | Grading Fee  (per Card) | Estimated Grading Time (in days) |
| :---- | :---- | :---- | :---- |
| PSA Europe | Standard | 49.99€ | 80-90 |
|  | Priortiy | 69.99€ | 70-90 |
|  | Express | 199€ | 25-35 |
|  | Super Express | 349€ | 25-35 |
| CGC | Bulk (min 25 cards) | 17€ | 150 |
|  | Economy | 20€ | 90 |
|  | Standard | 55€ | 10 |
|  | Express | 100€ | 5 |
|  | Walkthrough | 200€ | 2 |

   

2) ### Users and Customers

   The primary users are trading card resellers and professional card dealers who regularly buy ungraded cards, assess their condition, submit promising cards to grading companies such as PSA, TAG, or CGC, and resell them for a profit.  
   The application is especially valuable to:  
* Professional resellers: process many cards and need to make quick, consistent purchasing decisions.  
* Small card-shop owners and independent sellers: need to minimize grading costs and avoid unprofitable purchases.  
* Beginner resellers: lack the experience to accurately estimate a card's potential grade and resale value.  
  The resellers and card businesses themselves would pay for the application, likely through a monthly subscription. They are the direct beneficiaries of fewer costly mistakes, better purchasing decisions, and more efficient card evaluation. Individual collectors could be a secondary customer segment.  
  According to [Grand View Research](https://www.grandviewresearch.com/industry-analysis/trading-cards-market-report), the global trading cards market was valued at approximately \$30 billion in 2025, with a projected value of \$32.1 billion in 2026\.


3) ### Interviews

   Our earlier email outreach received no response. We have no reseller interview findings to report. The [reseller pilot](evaluation/reseller-pilot.md) gives us a consistent test and a place to record evidence after people try the app.
   

4) ### Alternatives

The most common alternative is to rely on personal experience and knowledge to assess a card's condition. However, even experienced resellers can overlook minor defects or make mistakes due to distractions and time pressure. Developing reliable grading expertise also takes considerable time, creating a significant barrier to entry for new resellers

Resellers can purchase cards based on their initial impressions and submit them directly for professional grading. Although this approach can be profitable, it exposes buyers to considerable financial risk when the final grade is lower than expected, potentially resulting in lost money and wasted time.

[SnapCard](https://trysnapcard.com/) already offers AI-assisted card pre-grading. However, its iOS-only availability may exclude Android users, representing a potential opportunity for our application. Some user reviews also raise concerns about subscription pricing and grading accuracy. These concerns highlight areas where we could differentiate our product through broader platform support, competitive pricing, and reliable, transparent grade estimates.

5) ### Value proposition

For trading card resellers who need to assess ungraded cards quickly and avoid costly grading mistakes, our application is an AI-powered pre-grading tool that estimates card grades and helps determine whether professional grading is financially worthwhile, unlike manual inspection or existing pre-grading tools that may be inaccessible or insufficiently reliable for their needs. 

6) ### Why AI?

AI enables our application to analyze card images and detect subtle defects, such as scratches, edge wear, corner damage, and centering issues, that may be overlooked during manual inspection. Without AI, evaluating each card would require significant expertise and time, making large-scale, consistent pre-grading difficult and expensive. AI allows us to automate this initial assessment, provide rapid grading estimates, and help resellers make informed purchasing decisions before investing in professional grading. 


## 2026-10-19 — Milestone 2: Experiment (feedback received)

**Feedback (19 Oct 2026):** The first experiment was a single card checked by hand in the ChatGPT interface, which is not a repeatable experiment. M2 requires a script that others can run, at least ten labeled cases, and per-defect counts of defects found and defects invented. Every task needs a named owner.

**Rework (30 Oct 2026):** replaced the manual ChatGPT pilot with `run_experiment.py`; labeled ten photos across five categories; added manual centering measurement in `measure_centering.py`.

### Experiment design
- **Question:** Can Gemini 3.8 Flash identify corner wear, edge wear, surface scratches, card bending, and other visible issues in card photos?
- **Dataset:** [10] card photos in `experiment/cases.csv`. Labels in `experiment/reference_defects.csv` (5 categories × 10 photos = 50 pairs).
- **Method:** One image per API request. The script records responses, latency, and token use. Centering is excluded from the model and measured in code from manually selected landmarks.
- **Headline metric:** Precision and recall, reported per defect type and in aggregate. Precision shows how many detections were real (invented defects lower it). Recall shows how many real defects were found.
- **Uncertain labels:** Excluded from the metrics and counted separately.


## 2026-11-16 — Milestone 3: Minimum viable product

### Review feedback received (23 Nov 2026)
- The AI feature was optional and off by default, so it was not in the critical path.
- Core features were missing: grade range, marked photo, and profit calculation.
- The submission had no repository link or tag.
- The AI found none of the labelled defects (photos 1, 3, and 4 contain corner wear or a scratch). Gemini returned "no defect" in every category.
- Requests failed with HTTP 503 under load, and users saw the raw error message.
- The quality check passed a heavily blurred photo and did not check that a card was present.

### Changes since feedback (verify each one and link its commit)
- **AI in the critical path:**
- **Result screen:**
- **Profit calculation:**
- **Quality check:**

## 2026-11-30 — Milestone 4: Testing and iteration

### Feedback received (4 Dec 2026)
- The headline metric measured photo acceptance (84% → 95%), not defect detection.
- Results were copied by hand and contained errors.
- The evaluation write-up described our own grading as "supplied by the user".
- The results tables did not render on GitHub because of blank lines between rows.
- Card 3 (worn and bent) still returned no defects.
- The failure cases were paraphrased, not quoted.
- There was no customer evidence.

### Evaluation design
- **Dataset:** 20 card photos, labelled by us before any app run.
- **Headline metric:** Defects found (true positives) and defects invented (false positives) per category, with precision and recall. Photo acceptance is reported separately as a secondary measure.

## 2026-12-13 — Final submission

**Completed:**
- Final report (PDF) and slides (PDF).
- Problem, customer, and value proposition.
- Product with screenshots, architecture diagram, and how it works.
- Evaluation on 20 labelled card photos, before and after changes.
- Business case with unit economics.
- Privacy, risk, and ethics; limitations; AI tools used; who did what.
- README tested on a second machine, with `.env.example` and example data.

**Customer evidence:** No reseller interviews or pilots completed. One card shop visit, which provided no interview data.