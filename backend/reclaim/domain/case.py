from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from datetime import datetime

from .enums import FailureClass, ProvenanceTag

CASE_CONTEXT_GROUPS: dict[str, tuple[str, ...]] = {
    "identity": (
        "case_id",
        "merchant_id",
        "customer_id",
        "transaction_id",
        "invoice_id",
        "subscription_id",
    ),
    "money": ("amount_paise", "currency", "recoverable_amount_paise", "cart_value_paise"),
    "timing": (
        "created_at",
        "failed_at",
        "minutes_since_failure",
        "recovery_window_ends_at",
        "aging_bucket",
    ),
    "failure": (
        "failure_code",
        "failure_reason",
        "failure_class",
        "attempt_number",
        "is_first_failure",
    ),
    "rail": (
        "payment_method",
        "rail",
        "issuer_bank",
        "gateway_id",
        "gateway_health_score",
        "gateway_trend",
    ),
    "customer": (
        "lifetime_value_paise",
        "historical_success_rate",
        "txn_count_90d",
        "previous_failures",
        "previous_recoveries",
        "days_since_first_txn",
        "segment",
        "engagement_score",
        "preferred_language",
        "opted_out",
        "preferred_channel",
    ),
    "history": (
        "retry_count_window",
        "contact_count_window",
        "last_contact_at",
        "channels_used",
        "ignored_message_count",
        "last_response_at",
        "recovery_memory_summary",
    ),
    "intent": ("checkout_intent_score", "time_on_checkout_s", "method_switch_count"),
    "risk": ("dispute_risk_score", "duplicate_suspicion", "refund_flag", "fraud_flag"),
}

MODEL_FEATURE_FIELDS: tuple[str, ...] = (
    "amount_paise",
    "recoverable_amount_paise",
    "cart_value_paise",
    "minutes_since_failure",
    "aging_bucket",
    "failure_code",
    "failure_class",
    "attempt_number",
    "is_first_failure",
    "payment_method",
    "rail",
    "issuer_bank",
    "gateway_id",
    "gateway_health_score",
    "gateway_trend",
    "lifetime_value_paise",
    "historical_success_rate",
    "txn_count_90d",
    "previous_failures",
    "previous_recoveries",
    "days_since_first_txn",
    "segment",
    "engagement_score",
    "preferred_language",
    "opted_out",
    "preferred_channel",
    "retry_count_window",
    "contact_count_window",
    "channel_saturation",
    "ignored_message_count",
    "hours_since_last_contact",
    "checkout_intent_score",
    "time_on_checkout_s",
    "method_switch_count",
    "dispute_risk_score",
    "duplicate_suspicion",
    "refund_flag",
    "fraud_flag",
)

DIAGNOSTIC_SIGNALS: tuple[str, ...] = (
    "failure_code",
    "failure_class",
    "attempt_number",
    "gateway_health_score",
    "historical_success_rate",
    "minutes_since_failure",
    "previous_failures",
    "rail",
)

PII_DENYLIST: frozenset[str] = frozenset(
    {
        "name",
        "customer_name",
        "phone",
        "phone_number",
        "msisdn",
        "email_address",
        "address",
        "pan",
        "card_number",
        "cvv",
        "vpa",
        "account_number",
        "ifsc",
        "external_ref",
    }
)

_CARD_LIKE = re.compile(r"\b\d{12,19}\b")
_PHONE_LIKE = re.compile(r"\b(?:\+?91[\s-]?)?[6-9]\d{9}\b")


