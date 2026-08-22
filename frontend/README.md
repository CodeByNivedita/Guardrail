# LLM Security Gateway — Console (Frontend)

A dashboard/playground UI for the FastAPI-based LLM Security Gateway. Lets you send
prompts through the gateway, watch them move through Input Guard → Gemini → Output
Guard in real time, and view live detection metrics.

## Setup

```bash
npm install
npm run dev
```

Runs at `http://localhost:5173`. It expects the backend at `http://localhost:8000`
(override with a `.env` file: `VITE_API_BASE_URL=http://your-backend-url`).

## Before it will work: two backend fixes needed

1. **Enable CORS**, or the browser will block requests from `localhost:5173`.
   See `backend-fixes/main.py`.
2. **`run_pipeline` never returns on the success path** — right now a fully-allowed
   request falls through the function with no `return`, so `/api/chat` returns `None`.
   See `backend-fixes/pipeline.py` for a corrected version that also fixes an
   undefined `detector` variable used in the metrics call on the block path.

Copy those two files over `backend/app/main.py` and `backend/app/gateway/pipeline.py`
(or diff them against your current versions) and the console will work end to end.
