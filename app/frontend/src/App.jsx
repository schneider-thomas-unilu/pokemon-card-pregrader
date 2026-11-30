import { useEffect, useRef, useState } from "react";
import { detectImageBorders } from "./borderDetection.js";
import logo from "./logo.svg";

const defectLabels = {
  corner_wear: "Corner wear",
  edge_wear: "Edge wear",
  surface_scratch: "Surface scratches",
  card_bending: "Card bending",
  other_visible_issue: "Other visible issue",
};

function landmarkPath(points, size) {
  if (!size || points.length < 2) return "";
  return `${points.map(([x, y], index) => `${index === 0 ? "M" : "L"} ${(x / size.width) * 100} ${(y / size.height) * 100}`).join(" ")}${points.length === 4 ? " Z" : ""}`;
}

function clampView(view) {
  return view;
}

export default function App() {
  const stageRef = useRef(null);
  const frameRef = useRef(null);
  const [view, setView] = useState({ zoom: 1, x: 0, y: 0 });
  const viewRef = useRef(view);

  function applyView(next) {
    viewRef.current = next;
    setView(next);
  }
    const imageRef = useRef(null);
  const uploadInput = useRef(null);
  const cameraVideo = useRef(null);
  const cameraStream = useRef(null);
  const errorCloseButton = useRef(null);
  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState("");
  const [imageSize, setImageSize] = useState(null);
  const [outer, setOuter] = useState([]);
  const [innerCorners, setInnerCorners] = useState([]);
  const [estimatedCorners, setEstimatedCorners] = useState(false);
  const includeAi = true;
  const [cameraOpen, setCameraOpen] = useState(false);
  const [cameraError, setCameraError] = useState("");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!error) return undefined;
    errorCloseButton.current?.focus();
    function dismissOnEscape(event) {
      if (event.key === "Escape") setError("");
    }
    window.addEventListener("keydown", dismissOnEscape);
    return () => window.removeEventListener("keydown", dismissOnEscape);
  }, [error]);

  function setPhoto(selected) {
    if (!selected) return;
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setFile(selected);
    setPreviewUrl(URL.createObjectURL(selected));
    setImageSize(null);
    setOuter([]);
    setInnerCorners([]);
    setEstimatedCorners(false);
    setResult(null);
    setError("");
    applyView({ zoom: 1, x: 0, y: 0 });
  }

  function chooseFile(event) {
    const selected = event.target.files?.[0];
    event.target.value = "";
    setPhoto(selected);
  }

  function preparePhoto(event) {
    const image = event.currentTarget;
    setImageSize({ width: image.naturalWidth, height: image.naturalHeight });
    placeCorners(image);
  }

  function placeCorners(image) {
    const { outer: detectedOuter, inner: detectedInner, estimated } = detectImageBorders(image);
    setOuter(detectedOuter);
    setInnerCorners(detectedInner);
    setEstimatedCorners(estimated);
    setResult(null);
  }

  function closeCamera() {
    cameraStream.current?.getTracks().forEach((track) => track.stop());
    cameraStream.current = null;
    setCameraOpen(false);
    setCameraError("");
  }

  useEffect(() => {
    if (!cameraOpen) return undefined;
    let cancelled = false;

    async function startCamera() {
      if (!navigator.mediaDevices?.getUserMedia) {
        setCameraError("This browser cannot open a camera here. Try a supported browser on HTTPS or localhost.");
        return;
      }
      try {
        const stream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: { ideal: "environment" } },
          audio: false,
        });
        if (cancelled) {
          stream.getTracks().forEach((track) => track.stop());
          return;
        }
        cameraStream.current = stream;
        if (cameraVideo.current) cameraVideo.current.srcObject = stream;
      } catch {
        if (!cancelled) setCameraError("Camera access was blocked or no camera is available. Check browser permissions and try again.");
      }
    }

    startCamera();
    return () => {
      cancelled = true;
      cameraStream.current?.getTracks().forEach((track) => track.stop());
      cameraStream.current = null;
    };
  }, [cameraOpen]);

  useEffect(() => {
    const stage = stageRef.current;
    if (!stage) return undefined;
    function onWheel(event) {
      if (!event.ctrlKey) return;
      event.preventDefault();
      const frame = frameRef.current;
      if (!frame) return;
      const { zoom, x, y } = viewRef.current;
      const nextZoom = Math.min(8, Math.max(0.2, zoom * Math.exp(-event.deltaY * 0.0015)));
      if (nextZoom === zoom) return;
      const rect = frame.getBoundingClientRect();
      const px = (event.clientX - rect.left) / zoom;
      const py = (event.clientY - rect.top) / zoom;
      applyView(clampView({ zoom: nextZoom, x: x + px * (zoom - nextZoom), y: y + py * (zoom - nextZoom) }, frame));
    }
    stage.addEventListener("wheel", onWheel, { passive: false });
    return () => stage.removeEventListener("wheel", onWheel);
  }, [previewUrl]);

  function capturePhoto() {
    const video = cameraVideo.current;
    if (!video?.videoWidth || !video.videoHeight) {
      setCameraError("The camera is still starting. Please try again in a moment.");
      return;
    }
    const canvas = document.createElement("canvas");
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const context = canvas.getContext("2d");
    if (!context) {
      setCameraError("Could not capture the photo. Please try again.");
      return;
    }
    context.drawImage(video, 0, 0);
    canvas.toBlob((blob) => {
      if (!blob || !cameraStream.current) {
        setCameraError("Could not capture the photo. Please try again.");
        return;
      }
      setPhoto(new File([blob], `card-${Date.now()}.jpg`, { type: "image/jpeg" }));
      closeCamera();
    }, "image/jpeg", 0.92);
  }

  function pointFromEvent(event) {
  const image = imageRef.current;
  if (!image?.naturalWidth) return null;
  const bounds = image.getBoundingClientRect();
  const clamp = (value, max) => Math.min(Math.max(value, 0), max);
  return [
    Number(clamp(((event.clientX - bounds.left) / bounds.width) * image.naturalWidth, image.naturalWidth).toFixed(2)),
    Number(clamp(((event.clientY - bounds.top) / bounds.height) * image.naturalHeight, image.naturalHeight).toFixed(2)),
  ];
}

