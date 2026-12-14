import secrets
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.security import (
    bearer, current_user, hash_password, token_hash, utcnow, verify_password,
)
from app.database.connection import get_db
from app.models.user import User, UserSession

router = APIRouter(prefix="/api/auth", tags=["Auth"])

SESSION_HOURS = 8
MAX_FAILED = 5
LOCK_MINUTES = 15
# unknown username par bhi utna hi time lage
_DUMMY_HASH = hash_password(secrets.token_hex(16))


class LoginIn(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=200)


class UserOut(BaseModel):
    username: str
    role: str


class LoginOut(UserOut):
    token: str


@router.post("/login", response_model=LoginOut)
def login(body: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == body.username.strip().lower()).with_for_update())
    if user and user.locked_until and user.locked_until > utcnow():
        raise HTTPException(status_code=429, detail="Too many wrong attempts. Try again in a few minutes.")

    ok = verify_password(body.password, user.password_hash if user else _DUMMY_HASH)
    if not (user and ok and user.is_active):
        if user:
            user.failed_logins += 1
            if user.failed_logins >= MAX_FAILED:
                user.locked_until, user.failed_logins = utcnow() + timedelta(minutes=LOCK_MINUTES), 0
            db.commit()
        raise HTTPException(status_code=401, detail="Wrong username or password.")

    user.failed_logins, user.locked_until = 0, None
    token = secrets.token_urlsafe(32)
    db.execute(delete(UserSession).where(UserSession.expires_at <= utcnow()))
    db.add(UserSession(token_hash=token_hash(token), user_id=user.id,
                       expires_at=utcnow() + timedelta(hours=SESSION_HOURS)))
    db.commit()
    return LoginOut(token=token, username=user.username, role=user.role)


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(current_user)):
    return UserOut(username=user.username, role=user.role)


@router.post("/logout")
def logout(cred: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(get_db)):
    if cred:
        db.execute(delete(UserSession).where(UserSession.token_hash == token_hash(cred.credentials)))
        db.commit()
    return {"ok": True}
