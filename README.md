# chutes-image-to-openai

FastAPI proxy that exposes an OpenAI-compatible images endpoint and forwards requests to a Chutes image backend.

## Endpoint

- `POST /v1/images/generations`

Request body:

```json
{
  "prompt": "A retro-futuristic city at sunrise",
  "size": "1024x1024",
  "n": 1
}
```

Response body:

```json
{
  "created": 1767225600,
  "data": [
    {
      "url": "data:image/jpeg;base64,...",
      "b64_json": "..."
    }
  ]
}
```

## Requirements

- Python 3.11+

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Run server:

```bash
uvicorn chutes_proxy.app:app --app-dir src --host 0.0.0.0 --port 8001
```

Compatibility entrypoint:

```bash
uvicorn proxy:app --host 0.0.0.0 --port 8001
```

## Project Structure

```text
src/chutes_proxy/
  app.py                  # FastAPI app factory + lifespan
  config.py               # env loading and config validation
  schemas.py              # request/response models
  security.py             # token extraction helpers
  domain/validation.py    # size/prompt validation logic
  services/chutes_client.py
  api/routes/images.py    # OpenAI-compatible endpoint
proxy.py                  # backward-compatible entrypoint
```

## Environment Variables

- `CHUTES_URL` (required, no default): URL of Chutes generation endpoint.
- `CHUTES_KEY` (default: empty): Bearer token for Chutes (optional if upstream is public).
- `PROXY_TOKEN` (default: empty): Token required by this proxy. Supports `Authorization: Bearer <token>` or `X-API-Key: <token>`.
- `DEFAULT_IMAGE_SIZE` (default: `1024x1024`): Default request size.
- `MAX_IMAGE_DIMENSION` (default: `2048`): Max allowed width/height per side.
- `DEFAULT_NUM_INFERENCE_STEPS` (default: `20`): Forwarded to Chutes as `num_inference_steps`.
- `REQUEST_TIMEOUT_SECONDS` (default: `120`): Timeout for upstream request in seconds. Set `0` to disable timeout.
- `CHUTES_PROMPT_MAX_LENGTH` (default: `1200`): Max prompt length accepted by proxy.
- `AUTO_TRIM_PROMPT` (default: `true`): If `true`, long prompts are trimmed; otherwise request is rejected.
- `LOG_LEVEL` (default: `INFO`): Python logging level, e.g. `INFO`, `WARNING`, `DEBUG`.

## Auth Behavior

- If `PROXY_TOKEN` is set, unauthorized requests return `403 Forbidden`.
- If `PROXY_TOKEN` is empty, endpoint is public (the app logs a warning on startup).

## cURL Example

```bash
curl -X POST 'http://127.0.0.1:8001/v1/images/generations' \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer YOUR_PROXY_TOKEN' \
  -d '{"prompt":"A cinematic mountain landscape","size":"1024x1024","n":1}'
```

## Production Notes

- Put proxy behind HTTPS reverse proxy (Nginx/Caddy/Cloudflare).
- Set `PROXY_TOKEN` to a strong random secret.
- Restrict inbound access (IP allowlist or private network) if possible.
- Monitor logs for upstream timeout/error rates.
- Use `X-Request-ID` from responses to correlate client errors with server logs.

## Limitations

- Supports only `n = 1`.
- Returns JPEG content from upstream encoded as data URL/base64.
