from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from .clock import Clock
from .rng import draw


@dataclass
class OutboundMessage:
    case_id: str
    customer_id: str
    channel: str
    language: str
    template_id: str
    body: str
    variables: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class CommsResult:
    ok: bool
    status: str
    message_id: str | None = None
    detail: str = ""


class CommsChannel(Protocol):
    def send(self, msg: OutboundMessage, idempotency_key: str) -> CommsResult: ...


class SimulatedComms:
    provenance = "SIMULATED"

    def __init__(self, seed: int, clock: Clock) -> None:
        self.seed = seed
        self.clock = clock
        self.sent: list[OutboundMessage] = []
        self.hard_fail_rate = 0.006
        self.unconfirmed_rate = 0.010
        self.force_failure = False

    def send(self, msg: OutboundMessage, idempotency_key: str) -> CommsResult:
        if self.force_failure:
            return CommsResult(
                ok=False, status="failed", detail="notification provider unavailable"
            )
        u = draw(self.seed, "comms:send", idempotency_key)
        if u < self.hard_fail_rate:
            return CommsResult(
                ok=False, status="failed", detail="notification provider rejected the message"
            )
        message_id = "msg_" + idempotency_key[:12]
        self.sent.append(msg)
        if u < self.hard_fail_rate + self.unconfirmed_rate:
            return CommsResult(
                ok=True,
                status="delivery_unconfirmed",
                message_id=message_id,
                detail="dispatched but no delivery confirmation within SLA",
            )
        return CommsResult(ok=True, status="delivered", message_id=message_id, detail="delivered")
