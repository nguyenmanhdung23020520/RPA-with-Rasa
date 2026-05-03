# API Contract - Automation Gateway

## Service Port

```text
http://localhost:8000

Allowed Job Types
    refund_request
    ticket_creation
    kpi_report_request
Allowed Job Statuses
    QUEUED
    DISPATCHED
    RUNNING
    SUCCEEDED
    FAILED_BUSINESS
    FAILED_TECHNICAL

POST /api/v1/jobs
Request
    {
    "job_type": "refund_request",
    "sender_id": "user_001",
    "payload": {
        "order_id": "ORD-001",
        "reason": "damaged item"
    },
    "idempotency_key": "sha256(job_type:sender_id:payload)",
    "correlation_id": "uuid-v4"
    }
Response
    {
    "job_id": "JOB-001",
    "status": "QUEUED",
    "message": "Job accepted"
    }

GET /api/v1/jobs/{job_id}
    Returns one stored job record.

POST /api/v1/callbacks/executions
Request
    {
    "job_id": "JOB-001",
    "status": "SUCCEEDED",
    "result": {
        "message": "Refund processed"
    },
    "error": null
    }
SQLite Schema
    CREATE TABLE IF NOT EXISTS jobs (
        job_id TEXT PRIMARY KEY,
        job_type TEXT NOT NULL,
        sender_id TEXT NOT NULL,
        payload TEXT NOT NULL,
        status TEXT NOT NULL,
        idempotency_key TEXT UNIQUE NOT NULL,
        correlation_id TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        completed_at TEXT,
        retry_count INTEGER DEFAULT 0,
        result TEXT,
        error TEXT
    );
    CREATE TABLE IF NOT EXISTS workflow_events (
        event_id TEXT PRIMARY KEY,
        job_id TEXT NOT NULL,
        step_name TEXT NOT NULL,
        actor TEXT NOT NULL,
        status TEXT NOT NULL,
        started_at TEXT NOT NULL,
        ended_at TEXT,
        message TEXT
    );