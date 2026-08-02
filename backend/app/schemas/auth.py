from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ==========================================================
# Register Request
# ==========================================================

class RegisterRequest(BaseModel):
    """
    Request body for user registration.
    """

    username: str = Field(
        ...,
        min_length=3,
        max_length=100,
        description="Unique username"
    )

    email: EmailStr

    password: str = Field(
        ...,
        min_length=8,
        max_length=100,
        description="User password"
    )


# ==========================================================
# Login Request
# ==========================================================

class LoginRequest(BaseModel):
    """
    Request body for user login.
    """

    email: EmailStr

    password: str


# ==========================================================
# User Response
# ==========================================================

class UserResponse(BaseModel):
    """
    User information returned by the API.
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID

    username: str | None = None

    email: EmailStr

    is_active: bool

    created_at: datetime

    last_login: datetime | None = None


# ==========================================================
# Token Response
# ==========================================================

class TokenResponse(BaseModel):
    """
    JWT token returned after successful login.
    """

    access_token: str

    token_type: str = "bearer"

    user: UserResponse


# ==========================================================
# Authentication Message
# ==========================================================

class AuthMessage(BaseModel):
    """
    Generic success message.
    """

    message: str


# ==========================================================
# Registration Response
# ==========================================================

class RegisterResponse(BaseModel):
    """
    Response after successful registration.
    """

    message: str

    user: UserResponse