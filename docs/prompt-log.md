# Prompt Log


## Feature 1: Due Dates + Overdue Filter

**Weak Prompt:**
> add due dates to tasks

**What AI returned:**
- Explored the backend & frontend files, almost all files in the project.
- AI was able to add the due_date field to all models.
- AI did not introduce the is_overdue field.
- AI added the due date field to the modal in the UI, but did not show it on the board.

**Strong Prompt 1 - Changes on Create Task:**

You are a senior Python backend engineer. Modify the Create Task route to accept an optional 'due_date' field.

Context files:
@app/main.py
@app/models.py
@app/storage.py

Requirements:
- Modify the POST /tasks route by adding the 'due_date' field as an optional date (no time component, e.g. YYYY-MM-DD).
- The 'due_date' field accepts past dates as well as future dates 
- do not reject a due date just because it's before today.
- Reject malformed date values with a 422 response, consistent with existing field validation in this project.

Constraints:
- Do not change the frontend.
- Do not change any other routes.

**Strong Prompt 2 - Changes on Update Task:**

You are a senior Python backend engineer. Modify the Update Task route to accept an optional 'due_date' field.

Context files:
@app/main.py
@app/models.py
@app/storage.py

Requirements:
- Modify the PATCH /tasks/{task_id} route so 'due_date' can be updated like any other field.
- The 'due_date' field accepts past dates as well as future dates.
- 'due_date' must support the existing partial-update behavior: a PATCH request should be able to update 'due_date' alone, or together with any of title, description, status, priority, assignee.

Constraints:
- Do not change the frontend.
- Do not change any other routes.

**Strong Prompt 3 - Changes on Get Tasks:**

You are a senior Python backend engineer. Modify the Get Tasks route and response model to expose overdue status.

Context files:
@app/main.py
@app/models.py
@app/storage.py

Requirements:
- Add a 'due_date' field to the Task response.
- Add a computed 'is_overdue' field to the Task response: true only when 'due_date' is before today AND the task's status is not 'Done'; false when 'due_date' is missing.
- Add an optional 'overdue' boolean query parameter to GET /tasks that filters the returned list to tasks whose 'is_overdue' matches the requested value.

Constraints:
- Do not change the frontend.
- Do not change any other routes.

## Feature 2: Advanced Search + Combined Filters

**Weak Prompt:**
> add search to the app

**What AI returned:**
- Explored the backend & frontend files, almost all files in the project.
- AI changed the backend code and frontend code to filter tasks by title only.

**Strong Prompt 1 - Changes on Get Tasks:**

You are a senior Python backend engineer. Extend the task-listing route to support text search and additional filters, combinable with the filters that already exist.

Context files:
@app/main.py
@app/models.py
@app/storage.py

Requirements:
- Modify the GET /tasks route to accept these optional query parameters: 'q' (matches title or description), 'assignee', and 'overdue' (boolean), in addition to the existing 'status' and 'priority'.
- For 'q' and 'assignee', match partially and case-insensitively (substring match).
- For 'status' and 'priority', require an exact match against the existing enum values — reject an unrecognized value the same way these two params already do.
- The 'overdue' filter returns only tasks where 'is_overdue' equals the requested boolean value.
- All active filters combine with AND logic — a request with multiple filters set should only return tasks matching every one of them.

Constraints:
- Do not change the HTTP status codes of the GET /tasks endpoint for valid requests.
- Do not change the frontend.
- Do not change any other routes.

**Strong Prompt 2 - Changes on UI:**

You are a senior frontend engineer working in a single-file vanilla-JS app (no framework, no build step). In @frontend/index.html, add a new filter/search bar section at the top of the board, above the task columns.

Requirements:
- The filter section contains: a textbox to search by title or description, a dropdown to filter by priority, a dropdown to filter by status, a textbox for assignee, and a checkbox for overdue-only tasks.
- Lay all fields out compactly in a single row (wrapping is fine on narrow screens).
- Add a button called "Apply" that triggers an HTTP GET request to the /tasks route, passing the current filter values as query parameters, and re-renders the board with the response.
- Filters should only be applied when the user clicks Apply (or presses Enter in a field) — not on every keystroke.

Constraints:
- Do not change the HTTP status codes of the GET /tasks endpoint.
