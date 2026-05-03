import json
from pathlib import Path
from typing import Any

from gateway.database import DB_PATH, get_connection, init_db


class JobStore:
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        init_db(self.db_path)

    def create_job(self, job: dict[str, Any]) -> None:
        payload = json.dumps(job["payload"], ensure_ascii=False)

        with get_connection(self.db_path) as conn:
            conn.execute(
                """
                INSERT INTO jobs (
                    job_id, job_type, sender_id, payload, status,
                    idempotency_key, correlation_id, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    job["job_id"],
                    job["job_type"],
                    job["sender_id"],
                    payload,
                    job["status"],
                    job["idempotency_key"],
                    job["correlation_id"],
                    job["created_at"],
                    job["updated_at"],
                ),
            )
            conn.commit()

    def get_job(self, job_id: str) -> dict[str, Any] | None:
        with get_connection(self.db_path) as conn:
            row = conn.execute(
                "SELECT * FROM jobs WHERE job_id = ?",
                (job_id,),
            ).fetchone()

        if row is None:
            return None

        record = dict(row)
        record["payload"] = json.loads(record["payload"])
        record["result"] = json.loads(record["result"]) if record["result"] else None
        record["error"] = json.loads(record["error"]) if record["error"] else None
        return record

    def get_job_by_idempotency_key(self, idempotency_key: str) -> dict[str, Any] | None:
        with get_connection(self.db_path) as conn:
            row = conn.execute(
                "SELECT * FROM jobs WHERE idempotency_key = ?",
                (idempotency_key,),
            ).fetchone()

        if row is None:
            return None

        record = dict(row)
        record["payload"] = json.loads(record["payload"])
        record["result"] = json.loads(record["result"]) if record["result"] else None
        record["error"] = json.loads(record["error"]) if record["error"] else None
        return record

    def update_job_status(
        self,
        job_id: str,
        status: str,
        updated_at: str,
        completed_at: str | None = None,
        result: dict[str, Any] | None = None,
        error: dict[str, Any] | None = None,
    ) -> None:
        with get_connection(self.db_path) as conn:
            conn.execute(
                """
                UPDATE jobs
                SET status = ?,
                    updated_at = ?,
                    completed_at = COALESCE(?, completed_at),
                    result = COALESCE(?, result),
                    error = COALESCE(?, error)
                WHERE job_id = ?
                """,
                (
                    status,
                    updated_at,
                    completed_at,
                    json.dumps(result, ensure_ascii=False) if result is not None else None,
                    json.dumps(error, ensure_ascii=False) if error is not None else None,
                    job_id,
                ),
            )
            conn.commit()

    def append_event(self, event: dict[str, Any]) -> None:
        with get_connection(self.db_path) as conn:
            conn.execute(
                """
                INSERT INTO workflow_events (
                    event_id, job_id, step_name, actor, status,
                    started_at, ended_at, message
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event["event_id"],
                    event["job_id"],
                    event["step_name"],
                    event["actor"],
                    event["status"],
                    event["started_at"],
                    event.get("ended_at"),
                    event.get("message"),
                ),
            )
            conn.commit()

    def count_events_for_job(self, job_id: str) -> int:
        with get_connection(self.db_path) as conn:
            row = conn.execute(
                "SELECT COUNT(*) AS count FROM workflow_events WHERE job_id = ?",
                (job_id,),
            ).fetchone()

        return int(row["count"])