function startDrag(event) {
  if (event.button === 1 || (event.button === 0 && event.shiftKey)) { startPan(event); return; }
  if (event.button !== 0) return;
  const image = imageRef.current;
  if (!image?.naturalWidth) return;
  const bounds = image.getBoundingClientRect();
  const scaleX = bounds.width / image.naturalWidth;
  const scaleY = bounds.height / image.naturalHeight;
  let best = null;
  [["outer", outer], ["inner", innerCorners]].forEach(([kind, points]) => {
    points.forEach(([x, y], index) => {
      const distance = Math.hypot(bounds.left + x * scaleX - event.clientX, bounds.top + y * scaleY - event.clientY);
      if (distance <= 16 && (!best || distance < best.distance)) best = { kind, index, distance };
    });
  });
  if (!best) return;

  event.preventDefault();

  const move = (moveEvent) => {
    const point = pointFromEvent(moveEvent);
    if (!point) return;
    const update = (points) => points.map((p, i) => (i === best.index ? point : p));
    if (best.kind === "outer") setOuter(update);
    else setInnerCorners(update);
    setResult(null);
  };
  const end = () => {
    window.removeEventListener("pointermove", move);
    window.removeEventListener("pointerup", end);
    window.removeEventListener("pointercancel", end);
  };
  window.addEventListener("pointermove", move);
  window.addEventListener("pointerup", end);
  window.addEventListener("pointercancel", end);
}

