import logging
from contextlib import asynccontextmanager
from uuid import uuid4

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from chutes_proxy.api.routes.images import router as images_router
from chutes_proxy.config import settings


logger = logging.getLogger("proxy")
logging.basicConfig(level=settings.log_level)


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with httpx.AsyncClient() as client:
        app.state.http_client = client
        yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="Chutes to OpenAI Image Proxy",
        version="1.0.0",
        lifespan=lifespan,
    )

    @app.middleware("http")
    async def request_id_middleware(request: Request, call_next):
        request_id = request.headers.get("x-request-id") or uuid4().hex
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        request_id = getattr(request.state, "request_id", "-")
        logger.warning(
            "Request failed status=%s method=%s path=%s request_id=%s detail=%s",
            exc.status_code,
            request.method,
            request.url.path,
            request_id,
            exc.detail,
        )
        response = JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail, "request_id": request_id},
        )
        response.headers["X-Request-ID"] = request_id
        return response

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        request_id = getattr(request.state, "request_id", "-")
        logger.exception(
            "Unhandled error method=%s path=%s request_id=%s",
            request.method,
            request.url.path,
            request_id,
        )
        detail = "Internal server error"
        response = JSONResponse(
            status_code=500,
            content={"detail": detail, "request_id": request_id},
        )
        response.headers["X-Request-ID"] = request_id
        return response

    @app.get("/healthz")
    async def healthz(request: Request):
        client = getattr(request.app.state, "http_client", None)
        if client is None or client.is_closed:
            return JSONResponse(status_code=503, content={"status": "degraded"})
        return {"status": "ok"}

    app.include_router(images_router)
    return app


app = create_app()
