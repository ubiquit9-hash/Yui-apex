# YUI APEX v0.2

Cloud-ready FastAPI prototype for YUI. It connects to a hosted model through Hugging Face's OpenAI-compatible Chat Completions endpoint and stores recent conversation history in SQLite.

> This is an application prototype around an existing hosted model, not a newly trained foundation model.

## Features
- FastAPI chat endpoint and interactive API docs
- Hugging Face model-provider adapter
- Server-side secrets (provider token is never sent to the client)
- Basic per-user SQLite conversation history
- Optional app-level API-key protection
- Health endpoint and automated tests

## Setup
Requires Python 3.10+.

```bash
pip install -r requirements.txt
cp .env.example .env
```

Set `HF_TOKEN` in `.env` to a Hugging Face token with Inference Providers permission. Check the selected model's current availability and price before use. Never commit your real `.env`.

Run:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000/docs`.

Example request:
```json
{"user_id":"demo","message":"Hello YUI"}
```

If `APP_API_KEY` is configured, send it in the `X-API-Key` header.

## Tests
```bash
pip install -r requirements-dev.txt
pytest -q
```
Tests mock the model provider and do not spend inference credits.

## Deployment and security
- Set `HF_TOKEN` and a long random `APP_API_KEY` in your host's encrypted environment/secrets settings.
- Do not put provider tokens in frontend code, screenshots, chat messages, or Git.
- Use HTTPS and restrict access before exposing the API publicly.
- SQLite is suitable for a single-instance prototype; use managed PostgreSQL for multi-instance production.
- A healthy app endpoint does not guarantee model access or token validity.

## Limitations
No model training, fine-tuning, autonomous shell execution, browser control, or device access is included in this version. Memory is limited recent-message history.

Hugging Face docs: https://huggingface.co/docs/inference-providers/en/tasks/chat-completion
