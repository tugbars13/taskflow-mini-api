def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_task(client):
    response = client.post(
        "/tasks",
        json={
            "title": "Prepare slides",
            "description": "OpenHands presentation",
            "priority": "high",
            "due_date": "2026-12-31",
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    assert body["title"] == "Prepare slides"
    assert body["priority"] == "high"
    assert body["completed"] is False
    assert body["due_date"] == "2026-12-31"


def test_create_task_uses_default_priority(client):
    response = client.post("/tasks", json={"title": "No priority given"})

    assert response.status_code == 201
    assert response.json()["priority"] == "medium"


def test_create_task_requires_title(client):
    response = client.post("/tasks", json={"description": "missing title"})

    assert response.status_code == 422


def test_create_task_rejects_invalid_priority(client):
    response = client.post("/tasks", json={"title": "Task", "priority": "urgent"})

    assert response.status_code == 422


def test_get_task_by_id(client, create_task):
    created = create_task(title="Read paper")

    response = client.get(f"/tasks/{created['id']}")

    assert response.status_code == 200
    assert response.json()["title"] == "Read paper"


def test_get_missing_task_returns_404(client):
    response = client.get("/tasks/9999")

    assert response.status_code == 404


def test_list_tasks(client, create_task):
    create_task(title="First")
    create_task(title="Second")

    response = client.get("/tasks")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert {task["title"] for task in body["items"]} == {"First", "Second"}


def test_filter_by_priority(client, create_task):
    create_task(title="Low task", priority="low")
    create_task(title="High task", priority="high")

    response = client.get("/tasks", params={"priority": "high"})

    assert response.status_code == 200
    titles = [task["title"] for task in response.json()["items"]]
    assert titles == ["High task"]


def test_filter_completed_tasks(client, create_task):
    done = create_task(title="Done")
    create_task(title="Pending")
    client.patch(f"/tasks/{done['id']}", json={"completed": True})

    response = client.get("/tasks", params={"completed": "true"})

    titles = [task["title"] for task in response.json()["items"]]
    assert titles == ["Done"]


def test_update_task_title(client, create_task):
    created = create_task(title="Old title")

    response = client.patch(f"/tasks/{created['id']}", json={"title": "New title"})

    assert response.status_code == 200
    assert response.json()["title"] == "New title"
    assert response.json()["priority"] == created["priority"]
