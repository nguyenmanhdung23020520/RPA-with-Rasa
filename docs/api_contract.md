# API Contract - Automation Gateway

## Service Port

```text
http://localhost:8000
```

## Allowed Job Types

```text
refund_request
ticket_creation
kpi_report_request
```

No aliases are allowed.

## Allowed Job Statuses

```text
QUEUED
DISPATCHED
RUNNING
SUCCEEDED
FAILED_BUSINESS
FAILED_TECHNICAL
```

Terminal statuses:

```text
SUCCEEDED
FAILED_BUSINESS
FAILED_TECHNICAL
```

## POST /api/v1/jobs

Rasa Custom Actions call this endpoint to create automation jobs.

### Request

```json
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
```

### Required Fields

| Field | Type | Required | Notes |
|---|---|---|---|
| job_type | string | yes | One of the three allowed job types |
| sender_id | string | yes | User/session id from Rasa |
| payload | object | yes | Job-specific payload |
| idempotency_key | string | yes | Prevents duplicate side effects |
| correlation_id | string | yes | Trace id across services |

### Payload: refund_request

```json
{
  "order_id": "ORD-001",
  "reason": "damaged item"
}
```

### Payload: ticket_creation

```json
{
  "category": "network",
  "priority": "high",
  "description": "cannot connect to wifi"
}
```

### Payload: kpi_report_request

```json
{
  "date_range": "last_7_days"
}
```

### Response: 202 Accepted

```json
{
  "job_id": "JOB-001",
  "status": "QUEUED",
  "message": "Job accepted"
}
```

### Idempotency Rule

If the same `idempotency_key` is submitted again, Gateway returns the existing `job_id` and does not create a second job record.

## GET /api/v1/jobs/{job_id}

Returns one stored job record.

### Response Example

```json
{
  "job_id": "JOB-001",
  "job_type": "refund_request",
  "sender_id": "user_001",
  "payload": {
    "order_id": "ORD-001",
    "reason": "damaged item"
  },
  "status": "SUCCEEDED",
  "idempotency_key": "abc123",
  "correlation_id": "uuid-v4",
  "created_at": "2026-05-03T10:00:00+00:00",
  "updated_at": "2026-05-03T10:00:05+00:00",
  "completed_at": "2026-05-03T10:00:05+00:00",
  "retry_count": 0,
  "result": {
    "message": "Refund processed"
  },
  "error": null
}
```

## POST /api/v1/callbacks/executions

Robot Framework calls this endpoint after execution.

### Request

```json
{
  "job_id": "JOB-001",
  "status": "SUCCEEDED",
  "result": {
    "message": "Refund processed"
  },
  "error": null
}
```

### Response

```json
{
  "job_id": "JOB-001",
  "acknowledged": true,
  "message": "Callback accepted"
}
```

## SQLite Schema

```sql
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
```

```sql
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
```
