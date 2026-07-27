"""
Auth routes exposed to the frontend.

POST /api/auth/register  — create account
POST /api/auth/login     — authenticate, receive JWT
GET  /api/auth/me        — return current user info (requires JWT)
"""

from fastapi import APIRouter, Depends, Request

from apiservice.security import require_auth

router = APIRouter(prefix="/api/auth")


@router.post("/register", status_code=201)
async def register(request: Request) -> dict:
    body = await request.json()
    auth = request.app.state.auth
    return await auth.register(
        username=body.get("username", ""),
        password=body.get("password", ""),
    )


@router.post("/login")
async def login(request: Request) -> dict:
    body = await request.json()
    auth = request.app.state.auth
    return await auth.login(
        username=body.get("username", ""),
        password=body.get("password", ""),
    )


@router.get("/me")
async def me(request: Request, user_id: int = Depends(require_auth)) -> dict:
    db = request.app.state.db
    return await db.get_user(user_id)
