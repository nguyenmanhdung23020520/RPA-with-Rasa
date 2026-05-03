# Gateway Architecture

## Role

The Automation Gateway is the control plane between Rasa and Robot Framework. Rasa sends validated business intent payloads to the Gateway. The Gateway creates a durable job record, applies idempotency, records audit events, dispatches the correct Robot Framework suite, and accepts execution callbacks.

## Components

| File | Responsibility |
|---|---|
| gateway/main.py | FastAPI app, HTTP endpoints, payload validation, lifecycle entry points |
| gateway/models.py | Pydantic request/response models and allowed status/job enums |
| gateway/database.py | SQLite path, schema, and connection helpers |
| gateway/job_store.py | Persistence methods for jobs and workflow events |
| gateway/dispatcher.py | job_type to Robot Framework mapping and subprocess dispatch |
| data/processed/workflow.db | SQLite database used by Gateway and dashboard |

## Lifecycle

```text
Rasa action
  -> POST /api/v1/jobs
  -> validate job_type and payload fields
  -> check idempotency_key
  -> insert jobs row with status=QUEUED
  -> append workflow_events row: job_created
  -> background dispatch_job(job_id)
  -> Robot Framework execution
  -> POST /api/v1/callbacks/executions
  -> update jobs row to terminal status
  -> append workflow_events row: execution_callback
```

## Job Type Dispatch

| job_type | Robot suite | Variables passed |
|---|---|---|
| refund_request | rpa/refund_robot.robot | JOB_ID, CALLBACK_URL, ORDER_ID, REASON |
| ticket_creation | rpa/ticket_robot.robot | JOB_ID, CALLBACK_URL, CATEGORY, PRIORITY, DESCRIPTION |
| kpi_report_request | rpa/kpi_robot.robot | JOB_ID, CALLBACK_URL, DATE_RANGE, WORKFLOW_DB_PATH |

## Idempotency

`idempotency_key` is unique in the `jobs` table. If Rasa retries the same request, Gateway returns the existing `job_id` with message `Job already accepted`. It does not insert a duplicate job and does not create a second business effect.

## Callback Contract

Robots must call:

```text
POST /api/v1/callbacks/executions
```

Allowed callback statuses:

```text
SUCCEEDED
FAILED_BUSINESS
FAILED_TECHNICAL
```

When a callback is accepted, Gateway sets `completed_at`, updates `result` or `error`, and writes an `execution_callback` workflow event.

## Current Integration Note

During Day 11 E2E testing, Robot Framework suites were not yet integrated in the repo, so dispatch produced `robot_dispatch_failed` events. Manual callbacks were used to verify Gateway callback behavior and dashboard-ready terminal records.

## Troubleshooting

| Symptom | Likely Cause | Fix |
|---|---|---|
| localhost refused to connect | Uvicorn is not running | Run `uvicorn gateway.main:app --reload --port 8000` |
| 422 from POST /jobs | Missing required payload field | Compare payload with `docs/api_contract.md` |
| Job remains RUNNING | Robot did not callback | Check robot logs and callback URL |
| FAILED_TECHNICAL robot file not found | Missing `rpa/*.robot` file | Coordinate with RPA lead or add the expected suite |
| Git cannot restore workflow.db | Server still holds SQLite file | Stop Uvicorn and retry |
