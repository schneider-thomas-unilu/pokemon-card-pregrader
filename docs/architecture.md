# A-Eye application architecture

The browser handles capture, upload, and automatic placement of the outer and inner borders. The FastAPI backend checks the submitted photo and computes perspective-corrected centering. A successful review combines those measurements, Gemini's visible-defect observations, and available market prices.

```mermaid
flowchart LR
    subgraph app["A-Eye · Docker Compose"]
        UI["React browser · photo and draggable borders"]
        API["FastAPI · POST /api/analyze"]
        QA["Photo quality and centering"]
        REVIEW["Experimental grade and selling suggestion"]
        UI -->|"Photo and landmarks"| API
        API --> QA
        QA -->|"Usable photo"| REVIEW
        QA -->|"Retake guidance"| UI
        REVIEW -->|"Review JSON"| UI
    end
    subgraph providers["External providers"]
        G["Gemini Generative Language API v1beta"]
        P["PokéWallet"]
        T["Pokémon Price Tracker API v2"]
    end
    QA -->|"Photo, prompt and schema"| G
    G -->|"Eligibility, identity and defects"| REVIEW
    REVIEW -->|"Set, collector number and language"| P
    P -->|"Cardmarket EUR and TCGplayer USD benchmarks"| REVIEW
    REVIEW -->|"TCGplayer product ID when configured"| T
    T -->|"Graded sold-price medians"| REVIEW
```

- **Browser and geometry.** The detector considers upright and sideways outlines and provides eight draggable handles. The backend checks resolution, focus, pixelation, glare and visible perimeter evidence, then calculates opposing printed-border ratios from the submitted landmarks.
- **Gemini.** The backend keeps the prompt and response schema in [gemini_contract.py](../app/backend/services/gemini_contract.py). A submitted photo that passes local checks goes to Gemini. Compose defaults to `gemini-3.8-flash` with `gemini-3.1-flash-lite` as fallback. Gemini returns eligibility, identity, and visible defects with evidence and approximate locations.
- **Market data.** PokéWallet receives catalog queries for the card identity, including printed language. The review labels English fallback prices. With a configured graded-pricing key, Pokémon Price Tracker receives the matched TCGplayer product ID. Neither pricing provider receives the photo.
- **Results.** The browser shows centering, defect markers, an experimental grade, and selling suggestions. Market benchmarks and grading outcomes leave the final sale proceeds uncertain.
- **Storage and secrets.** The app holds photos in browser state and request memory. It has no database or persistent photo store. Compose passes the keys from the ignored `app/.env` file to the backend only. Each provider receives its own key.

The separate [experiment](../experiment/README.md) runs independently of the app. The earlier [SVG diagram](architecture-diagram.svg) and [Mermaid source](architecture-diagram.mmd) document the application before the pricing integrations.
