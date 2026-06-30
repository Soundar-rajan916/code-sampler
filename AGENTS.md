# AGENTS.md

## Scope

- Single FastAPI app. Real entrypoint is `app.main:app`.
- Only API route is `POST /extract-code`; `GET /health` is the only other app endpoint.

## Run And Verify

- Install deps with `pip install -r requirements.txt`.
- Local dev server command is `uvicorn app.main:app --reload`.
- If Windows reports port access errors on `8000`, run Uvicorn on another port, for example `uvicorn app.main:app --reload --port 8001`.
- Fast verification that does not hit Groq: `python -m compileall app`.

## Execution Flow

- Request model is in `app/models.py` as `RawDocumentation`.
- Routing is in `app/api.py`.
- App setup and exception handlers are in `app/main.py`.
- Groq call, retry loop, timeout handling, and the early return when incoming `code_examples` is empty are all in `app/groq_service.py`.
- The exact LLM system prompt lives in `app/prompts.py`; preserve it unless the task explicitly changes prompt behavior.

## Config And Environment

- Runtime config is loaded from environment variables in `app/config.py`; required key is `GROQ_API_KEY`.
- `python-dotenv` is used via `load_dotenv()`, so local runs depend on `.env` being present unless env vars are exported another way.
- Docker runs `uvicorn app.main:app --host 0.0.0.0 --port 8000` from `python:3.12-slim`.

## Repo Gotchas

- README examples assume port `8000`, but local development may need a different port if `8000` is already occupied.
- This repo currently includes `venv/` and generated `__pycache__/`; ignore them when inspecting project code.
- `.env` currently contains a real-looking Groq API key. Do not echo, rotate, commit, or reuse secrets without explicit user instruction.
