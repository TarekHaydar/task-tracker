# User Stories: Due Dates + Overdue Filter

## 1. Set a due date on a task

**As a** task tracker user
**I want to** set a due date when creating or editing a task
**So that** I know when it needs to be completed

### Acceptance Criteria

- The task modal (create and edit) has a "Due date" field that accepts a calendar date (no time-of-day).
- Due date is optional — a task can be created or saved with no due date.
- Submitting a due date in an invalid format is rejected (422) and the modal shows an error instead of saving.
- A due date in the past is accepted on create or update (so an already-late task can be logged).
- After saving, the task card shows the due date that was entered.
- Editing an existing task's due date and saving updates the value shown on its card.

## 2. See overdue tasks at a glance

**As a** task tracker user
**I want to** see which tasks are overdue directly on the board
**So that** I can spot and prioritize late work without opening each task

### Acceptance Criteria

- A task is overdue when its due date is before today and its status is not "Done".
- An overdue task's card displays a distinct "Overdue" pill alongside its due date.
- A task with no due date never shows the overdue pill.
- Marking an overdue task as "Done" removes the overdue pill, even though the due date is unchanged.
- A task whose due date is today or in the future never shows the overdue pill.

## 3. Filter the board to overdue tasks only

**As a** task tracker user
**I want to** filter the board down to only overdue tasks
**So that** I can focus on what's late without being distracted by on-time work

### Acceptance Criteria

- The filter bar above the board includes an "Overdue only" control.
- Enabling the filter and applying it shows only tasks currently flagged as overdue.
- Disabling the filter and applying it restores the full, unfiltered task list.
- If no tasks are overdue, applying the filter returns an empty result and the board's normal empty-state placeholders are shown (no error).
- The overdue filter can be combined with other filters (e.g., status or priority) already on the board, narrowing results by all active filters at once.

## Correction Log

### Wrong assumption: due date field could not contain a past date.

AI assumed that the due date fields could not contain a past date.

I corrected this assumption by informing AI that end users are allowed to enter a past date as the due date. This makes our tracking application less restrictive.

# User Stories: Search and combined filters

## 1. Search tasks by keyword

**As a** task tracker user
**I want to** search tasks by a keyword
**So that** I can quickly find a task without scanning the whole board

### Acceptance Criteria

- The filter bar includes a free-text search input.
- Applying a search term shows only tasks whose title or description contains that text.
- The match is case-insensitive (e.g., searching "invoice" matches a task titled "Invoice cleanup").
- A search term that matches nothing returns an empty result, and the board's per-column empty-state placeholders are shown (no error).
- Clearing the search box and applying restores the full, unfiltered task list.

## 2. Filter tasks by assignee

**As a** task tracker user
**I want to** filter tasks by assignee
**So that** I can see just the work assigned to a specific person

### Acceptance Criteria

- The filter bar includes an assignee input.
- Applying an assignee filter shows only tasks whose assignee contains the entered text, case-insensitively (e.g., "ada" matches "Ada Lovelace").
- A task with no assignee is excluded whenever a non-empty assignee filter is applied.
- Clearing the assignee field and applying restores tasks regardless of assignee.

## 3. Combine search and filters together

**As a** task tracker user
**I want to** combine keyword search with status, priority, assignee, and overdue filters
**So that** I can narrow down to exactly the tasks I need across multiple criteria at once

### Acceptance Criteria

- Applying more than one filter control at the same time (e.g., search text + status + priority) returns only tasks matching all active criteria, not just any one of them.
- Selecting an invalid value for an enum-based filter (status or priority) is rejected (422) rather than silently ignored.
- Any combination of filters can be cleared and reapplied without reloading the page.
- Filters are only applied when the user submits the filter bar (clicking Apply or pressing Enter in a field), not on every keystroke.


## Correction Log

### Wrong assumption: assume auto filter.

AI assumed that the filter should be applied automatically while filling in the search fields.

I corrected this assumption by informing AI that the search should be triggered manually by the end user by clicking the Apply button. This will reduce the number of calls to the backend.