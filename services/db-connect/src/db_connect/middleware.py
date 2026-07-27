"""Service-token guard: every inbound request must carry X-Service-Token."""

from fastapi import Header, HTTPException, Request


async def require_service_token(
    request: Request,
    x_service_token: str | None = Header(default=None),
) -> None:
    """
    FastAPI dependency injected on all non-health routes.
    Compares the X-Service-Token header against the expected token from
    app.state.settings.  Returns None on success; raises 403 on failure.
    """
    expected: str = request.app.state.settings.service_token
    if not x_service_token or x_service_token != expected:
        raise HTTPException(status_code=403, detail="Invalid or missing service token")
