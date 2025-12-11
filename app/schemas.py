from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# ---------------------------------------------------
# USER SCHEMAS
# ---------------------------------------------------
class CreateUser(BaseModel):
    username: str = Field(..., min_length=1, max_length=150)
    role: Optional[str] = Field("member", regex="^(admin|member)$")


class UserOut(BaseModel):
    id: int
    username: str
    role: str
    credits: int

    class Config:
        orm_mode = True


# ---------------------------------------------------
# RULE SCHEMAS (NO APPROVAL SYSTEM)
# ---------------------------------------------------
class CreateRule(BaseModel):
    pattern: str
    action: str                     # AUTO_ACCEPT or AUTO_REJECT
    description: Optional[str] = None


class RuleOut(BaseModel):
    id: int
    pattern: str
    action: str
    description: Optional[str]

    class Config:
        orm_mode = True


# ---------------------------------------------------
# COMMAND SCHEMAS (NO APPROVAL FIELDS)
# ---------------------------------------------------
class SubmitCommand(BaseModel):
    command_text: str


class CommandOut(BaseModel):
    id: int
    command_text: str
    status: str
    cost: int

    class Config:
        orm_mode = True


# ---------------------------------------------------
# AUDIT LOG
# ---------------------------------------------------
class AuditOut(BaseModel):
    id: int
    user_id: Optional[int]
    event: str
    details: Optional[str]
    created_at: datetime

    class Config:
        orm_mode = True
