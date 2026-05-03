import os
import sqlite3

import pytest
from pydantic import ValidationError

from gateway.models import CallbackPayload, JobCreate


from fastapi.testclient import TestClient

from gateway.database import init_db
from gateway.job_store import JobStore
from gateway.main import app, get_store
from gateway.dispatcher import build_robot_command

client = TestClient(app)

import pytest


@pytest.fixture(autouse=True)
def disable_dispatch_for_tests(monkeypatch) -> None:
    monkeypatch.setenv("GATEWAY_DISABLE_DISPATCH", "1")

def test_root_returns_service_info() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["service"] == "Automation Gateway"
    assert response.json()["status"] == "running"


def test_healthz_returns_ok() -> None:
    response = client.get("/healthz")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["database"] in {
        "data\\processed\\workflow.db",
        "data/processed/workflow.db",
    }


def test_init_db_creates_required_tables(tmp_path) -> None:
    db_path = tmp_path / "workflow.db"

    init_db(db_path)

    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        ).fetchall()

    tables = {row[0] for row in rows}
    assert "jobs" in tables
    assert "workflow_events" in tables


def test_job_store_create_get_update_and_append_event(tmp_path) -> None:
    db_path = tmp_path / "workflow.db"
    store = JobStore(db_path)

    store.create_job(
        {
            "job_id": "JOB-001",
            "job_type": "refund_request",
            "sender_id": "user_001",
            "payload": {"order_id": "ORD-001", "reason": "damaged item"},
            "status": "QUEUED",
            "idempotency_key": "idem-001",
            "correlation_id": "corr-001",
            "created_at": "2026-05-03T10:00:00Z",
            "updated_at": "2026-05-03T10:00:00Z",
        }
    )

    job = store.get_job("JOB-001")

    assert job is not None
    assert job["payload"]["order_id"] == "ORD-001"
    assert job["status"] == "QUEUED"

    store.update_job_status(
        "JOB-001",
        "RUNNING",
        updated_at="2026-05-03T10:00:01Z",
    )

    updated_job = store.get_job("JOB-001")

    assert updated_job is not None
    assert updated_job["status"] == "RUNNING"

    store.append_event(
        {
            "event_id": "EVT-001",
            "job_id": "JOB-001",
            "step_name": "job_created",
            "actor": "gateway",
            "status": "QUEUED",
            "started_at": "2026-05-03T10:00:00Z",
            "message": "Job created",
        }
    )

def test_job_create_accepts_valid_payload() -> None:
    job = JobCreate(
        job_type="refund_request",
        sender_id="user_001",
        payload={"order_id": "ORD-001", "reason": "damaged item"},
        idempotency_key="idem-001",
        correlation_id="corr-001",
    )

    assert job.job_type == "refund_request"
    assert job.payload["order_id"] == "ORD-001"


def test_job_create_rejects_unknown_job_type() -> None:
    with pytest.raises(ValidationError):
        JobCreate(
            job_type="unknown_job",
            sender_id="user_001",
            payload={},
            idempotency_key="idem-001",
            correlation_id="corr-001",
        )


def test_callback_rejects_non_terminal_status() -> None:
    with pytest.raises(ValidationError):
        CallbackPayload(
            job_id="JOB-001",
            status="RUNNING",
            result=None,
            error=None,
        )


def test_openapi_contains_gateway_models() -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200
    schemas = response.json()["components"]["schemas"]

    assert "JobCreate" in schemas
    assert "JobAccepted" in schemas
    assert "JobRecord" in schemas
    assert "CallbackPayload" in schemas
    assert "CallbackAck" in schemas

def test_create_job_endpoint_returns_202_and_persists_job(tmp_path) -> None:
    db_path = tmp_path / "workflow.db"

    def override_store() -> JobStore:
        return JobStore(db_path)

    app.dependency_overrides[get_store] = override_store

    try:
        response = client.post(
            "/api/v1/jobs",
            json={
                "job_type": "refund_request",
                "sender_id": "user_001",
                "payload": {
                    "order_id": "ORD-001",
                    "reason": "damaged item",
                },
                "idempotency_key": "idem-api-001",
                "correlation_id": "corr-api-001",
            },
        )

        assert response.status_code == 202
        body = response.json()
        assert body["status"] == "QUEUED"
        assert body["message"] == "Job accepted"

        get_response = client.get(f"/api/v1/jobs/{body['job_id']}")
        assert get_response.status_code == 200

        stored = get_response.json()
        assert stored["job_id"] == body["job_id"]
        assert stored["job_type"] == "refund_request"
        assert stored["payload"]["order_id"] == "ORD-001"
        assert stored["status"] == "QUEUED"
    finally:
        app.dependency_overrides.clear()


