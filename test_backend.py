from fastapi.testclient import TestClient
from main import app

with TestClient(app) as client:
    assert client.get("/").status_code == 200
    print("HOME: PASSED")

    r = client.post("/tasks", json={"title": "Build React frontend"})
    assert r.status_code == 201, r.text
    task_id = r.json()["id"]
    print("CREATE: PASSED")

    assert any(t["id"] == task_id for t in client.get("/tasks").json())
    print("READ: PASSED")

    r = client.patch(f"/tasks/{task_id}", json={"completed": True})
    assert r.status_code == 200 and r.json()["completed"]
    print("UPDATE: PASSED")

    assert client.delete(f"/tasks/{task_id}").status_code == 200
    print("DELETE: PASSED")

    assert client.delete("/tasks/999999").status_code == 404
    print("ERROR HANDLING: PASSED")

print("ALL TESTS PASSED")
