import { useEffect, useRef, useState } from "react";
import { analyzeCard } from "./api/analyzeCard.js";
import ErrorDialog from "./components/ErrorDialog.jsx";
import PhotoPanel from "./components/PhotoPanel.jsx";
import ReviewControls from "./components/ReviewControls.jsx";
import ReviewResult from "./components/ReviewResult.jsx";
import logo from "./logo.svg";

export default function App() {
  const [photos, setPhotos] = useState({});
  const photoUrls = useRef(new Map());
  const activeRequest = useRef(null);
  const [borders, setBorders] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const front = photos.front;

  useEffect(() => {
    const urls = photoUrls.current;
    return () => {
      urls.forEach((url) => URL.revokeObjectURL(url));
      urls.clear();
      activeRequest.current?.abort();
    };
  }, []);

  function invalidateReview() {
    activeRequest.current?.abort();
    activeRequest.current = null;
    setBusy(false);
    setResult(null);
  }

  function changePhoto(view, file) {
    const previousUrl = photoUrls.current.get(view);
    if (previousUrl) URL.revokeObjectURL(previousUrl);
    const photo = file ? { file, url: URL.createObjectURL(file) } : null;
    if (photo) photoUrls.current.set(view, photo.url);
    else photoUrls.current.delete(view);
    setPhotos((current) => ({ ...current, [view]: photo }));
    if (view === "front") setBorders(null);
    invalidateReview();
    setError("");
  }

  function changeBorders(next) {
    setBorders(next);
    invalidateReview();
  }

  async function submit(event) {
    event.preventDefault();
    if (activeRequest.current) return;
    setError("");
    setResult(null);
    if (!front) return setError("Choose a front photo of the card first.");
    if (borders?.outer.length !== 4) return setError("Mark all four outside corners of the card.");
    if (borders.inner.length !== 4) return setError("Mark all four corners of the inner printed border.");

    const request = new AbortController();
    activeRequest.current = request;
    setBusy(true);
    try {
      const review = await analyzeCard(front.file, borders, {
        back: photos.back?.file,
        side: photos.side?.file,
        signal: request.signal,
      });
      if (!request.signal.aborted) setResult(review);
    } catch (requestError) {
      if (request.signal.aborted) return;
      setError(
        requestError instanceof TypeError
          ? "Could not connect to the analysis service. Check that the app is running and try again."
          : requestError instanceof Error
            ? requestError.message
            : "An unexpected error interrupted the review. Please try again.",
      );
    } finally {
      if (activeRequest.current === request) {
        activeRequest.current = null;
        setBusy(false);
      }
    }
  }

  return (
    <main className="shell">
      <header className="topbar">
        <a className="brand" href="#" aria-label="PokéView home">
          <img className="brand-logo" src={logo} alt="" width="144" height="144" />
          <span>PokéView</span>
        </a>
      </header>

      <form className="workspace" onSubmit={submit}>
        <PhotoPanel
          photos={photos}
          borders={borders}
          onPhotoChange={changePhoto}
          onBordersChange={changeBorders}
        />
        <ReviewControls busy={busy} hasPhoto={Boolean(front)} />
      </form>

      {error && <ErrorDialog message={error} onClose={() => setError("")} />}
      {result && <ReviewResult result={result} photos={photos} />}
      <footer>
        <span>Preliminary observations only&mdash;not an official grade or financial guarantee.</span>
      </footer>
    </main>
  );
}
