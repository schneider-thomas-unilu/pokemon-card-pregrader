# PokéView application architecture

The browser handles capture, upload, and automatic placement of the outer and inner borders. The FastAPI backend checks the submitted photo and computes perspective-corrected centering. A successful review combines those measurements, Gemini's visible-defect observations, and available market prices.

![PokéView System Architecture](./architecture.svg)

- **Browser and geometry.** The detector considers upright and sideways outlines and provides eight draggable handles. The backend checks resolution, focus, pixelation, glare and visible perimeter evidence, then calculates opposing printed-border ratios from the submitted landmarks.
- **Gemini.** The backend keeps the prompt and response schema in [gemini_contract.py](../app/backend/services/gemini_contract.py). A submitted photo that passes local checks goes to Gemini. Compose defaults to `gemini-3.8-flash` with `gemini-3.1-flash-lite` as fallback. Gemini returns eligibility, identity, and visible defects with evidence and approximate locations.
- **Market data.** PokéWallet receives catalog queries for the card identity, including printed language. The review labels English fallback prices. With a configured graded-pricing key, Pokémon Price Tracker receives the matched TCGplayer product ID. Neither pricing provider receives the photo.
- **Results.** The browser shows centering, defect markers, an experimental grade, and selling suggestions. Market benchmarks and grading outcomes leave the final sale proceeds uncertain.
- **Storage and secrets.** The app holds photos in browser state and request memory. It has no database or persistent photo store. Compose passes the keys from the ignored `app/.env` file to the backend only. Each provider receives its own key.

The separate [experiment](../experiment/README.md) runs independently of the app. The earlier [SVG diagram](architecture-diagram.svg) and [Mermaid source](architecture-diagram.mmd) document the application before the pricing integrations.