def test_get_job_endpoint_returns_404_for_missing_job(tmp_path) -> None:
    db_path = tmp_path / "workflow.db"

    def override_store() -> JobStore:
        return JobStore(db_path)

    app.dependency_overrides[get_store] = override_store

    try:
        response = client.get("/api/v1/jobs/JOB-MISSING")

        assert response.status_code == 404
        assert response.json()["detail"] == "Job JOB-MISSING not found"
    finally:
        app.dependency_overrides.clear()

def test_create_job_is_idempotent_for_duplicate_key(tmp_path) -> None:
    db_path = tmp_path / "workflow.db"

    def override_store() -> JobStore:
        return JobStore(db_path)

    app.dependency_overrides[get_store] = override_store

    try:
        payload = {
            "job_type": "refund_request",
            "sender_id": "user_001",
            "payload": {
                "order_id": "ORD-001",
                "reason": "damaged item",
            },
            "idempotency_key": "idem-duplicate-001",
            "correlation_id": "corr-api-001",
        }

        first_response = client.post("/api/v1/jobs", json=payload)
        second_response = client.post("/api/v1/jobs", json=payload)

        assert first_response.status_code == 202
        assert second_response.status_code == 202

        first_body = first_response.json()
        second_body = second_response.json()

        assert second_body["job_id"] == first_body["job_id"]
        assert second_body["status"] == "QUEUED"
        assert second_body["message"] == "Job already accepted"

        store = JobStore(db_path)
        assert store.count_events_for_job(first_body["job_id"]) == 1
    finally:
        app.dependency_overrides.clear()


def test_execution_callback_updates_job_to_terminal_status(tmp_path) -> None:
    db_path = tmp_path / "workflow.db"

    def override_store() -> JobStore:
        return JobStore(db_path)

    app.dependency_overrides[get_store] = override_store

    try:
        create_response = client.post(
            "/api/v1/jobs",
            json={
                "job_type": "refund_request",
                "sender_id": "user_001",
                "payload": {
                    "order_id": "ORD-001",
                    "reason": "damaged item",
                },
                "idempotency_key": "idem-callback-001",
                "correlation_id": "corr-callback-001",
            },
        )

        assert create_response.status_code == 202
        job_id = create_response.json()["job_id"]

        callback_response = client.post(
            "/api/v1/callbacks/executions",
            json={
                "job_id": job_id,
                "status": "SUCCEEDED",
                "result": {"message": "Refund processed"},
                "error": None,
            },
        )

        assert callback_response.status_code == 200
        assert callback_response.json() == {
            "job_id": job_id,
            "acknowledged": True,
            "message": "Callback accepted",
        }

        get_response = client.get(f"/api/v1/jobs/{job_id}")
        stored = get_response.json()

        assert stored["status"] == "SUCCEEDED"
        assert stored["completed_at"] is not None
        assert stored["result"]["message"] == "Refund processed"

        store = JobStore(db_path)
        assert store.count_events_for_job(job_id) == 2
    finally:
        app.dependency_overrides.clear()

from gateway.dispatcher import build_robot_command


def test_build_refund_robot_command() -> None:
    command = build_robot_command(
        {
            "job_id": "JOB-001",
            "job_type": "refund_request",
            "payload": {
                "order_id": "ORD-001",
                "reason": "damaged item",
            },
        },
        "rpa/refund_robot.robot",
    )

    assert command == [
        "robot",
        "--variable",
        "JOB_ID:JOB-001",
        "--variable",
        "CALLBACK_URL:http://localhost:8000/api/v1/callbacks/executions",
        "--variable",
        "ORDER_ID:ORD-001",
        "--variable",
        "REASON:damaged item",
        "rpa/refund_robot.robot",
    ]

