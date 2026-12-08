import { useEffect, useRef, useState } from "react";

export default function CameraDialog({ open, viewLabel, onCapture, onClose }) {
  const videoRef = useRef(null);
  const streamRef = useRef(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!open) return undefined;
    let cancelled = false;

    async function startCamera() {
      if (!navigator.mediaDevices?.getUserMedia) {
        setError("This browser cannot open a camera here. Try a supported browser on HTTPS or localhost.");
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
        streamRef.current = stream;
        if (videoRef.current) videoRef.current.srcObject = stream;
      } catch {
        if (!cancelled) setError("Camera access was blocked or no camera is available. Check browser permissions and try again.");
      }
    }

    startCamera();
    return () => {
      cancelled = true;
      streamRef.current?.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    };
  }, [open]);

  function close() {
    setError("");
    onClose();
  }

  function capture() {
    const video = videoRef.current;
    if (!video?.videoWidth || !video.videoHeight) {
      setError("The camera is still starting. Please try again in a moment.");
      return;
    }
    const canvas = document.createElement("canvas");
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const context = canvas.getContext("2d");
    if (!context) {
      setError("Could not capture the photo. Please try again.");
      return;
    }
    const stream = streamRef.current;
    context.drawImage(video, 0, 0);
    canvas.toBlob((blob) => {
      if (streamRef.current !== stream) return;
      if (!blob) {
        setError("Could not capture the photo. Please try again.");
        return;
      }
      onCapture(new File([blob], `card-${Date.now()}.jpg`, { type: "image/jpeg" }));
      close();
    }, "image/jpeg", 0.92);
  }

  if (!open) return null;

  return (
    <div className="camera-backdrop">
      <section className="camera-dialog" role="dialog" aria-modal="true" aria-labelledby="camera-title">
        <div className="camera-heading">
          <h2 id="camera-title">Take a photo · {viewLabel}</h2>
          <button type="button" aria-label="Close camera" onClick={close}>×</button>
        </div>
        {error ? <p className="camera-error" role="alert">{error}</p> : <video ref={videoRef} autoPlay playsInline muted />}
        <div className="camera-actions">
          <button type="button" className="camera-cancel" onClick={close}>Cancel</button>
          <button type="button" className="camera-capture" onClick={capture} disabled={Boolean(error)}>Take picture</button>
        </div>
      </section>
    </div>
  );
}
