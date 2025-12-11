print(">>> MODELS FILE LOADED:", __file__)

from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func

Base = declarative_base()


# ---------------------------------------------------
# USERS
# ---------------------------------------------------
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String(150), unique=True, nullable=False)
    api_key = Column(String(128), unique=True, nullable=False)
    role = Column(String(20), nullable=False, default="member")
    credits = Column(Integer, nullable=False, default=100)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


# ---------------------------------------------------
# RULES (ONLY AUTO_ACCEPT / AUTO_REJECT)
# ---------------------------------------------------
class Rule(Base):
    __tablename__ = "rules"

    id = Column(Integer, primary_key=True)
    pattern = Column(String(1000), nullable=False)
    action = Column(String(50), nullable=False)  # AUTO_ACCEPT, AUTO_REJECT
    description = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


# ---------------------------------------------------
# COMMANDS (NO APPROVAL LOGIC)
# ---------------------------------------------------
class Command(Base):
    __tablename__ = "commands"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    command_text = Column(Text, nullable=False)
    status = Column(String(50), nullable=False)  # EXECUTED or REJECTED
    cost = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User")


# ---------------------------------------------------
# AUDIT LOGS
# ---------------------------------------------------
class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    event = Column(String(100), nullable=False)
    details = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User")
