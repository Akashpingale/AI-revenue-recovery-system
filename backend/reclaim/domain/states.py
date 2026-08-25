from __future__ import annotations

from .enums import ACTIVE_CASE_STATES, TERMINAL_CASE_STATES, CaseState

S = CaseState

EXPLICIT_TRANSITIONS: dict[CaseState, frozenset[CaseState]] = {
    S.DETECTED: frozenset({S.QUALIFIED, S.NON_RECOVERABLE}),
    S.QUALIFIED: frozenset({S.DIAGNOSED, S.NON_RECOVERABLE}),
    S.DIAGNOSED: frozenset({S.ACTION_SELECTED, S.NON_RECOVERABLE}),
    S.ACTION_SELECTED: frozenset({S.POLICY_CHECKED, S.NON_RECOVERABLE}),
    S.POLICY_CHECKED: frozenset(
        {S.EXECUTING, S.AWAITING_APPROVAL, S.POLICY_BLOCKED, S.WAITING, S.ESCALATED}
    ),
    S.AWAITING_APPROVAL: frozenset({S.EXECUTING, S.EXPIRED, S.POLICY_BLOCKED}),
    S.EXECUTING: frozenset({S.WAITING, S.POLICY_BLOCKED, S.RECOVERED}),
    S.WAITING: frozenset({S.RECOVERED, S.DIAGNOSED, S.EXPIRED, S.ESCALATED, S.WAITING}),
    S.ESCALATED: frozenset({S.DIAGNOSED, S.RECOVERED}),
    S.RECOVERED: frozenset(),
    S.EXPIRED: frozenset(),
    S.POLICY_BLOCKED: frozenset({S.DIAGNOSED}),
    S.NON_RECOVERABLE: frozenset(),
}

UNIVERSAL_TARGETS: frozenset[CaseState] = frozenset(
    {S.NON_RECOVERABLE, S.EXPIRED, S.ESCALATED}
)

INITIAL_STATE = S.DETECTED


class IllegalTransition(Exception):
    def __init__(self, from_state: CaseState | None, to_state: CaseState, trigger: str) -> None:
        self.from_state = from_state
        self.to_state = to_state
        self.trigger = trigger
        super().__init__(f"illegal transition {from_state} -> {to_state} via {trigger}")


def is_legal(from_state: CaseState | None, to_state: CaseState) -> bool:
    if from_state is None:
        return to_state is INITIAL_STATE
    if from_state in TERMINAL_CASE_STATES and from_state not in (
        S.ESCALATED,
        S.POLICY_BLOCKED,
    ):
        return False
    if to_state in UNIVERSAL_TARGETS:
        return True
    if to_state is S.WAITING and from_state in ACTIVE_CASE_STATES:
        return True
    return to_state in EXPLICIT_TRANSITIONS.get(from_state, frozenset())


def legal_targets(from_state: CaseState | None) -> frozenset[CaseState]:
    return frozenset(s for s in CaseState if is_legal(from_state, s))


LOOP_STAGES: tuple[str, ...] = (
    "DETECT",
    "QUALIFY",
    "DIAGNOSE",
    "PREDICT",
    "DECIDE",
    "POLICY",
    "EXECUTE",
    "OBSERVE",
    "ADAPT",
    "STOP",
    "MEASURE",
    "LEARN",
)

STATE_TO_LOOP_STAGE: dict[CaseState, int] = {
    S.DETECTED: 1,
    S.QUALIFIED: 2,
    S.DIAGNOSED: 4,
    S.ACTION_SELECTED: 5,
    S.POLICY_CHECKED: 6,
    S.AWAITING_APPROVAL: 6,
    S.EXECUTING: 7,
    S.WAITING: 8,
    S.RECOVERED: 12,
    S.ESCALATED: 10,
    S.EXPIRED: 11,
    S.POLICY_BLOCKED: 10,
    S.NON_RECOVERABLE: 10,
}
