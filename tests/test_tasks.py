from fastapi.testclient import TestClient


def test_create_task_valid_returns_201_with_full_body(client: TestClient):
    response = client.post(
        "/tasks",
        json={
            "title": "Write tests",
            "description": "Cover the task routes",
            "status": "ToDo",
            "priority": "High",
            "assignee": "Ada",
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["id"]
    assert body["title"] == "Write tests"
    assert body["description"] == "Cover the task routes"
    assert body["status"] == "ToDo"
    assert body["priority"] == "High"
    assert body["assignee"] == "Ada"
    assert body["created_at"]
    assert body["updated_at"]


def test_create_task_missing_title_returns_422(client: TestClient):
    response = client.post("/tasks", json={})

    assert response.status_code == 422


def test_create_task_blank_title_returns_422(client: TestClient):
    response = client.post("/tasks", json={"title": "   "})

    assert response.status_code == 422


def test_create_task_invalid_priority_returns_422(client: TestClient):
    response = client.post(
        "/tasks",
        json={"title": "Invalid priority", "priority": "Urgent"},
    )

    assert response.status_code == 422


def test_create_task_unknown_field_returns_422(client: TestClient):
    response = client.post(
        "/tasks",
        json={"title": "Unknown field", "unexpected": True},
    )

    assert response.status_code == 422


def test_list_tasks_empty_returns_200_and_empty_list(client: TestClient):
    response = client.get("/tasks")

    assert response.status_code == 200
    assert response.json() == []


def test_list_tasks_filter_by_status_no_match_returns_200_and_empty_list(
    client: TestClient,
    created_task: dict,
):
    response = client.get("/tasks", params={"status": "Done"})

    assert response.status_code == 200
    assert response.json() == []


def test_list_tasks_filter_by_priority_returns_only_matches(client: TestClient):
    low = client.post(
        "/tasks",
        json={"title": "Low priority", "priority": "Low"},
    )
    high = client.post(
        "/tasks",
        json={"title": "High priority", "priority": "High"},
    )
    assert low.status_code == 201
    assert high.status_code == 201

    response = client.get("/tasks", params={"priority": "High"})

    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["id"] == high.json()["id"]
    assert tasks[0]["priority"] == "High"


def test_get_task_by_id_returns_task(client: TestClient, created_task: dict):
    response = client.get(f"/tasks/{created_task['id']}")

    assert response.status_code == 200
    assert response.json() == created_task


def test_get_task_by_id_not_found_returns_404_with_detail(client: TestClient):
    response = client.get("/tasks/missing-id")

    assert response.status_code == 404
    assert response.json() == {"detail": "Task with id missing-id not found"}


def test_patch_partial_update_keeps_other_fields(client: TestClient):
    create_response = client.post(
        "/tasks",
        json={
            "title": "Original title",
            "description": "Keep this description",
            "priority": "High",
            "assignee": "Grace",
        },
    )
    assert create_response.status_code == 201
    original = create_response.json()

    response = client.patch(
        f"/tasks/{original['id']}",
        json={"title": "Updated title"},
    )

    assert response.status_code == 200
    updated = response.json()
    assert updated["title"] == "Updated title"
    assert updated["description"] == original["description"]
    assert updated["status"] == original["status"]
    assert updated["priority"] == original["priority"]
    assert updated["assignee"] == original["assignee"]


def test_patch_not_found_returns_404(client: TestClient):
    response = client.patch("/tasks/missing-id", json={"title": "Updated"})

    assert response.status_code == 404
    assert response.json() == {"detail": "Task with id missing-id not found"}


def test_patch_valid_transition_todo_to_inprogress_returns_200(
    client: TestClient,
    created_task: dict,
):
    response = client.patch(
        f"/tasks/{created_task['id']}",
        json={"status": "InProgress"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "InProgress"


def test_patch_invalid_transition_todo_to_done_returns_422(
    client: TestClient,
    created_task: dict,
):
    response = client.patch(
        f"/tasks/{created_task['id']}",
        json={"status": "Done"},
    )

    assert response.status_code == 422
    assert "Invalid status transition from ToDo to Done" in response.json()["detail"]


def test_patch_same_status_returns_200(
    client: TestClient,
    created_task: dict,
):
    response = client.patch(
        f"/tasks/{created_task['id']}",
        json={"status": "ToDo"},
    )

    assert response.status_code == 200


def test_patch_status_outside_enum_returns_422(
    client: TestClient,
    created_task: dict,
):
    response = client.patch(
        f"/tasks/{created_task['id']}",
        json={"status": "Blocked"},
    )

    assert response.status_code == 422
    assert "detail" in response.json()


def test_delete_existing_returns_204_no_body(
    client: TestClient,
    created_task: dict,
):
    response = client.delete(f"/tasks/{created_task['id']}")

    assert response.status_code == 204
    assert response.content == b""


def test_delete_missing_returns_404(client: TestClient):
    response = client.delete("/tasks/missing-id")

    assert response.status_code == 404
    assert response.json() == {"detail": "Task with id missing-id not found"}


def test_create_task_valid_due_date_returns_201(client: TestClient):
    response = client.post(
        "/tasks",
        json={"title": "Future task", "due_date": "2099-01-01"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["due_date"] == "2099-01-01"
    assert body["is_overdue"] is False


def test_create_task_invalid_due_date_format_returns_422(client: TestClient):
    response = client.post(
        "/tasks",
        json={"title": "Bad date", "due_date": "13/45/2026"},
    )

    assert response.status_code == 422


def test_overdue_task_returns_is_overdue_true(client: TestClient):
    response = client.post(
        "/tasks",
        json={"title": "Late task", "due_date": "2000-01-01"},
    )

    assert response.status_code == 201
    assert response.json()["is_overdue"] is True


def test_done_task_with_past_due_date_is_not_overdue(client: TestClient):
    response = client.post(
        "/tasks",
        json={"title": "Finished late task", "due_date": "2000-01-01", "status": "Done"},
    )

    assert response.status_code == 201
    assert response.json()["is_overdue"] is False


def test_update_task_due_date_returns_updated_value(client: TestClient, created_task: dict):
    response = client.patch(
        f"/tasks/{created_task['id']}",
        json={"due_date": "2099-06-15"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["due_date"] == "2099-06-15"
    assert body["is_overdue"] is False


def test_list_tasks_filter_by_overdue_returns_only_matches(client: TestClient):
    overdue = client.post(
        "/tasks",
        json={"title": "Overdue task", "due_date": "2000-01-01"},
    )
    not_overdue = client.post(
        "/tasks",
        json={"title": "Future task", "due_date": "2099-01-01"},
    )
    no_due_date = client.post("/tasks", json={"title": "No due date"})
    assert overdue.status_code == 201
    assert not_overdue.status_code == 201
    assert no_due_date.status_code == 201

    response = client.get("/tasks", params={"overdue": "true"})

    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["id"] == overdue.json()["id"]
    assert tasks[0]["is_overdue"] is True


def test_list_tasks_search_matches_title(client: TestClient):
    match = client.post("/tasks", json={"title": "Refactor zephyrium module"})
    other = client.post("/tasks", json={"title": "Unrelated task"})
    assert match.status_code == 201
    assert other.status_code == 201

    response = client.get("/tasks", params={"q": "zephyrium"})

    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["id"] == match.json()["id"]


def test_list_tasks_search_matches_description(client: TestClient):
    match = client.post(
        "/tasks",
        json={"title": "Some task", "description": "Investigate the zephyrium issue"},
    )
    other = client.post("/tasks", json={"title": "Other task", "description": "Nothing special"})
    assert match.status_code == 201
    assert other.status_code == 201

    response = client.get("/tasks", params={"q": "ZEPHYRIUM"})

    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["id"] == match.json()["id"]


def test_list_tasks_search_no_match_returns_200_and_empty_list(
    client: TestClient,
    created_task: dict,
):
    response = client.get("/tasks", params={"q": "nonexistent-xyz"})

    assert response.status_code == 200
    assert response.json() == []


def test_list_tasks_combine_status_and_priority_filters(client: TestClient):
    target = client.post(
        "/tasks",
        json={"title": "Match", "status": "ToDo", "priority": "High"},
    )
    wrong_priority = client.post(
        "/tasks",
        json={"title": "Wrong priority", "status": "ToDo", "priority": "Low"},
    )
    assert target.status_code == 201
    assert wrong_priority.status_code == 201

    response = client.get("/tasks", params={"status": "ToDo", "priority": "High"})

    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["id"] == target.json()["id"]


def test_list_tasks_filter_by_assignee_substring_case_insensitive(client: TestClient):
    match = client.post("/tasks", json={"title": "Assigned task", "assignee": "Ada Lovelace"})
    other = client.post("/tasks", json={"title": "Other task", "assignee": "Grace Hopper"})
    assert match.status_code == 201
    assert other.status_code == 201

    response = client.get("/tasks", params={"assignee": "ada"})

    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["id"] == match.json()["id"]


def test_list_tasks_invalid_status_filter_returns_422(client: TestClient):
    response = client.get("/tasks", params={"status": "NotAStatus"})

    assert response.status_code == 422
