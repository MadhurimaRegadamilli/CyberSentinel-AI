# Optional Band collaboration

CyberSentinel can run a separate Band worker for runtime collaboration. This is a real Band SDK agent, not a local mock. It listens for a message that names a synthetic event such as `evt-001`, invokes the same Sentinel → Cortex → Guardian orchestration, then replies in the Band room with the risk assessment and a human-review reminder.

The worker is optional and is not required for the web application. Band's Python SDK 9.3.0 supports Python 3.11–3.13. Install its optional dependencies with:

```powershell
python -m pip install -r backend\requirements-band.txt
```

Create/register a Band agent in the Band web app and save its `agent_id` and `api_key` in an untracked `agent_config.yaml`:

```yaml
cybersentinel:
  agent_id: "<Band agent ID>"
  api_key: "<Band agent API key>"
```

Then start the worker from the repository root:

```powershell
python -m backend.services.band_worker
```

Set `BAND_AGENT_CONFIG` if that file is stored elsewhere. The worker only accepts event IDs from the local synthetic fixture and never initiates defensive account actions.

## Band Desktop development collaboration

Band Desktop is a separate development-time collaboration product. It can connect local coding agents into shared rooms for planning, implementation, and review. CyberSentinel does not claim to install, configure, or invoke Band Desktop, and using the optional runtime SDK worker does not prove that Desktop collaboration occurred.
