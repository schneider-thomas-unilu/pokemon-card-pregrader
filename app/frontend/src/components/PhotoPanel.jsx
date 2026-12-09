import { useRef, useState } from "react";
import CameraDialog from "./CameraDialog.jsx";
import PhotoEditor from "./PhotoEditor.jsx";

const views = {
  front: {
    label: "Front",
    instruction: "Photograph the front straight on with all four corners visible.",
  },
  back: {
    label: "Back",
    instruction: "Photograph the back straight on to show wear, scratches, or creases.",
  },
  side: {
    label: "Right side",
    instruction: "Hold the camera level with the card’s right edge so its full profile is visible.",
  },
};

export default function PhotoPanel({ photos, borders, onPhotoChange, onBordersChange }) {
  const uploadInput = useRef(null);
  const cameraInput = useRef(null);
  const pickerView = useRef(null);
  const [selectedView, setSelectedView] = useState("front");
  const [cameraView, setCameraView] = useState(null);
  const { label, instruction } = views[selectedView];
  const selectedPhoto = photos[selectedView];

  function openPicker(input, view) {
    pickerView.current = view;
    input.current?.click();
  }

  function chooseFile(event) {
    const selected = event.target.files?.[0];
    event.target.value = "";
    if (selected) onPhotoChange(pickerView.current, selected);
  }

  function takePicture() {
    if (navigator.mediaDevices?.getUserMedia) {
      setCameraView(selectedView);
    } else {
      openPicker(cameraInput, selectedView);
    }
  }

  return (
    <section className="panel photo-panel">
      <div className="photo-heading">
        <p className="photo-formats">JPG, PNG or WebP</p>
      </div>

      <div className="photo-views" role="group" aria-label="Card photo views">
        {Object.entries(views).map(([view, { label: viewLabel }]) => (
          <button
            type="button"
            className="photo-view"
            key={view}
            aria-pressed={selectedView === view}
            onClick={() => setSelectedView(view)}
          >
            <span className={`photo-view-icon photo-view-icon--${view}`} aria-hidden="true" />
            <strong>{viewLabel}</strong>
            <small>{photos[view] ? "Added" : view === "front" ? "Required" : "Optional"}</small>
          </button>
        ))}
      </div>

      {photos.front && (
        <div hidden={selectedView !== "front"}>
          <PhotoEditor
            key={photos.front.url}
            previewUrl={photos.front.url}
            borders={borders}
            onBordersChange={onBordersChange}
          />
        </div>
      )}
      {selectedView !== "front" && selectedPhoto && (
        <div className="image-stage">
          <img src={selectedPhoto.url} alt={`${label} view of the card`} />
        </div>
      )}

      <div className={selectedPhoto ? "photo-view-actions" : "dropzone"}>
        {!selectedPhoto && (
          <>
            <strong>Add the {label.toLowerCase()} photo</strong>
            <span>{instruction}</span>
          </>
        )}
        <div className="photo-actions">
          <button type="button" className="browse" onClick={() => openPicker(uploadInput, selectedView)}>
            {selectedPhoto ? "Replace photo" : "Upload a photo"}
          </button>
          <button type="button" className="camera-button" onClick={takePicture}>
            Take a picture
          </button>
          {selectedPhoto && (
            <button type="button" className="change-photo" onClick={() => onPhotoChange(selectedView, null)}>
              Remove photo
            </button>
          )}
        </div>
      </div>

      <input ref={uploadInput} hidden type="file" accept="image/jpeg,image/png,image/webp" onChange={chooseFile} />
      <input ref={cameraInput} hidden type="file" accept="image/*" capture="environment" onChange={chooseFile} />
      <CameraDialog
        open={cameraView !== null}
        viewLabel={views[cameraView]?.label}
        onCapture={(file) => onPhotoChange(cameraView, file)}
        onDeviceCamera={() => openPicker(cameraInput, cameraView)}
        onClose={() => setCameraView(null)}
      />
    </section>
  );
}
