"""
Simple JWT authentication with worker/manager roles.
"""

import jwt
import datetime
from functools import wraps
from fastapi import HTTPException, Request

SECRET_KEY = "predictive-maintenance-secret-2024"
ALGORITHM = "HS256"

# In-memory user store
USERS = {
    "worker1": {"password": "worker123", "role": "worker", "name": "John Worker", "assigned_machines": [1, 2, 3, 5, 10]},
    "worker2": {"password": "worker123", "role": "worker", "name": "Sarah Tech", "assigned_machines": [4, 6, 7, 8, 15]},
    "manager1": {"password": "manager123", "role": "manager", "name": "Alex Manager", "assigned_machines": []},
    "admin": {"password": "admin123", "role": "manager", "name": "Admin User", "assigned_machines": []},
}


def create_token(username: str) -> str:
    user = USERS[username]
    payload = {
        "sub": username,
        "role": user["role"],
        "name": user["name"],
        "assigned_machines": user["assigned_machines"],
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=24),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


def get_current_user(request: Request) -> dict:
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing authorization")
    token = auth.split(" ")[1]
    return decode_token(token)


def authenticate(username: str, password: str) -> dict | None:
    user = USERS.get(username)
    if user and user["password"] == password:
        token = create_token(username)
        return {
            "token": token,
            "username": username,
            "role": user["role"],
            "name": user["name"],
            "assigned_machines": user["assigned_machines"],
        }
    return None
