import { useEffect, useRef } from "react";

export default function ErrorDialog({ message, onClose }) {
  const closeButton = useRef(null);

  useEffect(() => {
    closeButton.current?.focus();
    function dismissOnEscape(event) {
      if (event.key === "Escape") onClose();
    }
    window.addEventListener("keydown", dismissOnEscape);
    return () => window.removeEventListener("keydown", dismissOnEscape);
  }, [onClose]);

  return (
    <div className="error-backdrop">
      <section className="error-dialog" role="alertdialog" aria-modal="true" aria-labelledby="error-title" aria-describedby="error-description">
        <div className="error-heading">
          <span className="error-symbol" aria-hidden="true">!</span>
          <h2 id="error-title">Couldn’t complete the review</h2>
        </div>
        <p id="error-description">{message}</p>
        <button ref={closeButton} type="button" className="error-dismiss" onClick={onClose}>Close</button>
      </section>
    </div>
  );
}
