"""OpenAPI 3.1 / Swagger contract tests (Self-Directed Learning Tool)."""

import json
from pathlib import Path

from app.main import create_app


def test_openapi_schema_matches_exported_contract(tmp_path):
    app = create_app(tmp_path / "openapi.db")
    live_schema = app.openapi()

    contract_path = Path("docs/openapi.json")
    assert contract_path.exists(), "docs/openapi.json must be exported via scripts/export_openapi.py"
    exported_schema = json.loads(contract_path.read_text(encoding="utf-8"))

    assert live_schema["info"]["title"] == exported_schema["info"]["title"]
    assert set(live_schema["paths"].keys()) == set(exported_schema["paths"].keys())
    for expected_path in [
        "/api/health",
        "/api/categories",
        "/api/tasks",
        "/api/tasks/{task_id}/complete",
        "/api/notifications",
        "/api/analytics",
        "/api/export",
    ]:
        assert expected_path in live_schema["paths"]
