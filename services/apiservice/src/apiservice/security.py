"""
Local JWT verification for apiservice.

JWT tokens are verified here without a round-trip to the auth service.
The shared JWT_SECRET must match the secret used by the auth service to issue tokens.
"""

import logging

import jwt
from fastapi import Depends, Header, HTTPException, Request, status

logger = logging.getLogger(__name__)


def _decode_token(token: str, settings) -> dict:
    """Decode and validate a JWT, raising HTTPException on failure."""
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
            issuer=settings.jwt_issuer,
            options={"require": ["sub", "exp", "iss"]},
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def require_auth(
    request: Request,
    authorization: str | None = Header(default=None),
) -> int:
    """
    FastAPI dependency — validates the Bearer JWT and returns the user_id (int).

    Usage:
        user_id: int = Depends(require_auth)
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or malformed Authorization header",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = authorization[len("Bearer "):]
    settings = request.app.state.settings
    payload = _decode_token(token, settings)

    try:
        return int(payload["sub"])
    except (KeyError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
        )
