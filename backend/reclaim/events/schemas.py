from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from ..domain.enums import ProvenanceTag
from .catalogue import SUBJECT_TYPE_BY_EVENT, EventType


class EventSubject(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: str
    id: str


class RawEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_id: str
    event_type: EventType
    occurred_at: datetime
    merchant_id: str
    subject: EventSubject
    provenance: ProvenanceTag = ProvenanceTag.SIMULATED
    received_at: datetime | None = None
    schema_version: str = "1.0"
    actor: str = "gateway"
    payload: dict[str, Any] = Field(default_factory=dict)
    trace_id: str | None = None
    batch_run_id: str | None = None

    @field_validator("occurred_at", "received_at")
    @classmethod
    def _naive_utc(cls, v: datetime | None) -> datetime | None:
        if v is None:
            return None
        if v.tzinfo is not None:
            v = v.astimezone(timezone.utc).replace(tzinfo=None)
        return v


class CanonicalEvent(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    event_id: str
    event_type: EventType
    occurred_at: datetime
    received_at: datetime
    merchant_id: str
    provenance: ProvenanceTag
    schema_version: str
    subject_type: str
    subject_id: str
    actor: str
    payload: dict[str, Any]
    trace_id: str
    batch_run_id: str | None = None

    @property
    def expected_subject_type(self) -> str:
        return SUBJECT_TYPE_BY_EVENT[self.event_type]


class EventQuarantine(BaseModel):
    raw: dict[str, Any]
    error: str
    received_at: datetime


class ProcessingResult(BaseModel):
    event_id: str
    deduped: bool = False
    case_id: str | None = None
    state: str | None = None
    stop_reason: str | None = None
    note: str | None = None
    decision: dict[str, Any] | None = None
