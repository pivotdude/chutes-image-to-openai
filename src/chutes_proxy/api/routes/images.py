import base64
import time
from typing import Annotated

import httpx
from fastapi import APIRouter, Header, HTTPException, Request

from chutes_proxy.config import settings
from chutes_proxy.domain.validation import normalize_prompt_or_400, parse_size_or_400
from chutes_proxy.schemas import ImageReq
from chutes_proxy.security import resolve_token
from chutes_proxy.services.chutes_client import generate_image_bytes


router = APIRouter()


@router.post("/v1/images/generations")
async def gen_images(
    req: ImageReq,
    request: Request,
    authorization: Annotated[str | None, Header()] = None,
    x_api_key: Annotated[str | None, Header()] = None,
):
    if settings.proxy_token:
        incoming_token = resolve_token(authorization, x_api_key)
        if incoming_token != settings.proxy_token:
            raise HTTPException(status_code=403, detail="Forbidden")

    if req.n != 1:
        raise HTTPException(status_code=400, detail="Only n=1 is supported by this backend")

    width, height = parse_size_or_400(req.size, settings.max_image_dimension)
    prompt = normalize_prompt_or_400(
        req.prompt,
        settings.chutes_prompt_max_length,
        settings.auto_trim_prompt,
    )

    client: httpx.AsyncClient = request.app.state.http_client
    request_id = getattr(request.state, "request_id", None)
    img_bytes = await generate_image_bytes(
        client,
        settings,
        prompt=prompt,
        width=width,
        height=height,
        request_id=request_id,
    )
    b64 = base64.b64encode(img_bytes).decode("ascii")

    return {
        "created": int(time.time()),
        "data": [{"url": f"data:image/jpeg;base64,{b64}", "b64_json": b64}],
    }
