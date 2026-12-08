# A-Eye MVP

React + Vite frontend and FastAPI backend for the first Pokémon Card PreGrader workflow.

See the [current application architecture](../docs/architecture.md) for data flows, provider disclosure, and secret handling.

## Requirements

For the recommended Docker setup:

- Windows 10 or 11
- Docker Desktop
- Windows Subsystem for Linux (WSL 2)
- An internet connection for downloading dependencies and building containers

Python and Node.js do not need to be installed separately when using Docker.

## Quick Start: Run with Docker

### 1. Download the project

- Open the project's GitHub repository.
- Select **Code → Download ZIP**.
- Extract the downloaded ZIP file to your computer.

### 2. Install Docker Desktop

- Download and install [Docker Desktop for Windows](https://www.docker.com/products/docker-desktop/).
- If prompted, enable the **Virtual Machine Platform** and **Windows Subsystem for Linux** Windows features:
  1. Press `Windows + R`.
  2. Enter `optionalfeatures` and press Enter.
  3. Enable both features.
  4. Click OK and restart your computer if requested.
- If WSL 2 is not installed, open PowerShell as Administrator and run:

  ```powershell
  wsl --install
  wsl --update
  ```

- Open Docker Desktop and wait until Docker is running.

### 3. Configure the application

- Open the extracted project folder.
- Open the `app` directory in PowerShell.
- Create the environment file:

  ```powershell
  Copy-Item .env.example .env
  ```

- To enable Gemini-powered condition observations, open `app/.env` and add your Gemini API key:

  ```env
  GEMINI_API_KEY=your_api_key_here
  ```

- Completing a card review requires the Gemini API key.

**Important:** Do not commit your `.env` file or share your API key.

### 4. Build and start the application

From inside the `app` directory, run:

```powershell
docker compose up --build
```

Docker builds and starts the frontend and backend. The first build may take several minutes.

### 5. Open the application

Open your browser and visit:

**http://localhost:8080**

To stop the application, press `Ctrl+C` in the terminal and run:

```powershell
docker compose down
```

## Gemini configuration

The application uses Google's Gemini API for photo eligibility, card identification, and visible-condition observations.

- The configured default model is `gemini-3.8-flash`.
- The model can be changed through the `GEMINI_MODEL` environment variable in `app/.env`.
- Alternative models, including Gemini 3.5 and 3.1, have also been used for testing.
- Gemini availability and API quotas may affect whether an analysis request succeeds.
- A transient Gemini error or timeout switches the review to the configured fallback model. The review waits up to 105 seconds for Gemini and up to 20 more seconds for optional pricing. If pricing times out, the condition review is still shown.
- Submitting an analysis sends the front photo and any optional back or right-side photos to Gemini after local checks.
- Photos sent for analysis are not stored by this application.

The browser can place editable corners before submission. Completing a review requires a Gemini API key.

## Development setup

### Docker development mode

For frontend development with Vite hot reload, run the following from `app/`:

```powershell
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build
```

Open:

**http://localhost:5173**

The development service bind-mounts `frontend/`. Vite watches mounted files and updates the browser when changes are made.

To stop the development environment:

```powershell
docker compose -f docker-compose.yml -f docker-compose.dev.yml down
```

The browser port can be changed using `DEV_APP_PORT` in `app/.env`.

### Run locally without Docker

Python and Node.js must be installed for this option.

Start the backend from the repository root:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r app\backend\requirements.txt
uvicorn app.backend.main.app:app --reload
```

In a second terminal, start the frontend:

```powershell
cd app\frontend
npm install
npm run dev
```

Open:

**http://localhost:5173**

To use Gemini, configure `GEMINI_API_KEY` in the environment before starting the backend.

Set `GRADED_PRICING_API_KEY` in `app/.env` to enable graded sold-price medians in the selling recommendation. Use a [Pokémon Price Tracker API key](https://www.pokemonpricetracker.com/api-reference). The backend sends the matched TCGplayer product ID for the lookup. The comparison also links to sold listings when a catalog card is matched.

Set `CARD_PRICING_KEY` in `app/.env` to fetch raw market prices from PokéWallet. The lookup prioritizes the printed language. When it uses a match from the English catalog, the review labels those prices and keeps the original card language visible.

## MVP scope and limitations

- Supports JPEG, PNG, and WebP uploads, with a default 10 MB limit per photo.
- Performs basic image size, exposure, and focus checks and provides retake guidance.
- Supports selecting an existing image or using a live camera preview. Camera access requires browser permission and HTTPS or localhost.
- Select **Front** to add the required photo, then review the corner handles. **Back** and **Right side** are optional. A level view of the right edge can show bends that are hard to see from the front. Each view can be replaced or removed separately.
- The browser preselects four outside and four inner printed-border corners for upright or sideways cards. If detection is uncertain, it places estimated handles. Drag any corner to refine it, or use **Reset corners** to restore the initial placement.
- The application rectifies perspective and estimates opposing border ratios from the selected landmarks.
- Gemini checks photo eligibility and returns the printed card name, language, expansion and number when identifiable, plus possible visible defects, locations, severity, and confidence.
- The backend contains its own Gemini prompt, defect categories, response schema, and centering implementation. The separate experiment is not included in the app's Docker build context or runtime.
- Photo-quality and eligibility failures show retake guidance. Provider request errors show an application error message.
- The report presents photo quality, card outline, centering estimates, and whether condition observations were performed.
- Under **AI-detected defect locations**, select any submitted view to see its numbered markers. The same number identifies the defect across photos and in the findings list.
- The MVP does not assign a numerical grade because it does not have a calibrated grading model or validated grading thresholds.
- Model-reported confidence is not calibrated. Photo quality, lighting, viewing angle, and manual landmark selection can affect the results.

The application does not authenticate cards or provide an official grade or financial guarantee.

## Known Bugs and Limitations

1. **Imprecise corner placement:** Faint or full-art borders can produce estimated handles that need adjustment. Inaccurate placement can affect centering measurements.

2. **Gemini 3.8 Flash availability:** The intended model is frequently overloaded or temporarily unavailable. This can delay or prevent AI analysis. An alternative supported model may be needed for testing.

3. **Photo-quality sensitivity:** Glare, blur, poor lighting, and viewing angle can affect defect observations. Users may need to retake photos to obtain useful results.

4. **Unvalidated AI observations:** Gemini may miss defects or identify defects that are not present. Confidence values are not calibrated probabilities, and the application does not provide an official grade.

5. **View limitations:** A front-facing photo can miss wear on the back and bending visible only from the edge. Additional views can show more evidence. Hidden defects can still be missed.
