from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import User

# tokenUrl -> przycisk "Authorize" w Swaggerze (/docs)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def create_token(user: User) -> str:
    payload = {"sub": str(user.id), "role": user.role}
    if not settings.VULNERABLE:
        # POPRAWKA (API2): token ma datę ważności
        payload["exp"] = datetime.now(timezone.utc) + timedelta(minutes=settings.TOKEN_MINUTES)
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")


def decode_token(token: str) -> dict:
    if settings.VULNERABLE:
        # BŁĄD (API2): brak weryfikacji podpisu, algorytmu i daty ważności
        return jwt.decode(token, options={"verify_signature": False})
    # POPRAWKA (API2): sprawdzamy podpis, wymuszamy HS256, wymagamy exp i sub
    return jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=["HS256"],
        options={"require": ["exp", "sub"]},
    )


def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> User:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_token(token)
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise unauthorized
    user = db.get(User, user_id)
    if user is None:
        raise unauthorized
    return user


def require_role(role: str):
    def checker(user: User = Depends(get_current_user)) -> User:
        # BŁĄD (API5) w trybie podatnym: wystarczy być zalogowanym
        if not settings.VULNERABLE and user.role != role:  # POPRAWKA (API5)
            raise HTTPException(status_code=403, detail="Forbidden")
        return user

    return checker
