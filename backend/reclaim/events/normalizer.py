from __future__ import annotations

import hashlib
import logging
from datetime import datetime
from typing import Any

from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db.models import EventDedupe, EventRow
from .catalogue import SUBJECT_TYPE_BY_EVENT
from .schemas import CanonicalEvent, EventQuarantine, ProcessingResult, RawEvent

log = logging.getLogger(__name__)


class NormalizationError(Exception):
    def __init__(self, error: str, raw: dict[str, Any]) -> None:
        self.error = error
        self.raw = raw
        super().__init__(error)


def _trace_id(event_id: str) -> str:
    return "trc_" + hashlib.sha256(event_id.encode()).hexdigest()[:10]


def normalize(raw: dict[str, Any], now: datetime) -> CanonicalEvent:
    try:
        parsed = RawEvent.model_validate(raw)
    except ValidationError as exc:
        raise NormalizationError(_compact_error(exc), raw) from exc
    expected = SUBJECT_TYPE_BY_EVENT[parsed.event_type]
    if parsed.subject.type != expected:
        raise NormalizationError(
            f"subject.type must be '{expected}' for {parsed.event_type.value}", raw
        )
    return CanonicalEvent(
        event_id=parsed.event_id,
        event_type=parsed.event_type,
        occurred_at=parsed.occurred_at,
        received_at=parsed.received_at or now,
        merchant_id=parsed.merchant_id,
        provenance=parsed.provenance,
        schema_version=parsed.schema_version,
        subject_type=parsed.subject.type,
        subject_id=parsed.subject.id,
        actor=parsed.actor,
        payload=parsed.payload,
        trace_id=parsed.trace_id or _trace_id(parsed.event_id),
        batch_run_id=parsed.batch_run_id,
    )


def _compact_error(exc: ValidationError) -> str:
    parts = []
    for err in exc.errors()[:4]:
        loc = ".".join(str(p) for p in err["loc"])
        parts.append(f"{loc}: {err['msg']}")
    return "; ".join(parts)


class EventStore:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.quarantined: list[EventQuarantine] = []

    def next_seq(self) -> int:
        current = self.session.execute(
            select(EventRow.seq).order_by(EventRow.seq.desc()).limit(1)
        ).scalar()
        return int(current or 0) + 1

    def seen(self, event_id: str) -> ProcessingResult | None:
        row = self.session.get(EventDedupe, event_id)
        if row is None:
            return None
        stored = dict(row.result_ref or {})
        stored["deduped"] = True
        stored.setdefault("event_id", event_id)
        stored["note"] = "Duplicate event; no action taken."
        return ProcessingResult.model_validate(stored)

    def record(self, event: CanonicalEvent, seq: int) -> None:
        self.session.add(
            EventRow(
                event_id=event.event_id,
                seq=seq,
                merchant_id=event.merchant_id,
                event_type=event.event_type.value,
                occurred_at=event.occurred_at,
                received_at=event.received_at,
                provenance=event.provenance.value,
                schema_version=event.schema_version,
                subject_type=event.subject_type,
                subject_id=event.subject_id,
                actor=event.actor,
                payload=event.payload,
                trace_id=event.trace_id,
                batch_run_id=event.batch_run_id,
            )
        )

    def commit_dedupe(self, event: CanonicalEvent, result: ProcessingResult) -> None:
        payload = result.model_dump(mode="json")
        payload.pop("deduped", None)
        payload.pop("note", None)
        self.session.merge(
            EventDedupe(
                event_id=event.event_id,
                first_seen_at=event.received_at,
                result_ref=payload,
            )
        )

    def quarantine(self, err: NormalizationError, now: datetime) -> None:
        self.quarantined.append(
            EventQuarantine(raw=err.raw, error=err.error, received_at=now)
        )
        log.warning("event quarantined: %s", err.error)
