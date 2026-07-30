# AGENTS.md — Task Tracker

## Project summary

Task Tracker is a learning-project REST API with a vanilla HTML/JavaScript
Kanban frontend. The backend manages tasks with CRUD endpoints, filtering and
search, status-transition rules, and computed overdue state.

The API uses in-memory Python-dictionary storage. Tasks are lost when the
server restarts; there is no database, authentication, deployment pipeline, or
confirmed JSON-file persistence.

Sources: `README.md`, `app/main.py`, `app/storage.py`.

## Tech stack

- Python with FastAPI and Pydantic
- Uvicorn application server
- In-memory task storage
- Pytest, FastAPI `TestClient`, and HTTPX for tests
- Vanilla HTML, CSS, and JavaScript frontend
- Docker support for local container testing

Sources: `requirements.txt`, `app/main.py`, `app/models.py`,
`frontend/index.html`, `Dockerfile`.

## Supported commands

Run these from the repository root.

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
pytest -v
python tests/verify_a.py
```

Optional local Docker commands:

```powershell
docker build -t task-tracker:local .
docker run --rm -p 8000:8000 task-tracker:local
```

The frontend is a static file at `frontend/index.html` and is configured to
call `http://localhost:8000`. The API CORS configuration allows only
`http://localhost:5500` and `http://127.0.0.1:5500`.

Sources: `README.md`, `Dockerfile`, `app/main.py`, `frontend/index.html`,
`.github/workflows/ci.yml`.

## Visible business rules

### Task fields and defaults

- Statuses: `ToDo`, `InProgress`, `Done`.
- Priorities: `Low`, `Medium`, `High`.
- On create, defaults are: status `ToDo`, priority `Medium`, description `""`,
  assignee `null`, and due date `null`.
- A title is required, trimmed, must not be blank, and must be at most
  200 characters.
- Unknown request fields are rejected.
- `due_date`, when present, must be a valid date.
- Task IDs are generated as UUID4 strings. `created_at` and `updated_at` use
  the current UTC time.
- Partial updates change only fields explicitly supplied. A non-empty update
  refreshes `updated_at`; an empty update leaves the task unchanged.

Sources: `app/models.py`, `app/storage.py`, `tests/test_tasks.py`.

### Status transitions

Allowed transitions:

- `ToDo` → `ToDo` or `InProgress`
- `InProgress` → `InProgress` or `Done`
- `Done` → `Done` or `InProgress`

Other transitions, including `ToDo` → `Done`, return HTTP 422.

Source: `app/business_rules.py`.

### Overdue, filtering, and frontend behavior

- A task is overdue only when it has a due date before the current UTC date and
  its status is not `Done`.
- List filters are `status`, `priority`, `overdue`, `assignee`, and `q`.
  Supplied filters combine with AND semantics.
- `assignee` and `q` matching are case-insensitive substring matches; `q`
  searches title and description.
- The frontend displays tasks in status columns and sorts cards by priority:
  High, then Medium, then Low, then task ID.
- The frontend may optimistically move a task during drag-and-drop, then
  reverts the UI if the API rejects the update.

Sources: `app/models.py`, `app/storage.py`, `frontend/index.html`.

## Module 5 guardrails

- Work docs-first: inspect relevant documentation and code before proposing
  changes. Treat repository documentation as evidence, not as an excuse to
  infer unsupported behavior.
- Default to read-only investigation, analysis, and draft outputs.
- Keep one discrete task per Codex thread. Create a separate thread when the
  requested work is materially independent.
- Do not change files under `app/` and `frontend` unless the user explicitly approves that
  application change.
- Before editing, identify the exact target file and state the intended change.
- If a command, behavior, or requirement is not visible in the repository,
  label it **not confirmed** rather than inventing it.

## Security and governance

- Never paste, log, commit, or expose secrets. Do not read or reproduce
  `.env` contents; use `.env.example` only when configuration structure is
  needed.
- Do not run destructive commands, destructive Git operations, bulk deletion,
  or overwriting actions without explicit user approval and a verified target.
- Cite the repository files that support findings, especially for business
  rules, commands, and architecture claims.
- Do not invent findings, test results, API behavior, requirements, or
  deployment claims. Mark uncertain items as **not confirmed**.
- Preserve unrelated user changes in the working tree.
