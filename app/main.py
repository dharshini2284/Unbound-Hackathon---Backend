from fastapi import FastAPI, Depends, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from . import db, models, schemas, crud, utils
from .deps import get_db, get_user_by_api_key
from typing import List
import uvicorn

app = FastAPI(title="Command Gateway", version="1.0")

# ---------------------------------------------------
# CORS CONFIGURATION
# ---------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],                 # for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],                 # allows x-api-key
)

# ---------------------------------------------------
# INIT DATABASE + SEED
# ---------------------------------------------------
models.Base.metadata.create_all(bind=db.engine)

with db.SessionLocal() as session:
    utils.seed_initial(session)

# ---------------------------------------------------
# USER ENDPOINTS
# ---------------------------------------------------
@app.post("/users", response_model=schemas.UserOut)
def create_user(
    payload: schemas.CreateUser,
    db_s = Depends(get_db),
    current_user: models.User = Depends(get_user_by_api_key)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin privileges required")
    return crud.create_user(db_s, username=payload.username, role=payload.role)


@app.post("/users/create_with_key")
def create_user_with_key(
    payload: schemas.CreateUser,
    db_s = Depends(get_db),
    current_user: models.User = Depends(get_user_by_api_key)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin privileges required")
    
    user = crud.create_user(db_s, username=payload.username, role=payload.role)
    return {
        "id": user.id,
        "username": user.username,
        "role": user.role,
        "credits": user.credits,
        "api_key": user.api_key
    }


@app.get("/me", response_model=schemas.UserOut)
def whoami(current_user: models.User = Depends(get_user_by_api_key)):
    return current_user


# ---------------------------------------------------
# RULES
# ---------------------------------------------------
@app.post("/rules")
def create_rule(
    payload: schemas.CreateRule,
    db_s = Depends(get_db),
    current_user: models.User = Depends(get_user_by_api_key)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin privileges required")

    result = crud.create_rule(
        db_s,
        pattern=payload.pattern,
        action=payload.action,
        description=payload.description
    )
    return result


@app.get("/rules", response_model=List[schemas.RuleOut])
def list_rules(
    db_s = Depends(get_db),
    current_user: models.User = Depends(get_user_by_api_key)
):
    return crud.list_rules(db_s)


# ---------------------------------------------------
# COMMANDS
# ---------------------------------------------------
@app.post("/commands", response_model=schemas.CommandOut)
def submit_command(
    payload: schemas.SubmitCommand,
    db_s = Depends(get_db),
    current_user: models.User = Depends(get_user_by_api_key)
):
    return crud.submit_command(db_s, current_user, payload.command_text)


@app.get("/commands", response_model=List[schemas.CommandOut])
def list_commands(
    db_s = Depends(get_db),
    current_user: models.User = Depends(get_user_by_api_key)
):
    return crud.list_commands(db_s, current_user)


# ---------------------------------------------------
# AUDIT LOGS
# ---------------------------------------------------
@app.get("/audit", response_model=List[schemas.AuditOut])
def get_audit(
    db_s = Depends(get_db),
    current_user: models.User = Depends(get_user_by_api_key)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin privileges required")

    logs = (
        db_s.query(models.AuditLog)
        .order_by(models.AuditLog.id.desc())
        .limit(500)
        .all()
    )
    return logs


# ---------------------------------------------------
# LIST USERS
# ---------------------------------------------------
@app.get("/users", response_model=List[schemas.UserOut])
def list_users(
    db_s = Depends(get_db),
    current_user: models.User = Depends(get_user_by_api_key)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin privileges required")

    return db_s.query(models.User).order_by(models.User.id.asc()).all()


# ---------------------------------------------------
if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
