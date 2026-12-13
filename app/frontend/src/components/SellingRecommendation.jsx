import MarketComparison from "./MarketComparison.jsx";

function getSellingRecommendation(grade, pricing) {
  if (grade >= 9) {
    return {
      title: "Recommend grading",
      description: "The estimated grade is 9–10. Check recent graded sales and total submission costs before sending the card for professional grading.",
      category: "grading",
    };
  }

  const prices = pricing?.prices ?? [];
  if (!(grade >= 8 && pricing?.graded_prices?.length && !pricing.graded_reference) &&
      pricing?.finish_identified && !pricing.printing_needs_confirmation && !pricing.shared_reference &&
      prices.length && prices.every(({ amount }) => amount < 5)) {
    return {
      title: "Consider a bundle or local sale",
      description: "The available benchmarks are below €5 or US$5. Check whether a single sale is worth the fees and shipping.",
      category: "raw",
    };
  }
  if (grade >= 8) {
    return {
      title: "Check graded sales before paying to grade",
      description:
        "Compare recent graded sales with the raw benchmarks and subtract grading, shipping, and selling costs before deciding.",
      category: "grading",
    };
  }

  if (grade >= 5) {
    return {
      title: "Recommend selling raw",
      description:
        "The estimated grade is 5–7. Selling the card ungraded may be the more practical option.",
      category: "raw",
    };
  }

  return {
    title: "Low resale potential",
    description:
      "The estimated grade is below 5. Finding a buyer may be difficult, unless the card is rare or in demand.",
    category: "low",
  };
}

export default function SellingRecommendation({ grade, pricing, identity }) {
  if (typeof grade !== "number") return null;
  const recommendation = getSellingRecommendation(grade, pricing);
  return (
    <article className={`result-card recommendation-card ${recommendation.category}`}>
      <h3>Selling recommendation</h3>
      <h4>{recommendation.title}</h4>
      <p>{recommendation.description}</p>
      <MarketComparison pricing={pricing} identity={identity} />
    </article>
  );
}
