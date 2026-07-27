"""
Auth endpoints: register and login.

Both endpoints are protected by X-Service-Token (called by apiservice only).
Generic error messages are used to prevent user enumeration.
"""

import logging

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, field_validator

from auth_service.middleware import require_service_token

logger = logging.getLogger(__name__)

router = APIRouter(dependencies=[Depends(require_service_token)])

_MIN_PASSWORD_LEN = 8
_MAX_USERNAME_LEN = 50
_MAX_PASSWORD_LEN = 128


# ── Request / response models ──────────────────────────────────────────────────


class UserCreateRequest(BaseModel):
    username: str
    password: str

    @field_validator("username")
    @classmethod
    def username_valid(cls, v: str) -> str:
        v = v.strip()
        if not v or len(v) > _MAX_USERNAME_LEN:
            raise ValueError(f"username must be 1–{_MAX_USERNAME_LEN} characters")
        return v

    @field_validator("password")
    @classmethod
    def password_valid(cls, v: str) -> str:
        if len(v) < _MIN_PASSWORD_LEN or len(v) > _MAX_PASSWORD_LEN:
            raise ValueError(
                f"password must be {_MIN_PASSWORD_LEN}–{_MAX_PASSWORD_LEN} characters"
            )
        return v


class UserLoginRequest(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    id: int
    username: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ── Endpoints ──────────────────────────────────────────────────────────────────


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(body: UserCreateRequest, request: Request) -> UserResponse:
    """Create a new user account."""
    db = request.app.state.db
    provider = request.app.state.auth_provider

    # Check uniqueness — generic error to avoid enumeration
    existing = await db.get_user_by_username(body.username)
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Registration failed",
        )

    password_hash = provider.hash_password(body.password)
    user = await db.create_user(body.username, password_hash)
    return UserResponse(id=user["id"], username=user["username"])


@router.post("/login", response_model=TokenResponse)
async def login(body: UserLoginRequest, request: Request) -> TokenResponse:
    """Authenticate a user and return a JWT access token."""
    db = request.app.state.db
    provider = request.app.state.auth_provider

    user = await db.get_user_by_username(body.username)
    # Constant-time check to prevent timing attacks (verify even if no user)
    password_hash = user["password_hash"] if user else "$2b$12$invalidhashinvalidhash"
    valid = provider.verify_password(body.password, password_hash)

    if not user or not valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    token = provider.create_token(user_id=user["id"], username=user["username"])
    return TokenResponse(access_token=token)
