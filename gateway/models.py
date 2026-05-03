from enum import StrEnum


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
