from datetime import UTC, datetime, timedelta

import jwt
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel


SECRET_KEY = "super-secret-key-change-me"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

app = FastAPI(title="KR3 Task 7.1")
bearer = HTTPBearer(auto_error=False)

ROLE_PERMISSIONS = {
    "admin": {"create", "read", "update", "delete"},
    "user": {"read", "update"},
    "guest": {"read"},
}

USERS = {
    "alice_admin": {"password": "adminpass", "role": "admin"},
    "bob_user": {"password": "userpass", "role": "user"},
    "gary_guest": {"password": "guestpass", "role": "guest"},
}


class LoginRequest(BaseModel):
    username: str
    password: str


def make_token(username: str, role: str) -> str:
    payload = {
        "sub": username,
        "role": role,
        "exp": datetime.now(UTC) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> dict:
    if not credentials:
        raise HTTPException(status_code=401, detail="Missing token")
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token") from None

    role = payload.get("role")
    username = payload.get("sub")
    if not username or role not in ROLE_PERMISSIONS:
        raise HTTPException(status_code=401, detail="Invalid token payload")
    return {"username": username, "role": role}


def require_roles(*allowed_roles: str):
    def checker(user: dict = Depends(current_user)):
        if user["role"] not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return user

    return checker


@app.post("/login")
def login(data: LoginRequest):
    user = USERS.get(data.username)
    if not user or user["password"] != data.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = make_token(data.username, user["role"])
    return {"access_token": token, "token_type": "bearer", "role": user["role"]}


@app.get("/protected_resource")
def protected_resource(user: dict = Depends(require_roles("admin", "user"))):
    return {"message": "Access granted", "user": user}


@app.post("/admin/create")
def admin_create(user: dict = Depends(require_roles("admin"))):
    return {"message": "Admin create permission granted", "user": user}


@app.get("/content/read")
def read_content(user: dict = Depends(require_roles("admin", "user", "guest"))):
    return {"message": "Read permission granted", "user": user}


@app.put("/content/update")
def update_content(user: dict = Depends(require_roles("admin", "user"))):
    return {"message": "Update permission granted", "user": user}


@app.delete("/admin/delete")
def delete_content(user: dict = Depends(require_roles("admin"))):
    return {"message": "Delete permission granted", "user": user}
