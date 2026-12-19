# Hindsight Integration

CyberSentinel uses the official `hindsight-client` Python SDK against Hindsight Cloud or a compatible Hindsight API. The `HINDSIGHT_API_KEY`, `HINDSIGHT_API_URL`, and `HINDSIGHT_BANK_ID` values are backend-only settings. Investigation recall/reflect calls are restricted to strict `app:cybersentinel-ai` and per-employee tags. Bank listings use the strict app tag and filter for the app's analyst-feedback source. Unrelated or untagged bank contents are not surfaced to this application.

- **Recall:** Cortex retrieves relevant prior verified synthetic login memories for the same employee and event context.
- **Reflect:** Cortex asks the bank for a grounded summary of relevant history, including corrections or outdated-memory notices.
- **Retain:** only explicit human analyst feedback is written to the shared bank. It includes a unique document ID and metadata linking the retained note to its synthetic event and feedback action.

The app does not seed the bank with fabricated memory output. Before the first analyst feedback, the configured bank may have no relevant CyberSentinel memories. Memory-on investigations still use the real recall and reflect APIs and surface provider errors rather than falling back.

`python -m backend.services.provider_probe` performs a read-only Hindsight recall plus a small Groq completion. It does not retain data. An actual investigation invokes both Hindsight recall and reflect; feedback invokes retain.

## Corrections and outdated memories

Corrections are retained as new analyst-verified evidence with an explicit `corrected` action. Outdated findings are retained as notices instructing future reasoning not to use the old assessment as current evidence. The system keeps the history for auditability and does not claim to delete or rewrite Hindsight facts.
