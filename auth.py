from pwdlib import PasswordHash
from sqlalchemy.orm import Session
from models import User
from logging_config import logger

# Create a password hashing utility.
password_hash = PasswordHash.recommended()

def hash_password(password: str) -> str:
    """Convert a plain-text password into a secure hash."""
    return password_hash.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Check whether a password matches its stored hash."""
    return password_hash.verify(plain_password, hashed_password)

def register_user(db: Session, name: str, email: str, password: str):
    """Register a normal user."""

    existing_user = db.query(User).filter(User.email == email).first()

    if existing_user:
        return None

    new_user = User(
        name=name,
        email=email,
        password=hash_password(password),
        role="user",
        is_active=True
    )

    try:
        db.add(new_user)
        db.commit()
        logger.info("User registered successfully: user_id=%s", new_user.id)
        db.refresh(new_user)
        return new_user
    except Exception:
        db.rollback()
        raise


def authenticate_user(db: Session, email: str, password: str):
    """Verify login credentials and return an active user."""

    user = db.query(User).filter(User.email == email).first()

    if user is None:
        logger.warning("Failed login attempt: account not found.")
        return None

    if not verify_password(password, user.password):
        logger.warning("Failed login attempt: invalid credentials.")
        return None

    if not user.is_active:
        logger.warning("Login rejected: inactive account user_id=%s", user.id)
        return None

    logger.info(
    "Successful login: user_id=%s role=%s",
    user.id,
    user.role
)

    return user


from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from database import get_db


def get_current_user(
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Validate the session and retrieve the logged-in user.
    """

    user_id = request.session.get("user_id")
    session_role = request.session.get("role")

    if not user_id or not session_role:
        raise HTTPException(
            status_code=401,
            detail="Authentication required. Please log in."
        )

    user = db.query(User).filter(User.id == user_id).first()

    if user is None or not user.is_active:
        request.session.clear()
        raise HTTPException(
            status_code=401,
            detail="Invalid session or inactive account."
        )

    # Ensure the role stored in the session still matches the database.
    if user.role != session_role:
        request.session.clear()
        raise HTTPException(
            status_code=401,
            detail="Session is no longer valid. Please log in again."
        )

    return user



def get_current_admin(current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        logger.warning(
            "Forbidden admin access attempt: user_id=%s role=%s",
            current_user.id,
            current_user.role
        )
        raise HTTPException(
            status_code=403,
            detail="Administrator access required."
        )

    return current_user


def get_current_normal_user(current_user: User = Depends(get_current_user)):
    if current_user.role != "user":
        logger.warning(
            "Forbidden normal-user access attempt: user_id=%s role=%s",
            current_user.id,
            current_user.role
        )
        raise HTTPException(
            status_code=403,
            detail="Normal user access required."
        )
        logger.warning("Unauthorized request: authentication required.")

    return current_user
