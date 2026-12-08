import { useEffect, useRef, useState } from "react";
import { detectImageBorders } from "../borderDetection.js";

const initialView = { zoom: 1, x: 0, y: 0 };

function landmarkPath(points, size) {
  if (!size || points.length < 2) return "";
  const path = points.map(([x, y], index) =>
    `${index === 0 ? "M" : "L"} ${x / size.width * 100} ${y / size.height * 100}`,
  ).join(" ");
  return points.length === 4 ? `${path} Z` : path;
}

export default function PhotoEditor({ previewUrl, borders, onBordersChange }) {
  const stageRef = useRef(null);
  const frameRef = useRef(null);
  const imageRef = useRef(null);
  const stopTracking = useRef(null);
  const viewRef = useRef(initialView);
  const [view, setView] = useState(initialView);
  const [imageSize, setImageSize] = useState(null);
  const { outer = [], inner = [], estimated } = borders ?? {};

  function applyView(next) {
    viewRef.current = next;
    setView(next);
  }

  useEffect(() => {
    const stage = stageRef.current;
    function zoomAtPointer(event) {
      if (!event.ctrlKey) return;
      event.preventDefault();
      const { zoom, x, y } = viewRef.current;
      const nextZoom = Math.min(8, Math.max(0.2, zoom * Math.exp(-event.deltaY * 0.0015)));
      if (nextZoom === zoom) return;
      const rect = frameRef.current.getBoundingClientRect();
      const px = (event.clientX - rect.left) / zoom;
      const py = (event.clientY - rect.top) / zoom;
      applyView({ zoom: nextZoom, x: x + px * (zoom - nextZoom), y: y + py * (zoom - nextZoom) });
    }
    stage.addEventListener("wheel", zoomAtPointer, { passive: false });
    return () => {
      stage.removeEventListener("wheel", zoomAtPointer);
      stopTracking.current?.();
    };
  }, []);

  function trackPointer(move) {
    stopTracking.current?.();
    function stop() {
      window.removeEventListener("pointermove", move);
      window.removeEventListener("pointerup", stop);
      window.removeEventListener("pointercancel", stop);
      stopTracking.current = null;
    }
    stopTracking.current = stop;
    window.addEventListener("pointermove", move);
    window.addEventListener("pointerup", stop);
    window.addEventListener("pointercancel", stop);
  }

  function startPointerInteraction(event) {
    if (event.button === 1 || (event.button === 0 && event.shiftKey)) {
      event.preventDefault();
      const { clientX, clientY } = event;
      const start = viewRef.current;
      trackPointer((moveEvent) => applyView({
        zoom: start.zoom,
        x: start.x + moveEvent.clientX - clientX,
        y: start.y + moveEvent.clientY - clientY,
      }));
      return;
    }
    if (event.button !== 0 || !imageSize) return;

    const bounds = imageRef.current.getBoundingClientRect();
    const scaleX = bounds.width / imageSize.width;
    const scaleY = bounds.height / imageSize.height;
    let closest = null;
    for (const [kind, points] of Object.entries({ outer, inner })) {
      points.forEach(([x, y], index) => {
        const distance = Math.hypot(
          bounds.left + x * scaleX - event.clientX,
          bounds.top + y * scaleY - event.clientY,
        );
        if (distance <= 16 && (!closest || distance < closest.distance)) {
          closest = { kind, index, distance };
        }
      });
    }
    if (!closest) return;

    event.preventDefault();
    const { kind, index } = closest;
    const clampCoordinate = (value, max) => Number(Math.min(Math.max(value, 0), max).toFixed(2));
    trackPointer((moveEvent) => {
      const rect = imageRef.current.getBoundingClientRect();
      const point = [
        clampCoordinate((moveEvent.clientX - rect.left) / rect.width * imageSize.width, imageSize.width),
        clampCoordinate((moveEvent.clientY - rect.top) / rect.height * imageSize.height, imageSize.height),
      ];
      onBordersChange((current) => ({
        ...current,
        [kind]: current[kind].map((previous, i) => i === index ? point : previous),
      }));
    });
  }

  function preparePhoto(event) {
    const image = event.currentTarget;
    setImageSize({ width: image.naturalWidth, height: image.naturalHeight });
    onBordersChange(detectImageBorders(image));
  }

  const outerPath = landmarkPath(outer, imageSize);
  const innerPath = landmarkPath(inner, imageSize);
  const viewChanged = view.zoom !== 1 || view.x !== 0 || view.y !== 0;

  return (
    <>
      <div className="image-stage" ref={stageRef}>
        <div
          className="image-frame"
          ref={frameRef}
          style={{ transform: `translate(${view.x}px, ${view.y}px) scale(${view.zoom})`, "--zoom": view.zoom }}
        >
          <img
            ref={imageRef}
            src={previewUrl}
            alt="Uploaded card with editable border corners"
            onLoad={preparePhoto}
            onPointerDown={startPointerInteraction}
            onDragStart={(event) => event.preventDefault()}
          />
          <div className="image-overlay">
            {(outerPath || innerPath) && (
              <svg className="image-outline" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
                {outerPath && <path className="card-outline-line" d={outerPath} />}
                {innerPath && <path className="inner-outline-line" d={innerPath} />}
              </svg>
            )}
            {imageSize && Object.entries({ outer, inner }).flatMap(([kind, points]) =>
              points.map(([x, y], index) => (
                <span
                  key={`${kind}-${index}`}
                  className={`marker ${kind}-marker`}
                  style={{
                    left: `${x / imageSize.width * 100}%`,
                    top: `${y / imageSize.height * 100}%`,
                    transform: `translate(-50%, -50%) scale(${1 / view.zoom})`,
                  }}
                />
              )),
            )}
          </div>
        </div>
        {viewChanged && <button type="button" className="zoom-reset" onClick={() => applyView(initialView)}>Reset view</button>}
      </div>

      <div className="landmark-controls">
        <div className="landmark-topline">
          <div><strong>Review the card borders</strong></div>
        </div>
        <div className="mark-actions">
          <span className="mark-tab outer-tab">Outside corners</span>
          <span className="mark-tab inner-tab">Inner printed border</span>
          <button type="button" className="text-button" onClick={() => onBordersChange(detectImageBorders(imageRef.current))} disabled={!imageSize}>
            Reset corners
          </button>
        </div>
        <p className="next-point">
          {estimated
            ? "Some corners are estimates. Drag them onto the card borders before building your review."
            : "Drag any corner to adjust the outlines before building your review."}
        </p>
      </div>
    </>
  );
}
