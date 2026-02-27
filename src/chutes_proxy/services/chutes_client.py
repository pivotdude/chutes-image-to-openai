import logging

import httpx
from fastapi import HTTPException

from chutes_proxy.config import Settings


logger = logging.getLogger("proxy")


async def generate_image_bytes(
    client: httpx.AsyncClient,
    settings: Settings,
    *,
    prompt: str,
    width: int,
    height: int,
    request_id: str | None = None,
) -> bytes:
    payload = {
        "prompt": prompt,
        "width": width,
        "height": height,
        "num_inference_steps": settings.default_num_inference_steps,
    }
    headers = {"Authorization": f"Bearer {settings.chutes_key}"} if settings.chutes_key else {}
    timeout = None if settings.request_timeout_seconds == 0 else settings.request_timeout_seconds

    try:
        response = await client.post(
            settings.chutes_url,
            json=payload,
            headers=headers,
            timeout=timeout,
        )
    except httpx.TimeoutException as exc:
        logger.warning("Timeout from Chutes provider request_id=%s", request_id or "-")
        raise HTTPException(status_code=504, detail="Upstream request timed out") from exc
    except httpx.RequestError as exc:
        logger.exception("Failed to call Chutes provider request_id=%s", request_id or "-")
        raise HTTPException(status_code=502, detail="Failed to contact upstream provider") from exc

    if response.status_code != 200:
        logger.warning(
            "Chutes error status=%s request_id=%s body=%s",
            response.status_code,
            request_id or "-",
            response.text[:500],
        )
        raise HTTPException(status_code=502, detail="Upstream provider returned an error")

    return response.content
