import hashlib
import hmac
import secrets
from datetime import datetime, timezone

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.user import User, UserSession

MIN_PASSWORD_LENGTH = 8
_SCRYPT = {"n": 2 ** 14, "r": 8, "p": 1}
bearer = HTTPBearer(auto_error=False)


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, **_SCRYPT)
    return f"scrypt${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    _, salt, digest = stored.split("$")
    found = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), **_SCRYPT)
    return hmac.compare_digest(found.hex(), digest)


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _unauthorized():
    return HTTPException(status_code=401, detail="Please sign in.", headers={"WWW-Authenticate": "Bearer"})


def current_user(cred: HTTPAuthorizationCredentials | None = Depends(bearer),
                 db: Session = Depends(get_db)) -> User:
    if not cred:
        raise _unauthorized()
    user = db.scalar(
        select(User).join(UserSession, UserSession.user_id == User.id)
        .where(UserSession.token_hash == token_hash(cred.credentials),
               UserSession.expires_at > utcnow(), User.is_active.is_(True)))
    if not user:
        raise _unauthorized()
    return user


def require_role(*roles):
    """ADMIN ko har jagah permission hai."""
    def check(user: User = Depends(current_user)) -> User:
        if user.role != "ADMIN" and user.role not in roles:
            raise HTTPException(status_code=403, detail="Your role is not allowed to do this.")
        return user
    return check


planner_only = require_role("PLANNER")
officer_only = require_role("OFFICER")