def test_create_refund_job_rejects_missing_reason(tmp_path) -> None:
    db_path = tmp_path / "workflow.db"

    def override_store() -> JobStore:
        return JobStore(db_path)

    app.dependency_overrides[get_store] = override_store

    try:
        response = client.post(
            "/api/v1/jobs",
            json={
                "job_type": "refund_request",
                "sender_id": "user_001",
                "payload": {
                    "order_id": "ORD-001",
                },
                "idempotency_key": "idem-missing-reason",
                "correlation_id": "corr-missing-reason",
            },
        )

        assert response.status_code == 422
        detail = response.json()["detail"]
        assert detail["message"] == "Payload is missing required fields"
        assert detail["job_type"] == "refund_request"
        assert detail["missing_fields"] == ["reason"]
    finally:
        app.dependency_overrides.clear()


def test_create_ticket_job_accepts_required_payload_fields(tmp_path) -> None:
    db_path = tmp_path / "workflow.db"

    def override_store() -> JobStore:
        return JobStore(db_path)

    app.dependency_overrides[get_store] = override_store

    try:
        response = client.post(
            "/api/v1/jobs",
            json={
                "job_type": "ticket_creation",
                "sender_id": "user_001",
                "payload": {
                    "category": "network",
                    "priority": "high",
                    "description": "cannot connect to wifi",
                },
                "idempotency_key": "idem-ticket-day8",
                "correlation_id": "corr-ticket-day8",
            },
        )

        assert response.status_code == 202
        assert response.json()["status"] == "QUEUED"
    finally:
        app.dependency_overrides.clear()


def test_create_kpi_job_accepts_required_payload_fields(tmp_path) -> None:
    db_path = tmp_path / "workflow.db"

    def override_store() -> JobStore:
        return JobStore(db_path)

    app.dependency_overrides[get_store] = override_store

    try:
        response = client.post(
            "/api/v1/jobs",
            json={
                "job_type": "kpi_report_request",
                "sender_id": "user_001",
                "payload": {
                    "date_range": "last_7_days",
                },
                "idempotency_key": "idem-kpi-day8",
                "correlation_id": "corr-kpi-day8",
            },
        )

        assert response.status_code == 202
        assert response.json()["status"] == "QUEUED"
    finally:
        app.dependency_overrides.clear()

def test_build_kpi_robot_command() -> None:
    command = build_robot_command(
        {
            "job_id": "JOB-KPI-001",
            "job_type": "kpi_report_request",
            "payload": {
                "date_range": "last_7_days",
            },
        },
        "rpa/kpi_robot.robot",
    )

    assert command == [
        "robot",
        "--variable",
        "JOB_ID:JOB-KPI-001",
        "--variable",
        "CALLBACK_URL:http://localhost:8000/api/v1/callbacks/executions",
        "--variable",
        "DATE_RANGE:last_7_days",
        "--variable",
        "WORKFLOW_DB_PATH:data\\processed\\workflow.db",
        "rpa/kpi_robot.robot",
    ] or command == [
        "robot",
        "--variable",
        "JOB_ID:JOB-KPI-001",
        "--variable",
        "CALLBACK_URL:http://localhost:8000/api/v1/callbacks/executions",
        "--variable",
        "DATE_RANGE:last_7_days",
        "--variable",
        "WORKFLOW_DB_PATH:data/processed/workflow.db",
        "rpa/kpi_robot.robot",
    ]


def test_build_ticket_robot_command() -> None:
    command = build_robot_command(
        {
            "job_id": "JOB-TICKET-001",
            "job_type": "ticket_creation",
            "payload": {
                "category": "network",
                "priority": "high",
                "description": "cannot connect to wifi",
            },
        },
        "rpa/ticket_robot.robot",
    )

    assert command == [
        "robot",
        "--variable",
        "JOB_ID:JOB-TICKET-001",
        "--variable",
        "CALLBACK_URL:http://localhost:8000/api/v1/callbacks/executions",
        "--variable",
        "CATEGORY:network",
        "--variable",
        "PRIORITY:high",
        "--variable",
        "DESCRIPTION:cannot connect to wifi",
        "rpa/ticket_robot.robot",
    ]
