from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.models import User

from app.core.security import get_current_user

from app.schemas.auth import (
    RegisterRequest,
    RegisterResponse,
    TokenResponse,
    UserResponse,
)

from app.services.auth_service import (
    register_user,
    login_user,
    get_user_profile,
)


# ==========================================================
# Authentication Router
# ==========================================================

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# ==========================================================
# Register
# ==========================================================

@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=201
)
def register(
    request: RegisterRequest,
    db: Session = Depends(get_db)
):
    """
    Register a new user.
    """

    return register_user(
        request=request,
        db=db
    )


# ==========================================================
# Login (OAuth2 Compatible)
# ==========================================================

@router.post(
    "/login",
    response_model=TokenResponse
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    Login user using OAuth2 Password Flow.

    Swagger Authorize dialog sends:

        username=<email>
        password=<password>

    We pass it directly to the service layer so that
    we can handle both username and email logins.
    """

    return login_user(
        username_or_email=form_data.username,
        password=form_data.password,
        db=db
    )


# ==========================================================
# Current User
# ==========================================================

@router.get(
    "/me",
    response_model=UserResponse
)
def get_me(
    current_user: User = Depends(get_current_user)
):
    """
    Return authenticated user's profile.
    """

    return get_user_profile(current_user)