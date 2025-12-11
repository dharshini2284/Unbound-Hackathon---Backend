from fastapi import Header, HTTPException, Depends
from .db import SessionLocal
from .models import User


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_user_by_api_key(
    x_api_key: str = Header(None),
    db = Depends(get_db)
):
    if not x_api_key:
        raise HTTPException(status_code=401, detail="Missing API key")

    user = db.query(User).filter(User.api_key == x_api_key).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid API key")

    return user
