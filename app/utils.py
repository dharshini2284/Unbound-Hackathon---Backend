import secrets
import re
from typing import Optional
from sqlalchemy.orm import Session
from . import models
import os
from dotenv import load_dotenv

load_dotenv()

STARTING_CREDITS = int(os.getenv("STARTING_CREDITS", "100"))
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")


# ---------------------------------------------------
# API KEY GENERATION
# ---------------------------------------------------
def generate_api_key() -> str:
    return secrets.token_urlsafe(32)


# ---------------------------------------------------
# REGEX VALIDATOR
# ---------------------------------------------------
def validate_regex(pattern: str) -> bool:
    try:
        re.compile(pattern)
        return True
    except re.error as e:
        raise ValueError(str(e))


# ---------------------------------------------------
# SEED INITIAL DATA (ADMIN + BASIC RULES)
# ---------------------------------------------------
def seed_initial(db: Session):
    # Create admin user if missing
    admin = db.query(models.User).filter(models.User.username == ADMIN_USERNAME).first()
    if not admin:
        key = generate_api_key()
        admin = models.User(
            username=ADMIN_USERNAME,
            api_key=key,
            role="admin",
            credits=STARTING_CREDITS * 10
        )
        db.add(admin)
        db.commit()
        db.refresh(admin)
        print(f"Seeded admin user. username={ADMIN_USERNAME} api_key={key}")

    # Seed rules only if database has none
    existing = db.query(models.Rule).count()
    if existing == 0:
        starter_rules = [
            (r":\(\)\{\s*:\|\:&\s*\};:", "AUTO_REJECT", "fork bomb pattern"),
            (r"mkfs\.", "AUTO_REJECT", "filesystem creation"),
            (r"rm\s+-rf\s+/", "AUTO_REJECT", "dangerous remove root"),
            (r"git\s+(status|log|diff)", "AUTO_ACCEPT", "safe git commands"),
            (r"^(ls|cat|pwd|echo)\b", "AUTO_ACCEPT", "simple read commands"),
        ]

        for pattern, action, desc in starter_rules:
            db.add(models.Rule(pattern=pattern, action=action, description=desc))

        db.commit()
        print("Seeded default rules.")
