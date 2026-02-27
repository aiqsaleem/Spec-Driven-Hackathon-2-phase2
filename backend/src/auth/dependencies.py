from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from uuid import UUID
from src.auth.jwt import verify_access_token

security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> UUID:
    """
    FastAPI dependency to extract and verify authenticated user from JWT token.

    Args:
        credentials: HTTP Bearer token from Authorization header

    Returns:
        User ID (UUID) from verified token

    Raises:
        HTTPException: 401 if token is missing, invalid, or expired
    """
    print(f"[Auth] Received credentials")
    token = credentials.credentials
    print(f"[Auth] Extracted token: {token[:20]}...")

    payload = verify_access_token(token)
    print(f"[Auth] Payload after verification: {payload}")

    if payload is None:
        print("[Auth] Payload is None, raising 401")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id_str = payload.get("sub")
    print(f"[Auth] User ID from payload: {user_id_str}")
    if not user_id_str:
        print("[Auth] No user ID in payload, raising 401")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        user_id = UUID(user_id_str)
        print(f"[Auth] Successfully parsed user ID: {user_id}")
    except ValueError:
        print("[Auth] Invalid UUID format, raising 401")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user ID in token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user_id
