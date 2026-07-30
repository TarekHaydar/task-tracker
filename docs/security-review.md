| Finding ID | Proposed grade | Reason | Evidence needed or evidence used | Student decision to confirm |
|---|---|---|---|---|
| SEC-01 | Valid | The absence of authentication is explicitly intentional for this learning project, but it is a real production risk: all CRUD endpoints are publicly callable to any network client that reaches the API. “High” is appropriate only if deployed/shared; it overstates the risk for isolated local coursework. | Used `app/main.py` CRUD routes and `README.md:12-14, 177-181`, which explicitly state there is no authentication and no deployment pipeline. | Confirm whether your grading rubric accepts documented course-scope limitations as valid findings; if yes, retain it and note the local-only scope. |
| SEC-02 | Valid | There is a real type-invariant mismatch: the update model permits `null`, while the stored response model declares `title` and `description` as strings, and the update path bypasses construction-time validation. The specific “response-validation failure” outcome should be verified, but accepting/storing an invalid task shape is supported by the code. High severity may be stronger than needed for this small app; Medium is more defensible unless runtime testing confirms persistent request failures. | Used `app/models.py:54-62, 82-89, 92-103` and `app/storage.py:115-122`. Tests cover normal patching but do not cover `null` updates (`tests/test_tasks.py`). | Confirm with a focused test or manual request whether `PATCH {"title": null}` returns a 500, a 200 with invalid output, or another behavior; then choose the severity. |
| SEC-03 | Valid | The evidence directly supports unbounded text fields/query values and full in-memory listing with substring scans. This is a reasonable course-scope simplification, but becomes an availability/scalability risk with untrusted or large inputs. | Used `app/models.py:20-28, 54-62`, `app/main.py:87-94`, and `app/storage.py:64-78`. | Confirm whether Module 5 expects resource-limit/pagination risks as action items. If the rubric focuses only on immediately exploitable issues, downgrade this to Noise. |
| SEC-04 | Noise | The statements about mutable version ranges/tags are technically accurate, but no vulnerable dependency, compromised Action, malicious workflow input, or deployed supply-chain exposure is identified. “CI only runs pytest” is a production-hardening observation, not itself a security defect. | Used `requirements.txt:9-18`, `Dockerfile:2,13`, and `.github/workflows/ci.yml:12-26`. | Confirm whether your course explicitly requires reproducible builds, SHA-pinned Actions, or dependency scanning. If it does, treat this as Valid process risk; otherwise it is too generic. |
| SEC-05 | Noise | The behavior is factual, but `0.0.0.0` is normal inside a container and the README explicitly limits Docker to local testing. This is largely a deployment-context restatement of SEC-01 rather than an independent vulnerability. | Used `Dockerfile:28` and `README.md:109-118`, which calls Docker local-only. | Confirm whether the Docker command is expected to be used on shared/untrusted networks. If yes, classify as Valid but keep it Low; otherwise treat as Noise/duplicate. |


# Security Review Next Actions

| Finding ID | Smallest next action | Suggested action |
|---|---|---|
| SEC-01 | Documentation note | Add or retain a clear "local learning project only; no authentication or authorization" limitation in the README. Put authentication/ownership controls in the production backlog. |
| SEC-02 | Test | Add tests for `PATCH /tasks/{id}` with `{"title": null}` and `{"description": null}` to establish the actual behavior before changing code. |
| SEC-03 | Backlog | Add one backlog item: "Define field/query size limits and pagination before any non-local deployment." No immediate code change is necessary for course scope. |

## Backlog

| Finding ID | Backlog item | Severity | Owner | Status |
|---|---|---|---|---|
| SEC-03 | Define field/query size limits and pagination before any non-local deployment. | High | Tarek Haydar | New |
