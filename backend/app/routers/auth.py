"""Authentication endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..auth import create_access_token, get_current_user, hash_password, verify_password
from ..database import get_db
from ..config import settings
from ..models import User, UserRole
from ..password_policy import password_bytes, PASSWORD_LIMIT_MESSAGE
from ..schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserOut

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> TokenResponse:
    try:
        password_bytes(payload.password)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=PASSWORD_LIMIT_MESSAGE) from exc
    existing = db.query(User).filter(User.email == payload.email).one_or_none()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already in use")
    user = User(
        email=payload.email,
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
        role=UserRole.student,
        avatar_seed=payload.email.split("@", 1)[0],
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token(user)
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    try:
        password_bytes(payload.password)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=PASSWORD_LIMIT_MESSAGE) from exc
    user = db.query(User).filter(User.email == payload.email).one_or_none()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token(user)
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)) -> UserOut:
    return UserOut.model_validate(user)


@router.get("/demo-accounts")
def demo_accounts():
    """Expose deliberately public fixture credentials only in local demo mode."""
    if not settings.demo_mode:
        raise HTTPException(status_code=404, detail="Demo accounts disabled")

    return {
        "accounts": [
            {"role": "student", "email": "student@atomcamp.dev", "password": "student123", "label": "Student (Saram)"},
            {"role": "instructor", "email": "instructor@atomcamp.dev", "password": "instructor123", "label": "Instructor (Hira)"},
            {"role": "admin", "email": "admin@atomcamp.dev", "password": "admin123", "label": "Admin"},
        ]
    }