@dataclass
class CaseContext:
    case_id: str
    merchant_id: str
    customer_id: str | None = None
    transaction_id: str | None = None
    invoice_id: str | None = None
    subscription_id: str | None = None

    amount_paise: int = 0
    currency: str = "INR"
    recoverable_amount_paise: int = 0
    cart_value_paise: int = 0

    created_at: datetime | None = None
    failed_at: datetime | None = None
    minutes_since_failure: float = 0.0
    recovery_window_ends_at: datetime | None = None
    aging_bucket: str = "none"

    failure_code: str | None = None
    failure_reason: str | None = None
    failure_class: str = FailureClass.UNKNOWN.value
    attempt_number: int = 1
    is_first_failure: bool = True

    payment_method: str | None = None
    rail: str | None = None
    issuer_bank: str | None = None
    gateway_id: str | None = None
    gateway_health_score: float = 1.0
    gateway_trend: str = "stable"

    lifetime_value_paise: int = 0
    historical_success_rate: float = 0.5
    txn_count_90d: int = 0
    previous_failures: int = 0
    previous_recoveries: int = 0
    days_since_first_txn: int = 0
    segment: str = "STANDARD"
    engagement_score: float = 0.5
    preferred_language: str = "en"
    opted_out: bool = False
    preferred_channel: str | None = None

    retry_count_window: int = 0
    contact_count_window: int = 0
    last_contact_at: datetime | None = None
    channels_used: tuple[str, ...] = ()
    ignored_message_count: int = 0
    last_response_at: datetime | None = None
    recovery_memory_summary: str = ""

    checkout_intent_score: float = 0.0
    time_on_checkout_s: int = 0
    method_switch_count: int = 0

    dispute_risk_score: float = 0.0
    duplicate_suspicion: float = 0.0
    refund_flag: bool = False
    fraud_flag: bool = False

    risk_category: str = ""
    contacts_7d: int = 0
    contacts_30d: int = 0
    retries_7d: int = 0
    ignored_streak: int = 0
    fatigue_score: float = 0.0
    mandate_status: str | None = None
    mandate_pre_debit_notice_at: datetime | None = None
    mandate_category: str | None = None
    alternate_methods: tuple[str, ...] = ()
    incident_open: bool = False
    p99_merchant_amount_paise: int = 24_000_000
    lifetime_value_percentile: float = 0.5
    action_affinity: dict[str, float] = field(default_factory=dict)
    memory_excluded_actions: tuple[str, ...] = ()
    provenance: str = ProvenanceTag.SYNTHETIC.value
    allowed_channels_count: int = 3
    now: datetime | None = None

    @property
    def channel_saturation(self) -> float:
        if self.allowed_channels_count <= 0:
            return 0.0
        return min(1.0, len(set(self.channels_used)) / self.allowed_channels_count)

    @property
    def hours_since_last_contact(self) -> float:
        if self.last_contact_at is None or self.now is None:
            return 999.0
        return max(0.0, (self.now - self.last_contact_at).total_seconds() / 3600.0)

    @property
    def hours_since_last_response(self) -> float:
        if self.last_response_at is None or self.now is None:
            return 999.0
        return max(0.0, (self.now - self.last_response_at).total_seconds() / 3600.0)

    def features(self) -> dict[str, object]:
        out: dict[str, object] = {}
        for name in MODEL_FEATURE_FIELDS:
            out[name] = getattr(self, name)
        return out

    def to_dict(self) -> dict[str, object]:
        d = asdict(self)
        d["channel_saturation"] = self.channel_saturation
        d["hours_since_last_contact"] = self.hours_since_last_contact
        for k, v in list(d.items()):
            if isinstance(v, datetime):
                d[k] = v.isoformat()
            elif isinstance(v, tuple):
                d[k] = list(v)
        return d

    def redacted(self) -> dict[str, object]:
        allowed = set(MODEL_FEATURE_FIELDS) | {
            "case_id",
            "customer_id",
            "risk_category",
            "recovery_memory_summary",
            "fatigue_score",
            "mandate_status",
            "alternate_methods",
            "incident_open",
            "minutes_since_failure",
            "failure_reason",
        }
        out: dict[str, object] = {}
        for name in sorted(allowed):
            if name in PII_DENYLIST:
                continue
            value = getattr(self, name)
            if isinstance(value, datetime):
                value = value.isoformat()
            elif isinstance(value, tuple):
                value = list(value)
            if isinstance(value, str) and (_CARD_LIKE.search(value) or _PHONE_LIKE.search(value)):
                continue
            out[name] = value
        return out

    def evidence_coverage(self) -> float:
        present = 0
        for sig in DIAGNOSTIC_SIGNALS:
            value = getattr(self, sig, None)
            if value is None:
                continue
            if sig == "failure_class" and value == FailureClass.UNKNOWN.value:
                continue
            present += 1
        return present / len(DIAGNOSTIC_SIGNALS)

    def context_completeness(self) -> float:
        total = 0
        present = 0
        for names in CASE_CONTEXT_GROUPS.values():
            for name in names:
                if not hasattr(self, name):
                    continue
                total += 1
                if getattr(self, name) is not None:
                    present += 1
        return present / total if total else 0.0

    def fingerprint_parts(self) -> tuple[str, ...]:
        amount_bucket = "0"
        a = self.amount_paise
        for i, edge in enumerate((50_000, 200_000, 1_000_000, 5_000_000, 20_000_000)):
            if a >= edge:
                amount_bucket = str(i + 1)
        return (
            self.risk_category,
            self.failure_class,
            str(self.rail),
            self.segment,
            amount_bucket,
            str(min(self.attempt_number, 4)),
        )
