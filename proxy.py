import base64
import os

from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
from pydantic import BaseModel
import requests

app = FastAPI()

load_dotenv()

CHUTES_URL = os.getenv("CHUTES_URL", "").strip()
CHUTES_KEY = os.getenv("CHUTES_KEY", "").strip()
DEFAULT_IMAGE_SIZE = os.getenv("DEFAULT_IMAGE_SIZE", "1024x1024")
DEFAULT_NUM_INFERENCE_STEPS = int(os.getenv("DEFAULT_NUM_INFERENCE_STEPS", "20"))
REQUEST_TIMEOUT_SECONDS = int(os.getenv("REQUEST_TIMEOUT_SECONDS", "60"))

class ImageReq(BaseModel):
    prompt: str
    size: str = DEFAULT_IMAGE_SIZE
    n: int = 1

@app.post("/v1/images/generations")
async def gen_images(req: ImageReq):
    print(req)

    if not CHUTES_URL:
        raise HTTPException(status_code=500, detail="CHUTES_URL is not set")

    # Parse size in width/height
    try:
        w, h = map(int, req.size.lower().split("x"))
    except ValueError:
        raise HTTPException(status_code=400, detail="size must be in WIDTHxHEIGHT format")
    
    payload = {
        "prompt": req.prompt,
        "width": w, "height": h,
        "num_inference_steps": DEFAULT_NUM_INFERENCE_STEPS
    }

    headers = {"Authorization": f"Bearer {CHUTES_KEY}"} if CHUTES_KEY else {}
    resp = requests.post(
        CHUTES_URL,
        json=payload,
        headers=headers,
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    if resp.status_code != 200:
        raise HTTPException(status_code=resp.status_code, detail=resp.text)
    
    # Chutes returned JPEG bytes — convert to base64 URL
    img_bytes = resp.content
    b64 = base64.b64encode(img_bytes).decode()
    
    return {
        "created": int(resp.elapsed.total_seconds()),
        "data": [{"url": f"data:image/jpeg;base64,{b64}", "b64_json": b64}]
    }


# uvicorn proxy:app --reload --port 8001
# ngrok http 8001
