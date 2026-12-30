from datetime import datetime, timedelta, timezone

from sqlalchemy import delete
from sqlalchemy.orm import Session

from backend.auth.security import generate_session_token, hash_session_token
from backend.config import settings
from backend.mail import send_email
from backend.models.password_reset import PasswordResetToken
from backend.models.user import User


def create_password_reset_token(db: Session, user: User) -> str:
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
    return token

def send_password_reset_email(to: str, token: str) -> None:
    send_email(
        to=to,
        subject="Reset your password",
        body=(
            "A password reset was requested for your account.\n\n"
            f"Set a new password here: {settings.frontend_url}/reset-password?token={token}\n\n"
            f"This link expires in {settings.password_reset_expire_minutes} minutes. "
            "If you didn't request this, you can ignore this email."
        ),
    )
