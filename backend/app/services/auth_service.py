from datetime import datetime, timezone
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)

from app.database.models import User

from app.schemas.auth import (
    RegisterRequest,
    RegisterResponse,
    TokenResponse,
    UserResponse,
)


# ==========================================================
# Register User
# ==========================================================

def register_user(
    request: RegisterRequest,
    db: Session
) -> RegisterResponse:
    """
    Register a new user.
    """

    # Check username
    existing_username = (
        db.query(User)
        .filter(User.username == request.username)
        .first()
    )

    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists."
        )

    # Check email
    existing_email = (
        db.query(User)
        .filter(User.email == request.email)
        .first()
    )

    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already exists."
        )

    # Create user
    new_user = User(
        username=request.username,
        email=request.email,
        password_hash=hash_password(request.password),
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return RegisterResponse(
        message="User registered successfully.",
        user=UserResponse.model_validate(new_user)
    )


# ==========================================================
# Login User
# ==========================================================

def login_user(
    username_or_email: str,
    password: str,
    db: Session
) -> TokenResponse:
    """
    Authenticate a user and return a JWT token.
    """

    if "@" in username_or_email:
        user = (
            db.query(User)
            .filter(User.email == username_or_email)
            .first()
        )
    else:
        user = (
            db.query(User)
            .filter(User.raw_user_meta_data["username"].astext == username_or_email)
            .first()
        )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials."
        )

    if not verify_password(
        password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials."
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is disabled."
        )

    # Update last login
    user.last_login = datetime.now(timezone.utc)

    db.commit()
    db.refresh(user)

    # Create JWT
    access_token = create_access_token(
        data={
            "sub": user.email
        }
    )

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user)
    )


# ==========================================================
# Get Current User
# ==========================================================

def get_user_profile(
    current_user: User
) -> UserResponse:
    """
    Return the authenticated user's profile.
    """

    return UserResponse.model_validate(current_user)