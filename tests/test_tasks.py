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


def test_patch_same_status_returns_422(
    client: TestClient,
    created_task: dict,
):
    response = client.patch(
        f"/tasks/{created_task['id']}",
        json={"status": "ToDo"},
    )

    assert response.status_code == 422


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
