# Task Tracker API

A learning-project REST API built with **FastAPI**, developed per ADR-001:
*Use FastAPI with JSON File Storage*. This is the Module 4 build: task CRUD
endpoints, status-transition business rules, filtering/search, and a
vanilla JS/HTML/CSS Kanban frontend are all implemented.

**Despite the ADR title, task storage is currently an in-memory Python
dict (`app/storage.py`), not JSON file persistence.** All tasks are lost
whenever the server restarts.

This is a learning project. It is **not** production-ready: there is no
authentication, no database beyond the in-memory dict, and no deployment
pipeline — see [section 9](#9-project-conventions-and-current-limitations).

## Final Project

Branch reviewed: `final-project`

### What this submission demonstrates

- Existing Task Tracker app still runs inside the intended course scope.
- CI runs the pytest suite on push and/or pull request.
- Docker image builds and runs with `/health` returning 200.
- AI review, security, and ownership evidence is in `docs/`.

### How to run locally

```bash
python -m venv venv
source venv/bin/activate      # macOS / Linux
venv\Scripts\activate         # Windows

pip install -r requirements.txt

cp .env.example .env      # macOS / Linux
copy .env.example .env    # Windows

uvicorn app.main:app --reload --port 8000
```

### How to run tests

```bash
pytest -v
```

### How to run with Docker

```bash
docker build -t task-tracker:local .
docker run --rm -p 8000:8000 task-tracker:local
curl http://localhost:8000/health
```

### Evidence files

- [docs/release-evidence.md](docs/release-evidence.md)
- [docs/final-ai-review.md](docs/final-ai-review.md)
- [docs/ai-playbook.md](docs/ai-playbook.md)

### AI assistance summary

AI helped draft or review: CI setup, Docker, docs, security review, and debugging a broken test.
I verified the work by: running the pytest suite, reviewing diffs line by line, building and running the Docker image, hitting `/health` locally, and a manual read of the Dockerfile and CORS config.
One AI suggestion I rejected or corrected: AI initially rejected a same-status transition (e.g. `ToDo → ToDo`) as invalid; I corrected it after deciding a user should be able to re-save a task without changing its status, and updated `business_rules.py`/tests so same-status transitions are treated as valid no-ops.

## 1. Project overview

The API manages tasks with a `title`, `description`, `status` (`ToDo` /
`InProgress` / `Done`), `priority` (`Low` / `Medium` / `High`), optional
`assignee`, and optional `due_date`. It exposes:

- `GET /health` — liveness check
- `POST /tasks` — create a task
- `GET /tasks` — list tasks, with optional `status`, `priority`, `overdue`,
  `assignee`, `q` (text search) filters, combined as AND
- `GET /tasks/{task_id}` — fetch one task
- `PATCH /tasks/{task_id}` — partially update a task; status changes are
  validated against a fixed set of allowed transitions
- `DELETE /tasks/{task_id}` — delete a task

A Kanban-style frontend (`frontend/index.html`) consumes this API directly
in the browser; see the CORS note in [section 9](#9-project-conventions-and-current-limitations).

## 2. Prerequisites

- Python 3.10 or later. `[VERIFY]` The course may target Python 3.11
  specifically — `.github/workflows/ci.yml` pins `3.11` for CI, but
  `requirements.txt` pins no Python version, and the local
  `venv/pyvenv.cfg` in this repo records `3.13.5`. Confirm the exact
  version your course expects before relying on "3.10 or later."
- `pip`
- Docker (optional, only needed for [section 6](#6-run-with-docker))

## 3. Local setup

Run from the repository root:

```bash
python -m venv venv
source venv/bin/activate      # macOS / Linux
venv\Scripts\activate         # Windows

pip install -r requirements.txt

cp .env.example .env      # macOS / Linux
copy .env.example .env    # Windows
```

> The versions in `requirements.txt` are minimum-compatible pins. After
> installing, run `pip freeze > requirements.txt` to lock the exact
> resolved versions in your environment.

> `[VERIFY]` `python-dotenv` is listed in `requirements.txt`, but no
> module under `app/` currently imports `dotenv`/`load_dotenv` — the
> `.env` file is not actually read by the running app today. Creating it
> is harmless and keeps setup ready if that wiring is added later.

## 4. Run the app locally

```bash
uvicorn app.main:app --reload --port 8000
```

The API is available at `http://127.0.0.1:8000`. Interactive docs:

- Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- ReDoc: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

Quick check:

```bash
curl http://127.0.0.1:8000/health
```

```json
{"status": "ok", "timestamp": "2026-07-28T12:34:56.789012+00:00"}
```

To use the frontend, serve `frontend/index.html` from `http://localhost:5500`
or `http://127.0.0.1:5500` (e.g. VS Code Live Server) — those are the only
origins allowed by CORS (see [section 9](#9-project-conventions-and-current-limitations)).

## 5. Run tests

```bash
pytest -v
```

This runs `tests/test_tasks.py` via FastAPI's `TestClient`; storage is
reset before and after every test (`tests/conftest.py`).

`tests/verify_a.py` is a standalone manual verification script for
`app/models.py` validation, not a pytest file — run it directly:

```bash
python tests/verify_a.py
```

## 6. Run with Docker

The `Dockerfile` is a multi-stage build producing a slim runtime image
that runs as a non-root user, without `--reload`. This is for local
container testing only — it is **not** a deployment or production setup.

```bash
docker build -t task-tracker:local .
docker run --rm -p 8000:8000 task-tracker:local
```

Then check `http://localhost:8000/health`.

`[VERIFY]` The image does not load `.env` automatically (consistent with
`python-dotenv` currently being unused by `app/`). If that changes, pass
`--env-file .env` to `docker run`.

## 7. CI workflow summary

`.github/workflows/ci.yml` runs on every `push` and `pull_request` (no
branch filter). The single `test` job, on `ubuntu-latest`:

1. Checks out the repository.
2. Sets up Python 3.11.
3. Installs dependencies from `requirements.txt`.
4. Runs `pytest -v`.

CI only runs the test suite — it does not build or publish the Docker
image, and it does not deploy anything.

## 8. Project structure

```
task-tracker/
├── app/
│   ├── __init__.py
│   ├── main.py            # FastAPI app instance, CORS config, all routes
│   ├── models.py          # Pydantic schemas/enums (TaskStatus, TaskPriority, TaskCreate, TaskUpdate, TaskResponse)
│   ├── business_rules.py  # Status transition validation (VALID_TRANSITIONS)
│   └── storage.py         # In-memory task storage + GET /tasks filtering logic
├── frontend/
│   └── index.html         # Kanban board UI (drag-and-drop, create/edit modal)
├── tests/
│   ├── conftest.py        # client/created_task fixtures, autouse storage reset
│   ├── test_tasks.py      # pytest suite
│   └── verify_a.py        # standalone manual verification script (run with `python`, not pytest)
├── docs/
│   ├── mini-adr.md        # decision record — see section 10
│   ├── prompt-log.md
│   ├── reflection.md
│   ├── user-stories.md
│   └── verification.md
├── .github/
│   └── workflows/
│       └── ci.yml
├── Dockerfile
├── .dockerignore
├── pytest.ini
├── requirements.txt
├── .env.example
└── README.md
```

## 9. Project conventions and current limitations

- **Storage is in-memory, not persistent.** `app/storage.py` holds tasks
  in a plain `dict`; all data is lost on restart, despite ADR-001's title
  referencing JSON file storage.
- **No authentication or user accounts.**
- **No database.**
- **No deployment pipeline.** The `Dockerfile`/`.dockerignore` support
  local container runs only (see [section 6](#6-run-with-docker)); CI
  ([section 7](#7-ci-workflow-summary)) only runs tests.
- **Status transitions are restricted.** Allowed `(from, to)` pairs
  (`app/business_rules.py`, `VALID_TRANSITIONS`): `ToDo → InProgress`,
  `InProgress → Done`, `Done → InProgress`, and same-status no-ops
  (`ToDo → ToDo`, `InProgress → InProgress`, `Done → Done`). Any other
  transition (e.g. `ToDo → Done`) returns `422`.
- **CORS is locked to the frontend dev server origins**:
  `http://localhost:5500` and `http://127.0.0.1:5500`, methods
  `GET`/`POST`/`PATCH`/`DELETE`, header `Content-Type` only. The
  frontend's `API_BASE_URL` is hardcoded to `http://localhost:8000` —
  frontend and backend origins/ports must match this to work in a browser.
- `[VERIFY]` `python-dotenv` is in `requirements.txt` but unused by any
  `app/` import today.
- `[VERIFY]` Target Python version — see [section 2](#2-prerequisites).

## 10. Related decision record

See [docs/mini-adr.md](docs/mini-adr.md) for the mini-ADR covering the
`is_overdue` computation (backend vs. frontend) and the decision to test
it via `pytest` rather than a frontend JS test framework.
