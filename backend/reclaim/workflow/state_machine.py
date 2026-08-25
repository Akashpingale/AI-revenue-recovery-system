from __future__ import annotations

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..audit.chain import AuditLog
from ..db.models import CaseStateTransition, RecoveryCase
from ..domain.enums import (
    TERMINAL_CASE_STATES,
    Actor,
    CaseState,
    StopReason,
)
from ..domain.states import IllegalTransition, is_legal


class CaseStateMachine:
    def __init__(self, session: Session, audit: AuditLog) -> None:
        self.session = session
        self.audit = audit

    def _next_seq(self, case_id: str) -> int:
        current = self.session.execute(
            select(func.max(CaseStateTransition.seq)).where(
                CaseStateTransition.case_id == case_id
            )
        ).scalar()
        return int(current or 0) + 1

    def open(
        self,
        case: RecoveryCase,
        *,
        at: datetime,
        trigger: str,
        reason: str | None = None,
    ) -> None:
        case.state = CaseState.DETECTED.value
        self._record(case, None, CaseState.DETECTED, trigger, reason, Actor.SYSTEM, at)

    def transition(
        self,
        case: RecoveryCase,
        to: CaseState,
        *,
        trigger: str,
        actor: Actor,
        at: datetime,
        reason: str | None = None,
        stop_reason: StopReason | None = None,
        policy_version: int | None = None,
    ) -> None:
        from_state = CaseState(case.state) if case.state else None
        if not is_legal(from_state, to):
            self.audit.append(
                merchant_id=case.merchant_id,
                case_id=case.id,
                event="ILLEGAL_TRANSITION",
                actor=Actor.SYSTEM,
                ts=at,
                reason=f"illegal transition {from_state} -> {to} via {trigger}",
                policy_version=policy_version,
            )
            case.state = CaseState.ESCALATED.value
            case.stop_reason = StopReason.HUMAN_ESCALATION_REQUIRED.value
            case.closed_at = at
            self._record(
                case,
                from_state,
                CaseState.ESCALATED,
                "illegal_transition_guard",
                f"attempted {to.value}",
                Actor.SYSTEM,
                at,
            )
            raise IllegalTransition(from_state, to, trigger)

        case.state = to.value
        if stop_reason is not None:
            case.stop_reason = stop_reason.value
        if to in TERMINAL_CASE_STATES:
            case.closed_at = at
        elif to is CaseState.DIAGNOSED:
            case.closed_at = None
        self._record(case, from_state, to, trigger, reason, actor, at)
        self.audit.append(
            merchant_id=case.merchant_id,
            case_id=case.id,
            event=f"STATE_{to.value}",
            actor=actor,
            ts=at,
            reason=reason or (stop_reason.value if stop_reason else None),
            policy_version=policy_version,
            decision={
                "from_state": from_state.value if from_state else None,
                "to_state": to.value,
                "trigger": trigger,
                "stop_reason": stop_reason.value if stop_reason else None,
            },
        )

    def _record(
        self,
        case: RecoveryCase,
        from_state: CaseState | None,
        to: CaseState,
        trigger: str,
        reason: str | None,
        actor: Actor,
        at: datetime,
    ) -> None:
        self.session.add(
            CaseStateTransition(
                case_id=case.id,
                seq=self._next_seq(case.id),
                from_state=from_state.value if from_state else None,
                to_state=to.value,
                trigger=trigger,
                reason=reason,
                actor=str(actor),
                at=at,
            )
        )
