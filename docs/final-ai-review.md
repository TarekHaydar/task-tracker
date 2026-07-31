# Final AI Review and Ownership Evidence  

## AGENTS.md guardrails 
- Repo-specific stack and commands included: yes
- Docs-first/read-first guardrail included: yes
- Unexpected app/frontend edits rule included: yes

## AI code review mini-log

| AI comment | Grade: Useful / Noise / Wrong | Reason | Verification or decision |
|---|---|---|---|
| Diff review on commit db09558 flagged that `tests/test_tasks.py:179` still expected `400` instead of `200` after my fix — the test was still broken. | Useful | Caught a regression I introduced myself and missed on my own re-read of the diff. | Changed the status code back to `200`; ran `pytest -v` and all tests passed. |
| Rejected a status transition from a status to the same value (e.g. `ToDo -> ToDo`) as invalid. | Wrong | Same-status updates are an intentional no-op in this project's business rules — a user may be updating another field (e.g. `assignee`) without changing status. | Rejected the AI's suggestion; re-prompted explicitly that same-status transitions must be valid; `VALID_TRANSITIONS` and `test_patch_same_status_returns_200` confirm `200`. |

## AI security mini-review

| Finding | File evidence | Grade: Valid / False Positive / Noise | Reason | Next action |
|---|---|---|---|---|
| No authentication on any endpoint — anyone who can reach the API can create, read, update, or delete tasks. | `app/main.py:53,87,128`, `README.md:177` | Valid | Accurate and directly evidenced; matches the project's own README disclosure of no auth. | Accepted as a known limitation for a local learning project; adding auth needs explicit approval per `AGENTS.md`; documented in README section 9. No code change. |
| No length limits on text fields or search terms, and `GET /tasks` scans all tasks in memory on every request. | `app/models.py:20-28,54-62`, `app/main.py:87-94`, `app/storage.py:64-78` | Valid | Technically correct, though low real-world impact at this project's scale (in-memory dict, single local user). | Accepted as low-priority; no action taken — acceptable tradeoff for the course scope. |
| `TaskUpdate` allows `title`/`description` to be set to `null` even though `TaskResponse` requires them as non-optional strings, and `storage.update_task`'s `model_copy` skips revalidation. AI hedged: "not fully sure it would actually break a request." | `app/models.py:54-62,82-89,92-103`, `app/storage.py:115-122` | Valid | Confirmed real via manual reproduction (see "Manual check" below) — worse than the AI's own hedge suggested, not just theoretical. | Fix needed: reject explicit `null` for `title`, or revalidate after `model_copy`. Not yet fixed in code. |

### Manual check

I reproduced the null-update finding with a live PATCH/GET against a TestClient, confirming title really gets persisted as null. The test did not tackle this scenario. It matters because it shows me that the existing tests does not covert all scenarios.


### Rejected or corrected aI output.

AI did not want to accept the status transmission from a status to the same value.

I did not accept it and I gave a new prompt that says explicitly that changing from status to the same value is acceptable. because maybe the end-user is changing another field rather than the status.

## Three AI usage rules 
1. Never paste: real names, contact info, secrets, API.
2. Always verify: AI answers.
3. Record AI contributions by: version control like git.

### Ownership statement

I feel comfortable to submit this project as my own work because I started working from scratch.  
I did the following in order, brainstorming, backend, frontend, docker and githbub workflow.  
I was reviewing every output from the AI agent. I did not accept all changes blindly, I was re-prompting wrong result like the allowed transmission 'VALID_TRANSITIONS' listed in `business_rules.py:6` file.  
I have broken most of tests listed in the 'test_tasks.py' file, to make sure they go red, then go green again after fixing the broken code.  
I feel comfortable to submit this project because I can explain every file inside it, like business rules, technical decisions, containerized, github workflow, etc ...