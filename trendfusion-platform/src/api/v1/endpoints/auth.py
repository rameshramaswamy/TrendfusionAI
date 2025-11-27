from fastapi import APIRouter, Depends
from typing import Any
from src.core.security import verify_token
from src.core.limiter import limiter
router = APIRouter()

@router.get("/me")
@limiter.limit("5/minute")
def read_users_me(current_user: dict = Depends(verify_token)) -> Any:
    """
    Test endpoint. If you see the response, your JWT is valid.
    """
    return {
        "status": "authenticated",
        "auth0_user_id": current_user.get("sub"),
        "permissions": current_user.get("permissions", [])
    }