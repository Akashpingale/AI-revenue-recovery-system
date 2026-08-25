from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import time

from .enums import ActionType, Channel

DEFAULT_COST_MODEL: dict[str, int] = {
    "retry_attempt": 60,
    "sms": 18,
    "whatsapp": 85,
    "email": 5,
    "voice": 320,
    "payment_link": 10,
    "human_escalation": 4200,
    "fatigue_unit": 900,
}

COST_RATIONALE: dict[str, str] = {
    "retry_attempt": "gateway + processing overhead",
    "sms": "per message",
    "whatsapp": "per conversation",
    "email": "per send",
    "voice": "per connected minute",
    "payment_link": "infra",
    "human_escalation": "6 min analyst time @ \u20b9420/h",
    "fatigue_unit": "modelled lifetime response-rate erosion per contact (ESTIMATED)",
}

DISPUTE_LOSS_FACTOR = 0.018

ALL_ACTION_NAMES: tuple[str, ...] = tuple(a.value for a in ActionType)


@dataclass(frozen=True)
class PolicySnapshot:
    merchant_id: str
    version: int
    max_retries: int = 3
    max_contacts: int = 2
    recovery_window_hours: int = 48
    min_gap_between_contacts_hours: int = 6
    allowed_channels: tuple[str, ...] = ("sms", "email", "whatsapp")
    quiet_hours_start: time | None = time(21, 0)
    quiet_hours_end: time | None = time(9, 0)
    business_days_only: bool = False
    high_value_threshold_paise: int = 2_000_000
    human_approval_threshold_paise: int = 5_000_000
    max_discount_bps: int = 500
    min_case_value_paise: int = 20_000
    fatigue_ceiling: float = 0.70
    min_net_value_paise: int = 0
    min_confidence: float = 0.60
    risk_tolerance: str = "balanced"
    allowed_actions: tuple[str, ...] = ALL_ACTION_NAMES
    daily_cost_budget_paise: int = 2_500_000
    cost_model: dict[str, int] = field(default_factory=lambda: dict(DEFAULT_COST_MODEL))
    incentive_band_enabled: bool = False
    notes: str = ""

    def cost(self, key: str) -> int:
        return int(self.cost_model.get(key, DEFAULT_COST_MODEL.get(key, 0)))

    def allows(self, action: ActionType) -> bool:
        return action.value in self.allowed_actions

    def allows_channel(self, channel: Channel) -> bool:
        return channel.value in self.allowed_channels

    def with_overrides(self, **kwargs: object) -> "PolicySnapshot":
        return replace(self, **kwargs)  # type: ignore[arg-type]


VERTICAL_PRESETS: dict[str, dict[str, object]] = {
    "Subscription SaaS": {
        "max_retries": 3,
        "max_contacts": 2,
        "recovery_window_hours": 72,
        "min_gap_between_contacts_hours": 12,
        "allowed_channels": ("email", "whatsapp"),
        "min_case_value_paise": 20_000,
        "fatigue_ceiling": 0.70,
        "max_discount_bps": 300,
        "human_approval_threshold_paise": 5_000_000,
        "allowed_actions": tuple(
            a for a in ALL_ACTION_NAMES if a != ActionType.OFFER_PREAPPROVED_INCENTIVE.value
        ),
        "notes": "Renewal-heavy. Churn risk dominates; contact sparingly.",
    },
    "D2C Commerce": {
        "max_retries": 2,
        "max_contacts": 2,
        "recovery_window_hours": 24,
        "min_gap_between_contacts_hours": 6,
        "allowed_channels": ("sms", "whatsapp", "email"),
        "min_case_value_paise": 50_000,
        "fatigue_ceiling": 0.65,
        "max_discount_bps": 800,
        "human_approval_threshold_paise": 2_000_000,
        "incentive_band_enabled": True,
        "allowed_actions": ALL_ACTION_NAMES,
        "notes": "Cart recovery. Incentives permitted inside an approved band.",
    },
    "B2B Receivables": {
        "max_retries": 1,
        "max_contacts": 3,
        "recovery_window_hours": 720,
        "min_gap_between_contacts_hours": 72,
        "allowed_channels": ("email",),
        "business_days_only": True,
        "min_case_value_paise": 500_000,
        "fatigue_ceiling": 0.80,
        "max_discount_bps": 200,
        "human_approval_threshold_paise": 10_000_000,
        "allowed_actions": ALL_ACTION_NAMES,
        "notes": "Invoice aging and promise-to-pay. Escalate to a human early.",
    },
    "High-Trust / Low-Contact": {
        "max_retries": 2,
        "max_contacts": 1,
        "recovery_window_hours": 48,
        "min_gap_between_contacts_hours": 24,
        "allowed_channels": ("email",),
        "min_case_value_paise": 100_000,
        "fatigue_ceiling": 0.40,
        "min_net_value_paise": 50_000,
        "max_discount_bps": 0,
        "human_approval_threshold_paise": 2_000_000,
        "allowed_actions": tuple(
            a
            for a in ALL_ACTION_NAMES
            if a
            not in (
                ActionType.OFFER_PREAPPROVED_INCENTIVE.value,
                ActionType.SEND_REMINDER.value,
            )
        ),
        "notes": "Relationship first. One contact maximum, high value floor.",
    },
}
