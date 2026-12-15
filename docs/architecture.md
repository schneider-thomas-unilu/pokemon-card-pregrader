# PokéView application architecture

The browser handles capture, upload, and automatic placement of the outer and inner borders. The FastAPI backend checks the submitted photo and computes perspective-corrected centering. A successful review combines those measurements, Gemini's visible-defect observations, and available market prices.

![PokéView System Architecture](./architecture.svg)

- **Browser and geometry.** The detector considers upright and sideways outlines and provides eight draggable handles. The backend checks resolution, focus, pixelation, glare and visible perimeter evidence, then calculates opposing printed-border ratios from the submitted landmarks.
- **Gemini.** The backend keeps the prompt and response schema in [gemini_contract.py](../app/backend/services/gemini_contract.py). A submitted photo that passes local checks goes to Gemini. Compose defaults to `gemini-3.8-flash` with `gemini-3.1-flash-lite` as fallback. Gemini returns eligibility, identity, and visible defects with evidence and approximate locations.
- **Market data.** PokéWallet receives catalog queries for the card identity, including printed language. The review labels English fallback prices. With a configured graded-pricing key, Pokémon Price Tracker receives the matched TCGplayer product ID. Neither pricing provider receives the photo.
- **Results.** The browser shows centering, defect markers, an experimental grade, and selling suggestions. Market benchmarks and grading outcomes leave the final sale proceeds uncertain.
- **Storage and secrets.** The app holds photos in browser state and request memory. It has no database or persistent photo store. Compose passes the keys from the ignored `app/.env` file to the backend only. Each provider receives its own key.

The separate [experiment](../experiment/README.md) runs independently of the app. The earlier [SVG diagram](architecture-diagram.svg) and [Mermaid source](architecture-diagram.mmd) document the application before the pricing integrations.

## Backend code map

- `POST /api/analyze` coordinates validation, Gemini, grading, and pricing. Start in [analysis.py](../app/backend/api/analysis.py).
- Upload decoding, retake guidance and checks for each photo view live in [photo_uploads.py](../app/backend/api/photo_uploads.py), [photo_quality.py](../app/backend/services/photo_quality.py), and [photo_views.py](../app/backend/services/photo_views.py).
- Perspective correction and deductions live in [centering.py](../app/backend/services/centering.py) and [grading.py](../app/backend/services/grading.py).
- The Gemini client manages requests, retries and timeouts. Its contract defines the prompt, schema and response validation. [gemini_client.py](../app/backend/services/gemini_client.py), [gemini_contract.py](../app/backend/services/gemini_contract.py).
- Pricing services handle catalog matching, language fallback and graded sales lookups. [card_pricing.py](../app/backend/services/card_pricing.py), [graded_pricing.py](../app/backend/services/graded_pricing.py).
