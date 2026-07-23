# Task Tracker API

A minimal learning-project REST API built with **FastAPI**, as defined in
ADR-001: *Use FastAPI with JSON File Storage*. This is a Module 1
skeleton: it provides the project structure, a running FastAPI
application, and a `/health` endpoint. CRUD endpoints, JSON file
persistence, business rules, and the frontend will be added in later
modules.

## Project scope (current skeleton)

This skeleton intentionally includes:

- A FastAPI application instance (`app/main.py`)
- A `GET /health` endpoint
- Configuration via environment variables (`.env`)
- A dependency list ready for future testing (`pytest`, `httpx`)

This skeleton intentionally excludes (for now):

- CRUD endpoints for tasks
- Authentication or user accounts
- Database or JSON file persistence
- Docker or cloud deployment
- The frontend (HTML/CSS/JS)
- Notifications or real-time updates

## Folder structure

```
task-tracker/
├── app/
│   ├── __init__.py
│   └── main.py
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Prerequisites

- Python 3.10 or later
- `pip`

## Setup

1. **Clone or copy this project** into a local folder, e.g. `task-tracker/`.

2. **Create and activate a virtual environment:**

   ```bash
   python -m venv venv
   source venv/bin/activate      # macOS / Linux
   venv\Scripts\activate         # Windows
   ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

   > The versions in `requirements.txt` are minimum-compatible pins.
   > After installing, run `pip freeze > requirements.txt` to lock the
   > exact resolved versions in your environment.

4. **Create your local environment file:**

   ```bash
   cp .env.example .env      # macOS / Linux
   copy .env.example .env    # Windows
   ```

## Running the application

Start the development server with Uvicorn:

```bash
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://127.0.0.1:8000`.

## Testing the health endpoint

With the server running, test it with `curl`:

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{
  "status": "ok",
  "timestamp": "2026-07-21T12:34:56.789012+00:00"
}
```

## Interactive API documentation (Swagger)

FastAPI automatically generates interactive API docs. With the server
running, open in your browser:

- Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- ReDoc: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

## Next steps

Future modules will add, on top of this skeleton:

- Pydantic models for tasks and status transitions
- A repository layer for JSON file persistence
- A service layer enforcing business rules (e.g. one-directional status
  transitions: `ToDo` → `InProgress` → `Done`)
- CRUD REST endpoints
- Automated tests with `pytest` and `httpx`
- A separate frontend (HTML/CSS/JS)
