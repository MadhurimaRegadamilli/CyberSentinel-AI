# Implementation Plan

## 1. Establish the project and provider integrations
- Keep the requested React/Vite frontend and FastAPI backend in separate folders.
- Load provider credentials only from backend environment variables; never expose keys to Vite.
- Add provider health checks and a focused connectivity test for Groq and Hindsight before implementing the full workflow.
- Make Hindsight retain, recall, and reflect explicit operations behind a small service boundary.

## 2. Build the defensive investigation backend
- Define validated synthetic login, investigation, analyst-feedback, and memory schemas.
- Seed 50 synthetic events with verified outcomes and persist events, investigations, and feedback in SQLite.
- Implement Sentinel (event analysis), Cortex (Hindsight retrieval/reflection), and Guardian (LLM-grounded assessment) with visible, ordered handoffs.
- Support memory-enabled and memory-disabled assessments of the same event, measured with actual elapsed time.
- Keep recommendations advisory: no account blocking, real attack simulation, or non-synthetic input sources.

## 3. Build the operator frontend
- Implement five navigable responsive pages in the specified dark enterprise visual style.
- Connect screens to the backend API; use Recharts, Lucide, and Framer Motion for charts, icons, and workflow transitions.
- Show evidence, assessment explanations, analyst corrections, memory history, and unavailable-provider errors clearly.

## 4. Validate and document
- Test schema validation, agent handoffs, feedback/correction behavior, persistence, provider boundaries, and API error handling.
- Run backend tests and frontend build; exercise a synthetic end-to-end investigation.
- Document setup, environment variables, provider limitations, measured latency, and optional Band SDK versus actual Band Desktop collaboration.

## Acceptance sequence
1. Folder structure and this plan exist.
2. Groq and Hindsight connectivity checks run before feature implementation; missing credentials or network access are reported as blocked, never simulated.
3. Full-stack implementation uses live provider services when configured and clearly surfaces service errors otherwise.
4. Tests and build complete, with provider-dependent checks reported separately when external credentials are unavailable.
