---
title: YUI APEX
emoji: 🤖
colorFrom: blue
colorTo: purple
sdk: docker
app_port: 7860
---

# YUI APEX v0.2

Cloud-ready FastAPI prototype for YUI. It connects to a hosted model through Hugging Face's OpenAI-compatible Chat Completions endpoint and stores recent conversation history in SQLite.

> This is an application prototype around an existing hosted model, not a newly trained foundation model.

## Features
- FastAPI chat endpoint and interactive API docs
- Hugging Face model-provider adapter
- Server-side provider token (never sent to the client)
- Basic per-user SQLite conversation history
- Optional app-level API-key protection
- Health endpoint and automated tests

## Deploy on Render (free)

The repository includes `render.yaml` for a free Render Web Service. In Render, choose **New → Blueprint**, connect this GitHub repository, and review the service settings before deploying. Select the **Free** instance plan if prompted.

Set these values in Render's environment-variable prompt/settings:
- `HF_TOKEN`: your Hugging Face token with Inference Providers permission (keep it secret).
- `APP_API_KEY`: a long, random private key used by your client when calling `/chat`.
- `HF_MODEL`: optional; defaults to the model shown in `app/config.py`.

Free Render services sleep after 15 minutes without inbound traffic and may take about a minute to wake. Their local filesystem is ephemeral: the current SQLite chat history can be lost when the service sleeps, restarts, or redeploys. This is a prototype deployment, not durable production hosting.

## Deploy as a Docker Space
This repository includes a Dockerfile and is configured for port 7860.
In the Space settings, add these **Secrets**:
- `HF_TOKEN`: Hugging Face token with permission to make calls to Inference Providers.
- `APP_API_KEY`: optional but strongly recommended before sharing the app publicly; use a long random value.

Add these **Variables** if needed:
- `HF_MODEL`: model identifier available to your account/provider. Check current availability and pricing before use.
- `MAX_HISTORY_MESSAGES`: default 12.
- `MAX_OUTPUT_TOKENS`: default 400.

Never put real tokens in README, source files, chat messages, or screenshots.

## API
- `GET /` — basic service information
- `GET /health` — service health and whether model configuration is present
- `POST /chat` — chat endpoint

Example request:
```json
{"user_id":"demo","message":"Hello YUI"}
```

If `APP_API_KEY` is set, send it as the `X-API-Key` header.

Interactive API docs are available at `/docs`.

## Local run
Requires Python 3.10+.

```bash
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Tests
```bash
pip install -r requirements-dev.txt
pytest -q
```
Tests mock the model provider and do not spend inference credits.

## Limitations
No model training, fine-tuning, autonomous shell execution, browser control, or device access is included. Memory is limited recent-message history. SQLite is intended for a single-instance prototype.

Hugging Face Inference Providers documentation:
https://huggingface.co/docs/inference-providers/en/tasks/chat-completion
