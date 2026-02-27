from pydantic import BaseModel, EmailStr, Field, field_validator
from uuid import UUID
from datetime import datetime
import re


class RegisterRequest(BaseModel):
    """Request schema for user registration"""
    name: str = Field(..., min_length=1, max_length=255, description="User's full name")
    email: EmailStr = Field(..., description="User's email address")
    password: str = Field(..., min_length=8, max_length=72, description="User's password")

    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Validate password meets requirements"""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one number')
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "name": "John Doe",
                "email": "user@example.com",
                "password": "SecurePass123"
            }
        }


class RegisterResponse(BaseModel):
    """Response schema for successful registration"""
    message: str = Field(..., description="Success message")
    user_id: UUID = Field(..., description="Created user's ID")

    class Config:
        json_schema_extra = {
            "example": {
                "message": "User registered successfully",
                "user_id": "550e8400-e29b-41d4-a716-446655440000"
            }
        }


class SignInRequest(BaseModel):
    """Request schema for user sign-in"""
    email: EmailStr = Field(..., description="User's email address")
    password: str = Field(..., description="User's password")

    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "password": "SecurePass123"
            }
        }


class SignInResponse(BaseModel):
    """Response schema for successful sign-in"""
    token: str = Field(..., description="JWT access token")
    user_id: UUID = Field(..., description="User's ID")
    name: str = Field(..., description="User's name")
    email: str = Field(..., description="User's email")
    expires_at: datetime = Field(..., description="Token expiration timestamp")

    class Config:
        json_schema_extra = {
            "example": {
                "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "user_id": "550e8400-e29b-41d4-a716-446655440000",
                "name": "John Doe",
                "email": "user@example.com",
                "expires_at": "2026-02-17T12:00:00Z"
            }
        }


class ErrorResponse(BaseModel):
    """Standard error response schema"""
    error: str = Field(..., description="Error message")

    class Config:
        json_schema_extra = {
            "example": {
                "error": "Invalid email or password"
            }
        }
