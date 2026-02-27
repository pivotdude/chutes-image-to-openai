# chutes-image-to-openai

FastAPI proxy that exposes an OpenAI-compatible images endpoint and forwards requests to a Chutes image backend.

## Endpoint

- `POST /v1/images/generations`
- `GET /healthz`

Request body:

```json
{
  "prompt": "A retro-futuristic city at sunrise",
  "size": "1024x1024",
  "n": 1,
  "response_format": "b64_json"
}
```

Response body:

```json
{
  "created": 1767225600,
  "data": [
    {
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

Run with Docker Compose:

```bash
cp .env.example .env
# set CHUTES_URL in .env
docker compose up -d --build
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
- `APP_PORT` (default: `8001`): Host port mapping for `docker compose` (`APP_PORT:8001`).
- `DEFAULT_IMAGE_SIZE` (default: `1024x1024`): Default request size.
- `MAX_IMAGE_DIMENSION` (default: `2048`): Max allowed width/height per side.
- `DEFAULT_NUM_INFERENCE_STEPS` (default: `20`): Forwarded to Chutes as `num_inference_steps`.
- `REQUEST_TIMEOUT_SECONDS` (default: `120`): Timeout for upstream request in seconds (`>= 1`).
- `CHUTES_PROMPT_MAX_LENGTH` (default: `1200`): Max prompt length accepted by proxy.
- `AUTO_TRIM_PROMPT` (default: `true`): If `true`, long prompts are trimmed; otherwise request is rejected.
- `LOG_LEVEL` (default: `INFO`): Python logging level, e.g. `INFO`, `WARNING`, `DEBUG`.

## Request Options

- `response_format` (default: `b64_json`): `b64_json` returns base64 payload, `url` returns `data:image/jpeg;base64,...`.

## Auth Behavior

- Each request must include Chutes token in `Authorization: Bearer <token>` or `X-API-Key: <token>`.
- Proxy forwards this token to Chutes as `Authorization: Bearer <token>`.
- If token is missing, proxy returns `401`.

## cURL Example

```bash
curl -X POST 'http://127.0.0.1:8001/v1/images/generations' \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer YOUR_CHUTES_TOKEN' \
  -d '{"prompt":"A cinematic mountain landscape","size":"1024x1024","n":1,"response_format":"b64_json"}'
```

## Production Notes

- Put proxy behind HTTPS reverse proxy (Nginx/Caddy/Cloudflare).
- Restrict inbound access (IP allowlist or private network) if possible.
- Monitor logs for upstream timeout/error rates.
- Use `X-Request-ID` from responses to correlate client errors with server logs.
- Container image includes Docker `HEALTHCHECK` probing `/healthz`.

## Limitations

- Supports only `n = 1`.
- Returns JPEG content from upstream as either `b64_json` or data URL (via `response_format`).
