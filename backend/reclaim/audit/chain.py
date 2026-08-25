from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import AGENT_VERSION
from ..db.models import AuditEvent
from ..domain.enums import Actor
from ..settings import code_sha

GENESIS_HASH = "0" * 64

CHAINED_FIELDS = (
    "merchant_id",
    "case_id",
    "seq",
    "ts",
    "actor",
    "event",
    "agent_version",
    "policy_version",
    "model_version",
    "code_sha",
    "input_snapshot",
    "decision",
    "reason",
    "confidence",
    "action",
    "policy_result",
    "execution_result",
    "outcome",
)


def canonical_json(payload: dict[str, Any]) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)


def row_hash(prev_hash: str, payload: dict[str, Any]) -> str:
    body = {k: payload.get(k) for k in CHAINED_FIELDS}
    return hashlib.sha256((prev_hash + canonical_json(body)).encode()).hexdigest()


@dataclass
class ChainVerification:
    intact: bool
    events: int
    broken_at: int | None
    detail: str | None


class AuditLog:
    def __init__(self, session: Session, model_version: str | None = None) -> None:
        self.session = session
        self.model_version = model_version
        row = session.execute(
            select(AuditEvent.seq, AuditEvent.hash).order_by(AuditEvent.seq.desc()).limit(1)
        ).first()
        self._seq = int(row[0]) if row else 0
        self._hash = str(row[1]) if row else GENESIS_HASH

    @property
    def head_hash(self) -> str:
        return self._hash

    @property
    def length(self) -> int:
        return self._seq

    def append(
        self,
        *,
        merchant_id: str,
        event: str,
        actor: Actor | str,
        ts: datetime,
        case_id: str | None = None,
        policy_version: int | None = None,
        reason: str | None = None,
        confidence: float | None = None,
        input_snapshot: dict[str, Any] | None = None,
        decision: dict[str, Any] | None = None,
        action: dict[str, Any] | None = None,
        policy_result: dict[str, Any] | None = None,
        execution_result: dict[str, Any] | None = None,
        outcome: dict[str, Any] | None = None,
    ) -> AuditEvent:
        self._seq += 1
        payload: dict[str, Any] = {
            "merchant_id": merchant_id,
            "case_id": case_id,
            "seq": self._seq,
            "ts": ts.isoformat(),
            "actor": str(actor),
            "event": event,
            "agent_version": AGENT_VERSION,
            "policy_version": policy_version,
            "model_version": self.model_version,
            "code_sha": code_sha(),
            "input_snapshot": input_snapshot or {},
            "decision": decision or {},
            "reason": reason,
            "confidence": confidence,
            "action": action or {},
            "policy_result": policy_result or {},
            "execution_result": execution_result or {},
            "outcome": outcome or {},
        }
        digest = row_hash(self._hash, payload)
        row = AuditEvent(
            merchant_id=merchant_id,
            case_id=case_id,
            seq=self._seq,
            ts=ts,
            actor=str(actor),
            event=event,
            agent_version=AGENT_VERSION,
            policy_version=policy_version,
            model_version=self.model_version,
            code_sha=code_sha(),
            input_snapshot=payload["input_snapshot"],
            decision=payload["decision"],
            reason=reason,
            confidence=confidence,
            action=payload["action"],
            policy_result=payload["policy_result"],
            execution_result=payload["execution_result"],
            outcome=payload["outcome"],
            prev_hash=self._hash,
            hash=digest,
        )
        self.session.add(row)
        self._hash = digest
        return row


def verify_chain(session: Session, limit: int | None = None) -> ChainVerification:
    stmt = select(AuditEvent).order_by(AuditEvent.seq.asc())
    if limit:
        stmt = stmt.limit(limit)
    prev = GENESIS_HASH
    count = 0
    expected_seq = 0
    for row in session.execute(stmt).scalars():
        count += 1
        expected_seq += 1
        if row.seq != expected_seq:
            return ChainVerification(
                intact=False,
                events=count,
                broken_at=row.seq,
                detail=f"sequence gap: expected {expected_seq}, found {row.seq}",
            )
        if row.prev_hash != prev:
            return ChainVerification(
                intact=False,
                events=count,
                broken_at=row.seq,
                detail="prev_hash does not match preceding row hash",
            )
        payload = {
            "merchant_id": row.merchant_id,
            "case_id": row.case_id,
            "seq": row.seq,
            "ts": row.ts.isoformat(),
            "actor": row.actor,
            "event": row.event,
            "agent_version": row.agent_version,
            "policy_version": row.policy_version,
            "model_version": row.model_version,
            "code_sha": row.code_sha,
            "input_snapshot": row.input_snapshot or {},
            "decision": row.decision or {},
            "reason": row.reason,
            "confidence": row.confidence,
            "action": row.action or {},
            "policy_result": row.policy_result or {},
            "execution_result": row.execution_result or {},
            "outcome": row.outcome or {},
        }
        recomputed = row_hash(prev, payload)
        if recomputed != row.hash:
            return ChainVerification(
                intact=False,
                events=count,
                broken_at=row.seq,
                detail="row hash does not match its contents (tampering detected)",
            )
        prev = row.hash
    return ChainVerification(intact=True, events=count, broken_at=None, detail=None)
