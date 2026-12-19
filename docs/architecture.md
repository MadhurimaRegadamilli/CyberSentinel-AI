# Architecture

## Data flow

1. The frontend reads only generated synthetic events from FastAPI.
2. Sentinel scores city, device, and business-hour deviations against each synthetic profile.
3. When enabled, Cortex calls Hindsight `recall` and `reflect` on the configured shared bank. When disabled, it makes no memory request.
4. Guardian sends the event and both agents' evidence to Groq and validates the returned JSON assessment.
5. The backend persists the assessment and measured agent timings to SQLite.
6. Human feedback is retained through Hindsight and recorded in SQLite. Corrected and outdated items are stored as explicit, auditable updates; earlier memories are not silently erased.

## Boundaries and safety

- Provider keys are read by the backend only; Vite never receives them.
- `data/synthetic_logins.json` is the event fixture and `data/verified_incidents.json` contains synthetic benchmark outcomes. The event API intentionally withholds ground truth so it does not bias the assessment.
- Guardian recommendations are advisory. The app does not block accounts or access live authentication systems.
- Hindsight/Groq errors return an explicit API error; no synthetic provider responses or memory results are substituted.
- The database stores synthetic events, generated investigations, and analyst feedback in `backend/database/cybersentinel.db`.

## Main endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Report API and provider configuration status |
| GET | `/api/analytics` | Derive dashboard statistics from event and investigation records |
| GET | `/api/events` | Search/filter synthetic login events |
| POST | `/api/events/{event_id}/investigate` | Run Sentinel → Cortex → Guardian |
| POST | `/api/investigations/compare/{event_id}` | Run the same event with memory on and off |
| POST | `/api/investigations/{id}/feedback` | Validate analyst decision and retain it in Hindsight |
| GET | `/api/memories` | Read Hindsight memories and local feedback timeline |

Interactive API reference is available at `/docs`.
