import { useRef, useState } from "react";
import CameraDialog from "./CameraDialog.jsx";
import PhotoEditor from "./PhotoEditor.jsx";

export default function PhotoPanel({ previewUrl, borders, onPhotoChange, onBordersChange }) {
  const uploadInput = useRef(null);
  const [cameraOpen, setCameraOpen] = useState(false);

  function chooseFile(event) {
    const selected = event.target.files?.[0];
    event.target.value = "";
    if (selected) onPhotoChange(selected);
  }

  return (
    <section className="panel photo-panel">
      <div className="photo-heading">
        <p className="photo-formats">JPG, PNG or WebP · front of card</p>
        {previewUrl && (
          <button type="button" className="change-photo" onClick={() => onPhotoChange(null)}>
            Change photo
          </button>
        )}
      </div>

      {previewUrl ? (
        <PhotoEditor key={previewUrl} previewUrl={previewUrl} borders={borders} onBordersChange={onBordersChange} />
      ) : (
        <div className="dropzone">
          <span className="upload-icon">↑</span>
          <strong>Choose how to add your card</strong>
          <span>Front-facing, evenly lit, fully in view</span>
          <div className="photo-actions">
            <button type="button" className="browse" onClick={() => uploadInput.current?.click()}>↑ &nbsp; Upload a photo</button>
            <button type="button" className="camera-button" onClick={() => setCameraOpen(true)}>▣ &nbsp; Take a picture</button>
          </div>
          <span className="photo-hint">A clear, straight-on photo helps make the review more useful.</span>
        </div>
      )}

      <input ref={uploadInput} hidden type="file" accept="image/jpeg,image/png,image/webp" onChange={chooseFile} />
      <CameraDialog open={cameraOpen} onCapture={onPhotoChange} onClose={() => setCameraOpen(false)} />
    </section>
  );
}
