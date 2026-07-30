# Release Evidence

## Baseline

- Branch: `final-project`
- Date: 30/7/2026
- Local app run command: uvicorn app.main:app --reload --port 8000
- /health result: curl http://127.0.0.1:8010/health returns 200 {"status":"ok","timestamp":"2026-07-30T14:41:28.057650+00:00"}
- Frontend check: frontend run on http://localhost:5500, serve the frontend/index.html file, test manually the Kanban board, create, update, edit tasks.
- Test command: `pytest -v`
- Test result: 30 passed, 0 failed 

## CI evidence

- Workflow file: .github/workflows/ci.yml
- Latest run link or note: successful run — https://github.com/TarekHaydar/task-tracker/actions/runs/30532418538 ; failed run — https://github.com/TarekHaydar/task-tracker/actions/runs/30534088225/job/90843040419
- Test command used by CI: `pytest -v`
- Shortcut check: confirmed clean by reading `ci.yml` directly — no `continue-on-error`, no `|| true`, no skip on error.

## Docker evidence

- Build command: docker build -t task-tracker:local .
- Run command: docker run --rm -p 8000:8000 task-tracker:local
- /health check: curl http://127.0.0.1:8010/health returns 200 {"status":"ok","timestamp":"2026-07-30T14:41:28.057650+00:00"}
- Non-root check, if implemented: User app is used before the CMD command. so the container runs as app user not the root.
- No-baked-secrets check: confirmed by reading the `Dockerfile` and `.dockerignore` files. Both files do not expose any secrets.

## Documentation claim-vs-reality log

| Claim checked | Evidence used | Result | Change made, if any |
|---|---|---|---|
| README says `GET /health` returns 200 with `{"status": "ok", ...}` | Ran the app locally and `curl`'d `/health` directly | Matched — `200 {"status":"ok","timestamp":"..."}` | None |
| README says an invalid status transition (e.g. `ToDo → Done`) returns 422 with the allowed transitions listed | Created a task, `PATCH`ed its status from `ToDo` to `Done` | Matched — `422`, detail lists the allowed `(from, to)` pairs | None |
| README/Dockerfile description says the image is a non-root, multi-stage build with no `--reload` | Read `Dockerfile` directly | Matched — `builder`/`runtime` stages, `USER app`, `CMD` has no `--reload` flag | None |
| README says CI only runs the test suite — no build or deploy step | Read `.github/workflows/ci.yml` directly | Matched — one `test` job, 4 steps (checkout, set up Python 3.11, install deps, `pytest -v`), nothing else | None |
| README implies the full test suite passes | Ran `pytest -v` | Matched — 30 passed, 0 failed | None |
