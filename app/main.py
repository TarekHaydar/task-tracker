"""
Task Tracker API - application entry point.

This module creates the FastAPI application instance and defines
the basic health check endpoint. Per ADR-001, this skeleton does not
yet implement CRUD endpoints, persistence, or business logic — those
will be added in later modules on top of the repository/service
layers described in the architecture decision record.
"""

from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

from app import storage
from app.business_rules import validate_status_transition
from app.models import TaskCreate, TaskPriority, TaskResponse, TaskStatus, TaskUpdate

app = FastAPI(
    title="Task Tracker API",
    description="A minimal learning-project REST API for managing tasks.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500", "http://127.0.0.1:5500"],
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Content-Type"],
)


@app.get("/health", tags=["health"])
def get_health() -> dict:
    """Report basic service liveness.

    Returns:
        dict: JSON payload with:
            - status (str): Always "ok".
            - timestamp (str): Current UTC time in ISO 8601 format.

    Example:
        GET /health -> 200
        {"status": "ok", "timestamp": "2026-07-28T12:00:00+00:00"}
    """
    return {
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.post(
    "/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["tasks"],
)
def create_task(payload: TaskCreate) -> TaskResponse:
    """Create a new task.

    Delegates default-filling, ID/timestamp assignment, and storage to
    `storage.add_task`; this handler adds no logic of its own.

    Args:
        payload (TaskCreate): Task fields from the request body.
            `title` is required; other fields fall back to their
            `TaskCreate` defaults if omitted.

    Returns:
        TaskResponse: The newly created task, including generated
            `id`, `created_at`, `updated_at`, and computed `is_overdue`.

    Raises:
        None directly. FastAPI returns HTTP 422 automatically if
        `payload` fails `TaskCreate` validation (e.g. blank/overlong
        title, unknown field, invalid enum value) before this
        function runs.

    Example:
        POST /tasks
        {"title": "Write docs"} -> 201 TaskResponse
    """
    return storage.add_task(payload)


@app.get("/tasks", response_model=list[TaskResponse], tags=["tasks"])
def list_tasks(
    status: TaskStatus | None = None,
    priority: TaskPriority | None = None,
    overdue: bool | None = None,
    assignee: str | None = None,
    q: str | None = None,
) -> list[TaskResponse]:
    """List tasks, optionally filtered by query parameters.

    All supplied filters are combined with AND semantics (a task must
    match every non-`None` filter to be included). Filtering logic
    lives in `storage.get_all_tasks`.

    Args:
        status (TaskStatus | None): Exact-match filter on task status.
        priority (TaskPriority | None): Exact-match filter on task
            priority.
        overdue (bool | None): Filter on each task's computed
            `is_overdue` value, evaluated at request time.
        assignee (str | None): Case-insensitive substring match
            against `assignee`. Tasks with no assignee never match.
        q (str | None): Case-insensitive substring search across
            `title` and `description`.

    Returns:
        list[TaskResponse]: Matching tasks, in storage order (not
            otherwise sorted).

    Raises:
        None directly. FastAPI returns HTTP 422 automatically if
        `status` or `priority` is supplied but not a valid enum value.

    Example:
        GET /tasks?status=ToDo&priority=High
    """
    return storage.get_all_tasks(
        status=status, priority=priority, overdue=overdue, assignee=assignee, q=q
    )


@app.get("/tasks/{task_id}", response_model=TaskResponse, tags=["tasks"])
def get_task(task_id: str) -> TaskResponse:
    """Retrieve a single task by id.

    Args:
        task_id (str): The task's `id`.

    Returns:
        TaskResponse: The matching task.

    Raises:
        HTTPException: 404 if no task with `task_id` exists.

    Example:
        GET /tasks/{task_id} -> 200 TaskResponse
    """
    task = storage.get_task_by_id(task_id)
    if task is None:
        raise HTTPException(
            status_code=404,
            detail=f"Task with id {task_id} not found",
        )
    return task


@app.patch("/tasks/{task_id}", response_model=TaskResponse, tags=["tasks"])
def update_task(task_id: str, payload: TaskUpdate) -> TaskResponse:
    """Partially update an existing task.

    Only fields explicitly present in the request body are changed;
    fields omitted entirely are left as-is. If `status` is included,
    the transition from the task's current status to the requested
    status is validated via `validate_status_transition` before the
    update is applied.

    [VERIFY]: Sending an optional field explicitly as `null` (e.g.
    `"assignee": null`) clears that field, distinct from omitting it
    (which leaves it unchanged) — this follows from
    `storage.update_task`'s use of Pydantic's `exclude_unset`. Confirm
    this is the intended product behavior before relying on it.

    Args:
        task_id (str): The task's `id`.
        payload (TaskUpdate): Fields to update; all fields optional.

    Returns:
        TaskResponse: The task after applying the update.

    Raises:
        HTTPException: 404 if no task with `task_id` exists.
        HTTPException: 422 if `status` is supplied and the transition
            from the task's existing status is not in
            `business_rules.VALID_TRANSITIONS`.

    Example:
        PATCH /tasks/{task_id}
        {"status": "InProgress"}
    """
    if payload.status is not None:
        existing = storage.get_task_by_id(task_id)
        if existing is None:
            raise HTTPException(
                status_code=404,
                detail=f"Task with id {task_id} not found",
            )
        validate_status_transition(existing.status, payload.status)

    updated_task = storage.update_task(task_id, payload)
    if updated_task is None:
        raise HTTPException(
            status_code=404,
            detail=f"Task with id {task_id} not found",
        )
    return updated_task


@app.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["tasks"],
)
def delete_task(task_id: str) -> None:
    """Delete a task by id.

    Args:
        task_id (str): The task's `id`.

    Returns:
        None: No response body; the route returns HTTP 204 on success.

    Raises:
        HTTPException: 404 if no task with `task_id` exists.

    Example:
        DELETE /tasks/{task_id} -> 204
    """
    deleted = storage.delete_task(task_id)
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail=f"Task with id {task_id} not found",
        )
