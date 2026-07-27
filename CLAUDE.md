# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

Task Tracker API — Module 4 of a learning project (per ADR-001: "Use FastAPI with JSON File Storage") built with FastAPI. Despite the ADR title, the current storage layer (`app/storage.py`) is an **in-memory dict**, not JSON file persistence — all data is lost on server restart.

## 1. Tech stack

- **Python** — README.md states "Python 3.10 or later"; `requirements.txt` pins no specific Python version. `[VERIFY]` course target of 3.11 could not be confirmed from the repo; the local `venv/pyvenv.cfg` records 3.13.5, which doesn't match either figure — treat "3.11" as unverified until confirmed.
- **FastAPI** (`requirements.txt`: `fastapi>=0.111.0`)
- **Pydantic v2** (`requirements.txt`: `pydantic>=2.7.0`; confirmed by v2-only APIs in `app/models.py`: `ConfigDict`, `field_validator`, `computed_field`)
- **Uvicorn** (`requirements.txt`: `uvicorn[standard]>=0.30.0`)
- **pytest** (`requirements.txt`: `pytest>=8.2.0`)
- **httpx** (`requirements.txt`: `httpx>=0.27.0`; used indirectly via FastAPI's `TestClient`)
- **python-dotenv** (`requirements.txt`: `python-dotenv>=1.0.1`) — `[VERIFY]` present in requirements but no `load_dotenv`/`dotenv` import found anywhere under `app/`; currently appears unused by the running app.
- **Frontend**: vanilla JavaScript/HTML/CSS — `frontend/index.html`, a single self-contained file with no framework and no build step.

## 2. Run command

```bash
uvicorn app.main:app --reload --port 8000
```

## 3. Test command

```bash
pytest -v
```

## 4. Architecture summary

- **Backend files**
  - `app/main.py` — FastAPI app instance, CORS config, and all routes (`/health`, `/tasks` CRUD). Routes delegate to `business_rules` and `storage`; they don't embed business logic themselves.
  - `app/models.py` — Pydantic schemas/enums: `TaskStatus`, `TaskPriority`, `TaskCreate`, `TaskUpdate`, `TaskResponse` (includes the computed `is_overdue` field). All three task models use `extra="forbid"`.
  - `app/business_rules.py` — **this is where task status transition rules live** (`validate_status_transition`, `VALID_TRANSITIONS`). See section 5.
  - `app/storage.py` — in-memory persistence (`_tasks: dict[str, TaskResponse]`) and filtering logic for `GET /tasks` (`status`, `priority`, `overdue`, `assignee`, `q`, combined as sequential AND). `_reset()` clears storage between tests.
- **Frontend files**
  - `frontend/index.html` — Kanban board UI (drag-and-drop across ToDo/InProgress/Done columns) plus a create/edit modal. Talks to the API via `fetch` against a hardcoded `API_BASE_URL`.
- **Tests**
  - `tests/test_tasks.py` — pytest suite using FastAPI's `TestClient`.
  - `tests/conftest.py` — `client` and `created_task` fixtures, plus an autouse fixture that calls `storage._reset()` before/after every test.
  - `tests/verify_a.py` — a standalone manual verification script for `app/models.py` validation; run with `python tests/verify_a.py`, not pytest.

## 5. Business rules

**Task status values** (`app/models.py`, `TaskStatus` enum): `ToDo`, `InProgress`, `Done`.

**Status transition rules** (`app/business_rules.py`, `VALID_TRANSITIONS`) — the exact set of allowed `(from, to)` pairs as implemented:

| From | To | Allowed? |
|---|---|---|
| ToDo | InProgress | ✅ |
| InProgress | Done | ✅ |
| Done | InProgress | ✅ |
| ToDo | ToDo | ✅ (same-status no-op) |
| InProgress | InProgress | ✅ (same-status no-op) |
| Done | Done | ✅ (same-status no-op) |
| any other pair (e.g. ToDo → Done, Done → ToDo) | ❌ → `HTTPException(422)` |

Same-status transitions (e.g. `ToDo → ToDo`) are explicitly included in `VALID_TRANSITIONS` and return 200 — this is intentional per the code, not a bug.

## 6. UI states and CORS notes

**UI states** (`frontend/index.html`):
- Loading: `.board-status.loading`, shown while `GET /tasks` is in flight ("Loading tasks...").
- Error: `.board-status.error`, shown on fetch/update failure with a message and a "Retry" button.
- Empty column: `.empty-column-placeholder` ("No tasks") per Kanban column when no tasks match.
- Modal validation error: `#modal-error`, shown inline in the create/edit modal on a failed save.
- Drag-and-drop status change is optimistic (UI updates immediately) and reverts (`revertTaskStatus`) if the backend PATCH fails.

**CORS** (`app/main.py`, `CORSMiddleware`):
- `allow_origins`: `http://localhost:5500`, `http://127.0.0.1:5500`
- `allow_methods`: `GET`, `POST`, `PATCH`, `DELETE`
- `allow_headers`: `Content-Type`
- The frontend's `API_BASE_URL` is hardcoded to `http://localhost:8000` — frontend and backend origins/ports must match this CORS config to work in a browser.

## 7. Do-not rules

Do not do any of the following without asking the user first:
- Add authentication or user accounts.
- Add a database (this project intentionally uses in-memory storage — see Project overview).
- Add deployment steps (Docker, cloud hosting, CI/CD, etc.).
- Make major UI changes to `frontend/index.html` (new layout, new framework, new build step). Small fixes consistent with the existing design are fine to propose, but confirm scope first.
