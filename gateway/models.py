from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class JobType(StrEnum):
    REFUND_REQUEST = "refund_request"
    TICKET_CREATION = "ticket_creation"
    KPI_REPORT_REQUEST = "kpi_report_request"


class JobStatus(StrEnum):
    QUEUED = "QUEUED"
    DISPATCHED = "DISPATCHED"
    RUNNING = "RUNNING"
    SUCCEEDED = "SUCCEEDED"
    FAILED_BUSINESS = "FAILED_BUSINESS"
    FAILED_TECHNICAL = "FAILED_TECHNICAL"


class TerminalJobStatus(StrEnum):
    SUCCEEDED = "SUCCEEDED"
    FAILED_BUSINESS = "FAILED_BUSINESS"
    FAILED_TECHNICAL = "FAILED_TECHNICAL"


class JobCreate(BaseModel):
    job_type: JobType
    sender_id: str = Field(..., min_length=1)
    payload: dict[str, Any]
    idempotency_key: str = Field(..., min_length=1)
    correlation_id: str = Field(..., min_length=1)


class JobAccepted(BaseModel):
    job_id: str
    status: JobStatus
    message: str


class JobRecord(BaseModel):
    job_id: str
    job_type: JobType
    sender_id: str
    payload: dict[str, Any]
    status: JobStatus
    idempotency_key: str
    correlation_id: str
    created_at: str
    updated_at: str
    completed_at: str | None = None
    retry_count: int = 0
    result: dict[str, Any] | None = None
    error: dict[str, Any] | None = None


class CallbackPayload(BaseModel):
    job_id: str = Field(..., min_length=1)
    status: TerminalJobStatus
    result: dict[str, Any] | None = None
    error: dict[str, Any] | None = None


class CallbackAck(BaseModel):
    job_id: str
    acknowledged: bool
    message: str
