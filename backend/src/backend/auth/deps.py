from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import Depends, HTTPException, Request, Response
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from backend.auth.security import hash_session_token, verify_password
from backend.db import get_db
from backend.config import settings
from backend.models.session import UserSession
from backend.models.user import User


def get_current_user(
    request: Request, response: Response, db: Annotated[Session, Depends(get_db)]
) -> User:
    token = request.cookies.get("session_token")
    not_authenticated = HTTPException(status_code=401, detail="Not authenticated")

    if token is None:
        raise not_authenticated

    user_session = db.scalar(
        select(UserSession).where(
            or_(UserSession.token_hash == hash_session_token(token))
        )
    )

    if user_session is None:
        raise not_authenticated

    # clear it
    now = datetime.now(timezone.utc)
    if user_session.expires_at <= now:
        db.delete(user_session)
        db.commit()
        raise not_authenticated

    # refresh
    session_lifetime = timedelta(minutes=settings.session_expire_minutes)
    if user_session.expires_at - now < session_lifetime / 2:
        user_session.expires_at = now + session_lifetime
        db.commit()
        response.set_cookie(
            key="session_token",
            value=token,
            httponly=True,
            samesite="lax",
            max_age=settings.session_expire_minutes * 60,
        )
    user = db.get(User, user_session.user_id)
    if user is None:
        raise not_authenticated
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_admin(user: CurrentUser) -> User:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin permission required")
    return user


AdminUser = Annotated[User, Depends(require_admin)]
