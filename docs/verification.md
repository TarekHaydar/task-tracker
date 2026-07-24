# Verification: Due Date + Overdue Fields

## Baseline check

Before this feature, the codebase had no concept of a due date anywhere:

- Create Task, Update Task, and Task Response objects do not have `due_date` or `is_overdue` field. Sending the `due_date` field could cause rejected request with 422.
- `storage.get_all_tasks` only filtered by `status` and `priority`; there was no `overdue` filter, and `GET /tasks` had no `overdue` query parameter.
- The frontend modal (`frontend/index.html`) had no date input, and task cards showed no due-date or overdue indicator.

## Backend test results

6 new tests have been added, all of them are passed:

```
test_create_task_valid_due_date_returns_201 PASSED
test_create_task_invalid_due_date_format_returns_422 PASSED
test_overdue_task_returns_is_overdue_true PASSED
test_done_task_with_past_due_date_is_not_overdue PASSED
test_update_task_due_date_returns_updated_value PASSED
test_list_tasks_filter_by_overdue_returns_only_matches PASSED
```

## Manual browser checks

I have tested the following scenarios manually from the browser:

- Create a task with a past due date => "Overdue" pill appears on the card
- Mark that overdue task "Done" => the "Overdue" pill disappears, even though the due date is unchanged
- Toggle "Overdue only" in the filter bar and Apply => only overdue tasks are shown
- Edit an existing task's due date via the modal => the card updates to reflect the new due date

All four scenarios behaved as expected.

## Behavior contract before/after

| | Before | After |
|---|---|---|
| `POST /tasks` body | `due_date` was rejected with 422 | `due_date` accepted as an optional `YYYY-MM-DD` date; malformed values rejected with 422; past dates accepted |
| `PATCH /tasks/{id}` body | Same — `due_date` unknown field, 422 | `due_date` can be updated independently of other fields |
| `TaskResponse` shape | `id, title, description, status, priority, assignee, created_at, updated_at` | Adds `due_date` (nullable) and computed `is_overdue` (`true` only when `due_date` is in the past **and** `status != Done`) |
| `GET /tasks` query params | `status`, `priority` only | Adds `overdue: bool` — combinable with `status`/`priority` via the same sequential-AND filtering already used in `storage.get_all_tasks` |

## Break test evidence


### 1. `test_done_task_with_past_due_date_is_not_overdue`

Broke it by removing the `status == TaskStatus.DONE` exemption from `is_overdue` in `app/models.py`:

```python
# broken version
def is_overdue(self) -> bool:
    if self.due_date is None:
        return False
    return self.due_date < datetime.now(timezone.utc).date()
```

Result — test fails as expected:

```
tests/test_tasks.py::test_done_task_with_past_due_date_is_not_overdue FAILED
    assert response.json()["is_overdue"] is False
    assert True is False
```

Reverted to the correct version. Test passes again.

### 2. `test_create_task_invalid_due_date_format_returns_422`

Broke it by changing `TaskCreate.due_date` from `Optional[date]` to `Optional[str]` in `app/models.py` (removing request-time date validation):

```python
# broken version
due_date: Optional[str] = None
```

Result — test fails as expected.

```
tests/test_tasks.py::test_create_task_invalid_due_date_format_returns_422 FAILED
E   pydantic_core._pydantic_core.ValidationError: 1 validation error for TaskResponse
E   due_date
E     Input should be a valid date or datetime, invalid character in year [type=date_from_datetime_parsing, input_value='13/45/2026', input_type=str]
```

Reverted to the correct version. Test passes again.

# Verification: Advanced Search + Combined Filters

## Baseline check

Before this feature, `GET /tasks` supported only three independent filters:

- `status` and `priority` — exact-match against the enum.
- `overdue` (added in the due-dates feature) — exact-match boolean.
- There was no text-search parameter and no `assignee` filter.
- The frontend had only the standalone "Show overdue only" checkbox added in the due-dates feature

## Backend test results

6 new tests have been added, all of them are passed:

```
test_list_tasks_search_matches_title
test_list_tasks_search_matches_description
test_list_tasks_search_no_match_returns_200_and_empty_list
test_list_tasks_combine_status_and_priority_filters
test_list_tasks_filter_by_assignee_substring_case_insensitive
test_list_tasks_invalid_status_filter_returns_422
```

## Manual browser checks

I have tested the following scenarios manually from the browser:

- Search by a keyword present in a task's title => only matching task(s) shown
- Search by a keyword present only in a task's description => only matching task(s) shown
- Filter by assignee (partial, mixed-case input) => matched case-insensitively
- Combine multiple filters (e.g. status + priority) at once => only tasks satisfying all active filters shown
- Clear all filters and Apply => all task(s) shown
- Search/filter with no matches => board shows all three columns with their normal "No tasks" empty state

All scenarios behaved as expected.

## Behavior contract before/after

| | Before | After |
|---|---|---|
| `GET /tasks` query params | `status`, `priority`, `overdue` only | Adds `q` (case-insensitive substring match on `title` OR `description`) and `assignee` (case-insensitive substring match) |
| Filter combination | `status`/`priority`/`overdue` already combined via sequential AND | `q` and `assignee` join the same sequential-AND chain in `storage.get_all_tasks` — any subset of the five filters can be combined |
| Invalid `status`/`priority` value | 422 (existing enum validation) | Unchanged — still 422; now verified by an explicit test against the list endpoint (`test_list_tasks_invalid_status_filter_returns_422`), which didn't exist before |
| `assignee`/`q` given an unmatchable value | N/A (didn't exist) | 200 with `[]` — no validation error, since free text has no "invalid" form |


## Break test evidence

### 1. `test_list_tasks_search_matches_description`

Broke it by narrowing the `q` filter in `app/storage.py` to only check `title`, dropping the `description` check:

```python
# broken version
if q is not None:
    needle = q.lower()
    tasks = [t for t in tasks if needle in t.title.lower()]
```

Result — test fails as expected:

```
tests/test_tasks.py::test_list_tasks_search_matches_description FAILED
    assert len(tasks) == 1
E   assert 0 == 1
E    +  where 0 = len([])
```

Reverted to matching `title` OR `description`; test passes as expected.

### 2. `test_list_tasks_filter_by_assignee_substring_case_insensitive`

Broke it by changing the `assignee` filter from a case-insensitive substring match to an exact match:

```python
# broken version
if assignee is not None:
    tasks = [t for t in tasks if t.assignee == assignee]
```

Result — test fails as expected (the test filters on `"ada"` against an assignee of `"Ada Lovelace"`, which no longer matches exactly):

```
tests/test_tasks.py::test_list_tasks_filter_by_assignee_substring_case_insensitive FAILED
    assert len(tasks) == 1
E   assert 0 == 1
E    +  where 0 = len([])
```

This confirms the test exercises substring/case-insensitivity.

Reverted to `assignee.lower() in t.assignee.lower()`; test passes as expected.
