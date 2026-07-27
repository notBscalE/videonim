"""Service-token authentication middleware."""

from fastapi import Depends, Header, HTTPException, Request, status


async def require_service_token(
    request: Request,
    x_service_token: str | None = Header(default=None),
) -> None:
    """Reject requests that do not carry the correct X-Service-Token header."""
    expected: str = request.app.state.settings.service_token
    if not x_service_token or x_service_token != expected:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid or missing service token",
        )
