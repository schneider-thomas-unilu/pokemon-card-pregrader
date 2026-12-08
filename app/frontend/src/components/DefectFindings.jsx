import { useState } from "react";

const defectLabels = {
  corner_wear: "Corner wear",
  edge_wear: "Edge wear",
  surface_scratch: "Surface scratches",
  card_bending: "Card bending",
  other_visible_issue: "Other visible issue",
};

const viewLabels = { front: "Front", back: "Back", side: "Right side" };

export function MarkedDefects({ defects, photos }) {
  const [selectedView, setSelectedView] = useState("front");
  const views = Object.keys(viewLabels).filter((view) => photos?.[view]?.url);
  const detectedDefects = Object.entries(defects)
    .filter(([, defect]) => defect.present)
    .map(([type, defect], index) => ({
      type,
      defect,
      number: index + 1,
      locations: Array.isArray(defect.locations)
        ? defect.locations.filter(
            (point) =>
              Number.isFinite(point.x) &&
              Number.isFinite(point.y) &&
              point.x >= 0 &&
              point.x <= 1000 &&
              point.y >= 0 &&
              point.y <= 1000 &&
              views.includes(point.view ?? "front")
          )
        : [],
    }));

  const markersByView = Object.fromEntries(views.map((view) => [
    view,
    detectedDefects.flatMap((item) => item.locations
      .filter((point) => (point.view ?? "front") === view)
      .map(({ x, y }) => ({ number: item.number, x, y }))),
  ]));

  return (
    <article className="result-card marked-photo-card">
      <h3>AI-detected defect locations</h3>

      <p>
        Numbered markers show where the AI found possible defects.
        The numbers match the findings below.
      </p>

      {views.length > 1 && (
        <div className="marked-view-controls" role="group" aria-label="Defect photo views">
          {views.map((view) => (
            <button
              type="button"
              key={view}
              className="photo-view"
              aria-pressed={selectedView === view}
              onClick={() => setSelectedView(view)}
            >
              {viewLabels[view]}
              <small>{markersByView[view].length} marked</small>
            </button>
          ))}
        </div>
      )}

      {views.map((view) => (
        <div key={view} hidden={selectedView !== view}>
          <div className="marked-photo">
            <img src={photos[view].url} alt={`${viewLabels[view]} photo with AI defect location markers`} />
            {markersByView[view].map((marker, index) => (
              <span
                key={`${marker.number}-${index}`}
                className="defect-marker"
                style={{ left: `${marker.x / 10}%`, top: `${marker.y / 10}%` }}
                title={`Defect ${marker.number}`}
              >
                {marker.number}
              </span>
            ))}
          </div>
          {markersByView[view].length === 0 && (
            <p className="no-markers">No defect locations were marked on this view.</p>
          )}
        </div>
      ))}

      <div className="marked-defect-list">
        {detectedDefects.length > 0 ? (
          detectedDefects.map((item) => (
            <div className="marked-defect-item" key={item.type}>
              <span className="defect-number">{item.number}</span>

              <div>
                <strong>{defectLabels[item.type] || item.type}</strong>
                <p>
                  {item.defect.evidence ||
                    "No additional evidence provided."}
                </p>
                <small>
                  Severity: {item.defect.severity}
                  {item.locations.length === 0
                    ? " · No location provided"
                    : ` · Marked on ${[...new Set(item.locations.map((point) => viewLabels[point.view ?? "front"]))].join(", ")}`}
                </small>
              </div>
            </div>
          ))
        ) : (
          <p>No possible defects were reported by the AI.</p>
        )}
      </div>
    </article>
  );
}

export function PhotoObservations({ defects }) {
  return (
    <article className="result-card vision-card">
      <div className="vision-heading">
        <h3>Photo observations</h3>
        <span className="confidence-heading">AI confidence</span>
      </div>

      <p className="confidence-help">
        <strong>Possible</strong> means the AI noticed signs of a defect.
        <strong> Not seen</strong> means it found no clear evidence in this
        photo. The percentage is model-reported confidence, not a verified
        probability or a card grade.
      </p>

      <div className="defect-list">
        {Object.entries(defects).map(([type, defect]) => (
          <div className="defect" key={type}>
            <span className={defect.present ? "defect-state observed" : "defect-state"}>
              {defect.present ? "Possible" : "Not seen"}
            </span>
            <div>
              <strong>{defectLabels[type]}</strong>
              <p>{defect.evidence || "No visible evidence noted."}</p>
              {defect.present && (
                <small>Severity: {defect.severity}</small>
              )}
            </div>
            <span className="confidence">
              {(defect.confidence * 100).toFixed(0)}%
            </span>
          </div>
        ))}
      </div>

      <p className="confidence-disclaimer">
        AI confidence is not calibrated. Photo quality, lighting and
        viewing angle can affect these observations. Review the evidence yourself.
      </p>
    </article>
  );
}
