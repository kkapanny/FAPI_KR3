import secrets
from datetime import UTC, datetime, timedelta

import jwt
from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from passlib.context import CryptContext
from pydantic import BaseModel
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address


SECRET_KEY = "super-secret-key-change-me"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
limiter = Limiter(key_func=get_remote_address)
app = FastAPI(title="KR3 Task 6.5")
app.state.limiter = limiter


@app.exception_handler(RateLimitExceeded)
def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(
        status_code=429,
        content={"detail": "Too many requests"},
    )


class UserCredentials(BaseModel):
    username: str
    password: str


fake_users_db: dict[str, str] = {}


def create_access_token(username: str) -> str:
    payload = {
        "sub": username,
        "exp": datetime.now(UTC) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


@app.post("/register", status_code=status.HTTP_201_CREATED)
@limiter.limit("1/minute")
def register(request: Request, data: UserCredentials):
    for db_username in fake_users_db:
        if secrets.compare_digest(db_username, data.username):
            raise HTTPException(status_code=409, detail="User already exists")

    fake_users_db[data.username] = pwd_context.hash(data.password)
    return {"message": "New user created"}


@app.post("/login")
@limiter.limit("5/minute")
def login(request: Request, data: UserCredentials):
    db_username = None
    stored_hash = None
    for username, password_hash in fake_users_db.items():
        if secrets.compare_digest(username, data.username):
            db_username = username
            stored_hash = password_hash
            break

    if db_username is None:
        raise HTTPException(status_code=404, detail="User not found")

    if not pwd_context.verify(data.password, stored_hash):
        raise HTTPException(status_code=401, detail="Authorization failed")

    token = create_access_token(db_username)
    return {"access_token": token, "token_type": "bearer"}
