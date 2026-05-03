# API Contract between Rasa and Automation Gateway

## Shared Job Types

Rasa will send only these job_type values:

- refund_request
- ticket_creation
- kpi_report_request

## Service Ports

- Rasa API: 5005
- Rasa Action Server: 5055
- FastAPI Gateway: 8000
- Streamlit Dashboard: 8501

## POST /api/v1/jobs

### Request Fields

| Field | Type | Required | Description |
|---|---|---|---|
| job_type | string | yes | One of refund_request, ticket_creation, kpi_report_request |
| sender_id | string | yes | User/session ID from Rasa |
| payload | object | yes | Business data for the job |
| idempotency_key | string | yes | Key to avoid duplicated jobs |
| correlation_id | string | yes | UUID for tracing the request |

### Request Example: refund_request

```json
{
  "job_type": "refund_request",
  "sender_id": "user_001",
  "payload": {
    "order_id": "ORD-001",
    "reason": "product damaged"
  },
  "idempotency_key": "sha256(job_type:sender_id:payload)",
  "correlation_id": "uuid-v4"
}
```

