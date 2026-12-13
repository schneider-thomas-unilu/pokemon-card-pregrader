function GradedComparison({ pricing }) {
  const { card, graded_prices: prices = [], graded_reference: reference } = pricing;
  const listing = reference ?? card;
  const query = new URLSearchParams({
    _nkw: [listing.name, listing.set, listing.number, languageName(listing.language), "Pokemon PSA"].filter(Boolean).join(" "),
    LH_Sold: "1",
    LH_Complete: "1",
  });
  const usd = new Intl.NumberFormat(undefined, { style: "currency", currency: "USD", currencyDisplay: "code" });
  return (
    <div className="market-comparison">
      <h4>Graded sold prices</h4>
      {prices.length ? (
        <>
          {reference && (
            <p>
              <strong>English graded-price reference.</strong> Your card is {languageName(card.language)}.
              {" "}These sales are for the English printing and may differ from sales of your card.
            </p>
          )}
          <ul className="market-prices">
            {prices.map(({ grader, grade, amount, sales_count: count }) => (
              <li key={`${grader}-${grade}`}>
                <span>{grader} {grade}<small>Median of {count} {count === 1 ? "sale" : "sales"}</small></span>
                <strong>{usd.format(amount)}</strong>
              </li>
            ))}
          </ul>
          <p>Source: Pokémon Price Tracker. These sales are for professionally graded copies.</p>
        </>
      ) : <p>No graded price quote is available for this printing.</p>}
      <p>
        Check sold listings on{" "}
        <a href={`https://www.ebay.com/sch/i.html?${query}`} target="_blank" rel="noreferrer">eBay US</a>
        {" and "}
        <a href={`https://www.ebay.de/sch/i.html?${query}`} target="_blank" rel="noreferrer">eBay Germany</a>.
        Verify the printing and grade before comparing prices.
      </p>
    </div>
  );
}

function languageName(code) {
  if (!code || code === "unknown") return "";
  if (code === "other") return "Other language";
  return new Intl.DisplayNames(["en"], { type: "language" }).of(code);
}

export default function MarketComparison({ pricing, identity }) {
  if (!pricing) return null;
  const card = pricing.card ?? {
    name: identity?.name, set: identity?.set_name, number: identity?.collector_number,
    language: identity?.language,
  };
  const cardLabel = [card.name, card.set, card.number, languageName(card.language)].filter(Boolean).join(" · ");
  const prices = pricing.prices ?? [];
  const markets = [...new Set(prices.map(({ market }) => market))];
  return (
    <div className="market-comparison">
      <h4>Raw market comparison</h4>
      {cardLabel && <p>{cardLabel}</p>}
      {pricing.message && <p>{pricing.message}</p>}
      {pricing.shared_reference && (
        <p>
          Your card is {languageName(card.language)}. The prices below come from the English catalog
          and may differ from what your printing sells for.
          {card.market_url && <> <a href={card.market_url} target="_blank" rel="noreferrer">Check Cardmarket listings</a> and filter by card language.</>}
        </p>
      )}
      {prices.length > 0 && (
        <>
          <ul className="market-prices">
            {prices.map(({ market, currency, amount, metric, variant, url, updated_at: updated }) => (
              <li key={`${market}-${variant}`}>
                <span>
                  {url ? <a href={url} target="_blank" rel="noreferrer">{market}</a> : market}
                  <small>{[metric, variant, updated?.slice(0, 10)].filter(Boolean).join(" · ")}</small>
                </span>
                <strong>{new Intl.NumberFormat(undefined, { style: "currency", currency, currencyDisplay: "code" }).format(amount)}</strong>
              </li>
            ))}
          </ul>
          {!pricing.finish_identified && <p>Confirm your card’s finish before using these prices.</p>}
          {pricing.printing_needs_confirmation && (
            <p>Check that the marketplace listings show the same printing as your card before using their prices.</p>
          )}
          <p>
            {markets.length > 1
              ? "Check Cardmarket for European sales or TCGplayer for US sales."
              : markets[0] === "Cardmarket"
                ? "Check Cardmarket if you sell in Europe."
                : "Check TCGplayer if you sell in the US."}
            {" "}Compare listings for your card’s condition and account for fees and shipping.
          </p>
        </>
      )}
      {pricing.card && markets.length < 2 && (
        <p>{["Cardmarket (EUR)", "TCGplayer (USD)"]
          .filter((label) => !markets.some((market) => label.startsWith(market)))
          .join(" and ")} {markets.length ? "has" : "have"} no price for the selected finish.</p>
      )}
      {pricing.card && <GradedComparison pricing={pricing} />}
    </div>
  );
}
