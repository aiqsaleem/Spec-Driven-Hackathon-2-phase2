from fastapi import APIRouter, HTTPException, status, Depends
from sqlmodel import Session, select
from src.api.schemas.auth import (
    RegisterRequest,
    RegisterResponse,
    SignInRequest,
    SignInResponse,
    ErrorResponse
)
from src.models.user import User
from src.core.database import get_session
from src.core.security import hash_password, verify_password
from src.auth.jwt import create_access_token
from src.core.config import settings
from datetime import datetime, timedelta

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid input"},
        409: {"model": ErrorResponse, "description": "Email already registered"}
    }
)
def register(
    request: RegisterRequest,
    session: Session = Depends(get_session)
):
    """
    Register a new user account.

    - **name**: User's full name
    - **email**: Valid email address (unique)
    - **password**: Minimum 8 characters with uppercase, lowercase, and number
    """
    # Check if email already exists
    existing_user = session.exec(
        select(User).where(User.email == request.email)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    # Hash password
    password_hash = hash_password(request.password)

    # Create new user
    new_user = User(
        name=request.name,
        email=request.email,
        password_hash=password_hash
    )

    session.add(new_user)
    session.commit()
    session.refresh(new_user)

    return RegisterResponse(
        message="User registered successfully",
        user_id=new_user.id
    )


@router.post(
    "/sign-in",
    response_model=SignInResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Invalid credentials"},
        400: {"model": ErrorResponse, "description": "Missing required fields"}
    }
)
def sign_in(
    request: SignInRequest,
    session: Session = Depends(get_session)
):
    """
    Authenticate user and receive JWT token.

    - **email**: User's email address
    - **password**: User's password
    """
    # Find user by email
    user = session.exec(
        select(User).where(User.email == request.email)
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    # Verify password
    if not verify_password(request.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    # Generate JWT token
    token = create_access_token(user.id, user.email)

    # Calculate expiration time
    expires_at = datetime.utcnow() + timedelta(hours=settings.JWT_EXPIRY_HOURS)

    return SignInResponse(
        token=token,
        user_id=user.id,
        name=user.name,
        email=user.email,
        expires_at=expires_at
    )
