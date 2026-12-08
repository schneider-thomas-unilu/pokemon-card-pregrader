const reviewSteps = [
  ["Photo quality", "Basic size, lighting and focus checks."],
  ["Card outline", "Your outside corners mark the card’s visible boundary."],
  ["Centering", "Outside and inner-border corners estimate opposing margins."],
  ["Visible condition", "AI observations of visible condition, with evidence and uncertainty."],
];

export default function ReviewControls({ busy, hasPhoto }) {
  return (
    <aside className="side-column">
      <section className="panel review-method-panel">
        <p className="panel-copy">
          Your card review combines photo-quality checks, centering analysis
          and AI-powered observations of visible card condition.
        </p>
        <div className="method-list">
          {reviewSteps.map(([title, description]) => (
            <div key={title}>
              <span aria-hidden="true">•</span>
              <p><strong>{title}</strong><small>{description}</small></p>
            </div>
          ))}
        </div>
        <div className="ai-review-info">
          <strong>AI condition review included</strong>
          <small>
            Every card review includes AI observations of visible corner wear,
            edge wear, surface scratches, bending and other visible issues.
          </small>
        </div>
        <button type="submit" className="analyze-button" disabled={busy || !hasPhoto}>
          {busy ? "Building your review…" : "Build my card review"} <span>↗</span>
        </button>
        <p className="privacy-note">
          Photos you add are sent to Google Gemini for AI condition analysis.
          This is a visual guide, not a professional grade.
        </p>
      </section>
    </aside>
  );
}
