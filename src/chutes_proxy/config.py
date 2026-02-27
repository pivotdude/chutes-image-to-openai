import os
from dataclasses import dataclass

from dotenv import load_dotenv

from chutes_proxy.domain.validation import parse_size_value


load_dotenv()


@dataclass(frozen=True)
class Settings:
    chutes_url: str
    chutes_key: str
    proxy_token: str
    default_image_size: str
    default_num_inference_steps: int
    request_timeout_seconds: int
    chutes_prompt_max_length: int
    auto_trim_prompt: bool
    max_image_dimension: int
    log_level: str


def _parse_bool(value: str) -> bool:
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _parse_int_env(name: str, default: str, *, min_value: int = 1) -> int:
    raw_value = os.getenv(name, default).strip()
    try:
        parsed = int(raw_value)
    except ValueError as exc:
        raise RuntimeError(f"{name} must be an integer") from exc

    if parsed < min_value:
        raise RuntimeError(f"{name} must be >= {min_value}")

    return parsed


def load_settings() -> Settings:
    chutes_url = os.getenv("CHUTES_URL", "").strip()
    if not chutes_url:
        raise RuntimeError("CHUTES_URL is required")

    settings = Settings(
        chutes_url=chutes_url,
        chutes_key=os.getenv("CHUTES_KEY", "").strip(),
        proxy_token=os.getenv("PROXY_TOKEN", "").strip(),
        default_image_size=os.getenv("DEFAULT_IMAGE_SIZE", "1024x1024").strip(),
        default_num_inference_steps=_parse_int_env("DEFAULT_NUM_INFERENCE_STEPS", "20"),
        request_timeout_seconds=_parse_int_env("REQUEST_TIMEOUT_SECONDS", "120", min_value=0),
        chutes_prompt_max_length=_parse_int_env("CHUTES_PROMPT_MAX_LENGTH", "1200"),
        auto_trim_prompt=_parse_bool(os.getenv("AUTO_TRIM_PROMPT", "true")),
        max_image_dimension=_parse_int_env("MAX_IMAGE_DIMENSION", "2048"),
        log_level=os.getenv("LOG_LEVEL", "INFO").strip().upper() or "INFO",
    )

    try:
        parse_size_value(settings.default_image_size, settings.max_image_dimension)
    except ValueError as exc:
        raise RuntimeError(f"DEFAULT_IMAGE_SIZE is invalid: {exc}") from exc

    return settings


settings = load_settings()
