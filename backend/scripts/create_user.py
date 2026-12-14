"""User banao ya password reset karo.
Usage: python -m scripts.create_user <username> <ADMIN|PLANNER|OFFICER>
"""
import sys
from getpass import getpass

from sqlalchemy import delete, select

from app.core.security import MIN_PASSWORD_LENGTH, hash_password
from app.database.connection import SessionLocal
from app.models.user import User, UserSession

ROLES = ("ADMIN", "PLANNER", "OFFICER")

if len(sys.argv) != 3 or sys.argv[2].upper() not in ROLES:
    raise SystemExit(__doc__)
username, role = sys.argv[1].strip().lower(), sys.argv[2].upper()
if not 2 <= len(username) <= 50:
    raise SystemExit("Username must be 2 to 50 characters.")

password = getpass("Password: ")
if len(password) < MIN_PASSWORD_LENGTH:
    raise SystemExit(f"Password must be at least {MIN_PASSWORD_LENGTH} characters.")
if password != getpass("Repeat password: "):
    raise SystemExit("Passwords do not match.")

with SessionLocal() as db:
    user = db.scalar(select(User).where(User.username == username))
    if user:
        db.execute(delete(UserSession).where(UserSession.user_id == user.id))
    else:
        user = User(username=username)
        db.add(user)
    user.password_hash, user.role = hash_password(password), role
    user.is_active, user.failed_logins, user.locked_until = True, 0, None
    db.commit()
print(f"User '{username}' saved with role {role}.")
