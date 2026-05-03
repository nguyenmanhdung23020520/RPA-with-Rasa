# Dashboard Data Contract

This document defines the stable data contract between the FastAPI Automation Gateway and the Streamlit KPI Dashboard.

## Data Source

The dashboard reads from the SQLite database:

```text
data/processed/workflow.db
```

The dashboard should treat this database as read-only.

## Tables

### jobs

Primary table for job-level KPI metrics.

| Column | Type | Description |
|---|---|---|
| job_id | TEXT | Primary identifier for one automation job |
| job_type | TEXT | One of refund_request, ticket_creation, kpi_report_request |
| sender_id | TEXT | User/session id from Rasa |
| payload | TEXT | JSON string containing job-specific input |
| status | TEXT | Current job lifecycle status |
| idempotency_key | TEXT | Unique key used to prevent duplicate jobs |
| correlation_id | TEXT | Trace id across Rasa, Gateway, and RPA |
| created_at | TEXT | ISO timestamp when job was accepted |
| updated_at | TEXT | ISO timestamp when job was last updated |
| completed_at | TEXT | ISO timestamp when job reached terminal status; nullable |
| retry_count | INTEGER | Number of retries attempted |
| result | TEXT | JSON string containing success metadata; nullable |
| error | TEXT | JSON string containing error metadata; nullable |

### workflow_events

Audit trail table for workflow-level events.

| Column | Type | Description |
|---|---|---|
| event_id | TEXT | Primary identifier for one workflow event |
| job_id | TEXT | Job id associated with this event |
| step_name | TEXT | Logical step name, e.g. job_created, robot_dispatch_failed, execution_callback |
| actor | TEXT | Component that emitted the event, e.g. gateway or rpa |
| status | TEXT | Status at this event |
| started_at | TEXT | ISO timestamp when the event started |
| ended_at | TEXT | ISO timestamp when the event ended; nullable |
| message | TEXT | Human-readable event detail |

## Stable Status Values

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

## KPI Queries

### Total Jobs

```sql
SELECT COUNT(*) AS total_jobs
FROM jobs;
```

### Success Rate

```sql
SELECT
  CASE
    WHEN COUNT(*) = 0 THEN 0
    ELSE 100.0 * SUM(CASE WHEN status = 'SUCCEEDED' THEN 1 ELSE 0 END) / COUNT(*)
  END AS success_rate
FROM jobs;
```

### Error Rate

```sql
SELECT
  CASE
    WHEN COUNT(*) = 0 THEN 0
    ELSE 100.0 * SUM(CASE WHEN status IN ('FAILED_BUSINESS', 'FAILED_TECHNICAL') THEN 1 ELSE 0 END) / COUNT(*)
  END AS error_rate
FROM jobs;
```

### Jobs By Type And Status

```sql
SELECT job_type, status, COUNT(*) AS count
FROM jobs
GROUP BY job_type, status
ORDER BY job_type, status;
```

### Average Cycle Time By Job Type

```sql
SELECT
  job_type,
  AVG(strftime('%s', completed_at) - strftime('%s', created_at)) AS avg_cycle_seconds
FROM jobs
WHERE completed_at IS NOT NULL
GROUP BY job_type
ORDER BY job_type;
```

### Recent Jobs

```sql
SELECT
  job_id,
  job_type,
  status,
  created_at,
  completed_at,
  result,
  error
FROM jobs
ORDER BY created_at DESC
LIMIT 20;
```

### Workflow Event Timeline

```sql
SELECT
  job_id,
  step_name,
  actor,
  status,
  started_at,
  ended_at,
  message
FROM workflow_events
ORDER BY started_at ASC;
```

## Recommended Dashboard Metrics

The Streamlit dashboard should show at minimum:

| Metric | Source |
|---|---|
| Total Jobs | COUNT(*) from jobs |
| Success Rate | SUCCEEDED / all jobs |
| Error Rate | FAILED_BUSINESS + FAILED_TECHNICAL / all jobs |
| Average Cycle Time | completed_at - created_at |
| Jobs By Type/Status | GROUP BY job_type, status |
| Recent Jobs | Last 20 rows from jobs |

## Python Read Example

```python
import sqlite3
import pandas as pd

DB_PATH = "data/processed/workflow.db"

conn = sqlite3.connect(DB_PATH)
jobs = pd.read_sql_query("SELECT * FROM jobs", conn)
events = pd.read_sql_query("SELECT * FROM workflow_events", conn)
```

## Notes For Dashboard Implementation

- Do not rename database columns without Gateway owner approval.
- Treat `payload`, `result`, and `error` as JSON strings when reading directly from SQLite.
- Use `completed_at IS NOT NULL` when computing cycle time.
- A job may have intermediate failure events such as `robot_dispatch_failed` during integration testing, while the final job status can still be `SUCCEEDED` after a manual callback.
- For final demo metrics, prefer a clean seeded DB with one successful job per live flow.