function startPan(event) {
  event.preventDefault();
  const frame = frameRef.current;
  if (!frame) return;
  const start = { px: event.clientX, py: event.clientY, ...viewRef.current };
  const move = (e) => applyView(clampView({ zoom: start.zoom, x: start.x + e.clientX - start.px, y: start.y + e.clientY - start.py }, frame));
  const end = () => {
    window.removeEventListener("pointermove", move);
    window.removeEventListener("pointerup", end);
    window.removeEventListener("pointercancel", end);
  };
  window.addEventListener("pointermove", move);
  window.addEventListener("pointerup", end);
  window.addEventListener("pointercancel", end);
}

  function resetActivePoints() {
    if (imageRef.current?.naturalWidth) placeCorners(imageRef.current);
  }

  async function submit(event) {
    event.preventDefault();
    setError("");
    setResult(null);
    if (!file) return setError("Choose a card photo first.");
    if (outer.length !== 4) {
      return setError("Mark all four outside corners of the card.");
    }
    if (innerCorners.length !== 4) {
      return setError("Mark all four corners of the inner printed border.");
    }

    const data = new FormData();
    data.append("image_file", file);
    data.append("card_corners", JSON.stringify(outer));
    data.append("inner_corners", JSON.stringify(innerCorners));

    setBusy(true);
    try {
      const response = await fetch("/api/analyze", { method: "POST", body: data });
      const responseText = await response.text();
      let body = null;
      if (responseText) {
        try {
          body = JSON.parse(responseText);
        } catch {
          if (response.ok) {
            throw new Error("The analysis service returned an unreadable response. Please try again.");
          }
        }
      }
      if (!response.ok) {
        const detail = body?.detail;
        if (typeof detail === "string") throw new Error(detail);
        if (detail && typeof detail === "object" && !Array.isArray(detail)) {
          const reasons = Array.isArray(detail.retake_reasons) ? detail.retake_reasons.join(" ") : "";
          const providerBody = typeof detail.provider_response_body === "string"
            ? `Gemini response body:\n${detail.provider_response_body}`
            : "";
          if (detail.message || reasons || providerBody) {
            throw new Error([detail.message, reasons, providerBody].filter(Boolean).join("\n\n"));
          }
        }
        if (Array.isArray(detail)) {
          const messages = detail.map((item) => item?.msg).filter(Boolean);
          if (messages.length) throw new Error(messages.join(" "));
        }
        const statusMessages = {
          413: "This photo is too large to upload. Choose a smaller image and try again.",
          415: "This photo format isn’t supported. Use a JPEG, PNG, or WebP image.",
          502: "The optional photo-analysis provider could not complete the request. Please try again later.",
          503: "The optional photo-analysis service is not configured right now.",
        };
        throw new Error(
          statusMessages[response.status]
            ?? `The analysis service returned an error (HTTP ${response.status}). Please try again.`,
        );
      }
      if (!body || typeof body !== "object") {
        throw new Error("The analysis service returned an empty response. Please try again.");
      }
      if (!body.vision) {
        throw new Error(
          "The AI condition review was not returned. Please try again later."
        );
      }

      setResult(body);
    } catch (requestError) {
      setError(
        requestError instanceof TypeError
          ? "Could not connect to the analysis service. Check that the app is running and try again."
          : requestError instanceof Error
            ? requestError.message
            : "An unexpected error interrupted the review. Please try again.",
      );
    } finally {
      setBusy(false);
    }
  }

  const outerPath = landmarkPath(outer, imageSize);
  const innerPath = landmarkPath(innerCorners, imageSize);

  return (
    <main className="shell">
      <header className="topbar">
        <a className="brand" href="#" aria-label="A-Eye home">
          <img className="brand-logo" src={logo} alt="" width="144" height="144" />
          <span>A-Eye</span>
        </a>
      </header>

      <form className="workspace" onSubmit={submit}>
        <section className="panel photo-panel">
          <div className="photo-heading">
            <p className="photo-formats">JPG, PNG or WebP · front of card</p>
            {previewUrl && (
              <button
                type="button"
                className="change-photo"
                onClick={() => {
                  if (previewUrl) URL.revokeObjectURL(previewUrl);
                  setFile(null);
                  setPreviewUrl("");
                  setImageSize(null);
                  setOuter([]);
                  setInnerCorners([]);
                  setEstimatedCorners(false);
                  setResult(null);
                  setError("");
                  applyView({ zoom: 1, x: 0, y: 0 });
                }}
              >
                Change photo
              </button>
            )}
          </div>
          {!previewUrl ? (
            <div className="dropzone">
              <span className="upload-icon">↑</span>
              <strong>Choose how to add your card</strong>
              <span>Front-facing, evenly lit, fully in view</span>
              <div className="photo-actions">
                <button type="button" className="browse" onClick={() => uploadInput.current?.click()}>↑ &nbsp; Upload a photo</button>
                <button type="button" className="camera-button" onClick={() => { setCameraError(""); setCameraOpen(true); }}>▣ &nbsp; Take a picture</button>
            </div>
              <span className="photo-hint">A clear, straight-on photo helps make the review more useful.</span>
              </div>
          ) : (
            <div className="image-stage" ref={stageRef}>
              <div
                className="image-frame"
                ref={frameRef}
                style={{ transform: `translate(${view.x}px, ${view.y}px) scale(${view.zoom})`, "--zoom": view.zoom }}
              >
                <img key={previewUrl} ref={imageRef} onPointerDown={startDrag} onDragStart={(e) => e.preventDefault()} src={previewUrl} alt="Uploaded card with editable border corners" onLoad={preparePhoto} />
                <div className="image-overlay">
                  {(outerPath || innerPath) && (
                    <svg className="image-outline" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
                      {outerPath && <path className="card-outline-line" d={outerPath} />}
                      {innerPath && <path className="inner-outline-line" d={innerPath} />}
                    </svg>
                  )}
                  {outer.map((point, index) => <span className="marker outer-marker" key={`o${index}`} style={{ left: `${imageSize ? point[0] / imageSize.width * 100 : 0}%`, top: `${imageSize ? point[1] / imageSize.height * 100 : 0}%`, transform: `translate(-50%, -50%) scale(${1 / view.zoom})` }} />)}
                  {innerCorners.map((point, index) => <span className="marker inner-marker" key={`i${index}`} style={{ left: `${imageSize ? point[0] / imageSize.width * 100 : 0}%`, top: `${imageSize ? point[1] / imageSize.height * 100 : 0}%`, transform: `translate(-50%, -50%) scale(${1 / view.zoom})` }} />)}
                </div>
              </div>
              {(view.zoom !== 1 || view.x !== 0 || view.y !== 0) && <button type="button" className="zoom-reset" onClick={() => applyView({ zoom: 1, x: 0, y: 0 })}>Reset view</button>}
            </div>
          )}
          {file && (
            <div className="landmark-controls">
              <div className="landmark-topline">
                <div><strong>Review the card borders</strong></div>
              </div>
              <div className="mark-actions">
                <span className="mark-tab outer-tab">Outside corners</span>
                <span className="mark-tab inner-tab">Inner printed border</span>
                <button type="button" className="text-button" onClick={resetActivePoints} disabled={!imageSize}>Reset corners</button>
              </div>
              <p className="next-point">
                {estimatedCorners
                  ? "Some corners are estimates. Drag them onto the card borders before building your review."
                  : "Drag any corner to adjust the outlines before building your review."}
              </p>
            </div>
          )}
        </section>

        <aside className="side-column">
          <section className="panel review-method-panel">
              <p className="panel-copy">
                Your card review combines photo-quality checks, centering analysis
                and AI-powered observations of visible card condition.
              </p>
            <div className="method-list">
              <div><span aria-hidden="true">•</span><p><strong>Photo quality</strong><small>Basic size, lighting and focus checks.</small></p></div>
              <div><span aria-hidden="true">•</span><p><strong>Card outline</strong><small>Your outside corners mark the card’s visible boundary.</small></p></div>
              <div><span aria-hidden="true">•</span><p><strong>Centering</strong><small>Outside and inner-border corners estimate opposing margins.</small></p></div>
              <div><span aria-hidden="true">•</span><p><strong>Visible condition</strong><small>AI observations of visible condition, with evidence and uncertainty.</small></p></div>
            </div>
              <div className="ai-review-info">
                <strong>AI condition review included</strong>
                <small>
                  Every card review includes AI observations of visible corner wear,
                  edge wear, surface scratches, bending and other visible issues.
                </small>
              </div>
            <button type="submit" className="analyze-button" disabled={busy || !file}>
              {busy ? "Building your review…" : "Build my card review"} <span>↗</span>
            </button>
            <p className="privacy-note">
              Your photo is sent to Google Gemini for AI condition analysis.
              This is a visual guide, not a professional grade.
            </p>
          </section>
        </aside>
      </form>

      <input ref={uploadInput} hidden type="file" accept="image/jpeg,image/png,image/webp" onChange={chooseFile} />
      {error && (
        <div className="error-backdrop">
          <section className="error-dialog" role="alertdialog" aria-modal="true" aria-labelledby="error-title" aria-describedby="error-description">
            <div className="error-heading">
              <span className="error-symbol" aria-hidden="true">!</span>
              <h2 id="error-title">Couldn’t complete the review</h2>
            </div>
            <p id="error-description">{error}</p>
            <button ref={errorCloseButton} type="button" className="error-dismiss" onClick={() => setError("")}>Close</button>
          </section>
        </div>
      )}
      {cameraOpen && (
        <div className="camera-backdrop">
          <section className="camera-dialog" role="dialog" aria-modal="true" aria-labelledby="camera-title">
            <div className="camera-heading"><h2 id="camera-title">Take a card photo</h2><button type="button" aria-label="Close camera" onClick={closeCamera}>×</button></div>
            {cameraError ? <p className="camera-error" role="alert">{cameraError}</p> : <video ref={cameraVideo} autoPlay playsInline muted />}
            <div className="camera-actions">
              <button type="button" className="camera-cancel" onClick={closeCamera}>Cancel</button>
              <button type="button" className="camera-capture" onClick={capturePhoto} disabled={Boolean(cameraError)}>Take picture</button>
            </div>
          </section>
        </div>
      )}
      {result && <Result result={result} photoUrl={previewUrl} />}
      <footer>
        <span>Preliminary observations only—not an official grade or financial guarantee.</span>
      </footer>
    </main>
  );
}

