
# Command Gateway Backend

This repository contains the backend API for **Command Gateway**, a secure, rule-driven command execution gateway built with FastAPI and SQLAlchemy.

The backend handles user authentication via API keys, rule evaluation (AUTO_ACCEPT and AUTO_REJECT), command execution, user credit accounting, and audit logging.

---

## Features

### Member Capabilities
- Authenticate using API key
- View profile and remaining credits
- Submit commands for validation & execution
- View history of submitted commands

### Admin Capabilities
- Manage users (create, view)
- Configure rules (regex patterns with AUTO_ACCEPT / AUTO_REJECT)
- View audit logs

### Rule Engine
Rules support:
- `AUTO_ACCEPT`: Command is executed and credits are deducted
- `AUTO_REJECT`: Command is rejected; credits are not deducted

---

## Tech Stack

- **Python 3.10+**
- **FastAPI**
- **SQLAlchemy ORM**
- **SQLite (default)**
- **Pydantic**
- **Uvicorn**

---

## Getting Started
### Clone the Repository

git clone https://github.com/dharshini2284/Unbound-Hackathon---Backend.git
cd Unbound-Hackathon---Backend

Create a .env file in the root folder:

STARTING_CREDITS=100
ADMIN_USERNAME=admin
DATABASE_URL=sqlite:///./command_gateway.db

Running the Server

Create and activate virtual environment:

python -m venv venv
source venv/bin/activate      # macOS/Linux
venv\\Scripts\\activate       # Windows

Install dependencies:
pip install -r requirements.txt

Start server:
uvicorn app.main:app --reload

Backend will run at:
http://127.0.0.1:8000

API docs:
http://127.0.0.1:8000/docs
