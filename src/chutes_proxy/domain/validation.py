import re

from fastapi import HTTPException


SIZE_PATTERN = re.compile(r"^(\d{1,5})x(\d{1,5})$")


def parse_size_value(size: str, max_dimension: int) -> tuple[int, int]:
    match = SIZE_PATTERN.fullmatch(size.lower().strip())
    if not match:
        raise ValueError("size must be in WIDTHxHEIGHT format")

    width, height = int(match.group(1)), int(match.group(2))

    if width <= 0 or height <= 0:
        raise ValueError("size values must be positive")

    if width > max_dimension or height > max_dimension:
        raise ValueError(f"size exceeds max dimension {max_dimension}")

    return width, height


def parse_size_or_400(size: str, max_dimension: int) -> tuple[int, int]:
    try:
        return parse_size_value(size, max_dimension)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


def normalize_prompt_or_400(prompt: str, max_length: int, auto_trim: bool) -> str:
    if len(prompt) <= max_length:
        return prompt

    if auto_trim:
        return prompt[:max_length]

    raise HTTPException(
        status_code=400,
        detail=f"prompt is too long (max {max_length} chars)",
    )
