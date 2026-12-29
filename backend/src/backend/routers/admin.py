import secrets
from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from backend.config import settings
from backend.auth.deps import AdminUser
from backend.auth.security import (
    generate_session_token,
    hash_password,
    hash_session_token,
)
from backend.db import get_db
from backend.mail import send_email
from backend.models.password_reset import PasswordResetToken
from backend.models.session import UserSession
from backend.models.user import User
from backend.schemas.user import UserResponse

router = APIRouter(prefix="/admin", tags=["admin"])


# kill a user session
@router.delete("/users/{user_id}/sessions", status_code=204)
def log_out_user(
    user_id: int, admin: AdminUser, db: Annotated[Session, Depends(get_db)]
) -> None:
    db.execute(delete(UserSession).where(UserSession.user_id == user_id))
    db.commit()


# kinda fuzzy search for a user by email
@router.get("/users", response_model=list[UserResponse])
def search_users(
    email: str, admin: AdminUser, db: Annotated[Session, Depends(get_db)]
) -> list[User]:
    return list(
        db.scalars(
            select(User)
            .where(User.email.ilike(f"%{email}%"))
            .order_by(User.email)
            .limit(50)
        ).all()
    )


@router.post("/users/{user_id}/reset-password", status_code=204)
def reset_user_password(
    user_id: int, admin: AdminUser, db: Annotated[Session, Depends(get_db)]
) -> None:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    user.password_hash = hash_password(secrets.token_urlsafe(32))
    db.execute(delete(UserSession).where(UserSession.user_id == user.id))
    db.execute(delete(PasswordResetToken).where(PasswordResetToken.user_id == user.id))

    token = generate_session_token()
    db.add(
        PasswordResetToken(
            user_id=user.id,
            token_hash=hash_session_token(token),
            expires_at=datetime.now(timezone.utc)
            + timedelta(minutes=settings.password_reset_expire_minutes),
        )
    )
    db.commit()

    send_email(
        to=user.email,
        subject="Reset your password",
        body=(
            "Your password has been reset.\n\n"
            f"To set a new one, go here: {settings.frontend_url}/reset-password?token={token}\n\n"
            f"This link expires in {settings.password_reset_expire_minutes} minutes."
        ),
    )
