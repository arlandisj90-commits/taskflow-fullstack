import pytest
from fastapi.testclient import TestClient
from main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def create_task(client):
    response = client.post("/tasks", json={"title": "Pytest test task"})
    assert response.status_code == 201, response.text
    return response.json()


def test_home(client):
    assert client.get("/").status_code == 200


def test_create_task(client):
    task = create_task(client)
    assert task["title"] == "Pytest test task"
    client.delete(f"/tasks/{task['id']}")


def test_read_tasks(client):
    task = create_task(client)
    response = client.get("/tasks")
    assert response.status_code == 200
    assert any(item["id"] == task["id"] for item in response.json())
    client.delete(f"/tasks/{task['id']}")


def test_update_task(client):
    task = create_task(client)
    response = client.patch(
        f"/tasks/{task['id']}",
        json={"completed": True}
    )
    assert response.status_code == 200
    assert response.json()["completed"] is True
    client.delete(f"/tasks/{task['id']}")


def test_delete_task(client):
    task = create_task(client)
    response = client.delete(f"/tasks/{task['id']}")
    assert response.status_code == 200


def test_delete_missing_task(client):
    response = client.delete("/tasks/999999")
    assert response.status_code == 404
