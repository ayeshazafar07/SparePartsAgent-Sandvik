# src/auth.py
from passlib.hash import bcrypt
from src.database import add_user, get_user_by_username

def hash_password(password: str) -> str:
    # bcrypt only supports passwords up to 72 bytes
    password = password[:72]
    return bcrypt.hash(password)

def verify_password(password: str, hashed: str) -> bool:
    password = password[:72]
    return bcrypt.verify(password, hashed)

def create_user(username: str, password: str, full_name: str = "", role: str = "user"):
    hashed = hash_password(password)
    return add_user(username, hashed, full_name, role)

def verify_user(username: str, password: str):
    """
    Returns user dict if credentials are valid, else None
    """
    user = get_user_by_username(username)
    if user and verify_password(password, user["password_hash"]):
        return user
    return None
