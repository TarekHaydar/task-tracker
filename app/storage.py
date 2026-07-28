from datetime import datetime, timezone
from typing import Optional
from uuid import uuid4

from app.models import TaskCreate, TaskPriority, TaskResponse, TaskStatus, TaskUpdate

_tasks: dict[str, TaskResponse] = {}


def add_task(payload: TaskCreate) -> TaskResponse:
    """Create and persist a new task from validated input.

    Args:
        payload (TaskCreate): Validated task-creation fields.

    Returns:
        TaskResponse: The stored task, with a new UUID4 `id` and
            `created_at`/`updated_at` both set to the current UTC time.
    """
    now = datetime.now(timezone.utc)
    task = TaskResponse(
        id=str(uuid4()),
        title=payload.title,
        description=payload.description or "",
        status=payload.status,
        priority=payload.priority,
        assignee=payload.assignee,
        due_date=payload.due_date,
        created_at=now,
        updated_at=now,
    )
    _tasks[task.id] = task
    return task


def get_all_tasks(
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None,
    overdue: Optional[bool] = None,
    assignee: Optional[str] = None,
    q: Optional[str] = None,
) -> list[TaskResponse]:
    """Return stored tasks, optionally filtered.

    Filters are applied sequentially and combined with AND semantics;
    a filter left as `None` is skipped.

    Args:
        status (TaskStatus | None): Exact-match filter.
        priority (TaskPriority | None): Exact-match filter.
        overdue (bool | None): Matched against each task's computed
            `is_overdue` property, evaluated at call time.
        assignee (str | None): Case-insensitive substring match; tasks
            with a falsy `assignee` (`None` or empty string) never
            match.
        q (str | None): Case-insensitive substring match against
            `title` or `description` (falsy `description` treated as
            empty string).

    Returns:
        list[TaskResponse]: Matching tasks, in the underlying dict's
            iteration order (insertion order).
    """
    tasks = list(_tasks.values())
    if status is not None:
        tasks = [t for t in tasks if t.status == status]
    if priority is not None:
        tasks = [t for t in tasks if t.priority == priority]
    if overdue is not None:
        tasks = [t for t in tasks if t.is_overdue == overdue]
    if assignee is not None:
        tasks = [t for t in tasks if t.assignee and assignee.lower() in t.assignee.lower()]
    if q is not None:
        needle = q.lower()
        tasks = [
            t for t in tasks
            if needle in t.title.lower() or needle in (t.description or "").lower()
        ]
    return tasks


def get_task_by_id(task_id: str) -> Optional[TaskResponse]:
    """Look up a single task by id.

    Args:
        task_id (str): The task's `id`.

    Returns:
        Optional[TaskResponse]: The task if found, else `None`.
    """
    return _tasks.get(task_id)


def update_task(task_id: str, payload: TaskUpdate) -> Optional[TaskResponse]:
    """Apply a partial update to a stored task.

    Only fields explicitly set on `payload` (per
    `model_dump(exclude_unset=True)`) are applied; fields not included
    in the request are left unchanged. `updated_at` is refreshed to
    the current UTC time whenever at least one field is applied.

    Args:
        task_id (str): The task's `id`.
        payload (TaskUpdate): Fields to update.

    Returns:
        Optional[TaskResponse]: The updated task; the unchanged
            existing task if `payload` had no fields set; or `None`
            if no task with `task_id` exists.
    """
    task = _tasks.get(task_id)
    if task is None:
        return None

    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        return task

    updated = task.model_copy(
        update={**updates, "updated_at": datetime.now(timezone.utc)}
    )
    _tasks[task_id] = updated
    return updated


def delete_task(task_id: str) -> bool:
    """Delete a task by id.

    Args:
        task_id (str): The task's `id`.

    Returns:
        bool: `True` if a task was deleted, `False` if no task with
            `task_id` existed.
    """
    if task_id not in _tasks:
        return False
    del _tasks[task_id]
    return True


def _reset() -> None:
    _tasks.clear()
