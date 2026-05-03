# AI Agent for Business Process Automation with RPA

Demo-grade system for combining a Rasa conversational agent, a FastAPI Automation Gateway, Robot Framework RPA suites, SQLite workflow logging, and a Streamlit KPI dashboard.

## Repository Layout

```text
chatbot/                Rasa assistant files
gateway/                FastAPI Automation Gateway
data/processed/         SQLite workflow database
docs/                   API, dashboard, and integration documentation
requirements-app.txt    Gateway/RPA/dashboard dependencies
requirements-rasa.txt   Rasa dependencies
```

## Gateway Quick Start

From PowerShell:

```powershell
cd C:\RPA-with-Rasa
python -m venv .venv-app
.\.venv-app\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements-app.txt
python -c "from gateway.database import init_db; init_db()"
uvicorn gateway.main:app --reload --port 8000
```

Health check:

```powershell
curl http://localhost:8000/healthz
```

Swagger/OpenAPI docs:

```text
http://localhost:8000/docs
```

## Gateway Test Command

```powershell
python -m pytest -q gateway/tests/test_jobs_api.py
```

## Key Gateway Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | /healthz | Service health check |
| POST | /api/v1/jobs | Create an automation job |
| GET | /api/v1/jobs/{job_id} | Read one job record |
| POST | /api/v1/callbacks/executions | Receive Robot Framework execution result |

## Documentation

| Document | Purpose |
|---|---|
| docs/api_contract.md | Canonical API payloads and SQLite schema |
| docs/gateway_architecture.md | Gateway lifecycle, dispatch, idempotency, troubleshooting |
| docs/dashboard_contract.md | SQL queries and DB contract for Streamlit dashboard |
| docs/bug_log.md | Day 11 integration bug bash notes |

## Live Job Types

```text
refund_request
ticket_creation
kpi_report_request
```
