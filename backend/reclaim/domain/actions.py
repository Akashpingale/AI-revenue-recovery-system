from __future__ import annotations

from dataclasses import dataclass, field

from .enums import ActionType, Channel

CONTACT_WEIGHT: dict[str, float] = {
    "retry": 0.15,
    "sms": 1.0,
    "email": 0.4,
    "whatsapp": 1.2,
    "voice": 2.5,
    "none": 0.0,
}


@dataclass(frozen=True)
class ActionSpec:
    action: ActionType
    is_contact: bool
    is_rail: bool
    default_channel: Channel | None
    max_per_window: int | None
    max_per_case: int | None
    attribution_window_minutes: int
    cost_key: str | None
    fatigue_key: str
    requires_contactable: bool
    requires_method_on_file: bool
    requires_alternate_method: bool
    requires_offer_band: bool
    requires_gateway_healthy: bool
    always_allowed: bool = False
    policy_requirements: tuple[str, ...] = field(default_factory=tuple)


ACTION_SPECS: dict[ActionType, ActionSpec] = {
    ActionType.RETRY_PAYMENT: ActionSpec(
        action=ActionType.RETRY_PAYMENT,
        is_contact=False,
        is_rail=True,
        default_channel=None,
        max_per_window=3,
        max_per_case=None,
        attribution_window_minutes=15,
        cost_key="retry_attempt",
        fatigue_key="retry",
        requires_contactable=False,
        requires_method_on_file=True,
        requires_alternate_method=False,
        requires_offer_band=False,
        requires_gateway_healthy=True,
        policy_requirements=("P03", "P09", "P16"),
    ),
    ActionType.WAIT_AND_RETRY: ActionSpec(
        action=ActionType.WAIT_AND_RETRY,
        is_contact=False,
        is_rail=True,
        default_channel=None,
        max_per_window=3,
        max_per_case=None,
        attribution_window_minutes=15,
        cost_key="retry_attempt",
        fatigue_key="retry",
        requires_contactable=False,
        requires_method_on_file=True,
        requires_alternate_method=False,
        requires_offer_band=False,
        requires_gateway_healthy=False,
        policy_requirements=("P03", "P16"),
    ),
    ActionType.SEND_PAYMENT_LINK: ActionSpec(
        action=ActionType.SEND_PAYMENT_LINK,
        is_contact=True,
        is_rail=False,
        default_channel=Channel.WHATSAPP,
        max_per_window=2,
        max_per_case=None,
        attribution_window_minutes=1440,
        cost_key="payment_link",
        fatigue_key="whatsapp",
        requires_contactable=True,
        requires_method_on_file=False,
        requires_alternate_method=False,
        requires_offer_band=False,
        requires_gateway_healthy=False,
        policy_requirements=("P04", "P06", "P07", "P08", "P13", "P20"),
    ),
    ActionType.SEND_REMINDER: ActionSpec(
        action=ActionType.SEND_REMINDER,
        is_contact=True,
        is_rail=False,
        default_channel=Channel.SMS,
        max_per_window=2,
        max_per_case=None,
        attribution_window_minutes=720,
        cost_key="sms",
        fatigue_key="sms",
        requires_contactable=True,
        requires_method_on_file=False,
        requires_alternate_method=False,
        requires_offer_band=False,
        requires_gateway_healthy=False,
        policy_requirements=("P04", "P06", "P07", "P08", "P13", "P20"),
    ),
    ActionType.OFFER_PREAPPROVED_INCENTIVE: ActionSpec(
        action=ActionType.OFFER_PREAPPROVED_INCENTIVE,
        is_contact=True,
        is_rail=False,
        default_channel=Channel.WHATSAPP,
        max_per_window=None,
        max_per_case=1,
        attribution_window_minutes=2880,
        cost_key="payment_link",
        fatigue_key="whatsapp",
        requires_contactable=True,
        requires_method_on_file=False,
        requires_alternate_method=False,
        requires_offer_band=True,
        requires_gateway_healthy=False,
        policy_requirements=("P04", "P06", "P07", "P08", "P10", "P13", "P20"),
    ),
    ActionType.REQUEST_ALTERNATE_PAYMENT_METHOD: ActionSpec(
        action=ActionType.REQUEST_ALTERNATE_PAYMENT_METHOD,
        is_contact=True,
        is_rail=False,
        default_channel=Channel.SMS,
        max_per_window=None,
        max_per_case=1,
        attribution_window_minutes=1440,
        cost_key="sms",
        fatigue_key="sms",
        requires_contactable=True,
        requires_method_on_file=False,
        requires_alternate_method=True,
        requires_offer_band=False,
        requires_gateway_healthy=False,
        policy_requirements=("P04", "P06", "P07", "P08", "P13", "P20"),
    ),
    ActionType.ESCALATE_TO_HUMAN: ActionSpec(
        action=ActionType.ESCALATE_TO_HUMAN,
        is_contact=False,
        is_rail=False,
        default_channel=None,
        max_per_window=None,
        max_per_case=1,
        attribution_window_minutes=4320,
        cost_key="human_escalation",
        fatigue_key="none",
        requires_contactable=False,
        requires_method_on_file=False,
        requires_alternate_method=False,
        requires_offer_band=False,
        requires_gateway_healthy=False,
        always_allowed=True,
    ),
    ActionType.PAUSE_WORKFLOW: ActionSpec(
        action=ActionType.PAUSE_WORKFLOW,
        is_contact=False,
        is_rail=False,
        default_channel=None,
        max_per_window=None,
        max_per_case=None,
        attribution_window_minutes=0,
        cost_key=None,
        fatigue_key="none",
        requires_contactable=False,
        requires_method_on_file=False,
        requires_alternate_method=False,
        requires_offer_band=False,
        requires_gateway_healthy=False,
        always_allowed=True,
    ),
    ActionType.DO_NOTHING: ActionSpec(
        action=ActionType.DO_NOTHING,
        is_contact=False,
        is_rail=False,
        default_channel=None,
        max_per_window=None,
        max_per_case=None,
        attribution_window_minutes=0,
        cost_key=None,
        fatigue_key="none",
        requires_contactable=False,
        requires_method_on_file=False,
        requires_alternate_method=False,
        requires_offer_band=False,
        requires_gateway_healthy=False,
        always_allowed=True,
    ),
}

CHANNEL_COST_KEY: dict[Channel, str] = {
    Channel.SMS: "sms",
    Channel.EMAIL: "email",
    Channel.WHATSAPP: "whatsapp",
    Channel.VOICE: "voice",
}

ALL_ACTIONS: tuple[ActionType, ...] = tuple(ACTION_SPECS.keys())

CONTACT_ACTIONS: frozenset[ActionType] = frozenset(
    a for a, s in ACTION_SPECS.items() if s.is_contact
)

RAIL_ACTIONS: frozenset[ActionType] = frozenset(a for a, s in ACTION_SPECS.items() if s.is_rail)


def spec(action: ActionType) -> ActionSpec:
    return ACTION_SPECS[action]


def fatigue_weight(action: ActionType, channel: Channel | None = None) -> float:
    s = spec(action)
    if s.is_contact and channel is not None:
        return CONTACT_WEIGHT[channel.value]
    return CONTACT_WEIGHT[s.fatigue_key]
