def resolve_token(
    authorization: str | None,
    x_api_key: str | None,
) -> str:
    bearer_token = ""
    if authorization:
        parts = authorization.split(" ", 1)
        if len(parts) == 2 and parts[0].lower() == "bearer":
            bearer_token = parts[1].strip()
    return bearer_token or (x_api_key or "").strip()
