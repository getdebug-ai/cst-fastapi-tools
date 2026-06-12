"""Wiring smoke tests.

Not security tests — these just confirm the app boots and a couple of
no-LLM routes respond with the expected shape. Routes that call OpenAI are
intentionally not exercised here so the suite stays offline and fast.
"""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_healthz_ok():
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_admin_health_reports_model():
    resp = client.get("/api/v1/admin/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert "model" in body


def test_user_uuid_route_is_stable():
    first = client.get("/api/v1/users/alice/uuid")
    second = client.get("/api/v1/users/alice/uuid")
    assert first.status_code == 200
    assert first.json()["username"] == "alice"
    # UUIDv5 is deterministic, so repeated lookups must agree.
    assert first.json()["uuid"] == second.json()["uuid"]
