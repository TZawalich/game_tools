from typing import Annotated

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    HTTPException,
    Response,
    Request,
)
from sqlalchemy import or_, select, delete
from sqlalchemy.orm import Session

from backend.auth.password_reset import (
    create_password_reset_token,
    send_password_reset_email,
)
from backend.auth.security import (
    generate_session_token,
    hash_session_token,
    hash_password,
    set_session_cookie,
    verify_password,
)
from backend.db import get_db
from backend.config import settings
from backend.models.password_reset import PasswordResetToken
from backend.models.user import User
from backend.models.session import UserSession
from backend.schemas.user import (
    ForgotPassword,
    PasswordReset,
    UserLogin,
    UserRegister,
    UserResponse,
)
from backend.auth.deps import CurrentUser
from backend.rate_limit import limiter

from datetime import timedelta, timezone, datetime

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=UserResponse)
@limiter.limit("5/minute")
def login(
    request: Request,
    body: UserLogin,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
) -> User:
    user = db.scalar(
        select(User).where(or_(User.email == body.login, User.username == body.login))
    )
    if user is None or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid login")

    token = generate_session_token()
    user_session = UserSession(
        user_id=user.id,
        token_hash=hash_session_token(token),
        expires_at=datetime.now(timezone.utc)
        + timedelta(minutes=settings.session_expire_minutes),
    )
    # cleanup dead old expired session
    db.execute(
        delete(UserSession).where(UserSession.expires_at < datetime.now(timezone.utc))
    )
    db.add(user_session)
    db.commit()

    set_session_cookie(response, token)

    return user


@router.post("/register", status_code=201, response_model=UserResponse)
@limiter.limit("3/minute")
def register(
    request: Request, body: UserRegister, db: Annotated[Session, Depends(get_db)]
) -> User:
    existing = db.scalar(
        select(User).where(
            or_(User.email == body.email, User.username == body.username)
        )
    )
    if existing is not None:
        raise HTTPException(status_code=409, detail="Email or username already taken")
    user = User(
        email=body.email,
        username=body.username,
        password_hash=hash_password(body.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/logout", status_code=204)
@limiter.limit("5/minute")
def logout(
    response: Response, request: Request, db: Annotated[Session, Depends(get_db)]
) -> None:
    token = request.cookies.get("session_token")
    if token is not None:
        db.execute(
            delete(UserSession).where(
                UserSession.token_hash == hash_session_token(token)
            )
        )
        db.commit()
    response.delete_cookie("session_token")


@router.get("/me", response_model=UserResponse)
def me(user: CurrentUser) -> User:
    return user


# this one is to force reset a password
@router.post("/reset-password", status_code=204)
@limiter.limit("5/minute")
def reset_password(
    request: Request, body: PasswordReset, db: Annotated[Session, Depends(get_db)]
) -> None:
    reset_token = db.scalar(
        select(PasswordResetToken).where(
            PasswordResetToken.token_hash == hash_session_token(body.token)
        )
    )
    if reset_token is None or reset_token.expires_at <= datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Invalid or expired reset link")

    user = db.get(User, reset_token.user_id)
    if user is None:
        raise HTTPException(status_code=400, detail="Invalid or expired reset link")

    user.password_hash = hash_password(body.new_password)
    db.delete(reset_token)
    db.commit()


# this guy is for someone requesting a password reset
@router.post("/forgot-password", status_code=204)
@limiter.limit("3/minute")
def forgot_password(
    request: Request,
    body: ForgotPassword,
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
) -> None:
    user = db.scalar(select(User).where(User.email == body.email))
    if user is None:
        return
    token = create_password_reset_token(db, user)
    db.commit()
    background_tasks.add_task(send_password_reset_email, user.email, token)
