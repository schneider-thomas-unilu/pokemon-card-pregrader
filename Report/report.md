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
