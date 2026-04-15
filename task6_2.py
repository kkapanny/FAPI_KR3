from typing import Dict
import secrets
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from passlib.context import CryptContext
from pydantic import BaseModel


app = FastAPI(title="KR3 Task 6.2")
security = HTTPBasic()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class UserBase(BaseModel):
    username: str

class User(UserBase):
    password: str

class UserInDB(UserBase):
    hashed_password: str

users_db: Dict[str, UserInDB] = {}

def auth_user(credentials: HTTPBasicCredentials = Depends(security)) -> UserInDB:
    username = credentials.username
    password = credentials.password

    user_in_db = None
    for db_username, db_user in users_db.items():
        if secrets.compare_digest(db_username, username):
            user_in_db = db_user
            break

    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid credentials",
        headers={"WWW-Authenticate": "Basic"},
    )

    if not user_in_db:
        raise unauthorized
    if not pwd_context.verify(password, user_in_db.hashed_password):
        raise unauthorized
    return user_in_db


@app.post("/register", status_code=status.HTTP_201_CREATED)
def register(user: User):
    if user.username in users_db:
        raise HTTPException(status_code=409, detail="User already exists")

    users_db[user.username] = UserInDB(
        username=user.username,
        hashed_password=pwd_context.hash(user.password),
    )
    return {"message": "User registered successfully"}


@app.get("/login")
def login(current_user: UserInDB = Depends(auth_user)):
    return {"message": f"Welcome, {current_user.username}!"}