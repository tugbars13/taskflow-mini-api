from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch) -> Iterator[TestClient]:
    """A test client backed by an isolated, temporary SQLite database."""
    monkeypatch.setenv("TASKFLOW_DB_PATH", str(tmp_path / "test.db"))
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def create_task(client):
    """Factory fixture that creates a task through the API and returns its JSON."""

    def _create(**overrides) -> dict:
        payload = {"title": "Write report", "priority": "medium", **overrides}
        response = client.post("/tasks", json=payload)
        assert response.status_code == 201, response.text
        return response.json()

    return _create
