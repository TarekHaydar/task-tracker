from datetime import date, datetime, timezone
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, computed_field, field_validator


class TaskStatus(str, Enum):
    TODO = "ToDo"
    IN_PROGRESS = "InProgress"
    DONE = "Done"


class TaskPriority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class TaskCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str
    description: Optional[str] = ""
    status: TaskStatus = TaskStatus.TODO
    priority: TaskPriority = TaskPriority.MEDIUM
    assignee: Optional[str] = None
    due_date: Optional[date] = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str) -> str:
        """Normalize and validate a task title.

        Args:
            v (str): Raw title value.

        Returns:
            str: The title with leading/trailing whitespace stripped.

        Raises:
            ValueError: If the stripped title is empty, or longer than
                200 characters. Pydantic converts this into an HTTP
                422 response.
        """
        stripped = v.strip()
        if not stripped:
            raise ValueError("title must not be blank")
        if len(stripped) > 200:
            raise ValueError("title must be at most 200 characters")
        return stripped


class TaskUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    assignee: Optional[str] = None
    due_date: Optional[date] = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: Optional[str]) -> Optional[str]:
        """Normalize and validate an optional task title update.

        Args:
            v (Optional[str]): Raw title value, or `None` if the
                title is not being updated.

        Returns:
            Optional[str]: `None` if `v` is `None`; otherwise the
                title with leading/trailing whitespace stripped.

        Raises:
            ValueError: If `v` is provided but, once stripped, is
                empty or longer than 200 characters. Pydantic converts
                this into an HTTP 422 response.
        """
        if v is None:
            return v
        stripped = v.strip()
        if not stripped:
            raise ValueError("title must not be blank")
        if len(stripped) > 200:
            raise ValueError("title must be at most 200 characters")
        return stripped


class TaskResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    title: str
    description: str
    status: TaskStatus
    priority: TaskPriority
    assignee: Optional[str]
    due_date: Optional[date] = None
    created_at: datetime
    updated_at: datetime

    @computed_field
    @property
    def is_overdue(self) -> bool:
        """Whether this task is past its due date and not yet done.

        Returns:
            bool: `False` if `due_date` is `None` or `status` is
                `TaskStatus.DONE`; otherwise `True` if `due_date` is
                earlier than the current UTC date.

        [VERIFY]: Comparison uses the current UTC calendar date only
        (no time-of-day, and no timezone adjustment for the caller's
        locale), so results near UTC midnight may not match a user's
        local sense of "today". Confirm this is the intended
        semantics.
        """
        if self.due_date is None or self.status == TaskStatus.DONE:
            return False
        return self.due_date < datetime.now(timezone.utc).date()
