from sqlalchemy.orm import Session
from . import models, utils
from typing import Optional, List
import re
from fastapi import HTTPException

COST_PER_COMMAND = 1  # fixed cost


# ---------------------------------------------------
# USERS
# ---------------------------------------------------
def create_user(db: Session, username: str, role: str = "member") -> models.User:
    existing = db.query(models.User).filter(models.User.username == username).first()
    if existing:
        raise HTTPException(status_code=400, detail="User already exists")

    api_key = utils.generate_api_key()
    user = models.User(
        username=username,
        role=role,
        api_key=api_key,
        credits=int(utils.STARTING_CREDITS)
    )

    db.add(user)
    db.commit()
    db.refresh(user)
    return user


# ---------------------------------------------------
# RULES
# ---------------------------------------------------
def create_rule(db: Session, pattern: str, action: str, description: Optional[str] = None):
    # Validate regex
    try:
        utils.validate_regex(pattern)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid regex pattern: {e}")

    action_up = action.upper()
    if action_up not in ("AUTO_ACCEPT", "AUTO_REJECT"):
        raise HTTPException(status_code=400, detail="Invalid action; only AUTO_ACCEPT and AUTO_REJECT allowed")

    # Conflict detection warnings
    warnings = []
    existing_rules = db.query(models.Rule).order_by(models.Rule.id).all()
    for r in existing_rules:
        try:
            if re.search(r.pattern, pattern) or re.search(pattern, r.pattern):
                warnings.append(
                    f"Potential overlap with rule id={r.id} pattern={r.pattern} action={r.action}"
                )
        except re.error:
            continue

    rule = models.Rule(
        pattern=pattern,
        action=action_up,
        description=description
    )

    db.add(rule)
    db.commit()
    db.refresh(rule)

    if warnings:
        detail = " ; ".join(warnings)
        db.add(
            models.AuditLog(
                user_id=None,
                event="RULE_CONFLICT_WARNING",
                details=f"New rule id={rule.id} warnings: {detail}"
            )
        )
        db.commit()

    return {"rule": rule, "warnings": warnings}


def list_rules(db: Session) -> List[models.Rule]:
    return db.query(models.Rule).order_by(models.Rule.id).all()


def get_first_matching_rule(db: Session, command_text: str) -> Optional[models.Rule]:
    rules = db.query(models.Rule).order_by(models.Rule.id).all()
    for r in rules:
        try:
            if re.search(r.pattern, command_text):
                return r
        except re.error:
            continue
    return None


# ---------------------------------------------------
# AUDIT LOG
# ---------------------------------------------------
def log_event(db: Session, user_id: Optional[int], event: str, details: Optional[str] = None):
    log = models.AuditLog(
        user_id=user_id,
        event=event,
        details=details
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


# ---------------------------------------------------
# COMMANDS (AUTO ACCEPT / AUTO REJECT ONLY)
# ---------------------------------------------------
def submit_command(db: Session, user: models.User, command_text: str) -> models.Command:
    matched = get_first_matching_rule(db, command_text)
    action = matched.action if matched else "AUTO_REJECT"

    # create command record
    cmd = models.Command(
        user_id=user.id,
        command_text=command_text,
        status="PENDING",
        cost=COST_PER_COMMAND
    )
    db.add(cmd)
    db.commit()
    db.refresh(cmd)

    # AUTO_REJECT → DO NOT deduct credits
    if action == "AUTO_REJECT":
        cmd.status = "REJECTED"
        db.add(models.AuditLog(
            user_id=user.id,
            event="COMMAND_REJECTED",
            details=f"Command '{command_text}' matched rule id={matched.id if matched else None}"
        ))
        db.add(cmd)
        db.commit()
        db.refresh(cmd)
        return cmd

    # AUTO_ACCEPT → deduct credits here ONLY
    if action == "AUTO_ACCEPT":
        if user.credits < COST_PER_COMMAND:
            cmd.status = "REJECTED"
            db.add(cmd)
            db.add(models.AuditLog(
                user_id=user.id,
                event="COMMAND_REJECTED",
                details=f"Insufficient credits for '{command_text}'"
            ))
            db.commit()
            db.refresh(cmd)
            raise HTTPException(status_code=402, detail="Insufficient credits")

        # Deduct credits only when ACCEPTED
        user.credits -= COST_PER_COMMAND
        cmd.status = "EXECUTED"
        cmd.cost = COST_PER_COMMAND

        db.add(user)
        db.add(cmd)
        db.add(models.AuditLog(
            user_id=user.id,
            event="COMMAND_EXECUTED",
            details=f"Executed '{command_text}' cost={COST_PER_COMMAND}"
        ))
        db.commit()
        db.refresh(cmd)
        return cmd

    raise HTTPException(status_code=500, detail="Unhandled rule action")



# ---------------------------------------------------
# LIST COMMANDS
# ---------------------------------------------------
def list_commands(db: Session, current_user: models.User) -> List[models.Command]:
    if current_user.role == "admin":
        return db.query(models.Command).order_by(models.Command.id.desc()).limit(500).all()

    return (
        db.query(models.Command)
        .filter(models.Command.user_id == current_user.id)
        .order_by(models.Command.id.desc())
        .limit(200)
        .all()
    )
