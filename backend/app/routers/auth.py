from datetime import datetime, timezone

import jwt
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.dependencies import get_current_user, get_current_user_optional
from app.core.rate_limit import rate_limit_auth
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    hash_token,
    verify_password,
)
from app.models.refresh_token import RefreshToken
from app.models.user import User
from app.models.user_preference import UserPreference
from app.schemas.user import (
    ChangePasswordRequest,
    DeactivateAccountRequest,
    LogoutRequest,
    MessageResponse,
    RefreshTokenRequest,
    TokenResponse,
    UserCreate,
    UserLogin,
    UserPreferenceResponse,
    UserPreferenceUpdate,
    UserResponse,
    UserUpdate,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _issue_token_pair(user: User, db: Session) -> dict:
    access_token = create_access_token(user.id, role=user.role)
    refresh_raw, jti, expires_at = create_refresh_token(user.id)

    db.add(
        RefreshToken(
            user_id=user.id,
            token_hash=hash_token(refresh_raw),
            jti=jti,
            expires_at=expires_at,
        )
    )
    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": refresh_raw,
        "token_type": "bearer",
        "expires_in": settings.access_token_expire_minutes * 60,
        "user": user,
    }


def _revoke_all_user_tokens(user_id: int, db: Session) -> None:
    db.query(RefreshToken).filter(
        RefreshToken.user_id == user_id,
        RefreshToken.is_revoked.is_(False),
    ).update({"is_revoked": True}, synchronize_session=False)


def _ensure_preferences(user: User, db: Session) -> UserPreference:
    prefs = (
        db.query(UserPreference)
        .filter(UserPreference.user_id == user.id)
        .first()
    )
    if prefs is None:
        prefs = UserPreference(user_id=user.id)
        db.add(prefs)
        db.commit()
        db.refresh(prefs)
    return prefs


def _authenticate(email: str, password: str, db: Session) -> User:
    normalized = email.strip().lower()
    user = db.query(User).filter(User.email == normalized).first()

    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive",
        )
    return user


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit_auth)],
)
def register_user(user_data: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered",
        )

    new_user = User(
        name=user_data.name,
        email=user_data.email,
        hashed_password=hash_password(user_data.password),
        role="user",
    )
    db.add(new_user)
    db.flush()

    db.add(UserPreference(user_id=new_user.id))
    db.commit()
    db.refresh(new_user)
    return new_user


@router.post(
    "/login",
    response_model=TokenResponse,
    dependencies=[Depends(rate_limit_auth)],
)
def login_user(user_data: UserLogin, db: Session = Depends(get_db)):
    user = _authenticate(user_data.email, user_data.password, db)
    return _issue_token_pair(user, db)


@router.post(
    "/token",
    response_model=TokenResponse,
    dependencies=[Depends(rate_limit_auth)],
    include_in_schema=False,
)
def login_oauth2_form(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = _authenticate(form_data.username, form_data.password, db)
    return _issue_token_pair(user, db)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    dependencies=[Depends(rate_limit_auth)],
)
def refresh_access_token(
    payload_data: RefreshTokenRequest,
    db: Session = Depends(get_db),
):
    invalid_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired refresh token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_token(payload_data.refresh_token, expected_type="refresh")
        user_id = int(payload["sub"])
        jti = payload["jti"]
    except (jwt.InvalidTokenError, KeyError, ValueError, TypeError):
        raise invalid_exc

    digest = hash_token(payload_data.refresh_token)
    stored = (
        db.query(RefreshToken)
        .filter(RefreshToken.token_hash == digest, RefreshToken.jti == jti)
        .first()
    )
    if stored is None:
        raise invalid_exc

    # Reuse detection: if an already-revoked token is replayed, revoke all sessions
    if stored.is_revoked:
        _revoke_all_user_tokens(stored.user_id, db)
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has been revoked",
            headers={"WWW-Authenticate": "Bearer"},
        )

    expires_at = stored.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at <= datetime.now(timezone.utc):
        stored.is_revoked = True
        db.commit()
        raise invalid_exc

    user = db.query(User).filter(User.id == user_id).first()
    if user is None or not user.is_active:
        raise invalid_exc

    # Rotate: revoke old token and issue new pair
    stored.is_revoked = True
    return _issue_token_pair(user, db)


@router.post("/logout", response_model=MessageResponse)
def logout_user(
    payload: LogoutRequest | None = None,
    current_user: User | None = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    data = payload or LogoutRequest()
    if data.all_devices and current_user is not None:
        _revoke_all_user_tokens(current_user.id, db)
        db.commit()
        return {"message": "Logged out from all devices"}

    if data.refresh_token:
        digest = hash_token(data.refresh_token)
        stored = db.query(RefreshToken).filter(RefreshToken.token_hash == digest).first()
        if stored:
            stored.is_revoked = True
            db.commit()

    return {"message": "Logged out successfully"}


@router.get("/me", response_model=UserResponse)
def get_my_profile(current_user: User = Depends(get_current_user)):
    return current_user


@router.put("/me", response_model=UserResponse)
def update_my_profile(
    updates: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    update_dict = updates.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        setattr(current_user, field, value)
    db.commit()
    db.refresh(current_user)
    return current_user


@router.post("/change-password", response_model=MessageResponse)
def change_password(
    data: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(data.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect",
        )
    if data.current_password == data.new_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be different from current password",
        )

    current_user.hashed_password = hash_password(data.new_password)
    _revoke_all_user_tokens(current_user.id, db)
    db.commit()
    return {"message": "Password updated successfully. Please log in again."}


@router.get("/preferences", response_model=UserPreferenceResponse)
def get_my_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _ensure_preferences(current_user, db)


@router.put("/preferences", response_model=UserPreferenceResponse)
def update_my_preferences(
    updates: UserPreferenceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    prefs = _ensure_preferences(current_user, db)
    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(prefs, field, value)
    db.commit()
    db.refresh(prefs)
    return prefs


@router.delete("/me", response_model=MessageResponse)
def deactivate_my_account(
    data: DeactivateAccountRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(data.password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password is incorrect",
        )
    current_user.is_active = False
    _revoke_all_user_tokens(current_user.id, db)
    db.commit()
    return {"message": "Account deactivated successfully"}
