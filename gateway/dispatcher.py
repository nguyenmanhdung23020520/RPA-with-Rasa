import os
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from gateway.job_store import JobStore
from gateway.models import JobStatus
from gateway.database import DB_PATH

ROBOT_BY_JOB_TYPE = {
    "refund_request": "rpa/refund_robot.robot",
    "ticket_creation": "rpa/ticket_robot.robot",
    "kpi_report_request": "rpa/kpi_robot.robot",
}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_event_id() -> str:
    return f"EVT-{uuid4().hex[:12].upper()}"


def callback_url() -> str:
    return os.getenv(
        "GATEWAY_CALLBACK_URL",
        "http://localhost:8000/api/v1/callbacks/executions",
    )


def should_dispatch() -> bool:
    return os.getenv("GATEWAY_DISABLE_DISPATCH", "0") != "1"


def dispatch_job(job_id: str, db_path: Path) -> None:
    store = JobStore(db_path)
    job = store.get_job(job_id)

    if job is None:
        return

    if not should_dispatch():
        return

    robot_path = ROBOT_BY_JOB_TYPE.get(job["job_type"])
    if robot_path is None:
        mark_failed(store, job_id, f"Unsupported job_type: {job['job_type']}")
        return

    robot_file = Path(robot_path)
    if not robot_file.exists():
        mark_failed(store, job_id, f"Robot file not found: {robot_path}")
        return

    if shutil.which("robot") is None:
        mark_failed(store, job_id, "Robot Framework command not found: robot")
        return

    now = utc_now()
    store.update_job_status(job_id, JobStatus.DISPATCHED.value, updated_at=now)
    store.append_event(
        {
            "event_id": new_event_id(),
            "job_id": job_id,
            "step_name": "job_dispatched",
            "actor": "gateway",
            "status": JobStatus.DISPATCHED.value,
            "started_at": now,
            "ended_at": now,
            "message": f"Dispatching {job['job_type']} to {robot_path}",
        }
    )

    now = utc_now()
    store.update_job_status(job_id, JobStatus.RUNNING.value, updated_at=now)
    store.append_event(
        {
            "event_id": new_event_id(),
            "job_id": job_id,
            "step_name": "robot_started",
            "actor": "gateway",
            "status": JobStatus.RUNNING.value,
            "started_at": now,
            "ended_at": now,
            "message": "Robot process started",
        }
    )

    command = build_robot_command(job, robot_path)

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=False,
    )

    latest_job = store.get_job(job_id)
    if latest_job is not None and latest_job["status"] in {
        JobStatus.SUCCEEDED.value,
        JobStatus.FAILED_BUSINESS.value,
        JobStatus.FAILED_TECHNICAL.value,
    }:
        return

    if result.returncode != 0:
        mark_failed(
            store,
            job_id,
            "Robot process failed",
            result={
                "returncode": result.returncode,
                "stdout": result.stdout[-2000:],
                "stderr": result.stderr[-2000:],
            },
        )


def build_robot_command(job: dict, robot_path: str) -> list[str]:
    payload = job["payload"]

    command = [
        "robot",
        "--variable",
        f"JOB_ID:{job['job_id']}",
        "--variable",
        f"CALLBACK_URL:{callback_url()}",
    ]

    if job["job_type"] == "refund_request":
        command.extend(
            [
                "--variable",
                f"ORDER_ID:{payload.get('order_id', '')}",
                "--variable",
                f"REASON:{payload.get('reason', '')}",
            ]
        )
        
    if job["job_type"] == "ticket_creation":
        command.extend(
            [
                "--variable",
                f"CATEGORY:{payload.get('category', '')}",
                "--variable",
                f"PRIORITY:{payload.get('priority', '')}",
                "--variable",
                f"DESCRIPTION:{payload.get('description', '')}",
            ]
        )
        
    if job["job_type"] == "kpi_report_request":
        command.extend(
            [
                "--variable",
                f"DATE_RANGE:{payload.get('date_range', '')}",
                "--variable",
                f"WORKFLOW_DB_PATH:{DB_PATH}",
            ]
        )

    command.append(robot_path)
    return command


def mark_failed(
    store: JobStore,
    job_id: str,
    message: str,
    result: dict | None = None,
) -> None:
    now = utc_now()
    store.update_job_status(
        job_id,
        JobStatus.FAILED_TECHNICAL.value,
        updated_at=now,
        completed_at=now,
        result=result,
        error={"message": message},
    )
    store.append_event(
        {
            "event_id": new_event_id(),
            "job_id": job_id,
            "step_name": "robot_dispatch_failed",
            "actor": "gateway",
            "status": JobStatus.FAILED_TECHNICAL.value,
            "started_at": now,
            "ended_at": now,
            "message": message,
        }
    )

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
