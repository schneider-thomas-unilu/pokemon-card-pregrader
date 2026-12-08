import { MarkedDefects, PhotoObservations } from "./DefectFindings.jsx";
import SellingRecommendation from "./SellingRecommendation.jsx";

export default function ReviewResult({ result, photos }) {
  const centering = result.centering;
  const grade = result.estimated_grade;
  const { card_identity: identity, defects } = result.vision;

  return (
    <section className="results">
      <div className="results-header">
        <h2>Review and supporting evidence</h2>
        <span className="quality-badge">
          <i /> PHOTO CHECK PASSED
        </span>
      </div>

      {result.photo?.views?.length > 1 && (
        <p className="confidence-help">Photos submitted · {result.photo.views.join(" · ")}</p>
      )}

      <article className="result-card grade-card">
        <div className="grade-heading">
          <div>
            <span className="grade-label">EXPERIMENTAL ESTIMATED GRADE</span>
            <p>Preliminary condition estimate</p>
          </div>
          <div className="grade-number">
            {grade?.value ?? "—"}
            <span>/10</span>
          </div>
        </div>

        <p className="grade-caveat">
          {result.grade_note}
        </p>

        {grade && (
          <div className="grade-breakdown">
            <div>
              <span>Centering deduction</span>
              <strong>−{grade.centering_deduction}</strong>
            </div>
            <div>
              <span>Visible defect deduction</span>
              <strong>−{grade.defect_deduction}</strong>
            </div>
          </div>
        )}
      </article>

      <SellingRecommendation grade={grade?.value} pricing={result.pricing} identity={identity} />

      <MarkedDefects defects={defects} photos={photos} />

      <article className="result-card centering-card">
        <h3>Centering estimate</h3>
        <p>
          Opposing inner-border margins are compared after correcting
          the card’s perspective.
        </p>
        <div className="centering-ratios">
          <div>
            <span>Left : right</span>
            <strong>{centering.left_right_ratio}</strong>
            <small>
              {centering.left_margin_percent}% : {centering.right_margin_percent}%
              of card width
            </small>
          </div>
          <div>
            <span>Top : bottom</span>
            <strong>{centering.top_bottom_ratio}</strong>
            <small>
              {centering.top_margin_percent}% : {centering.bottom_margin_percent}%
              of card height
            </small>
          </div>
        </div>
      </article>

      <PhotoObservations defects={defects} />

      <article className="result-card explanation-card">
        <h3>What each part means</h3>
        <div className="explanation-list">
          {result.review_basis.map((item) => (
            <div className="explanation-item" key={item.factor}>
              <span className="explanation-bullet" aria-hidden="true" />
              <div>
                <strong>{item.factor}</strong>
                <p>{item.explanation}</p>
                <small>{item.result}</small>
              </div>
            </div>
          ))}
        </div>
      </article>

      <div className="limitations">
        <strong>Keep in mind</strong>
        <ul>
          {result.limitations.map((limitation) => (
            <li key={limitation}>{limitation}</li>
          ))}
        </ul>
      </div>
    </section>
  );
}
