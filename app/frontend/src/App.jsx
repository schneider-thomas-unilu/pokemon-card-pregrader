import { useEffect, useState } from "react";
import { analyzeCard } from "./api/analyzeCard.js";
import ErrorDialog from "./components/ErrorDialog.jsx";
import PhotoPanel from "./components/PhotoPanel.jsx";
import ReviewControls from "./components/ReviewControls.jsx";
import ReviewResult from "./components/ReviewResult.jsx";
import logo from "./logo.svg";

export default function App() {
  const [photo, setPhoto] = useState(null);
  const [borders, setBorders] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const previewUrl = photo?.url ?? "";

  useEffect(() => {
    if (previewUrl) return () => URL.revokeObjectURL(previewUrl);
  }, [previewUrl]);

  function changePhoto(file) {
    setPhoto(file ? { file, url: URL.createObjectURL(file) } : null);
    setBorders(null);
    setResult(null);
    setError("");
  }

  function changeBorders(next) {
    setBorders(next);
    setResult(null);
  }

  async function submit(event) {
    event.preventDefault();
    setError("");
    setResult(null);
    if (!photo) return setError("Choose a card photo first.");
    if (borders?.outer.length !== 4) return setError("Mark all four outside corners of the card.");
    if (borders.inner.length !== 4) return setError("Mark all four corners of the inner printed border.");

    setBusy(true);
    try {
      setResult(await analyzeCard(photo.file, borders));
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

  return (
    <main className="shell">
      <header className="topbar">
        <a className="brand" href="#" aria-label="A-Eye home">
          <img className="brand-logo" src={logo} alt="" width="144" height="144" />
          <span>A-Eye</span>
        </a>
      </header>

      <form className="workspace" onSubmit={submit}>
        <PhotoPanel
          previewUrl={previewUrl}
          borders={borders}
          onPhotoChange={changePhoto}
          onBordersChange={changeBorders}
        />
        <ReviewControls busy={busy} hasPhoto={Boolean(photo)} />
      </form>

      {error && <ErrorDialog message={error} onClose={() => setError("")} />}
      {result && <ReviewResult result={result} photoUrl={previewUrl} />}
      <footer>
        <span>Preliminary observations only&mdash;not an official grade or financial guarantee.</span>
      </footer>
    </main>
  );
}
