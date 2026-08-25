from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Protocol

from ..domain.enums import FailureClass, FailureCode, Rail
from ..domain.rails import BASE_RETRY_SUCCESS, FAILURE_CODE_CLASS, capability
from .clock import Clock
from .outage import OutageSchedule
from .rng import clamp, draw, draw_int, draw_lognormal

TERMINAL_PAYMENT_STATES = frozenset({"captured", "refunded", "disputed", "cancelled"})

OUTCOME_TYPES: tuple[str, ...] = (
    "success",
    "transient_failure",
    "permanent_failure",
    "insufficient_funds",
    "invalid_payment_method",
    "bank_decline",
    "timeout",
    "gateway_outage",
    "repeated_failure",
    "delayed_success",
    "customer_action_required",
    "subscription_renewal",
    "checkout_abandonment",
)


@dataclass(frozen=True)
class PaymentTruth:
    payment_id: str
    status: str
    amount_paise: int
    rail: str
    captured_at: datetime | None = None
    updated_at: datetime | None = None

    @property
    def is_terminal(self) -> bool:
        return self.status in TERMINAL_PAYMENT_STATES


@dataclass(frozen=True)
class RailResult:
    ok: bool
    outcome_type: str
    failure_code: str | None = None
    failure_class: str | None = None
    latency_ms: int = 0
    detail: str = ""
    captured_at: datetime | None = None
    scheduled_for: datetime | None = None
    link_url: str | None = None
    idempotent_replay: bool = False
    unknown: bool = False


@dataclass(frozen=True)
class GatewayHealth:
    gateway_id: str
    rail: str
    window_minutes: int
    attempts: int
    failures: int
    failure_rate: float
    baseline_rate: float
    health_score: float
    z_score: float
    top_failure_code: str | None


@dataclass
class RetryContext:
    payment_id: str
    rail: str
    gateway_id: str
    failure_code: str
    attempt_number: int
    customer_reliability: float = 0.5
    gateway_health: float = 1.0
    contacts_7d: int = 0
    retries_7d: int = 0
    delay_minutes: float = 0.0
    at: datetime | None = None


@dataclass
class LinkRequest:
    case_id: str
    payment_id: str | None
    amount_paise: int
    expires_at: datetime | None = None
    metadata: dict[str, object] = field(default_factory=dict)


class PaymentRail(Protocol):
    def get_payment(self, payment_id: str) -> PaymentTruth: ...

    def retry_payment(self, ctx: RetryContext, idempotency_key: str) -> RailResult: ...

    def create_payment_link(self, req: LinkRequest, idempotency_key: str) -> RailResult: ...

    def get_gateway_health(self, gateway_id: str, rail: str, window_minutes: int) -> GatewayHealth: ...


def payday_multiplier(at: datetime) -> float:
    day = at.day
    if day <= 3 or day >= 25:
        return 1.55
    if 4 <= day <= 7:
        return 1.15
    return 0.88


def delay_multiplier(failure_code: str, delay_minutes: float) -> float:
    code = FailureCode(failure_code) if failure_code in FailureCode.__members__.values() else None
    cls = FAILURE_CODE_CLASS.get(code) if code else None
    if cls is FailureClass.TRANSIENT:
        if delay_minutes < 5:
            return 0.92
        if delay_minutes <= 90:
            return 1.22
        if delay_minutes <= 360:
            return 1.02
        return 0.78
    if code in (FailureCode.INSUFFICIENT_FUNDS, FailureCode.LIMIT_EXCEEDED):
        if delay_minutes >= 360:
            return 1.30
        if delay_minutes >= 60:
            return 1.12
        return 0.85
    return 1.0


def retry_success_probability(ctx: RetryContext, at: datetime) -> float:
    base = BASE_RETRY_SUCCESS.get(FailureCode(ctx.failure_code), 0.25) if _known(ctx.failure_code) else 0.25
    p = base
    p *= 0.65 + 0.70 * clamp(ctx.customer_reliability)
    p *= 0.40 + 0.60 * clamp(ctx.gateway_health)
    p *= 0.72 ** max(0, ctx.attempt_number - 1)
    p *= delay_multiplier(ctx.failure_code, ctx.delay_minutes)
    if ctx.failure_code == FailureCode.INSUFFICIENT_FUNDS.value:
        p *= payday_multiplier(at)
    if not capability(ctx.rail).supports_server_retry:
        p *= 0.35
    return clamp(p, 0.0, 0.95)


def _known(code: str) -> bool:
    return code in {c.value for c in FailureCode}


