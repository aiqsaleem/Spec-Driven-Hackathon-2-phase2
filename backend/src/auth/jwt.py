import jwt
from datetime import datetime, timedelta
from typing import Dict, Optional
from uuid import UUID
from src.core.config import settings


def create_access_token(user_id: UUID, email: str) -> str:
    """
    Generate a JWT access token for authenticated user.

    Args:
        user_id: User's unique identifier
        email: User's email address

    Returns:
        Encoded JWT token string
    """
    now = datetime.utcnow()
    expires_at = now + timedelta(hours=settings.JWT_EXPIRY_HOURS)

    payload = {
        "sub": str(user_id),  # Subject (user ID)
        "email": email,
        "iat": int(now.timestamp()),  # Issued at
        "exp": int(expires_at.timestamp())  # Expiration
    }

    token = jwt.encode(
        payload,
        settings.BETTER_AUTH_SECRET,
        algorithm=settings.JWT_ALGORITHM
    )

    return token


def verify_access_token(token: str) -> Optional[Dict]:
    """
    Verify and decode a JWT access token.

    Args:
        token: JWT token string to verify

    Returns:
        Decoded token payload if valid, None otherwise
    """
    try:
        print(f"[JWT] Verifying token: {token[:20]}...")
        print(f"[JWT] Using secret: {settings.BETTER_AUTH_SECRET[:10]}...")
        print(f"[JWT] Using algorithm: {settings.JWT_ALGORITHM}")

        payload = jwt.decode(
            token,
            settings.BETTER_AUTH_SECRET,
            algorithms=[settings.JWT_ALGORITHM],
            options={"verify_iat": False},  # Disable iat validation to avoid clock sync issues
            leeway=300  # Allow 5 minutes leeway for exp validation
        )
        print(f"[JWT] Token verified successfully. Payload: {payload}")
        return payload
    except jwt.ExpiredSignatureError as e:
        # Token has expired
        print(f"[JWT] Token expired: {e}")
        return None
    except jwt.InvalidTokenError as e:
        # Token is invalid
        print(f"[JWT] Invalid token: {e}")
        return None
