"""Smoke tests for the phase-one HTTP application."""

from fastapi.testclient import TestClient

from ai_knowledge_base.core.config import Settings
from ai_knowledge_base.main import create_app


def test_root_renders_status_page() -> None:
    client = TestClient(create_app(Settings(_env_file=None)))

    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Knowledge" in response.text
    assert "/api/v1/health" in response.text


def test_root_escapes_configured_app_name() -> None:
    settings = Settings(_env_file=None, app_name="<script>alert(1)</script>")
    client = TestClient(create_app(settings))

    response = client.get("/")

    assert "<title>&lt;script&gt;alert(1)&lt;/script&gt;</title>" in response.text


def test_health_check_reports_liveness() -> None:
    client = TestClient(create_app(Settings(_env_file=None)))

    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_cors_allows_only_configured_origins() -> None:
    settings = Settings(
        _env_file=None,
        cors_origins=["http://localhost:5173"],
    )
    client = TestClient(create_app(settings))

    allowed = client.options(
        "/api/v1/health",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    rejected = client.options(
        "/api/v1/health",
        headers={
            "Origin": "http://unlisted.example",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert allowed.status_code == 200
    assert allowed.headers["access-control-allow-origin"] == "http://localhost:5173"
    assert rejected.status_code == 400
    assert "access-control-allow-origin" not in rejected.headers


def test_openapi_docs_follow_debug_setting() -> None:
    development_client = TestClient(create_app(Settings(_env_file=None, debug=True)))
    production_client = TestClient(create_app(Settings(_env_file=None, debug=False)))

    assert development_client.get("/openapi.json").status_code == 200
    assert production_client.get("/openapi.json").status_code == 404
