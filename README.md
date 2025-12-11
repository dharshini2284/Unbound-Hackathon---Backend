<<<<<<< HEAD
# Command Gateway (Backend) — FastAPI

## Requirements
- Python 3.11+
- pip

## Install
1. Create virtualenv:
   python -m venv venv
   source venv/bin/activate

2. Install deps:
   pip install -r requirements.txt

3. Copy `.env` or edit environment variables.

## Run (local)
uvicorn app.main:app --reload

On first run the server seeds an `admin` user and default rules. The seeded admin API key is printed to stdout (and also stored in DB).

## Endpoints (summary)
- GET /me — returns current user (requires x-api-key)
- POST /users/create_with_key — create user and return API key (admin only)
- POST /rules — create a rule (admin only)
- GET /rules — list rules
- POST /commands — submit a command
- GET /commands — list commands (admin sees all, members see their own)
- GET /audit — admin-only audit logs

## Example (curl)
- View profile:
  curl -H "x-api-key: ADMIN_KEY" http://127.0.0.1:8000/me

- Create user (admin):
  curl -X POST -H "Content-Type: application/json" -H "x-api-key: ADMIN_KEY" -d '{"username":"alice","role":"member"}' http://127.0.0.1:8000/users/create_with_key

- Create rule:
  curl -X POST -H "Content-Type: application/json" -H "x-api-key: ADMIN_KEY" -d '{"pattern":"^(ls|cat)\\b","action":"AUTO_ACCEPT","description":"safe"}' http://127.0.0.1:8000/rules

- Submit command:
  curl -X POST -H "Content-Type: application/json" -H "x-api-key: MEMBER_KEY" -d '{"command_text":"ls -la"}' http://127.0.0.1:8000/commands

## Run tests
pytest -q

## Notes
- This project mocks execution (does not run shell commands).
- The `create_with_key` route is convenient for development; remove or change behavior before production.
- To move to Postgres: change `DATABASE_URL` in `.env` and add `psycopg2-binary` to requirements.
=======
# Unbound-Hackathon---Backend
>>>>>>> e3ae743d7108ebda08809595e6c9bbfec6196748
