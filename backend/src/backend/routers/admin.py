from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import delete
from sqlalchemy.orm import Session

from backend.auth.deps import AdminUser
from backend.db import get_db
from backend.models.session import UserSession

router = APIRouter(prefix="/admin", tags=["admin"])


#kill a user session
@router.delete("/users/{user_id}/sessions", status_code=204)
def log_out_user(
    user_id: int, admin: AdminUser, db: Annotated[Session, Depends(get_db)]
) -> None:
    db.execute(delete(UserSession).where(UserSession.user_id == user_id))
    db.commit()