class SimulatedRail:
    provenance = "SIMULATED"

    def __init__(
        self,
        seed: int,
        clock: Clock,
        outages: OutageSchedule,
        truth_lookup: Callable[[str], PaymentTruth],
        health_lookup: Callable[[str, str, int], GatewayHealth] | None = None,
    ) -> None:
        self.seed = seed
        self.clock = clock
        self.outages = outages
        self._truth_lookup = truth_lookup
        self._health_lookup = health_lookup
        self.calls: list[tuple[str, str]] = []
        self.fail_rate = 0.0
        self.timeout_rate = 0.0

    def get_payment(self, payment_id: str) -> PaymentTruth:
        self.calls.append(("get_payment", payment_id))
        return self._truth_lookup(payment_id)

    def retry_payment(self, ctx: RetryContext, idempotency_key: str) -> RailResult:
        self.calls.append(("retry_payment", ctx.payment_id))
        at = ctx.at or self.clock.now()
        latency = draw_int(self.seed, "rail:latency", 120, 2400, ctx.payment_id, ctx.attempt_number)

        if self.timeout_rate > 0 and draw(
            self.seed, "chaos:timeout", ctx.payment_id, ctx.attempt_number
        ) < self.timeout_rate:
            return RailResult(
                ok=False,
                outcome_type="timeout",
                failure_code=FailureCode.GATEWAY_TIMEOUT.value,
                failure_class=FailureClass.UNKNOWN.value,
                latency_ms=8000,
                detail="rail did not respond; outcome UNKNOWN",
                unknown=True,
            )
        if self.fail_rate > 0 and draw(
            self.seed, "chaos:rail500", ctx.payment_id, ctx.attempt_number
        ) < self.fail_rate:
            return RailResult(
                ok=False,
                outcome_type="transient_failure",
                failure_code=FailureCode.NETWORK_ERROR.value,
                failure_class=FailureClass.TRANSIENT.value,
                latency_ms=latency,
                detail="rail returned 500",
            )

        intensity, outage = self.outages.intensity(ctx.gateway_id, ctx.rail, at)
        if intensity > 0:
            fail_prob = 0.60 + 0.25 * intensity
            if draw(self.seed, "rail:outage", ctx.payment_id, ctx.attempt_number) < fail_prob:
                return RailResult(
                    ok=False,
                    outcome_type="gateway_outage",
                    failure_code=(outage.failure_code.value if outage else FailureCode.GATEWAY_DEGRADED.value),
                    failure_class=FailureClass.SYSTEMIC.value,
                    latency_ms=latency + 3000,
                    detail="gateway degraded",
                )

        p = retry_success_probability(ctx, at)
        u = draw(self.seed, "rail:retry", ctx.payment_id, ctx.attempt_number)
        if u < p:
            return RailResult(
                ok=True,
                outcome_type="success",
                latency_ms=latency,
                detail="captured on retry",
                captured_at=at,
            )
        code = FailureCode(ctx.failure_code) if _known(ctx.failure_code) else FailureCode.DO_NOT_HONOUR
        cls = FAILURE_CODE_CLASS[code]
        outcome = {
            FailureClass.TRANSIENT: "transient_failure",
            FailureClass.PERMANENT: "permanent_failure",
            FailureClass.CUSTOMER_ACTION_REQUIRED: "customer_action_required",
            FailureClass.SYSTEMIC: "gateway_outage",
            FailureClass.UNKNOWN: "repeated_failure",
        }[cls]
        if code is FailureCode.INSUFFICIENT_FUNDS:
            outcome = "insufficient_funds"
        elif code in (FailureCode.CARD_EXPIRED, FailureCode.INVALID_VPA):
            outcome = "invalid_payment_method"
        elif code is FailureCode.DO_NOT_HONOUR:
            outcome = "bank_decline"
        elif code is FailureCode.GATEWAY_TIMEOUT:
            outcome = "timeout"
        if ctx.attempt_number >= 3:
            outcome = "repeated_failure"
        return RailResult(
            ok=False,
            outcome_type=outcome,
            failure_code=code.value,
            failure_class=cls.value,
            latency_ms=latency,
            detail=f"retry {ctx.attempt_number} declined",
        )

    def create_payment_link(self, req: LinkRequest, idempotency_key: str) -> RailResult:
        self.calls.append(("create_payment_link", req.case_id))
        suffix = idempotency_key[:12]
        return RailResult(
            ok=True,
            outcome_type="success",
            latency_ms=draw_int(self.seed, "rail:link_latency", 40, 400, req.case_id),
            detail="payment link created",
            link_url=f"https://pay.simulated.reclaim/{suffix}",
        )

    def get_gateway_health(self, gateway_id: str, rail: str, window_minutes: int) -> GatewayHealth:
        if self._health_lookup is not None:
            return self._health_lookup(gateway_id, rail, window_minutes)
        return GatewayHealth(
            gateway_id=gateway_id,
            rail=rail,
            window_minutes=window_minutes,
            attempts=0,
            failures=0,
            failure_rate=0.0,
            baseline_rate=0.021,
            health_score=1.0,
            z_score=0.0,
            top_failure_code=None,
        )

    def schedule_delay(self, payment_id: str, attempt: int) -> timedelta:
        minutes = draw_lognormal(self.seed, "rail:delay", 3.4, 0.9, payment_id, attempt)
        return timedelta(minutes=min(720.0, max(8.0, minutes)))


class RazorpayTestModeRail:
    provenance = "MOCKED"
    implemented = False

    def _fail(self) -> None:
        raise NotImplementedError(
            "RazorpayTestModeRail is NOT_IMPLEMENTED. RECLAIM has never called a Razorpay API. "
            "This adapter exists to show the boundary, not to claim an integration."
        )

    def get_payment(self, payment_id: str) -> PaymentTruth:
        self._fail()
        raise AssertionError

    def retry_payment(self, ctx: RetryContext, idempotency_key: str) -> RailResult:
        self._fail()
        raise AssertionError

    def create_payment_link(self, req: LinkRequest, idempotency_key: str) -> RailResult:
        self._fail()
        raise AssertionError

    def get_gateway_health(self, gateway_id: str, rail: str, window_minutes: int) -> GatewayHealth:
        self._fail()
        raise AssertionError
