import jwt
from datetime import datetime, timedelta, timezone
import uuid
import os
from dotenv import load_dotenv
from pwdlib import PasswordHash
from app.repository.actions import get_user, get_token
from fastapi import Depends, HTTPException

load_dotenv()
SECRET_KEY = os.getenv("JWT_SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY не задан в переменных окружения")
ALGORITHM = "HS256"


def create_acceess_token() -> str:
    payload = {
        "sub": str(uuid.uuid4()),
        "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
        "iat": datetime.now(timezone.utc),
        "type": "access"
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token() -> str:
    payload = {
        "sub": str(uuid.uuid4()),
        "exp": datetime.now(timezone.utc) + timedelta(days=1),
        "iat": datetime.now(timezone.utc),
        "type": "refresh",
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(token) -> dict | None:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        print("Токен протух")
    except jwt.InvalidTokenError:
        print("Токен невалидный")
    return None

def create_hash(password):
    password_hash = PasswordHash.recommended()
    return password_hash.hash(password)

def get_current_user(refresh: str | None = None, login: str | None = None):
    if login:
        user = get_user(login=login)
        return user["id"]
    user = get_token(refresh=refresh)
    return user

def require_role(role: str, refresh: str | None = None, login: str | None = None):
    def role_check(current_user = Depends(get_current_user(refresh, login))):
        if current_user.role != role:
            raise HTTPException(
                status_code=403,
                detail="Недостаточно прав для выполнения операции",
            )
        return current_user
    return role_check