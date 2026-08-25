from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from ..domain.enums import ActionType, Channel, FailureClass, Language, RiskCategory
from .rng import clamp, draw, draw_lognormal

BASE_CONVERSION: dict[ActionType, float] = {
    ActionType.SEND_PAYMENT_LINK: 0.42,
    ActionType.SEND_REMINDER: 0.26,
    ActionType.OFFER_PREAPPROVED_INCENTIVE: 0.48,
    ActionType.REQUEST_ALTERNATE_PAYMENT_METHOD: 0.34,
    ActionType.ESCALATE_TO_HUMAN: 0.55,
}

CHANNEL_MULTIPLIER: dict[str, float] = {
    Channel.WHATSAPP.value: 1.15,
    Channel.SMS.value: 1.00,
    Channel.EMAIL.value: 0.80,
    Channel.VOICE.value: 1.30,
}

AGING_RATE: dict[str, float] = {
    "0-7": 0.62,
    "8-30": 0.41,
    "31-60": 0.23,
    "60+": 0.11,
    "none": 0.41,
}


@dataclass
class ResponseContext:
    case_id: str
    attempt_no: int
    risk_category: str
    failure_class: str
    amount_paise: int
    engagement_score: float
    historical_success_rate: float
    contacts_7d: int
    fatigue_score: float
    intent_score: float
    aging_bucket: str
    preferred_language: str
    message_language: str
    alternate_methods: int


@dataclass(frozen=True)
class ResponseOutcome:
    paid: bool
    responded: bool
    declined: bool
    opted_out: bool
    at: datetime
    conversion_probability: float


def conversion_probability(action: ActionType, channel: str | None, ctx: ResponseContext) -> float:
    base = BASE_CONVERSION.get(action)
    if base is None:
        return 0.0
    p = base
    p *= 0.55 ** max(0, ctx.contacts_7d)
    p *= 0.60 + 0.80 * clamp(ctx.engagement_score)
    p *= 0.70 + 0.60 * clamp(ctx.historical_success_rate)
    if channel:
        p *= CHANNEL_MULTIPLIER.get(channel, 1.0)
    if ctx.risk_category == RiskCategory.C_CHECKOUT_ABANDONMENT.value:
        p *= 0.35 + 1.75 * clamp(ctx.intent_score)
    if ctx.risk_category in (
        RiskCategory.F_OVERDUE_INVOICE.value,
        RiskCategory.G_BROKEN_PROMISE.value,
    ):
        p *= AGING_RATE.get(ctx.aging_bucket, 0.41) / 0.41
    if ctx.failure_class == FailureClass.PERMANENT.value:
        if action is ActionType.REQUEST_ALTERNATE_PAYMENT_METHOD and ctx.alternate_methods > 0:
            p *= 1.40
        else:
            p *= 0.70
    if ctx.message_language == Language.HI_EN.value and ctx.preferred_language in (
        Language.HI.value,
        Language.MR.value,
    ):
        p += 0.04
    p *= 0.75 ** max(0, ctx.attempt_no - 1)
    return clamp(p, 0.0, 0.92)


class ResponseSimulator:
    provenance = "SIMULATED"

    def __init__(self, seed: int) -> None:
        self.seed = seed

    def simulate(
        self,
        action: ActionType,
        channel: str | None,
        ctx: ResponseContext,
        dispatched_at: datetime,
        window_minutes: int,
    ) -> ResponseOutcome:
        p = conversion_probability(action, channel, ctx)
        key = (ctx.case_id, action.value, str(channel), ctx.attempt_no)
        u = draw(self.seed, "resp:convert", *key)
        opt_out_prob = 0.004 + 0.05 * (clamp(ctx.fatigue_score) ** 2)
        if draw(self.seed, "resp:optout", *key) < opt_out_prob:
            return ResponseOutcome(
                paid=False,
                responded=True,
                declined=False,
                opted_out=True,
                at=dispatched_at + timedelta(minutes=max(1.0, window_minutes * 0.15)),
                conversion_probability=p,
            )
        if u < p:
            frac = clamp(
                draw_lognormal(self.seed, "resp:when", -1.4, 0.85, *key), 0.01, 0.98
            )
            return ResponseOutcome(
                paid=True,
                responded=True,
                declined=False,
                opted_out=False,
                at=dispatched_at + timedelta(minutes=max(1.0, window_minutes * frac)),
                conversion_probability=p,
            )
        decline_prob = 0.08 + 0.12 * clamp(ctx.fatigue_score)
        if draw(self.seed, "resp:decline", *key) < decline_prob:
            return ResponseOutcome(
                paid=False,
                responded=True,
                declined=True,
                opted_out=False,
                at=dispatched_at + timedelta(minutes=max(1.0, window_minutes * 0.25)),
                conversion_probability=p,
            )
        return ResponseOutcome(
            paid=False,
            responded=False,
            declined=False,
            opted_out=False,
            at=dispatched_at + timedelta(minutes=window_minutes),
            conversion_probability=p,
        )
