# PokéView

PokéView reviews Pokémon cards from photos. The React frontend lets you adjust the card outline and printed border. The FastAPI backend estimates centering, asks Gemini to check the photos and identify visible defects, and calculates an experimental grade on a 1–10 scale. Optional pricing services add market comparisons and selling suggestions. See the [application architecture](../docs/architecture.md).

## Run with Docker

### 1. Download the project and start Docker

Clone the repository or download and extract it using **Code → Download ZIP** on GitHub. Start Docker Desktop. On Windows, use the WSL 2 backend and follow Docker’s installation steps if WSL 2 still needs to be set up. Docker builds the app with its own Python and Node.js dependencies. [Docker Desktop installation for Windows](https://docs.docker.com/desktop/setup/install/windows-install/)

### 2. Create `app/.env`

Open PowerShell at the repository root and run these commands to create the file if needed.

```powershell
cd app
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

If `app/.env` already exists, edit it in place. Keep your keys in that file and out of Git.

### 3. Get the API keys

1. **Gemini for card review.** Sign in to Google AI Studio, select **Create API key**, and choose a Google Cloud project. Copy the key into `GEMINI_API_KEY`. The primary model and fallback use the same key. [Google AI Studio API keys](https://aistudio.google.com/apikey)
2. **PokéWallet for raw prices (optional).** Create a PokéWallet account, open its dashboard, and create an API key. Copy the entire key into `CARD_PRICING_KEY`, including its `pk_live_` or `pk_test_` prefix. The same key covers TCGplayer and Cardmarket. [PokéWallet signup](https://pokewallet.io/auth/login?signup=1&source=pokemon) · [PokéWallet API docs](https://pokewallet.io/api-docs)
3. **Pokémon Price Tracker for graded sales (optional).** On the API page, choose **Get API Key**, sign in or create an account, and generate a key. Add it as `GRADED_PRICING_API_KEY` alongside the PokéWallet key. [Pokémon Price Tracker API](https://www.pokemonpricetracker.com/api-reference)

These are the entries to edit in `app/.env`. Leave an optional key blank if you are skipping that service.

```dotenv
GEMINI_API_KEY=your_gemini_key
CARD_PRICING_KEY=
GRADED_PRICING_API_KEY=
```

### 4. Start and open the app

Run the following from `app/` in PowerShell.

```powershell
.\start.ps1
```

The script starts Docker Compose in the background and prints the browser addresses for your PC and phone. Connect your phone to the same network as the PC and open the printed phone address. The default local address is [http://localhost:8080](http://localhost:8080). If you set `APP_PORT` in `app/.env`, the script prints the port Docker actually published.

Run `./start.ps1` again after changing a key or model setting. To watch logs, run `docker compose logs -f`. Stop the app with `docker compose down`. To start directly in the foreground, run `docker compose up --build`.

## Gemini model and fallback

| Setting | Docker default | Purpose |
| --- | --- | --- |
| `GEMINI_MODEL` | `gemini-3.8-flash` | Primary model for photo eligibility, card identification, and visible defects. |
| `GEMINI_FALLBACK_MODEL` | `gemini-3.1-flash-lite` | Model tried when the primary is unavailable, returns a retryable error, or times out. |
| `API_TIMEOUT_SECONDS` | `45` | Maximum time for an individual Gemini attempt, subject to the time remaining for the review. |
| `GEMINI_MAX_ATTEMPTS` | `3` | Attempt limit for a model when there is no next model to try. |
| `GEMINI_RETRY_DELAY_SECONDS` | `1` | Initial delay between retries. |

Set the model names in `app/.env` to models available to your Gemini project. The review allows up to 105 seconds for Gemini, followed by up to 20 seconds for optional pricing. The condition review is still returned if pricing times out. For provider errors, check the project’s API key and model access, and inspect `docker compose logs backend` for the upstream status.

## Price comparison and selling suggestions

- **Raw prices.** PokéWallet supplies TCGplayer market prices in USD and Cardmarket price trends in EUR when it has a matching card and finish. The app uses the card identity returned by Gemini, including the printed language, set, and collector number. If it finds a suitable English reference for a card printed in another language, it labels the prices as English and keeps the original language visible.
- **Graded prices.** Pokémon Price Tracker adds median sold prices in USD for a verified printing and finish. If sales in the printed language are unavailable, the app shows sales from a matching English printing when available and labels them as a language reference.
- **Selling suggestions.** The review recommends professional grading for estimated grades of 9–10. At lower grades, it uses the estimate and available market data to suggest checking graded sales, selling raw, or bundling low-value cards. Marketplace links let the seller check current listings and the exact printing.

## Review a card

1. Add a **Front** photo from a file or the camera. The **Back** and **Right side** photos are optional. A level right-edge photo helps show bends. JPEG, PNG, and WebP files are supported, with a default limit of 10 MB per photo. The live preview needs browser permission and HTTPS or localhost. Over local HTTP, **Take a picture** can open the phone’s native camera on supported browsers.
2. Check the four outside corners and the four inner printed-border corners selected by the browser. Drag any handle to refine the outline or use **Reset corners** to restore the initial selection. Sideways cards are supported, and faint or full-art borders may need manual adjustment.
3. Submit the review. The backend checks photo quality and selected views before contacting Gemini. It checks the front outline and rejects recognized card backs in the **Front** slot. It looks for the standard international or Japanese back in **Back** and a narrow edge profile in **Right side**. If the check asks for a retake, use a plain contrasting background or remove the optional photo. The app does not store the submitted photos.
4. Read the centering, estimated grade, and visible-condition findings. Under **AI-detected defect locations**, switch between submitted views to see the markers. The same number identifies the defect across photos and in the findings list.

The grade estimate combines centering measurements and visible-condition deductions using prototype rules. Treat it as preliminary guidance. Professional grading and authentication require independent inspection.

## Development setup

### Docker with frontend hot reload

Use the same `app/.env` and run the development overlay from `app/`.

```powershell
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build
```

Open [http://localhost:5173](http://localhost:5173). Set `DEV_APP_PORT` in `app/.env` to change the browser port. Vite reloads changes from the mounted `frontend/` directory. Run the following to stop the development stack.

```powershell
docker compose -f docker-compose.yml -f docker-compose.dev.yml down
```

### Run locally without Docker

Use Python 3.12 and Node.js 22 to match the container versions. Prepare `app/.env` using the API key steps above. Run the following from the repository root in PowerShell to start the backend.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r app\backend\requirements.txt
python -m uvicorn app.backend.main.app:app --reload --env-file app/.env
```

Run the following from the repository root in a second terminal to start the frontend.

```powershell
cd app\frontend
npm ci
npm run dev
```

Open [http://localhost:5173](http://localhost:5173). Vite proxies `/api` requests to the local backend on port `8000`. Restart the backend after editing `app/.env`.
