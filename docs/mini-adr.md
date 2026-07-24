# Mini ADR: Due Dates + Overdue Filter, Advanced Search

## Feature 1: The Calculation Of The Overdue Field.

**Discussion:** Where is the right place to calculate the `is_overdue` field, based on `due_date` — the frontend or the backend?

**Alternatives AI suggested:**
- *Overdue computed in the frontend* (compare `due_date` to `Date.now()` client-side) instead of backend. 

**Final Decision:**

- I rejected the solution suggested by AI in favor of backend computation.
- Backend gives one source of truth.
- The behavior could be verified by a pytest test instead of manual browser checks.

## Rejected as out of scope:
- AI suggested introducing a frontend JS test framework (e.g. Vitest + jsdom).
- I rejected that suggestion and relied on the pytest tests against the API instead.
- I manually verified and tested the frontend changes.