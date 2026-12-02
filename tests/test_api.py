"""Integration tests for the FastAPI REST endpoints and Swagger/OpenAPI schema."""

from fastapi.testclient import TestClient

from app.main import create_app


def test_full_rest_api_workflow(tmp_path):
    app = create_app(tmp_path / "api_test.db")
    client = TestClient(app)

    assert client.get("/api/health").json()["status"] == "ok"

    cat = client.post("/api/categories", json={"name": "Study", "color": "#10b981"}).json()
    assert cat["name"] == "Study"

    task = client.post(
        "/api/tasks",
        json={
            "title": "Finish CSE 3206 API",
            "priority": "high",
            "task_type": "standard",
            "category_id": cat["id"],
            "due_date": "2026-12-08",
        },
    ).json()
    assert task["id"] == 1

    filtered = client.get("/api/tasks", params={"priority": "high", "search": "CSE"}).json()
    assert len(filtered) == 1

    completed = client.post(f"/api/tasks/{task['id']}/complete").json()
    assert completed["status"] == "completed"

    analytics = client.get("/api/analytics").json()
    assert analytics["total_tasks"] == 1
    assert analytics["completed_tasks"] == 1
    assert analytics["completion_rate"] == 100.0

    export_json = client.get("/api/export", params={"format": "json"}).json()
    assert "generated_at" in export_json
    assert export_json["summary"]["completed_tasks"] == 1

    export_csv = client.get("/api/export", params={"format": "csv"})
    assert export_csv.status_code == 200
    assert "Finish CSE 3206 API" in export_csv.text

    notifs = client.get("/api/notifications", params={"unread_only": True}).json()
    assert len(notifs) == 2

    openapi = client.get("/openapi.json").json()
    assert openapi["info"]["title"] == "TaskFlow To-Do List API"
    assert "/api/tasks" in openapi["paths"]