function getSellingRecommendation(grade, pricing) {
  const prices = pricing?.prices ?? [];
  if (!(grade >= 8 && pricing?.graded_prices?.length) &&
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

function GradedComparison({ pricing }) {
  const { card, graded_prices: prices = [] } = pricing;
  const query = new URLSearchParams({
    _nkw: [card.name, card.set, card.number, languageName(card.language), "Pokemon PSA"].filter(Boolean).join(" "),
    LH_Sold: "1",
    LH_Complete: "1",
  });
  const usd = new Intl.NumberFormat(undefined, { style: "currency", currency: "USD", currencyDisplay: "code" });
  return (
    <div className="market-comparison">
      <h4>Graded sold prices</h4>
      {prices.length ? (
        <>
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

function MarketComparison({ pricing, identity }) {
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


function Result({ result, photoUrl }) {
  const centering = result.centering;
  const grade = result.estimated_grade;

  const detectedDefects = Object.entries(result.vision.defects)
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
              point.y <= 1000
          )
        : [],
    }));

  const markers = detectedDefects.flatMap((item) =>
    item.locations.map((point) => ({
      number: item.number,
      x: point.x,
      y: point.y,
    }))
  );
  const recommendation =
  typeof grade?.value === "number"
    ? getSellingRecommendation(grade.value, result.pricing)
    : null;

  return (
    <section className="results">
      <div className="results-header">
        <h2>Review and supporting evidence</h2>
        <span className="quality-badge">
          <i /> PHOTO CHECK PASSED
        </span>
      </div>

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

      {recommendation && (
        <article className={`result-card recommendation-card ${recommendation.category}`}>
          <h3>Selling recommendation</h3>
          <h4>{recommendation.title}</h4>
          <p>{recommendation.description}</p>
          <MarketComparison pricing={result.pricing} identity={result.vision.card_identity} />
        </article>
      )}



      <article className="result-card marked-photo-card">
        <h3>AI-detected defect locations</h3>

        <p>
          Numbered markers show where the AI identified possible defects.
          Locations are AI estimates and may not be exact.
        </p>

        {photoUrl && (
          <div className="marked-photo">
            <img
              src={photoUrl}
              alt="Card photo with AI defect location markers"
            />

            {markers.map((marker, index) => (
              <span
                key={`${marker.number}-${index}`}
                className="defect-marker"
                style={{
                  left: `${marker.x / 10}%`,
                  top: `${marker.y / 10}%`,
                }}
                title={`Defect ${marker.number}`}
              >
                {marker.number}
              </span>
            ))}
          </div>
        )}

        {markers.length === 0 && (
          <p className="no-markers">
            No defect locations were provided by the AI.
          </p>
        )}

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
                      : ` · ${item.locations.length} location(s) marked`}
                  </small>
                </div>
              </div>
            ))
          ) : (
            <p>No possible defects were reported by the AI.</p>
          )}
        </div>
      </article>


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
          {Object.entries(result.vision.defects).map(([type, defect]) => (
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

