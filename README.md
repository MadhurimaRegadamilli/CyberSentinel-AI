# CyberSentinel AI

Memory-driven synthetic login threat investigation with Sentinel, Cortex, and Guardian.
## Screenshots

### Sign in
![Sign in](docs/screenshots/01-login.png)

### Command Centre
![Command Centre dashboard](docs/screenshots/02-dashboard.png)

### Login Monitor
![Login Monitor with synthetic login events](docs/screenshots/03-login-monitor.png)

### Investigation with Hindsight memory on
![Investigation with memory on, showing recalled analyst feedback](docs/screenshots/04-investigation-memory-on.png)

### Memory ON vs OFF comparison
![Memory comparison in the Memory Centre](docs/screenshots/05-memory-comparison.png)
## Features

- Five-page React/Vite dashboard with Recharts, Lucide icons, Framer Motion, and Tailwind CSS.
- FastAPI backend with validated APIs and persistent SQLite event, investigation, and feedback records.
- Sentinel profile-deviation scoring; Cortex uses real Hindsight `recall` and `reflect`; Guardian uses Groq for an evidence-grounded explanation and advisory actions.
- Shared Hindsight bank with analyst feedback `retain`, plus explicit correction and outdated-memory records.
- Same-event memory-on/off comparison and measured per-agent/end-to-end latency.
- 50 deterministic synthetic login events with separate verified benchmark outcomes.
- Optional Band SDK runtime worker; Band Desktop usage is documented separately.

The system accepts synthetic login events only. Recommendations are for human review; no account blocking or live attack simulation is implemented.

## Requirements

- Python 3.10+ for the web backend (optional Band SDK worker requires Python 3.11–3.13).
- Node.js 20+ and npm.
- Groq API key and a Hindsight Cloud/API key, URL, and bank ID.

## Setup

From the repository root in PowerShell:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Set-Location frontend
npm install
Set-Location ..
```

Edit `.env` and set `GROQ_API_KEY`, `HINDSIGHT_API_KEY`, `HINDSIGHT_API_URL`, and `HINDSIGHT_BANK_ID`. Keep this file private; secrets are read only by the backend. `DATABASE_URL` defaults to the local SQLite database. Do not put provider keys in frontend variables.

## Verify provider connectivity

Before starting the application, run:

```powershell
.\.venv\Scripts\python.exe -m backend.services.provider_probe
```

The probe makes a small Groq completion and a read-only Hindsight recall; it never writes a Hindsight memory. It exits non-zero and names missing settings or the failing provider if connectivity cannot be verified.

## Run

Start the backend in one terminal:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Start the frontend in another:

```powershell
Set-Location frontend
npm run dev
```

Open the Vite URL (normally `http://127.0.0.1:5173`). FastAPI docs are at `http://127.0.0.1:8000/docs`. On first startup, SQLite is initialized and seeded from the checked-in synthetic fixtures.

## Tests and build

```powershell
.\.venv\Scripts\python.exe -m pytest backend\tests -q
Set-Location frontend
npm run build
npm audit --omit=dev
```

Automated tests use local synthetic fixtures and mocked providers; the provider probe is the separate live connectivity check. Live investigation latency and dashboard metrics are calculated from persisted runs, not hardcoded benchmark values.

## Documentation

- [Implementation plan](docs/implementation_plan.md)
- [Architecture and API](docs/architecture.md)
- [Hindsight integration](docs/hindsight_integration.md)
- [Band runtime and Desktop distinction](docs/band_usage.md)
- [Demo script](docs/demo_script.md)
