from __future__ import annotations

from dataclasses import dataclass

from .enums import FailureClass, FailureCode, Rail


@dataclass(frozen=True)
class RailCapability:
    rail: Rail
    supports_server_retry: bool
    requires_customer_presence: bool
    supports_mandate: bool
    pre_debit_notice_hours: int | None
    max_retries_per_cycle: int | None
    afa_free_ceiling_paise: int | None
    elevated_ceiling_paise: int | None
    elevated_ceiling_categories: tuple[str, ...]
    mandate_actions_require_afa: tuple[str, ...]
    notes: str


RAIL_CAPABILITIES: dict[Rail, RailCapability] = {
    Rail.UPI: RailCapability(
        rail=Rail.UPI,
        supports_server_retry=False,
        requires_customer_presence=True,
        supports_mandate=False,
        pre_debit_notice_hours=None,
        max_retries_per_cycle=None,
        afa_free_ceiling_paise=None,
        elevated_ceiling_paise=None,
        elevated_ceiling_categories=(),
        mandate_actions_require_afa=(),
        notes="Collect requests need customer action; server-side retry is not possible.",
    ),
    Rail.UPI_AUTOPAY: RailCapability(
        rail=Rail.UPI_AUTOPAY,
        supports_server_retry=True,
        requires_customer_presence=False,
        supports_mandate=True,
        pre_debit_notice_hours=24,
        max_retries_per_cycle=3,
        afa_free_ceiling_paise=1_500_000,
        elevated_ceiling_paise=10_000_000,
        elevated_ceiling_categories=("mutual_fund", "insurance", "credit_card_bill"),
        mandate_actions_require_afa=("pause", "modify", "cancel"),
        notes="Pre-debit notice modelled per E-Mandate Framework 2026. SIMULATED policy modelling.",
    ),
    Rail.CARD: RailCapability(
        rail=Rail.CARD,
        supports_server_retry=True,
        requires_customer_presence=False,
        supports_mandate=False,
        pre_debit_notice_hours=None,
        max_retries_per_cycle=None,
        afa_free_ceiling_paise=None,
        elevated_ceiling_paise=None,
        elevated_ceiling_categories=(),
        mandate_actions_require_afa=(),
        notes="Tokenised card reference only. No PAN stored.",
    ),
    Rail.CARD_EMANDATE: RailCapability(
        rail=Rail.CARD_EMANDATE,
        supports_server_retry=True,
        requires_customer_presence=False,
        supports_mandate=True,
        pre_debit_notice_hours=24,
        max_retries_per_cycle=3,
        afa_free_ceiling_paise=1_500_000,
        elevated_ceiling_paise=10_000_000,
        elevated_ceiling_categories=("mutual_fund", "insurance", "credit_card_bill"),
        mandate_actions_require_afa=("pause", "modify", "cancel"),
        notes="Pre-debit notice modelled per E-Mandate Framework 2026. SIMULATED policy modelling.",
    ),
    Rail.NETBANKING: RailCapability(
        rail=Rail.NETBANKING,
        supports_server_retry=False,
        requires_customer_presence=True,
        supports_mandate=False,
        pre_debit_notice_hours=None,
        max_retries_per_cycle=None,
        afa_free_ceiling_paise=None,
        elevated_ceiling_paise=None,
        elevated_ceiling_categories=(),
        mandate_actions_require_afa=(),
        notes="Customer must complete bank authentication.",
    ),
    Rail.WALLET: RailCapability(
        rail=Rail.WALLET,
        supports_server_retry=True,
        requires_customer_presence=False,
        supports_mandate=False,
        pre_debit_notice_hours=None,
        max_retries_per_cycle=None,
        afa_free_ceiling_paise=None,
        elevated_ceiling_paise=None,
        elevated_ceiling_categories=(),
        mandate_actions_require_afa=(),
        notes="Balance-dependent.",
    ),
    Rail.NACH: RailCapability(
        rail=Rail.NACH,
        supports_server_retry=True,
        requires_customer_presence=False,
        supports_mandate=True,
        pre_debit_notice_hours=24,
        max_retries_per_cycle=2,
        afa_free_ceiling_paise=None,
        elevated_ceiling_paise=None,
        elevated_ceiling_categories=(),
        mandate_actions_require_afa=("pause", "modify", "cancel"),
        notes="Batch settlement; presentation cycles limited.",
    ),
    Rail.PPI: RailCapability(
        rail=Rail.PPI,
        supports_server_retry=True,
        requires_customer_presence=False,
        supports_mandate=False,
        pre_debit_notice_hours=None,
        max_retries_per_cycle=None,
        afa_free_ceiling_paise=None,
        elevated_ceiling_paise=None,
        elevated_ceiling_categories=(),
        mandate_actions_require_afa=(),
        notes="Prepaid instrument; load-dependent.",
    ),
}

MANDATE_RAILS: frozenset[Rail] = frozenset(
    r for r, c in RAIL_CAPABILITIES.items() if c.supports_mandate
)


def capability(rail: Rail | str) -> RailCapability:
    if isinstance(rail, str):
        rail = Rail(rail)
    return RAIL_CAPABILITIES[rail]


FAILURE_CODE_CLASS: dict[FailureCode, FailureClass] = {
    FailureCode.GATEWAY_TIMEOUT: FailureClass.TRANSIENT,
    FailureCode.ISSUER_UNAVAILABLE: FailureClass.TRANSIENT,
    FailureCode.NETWORK_ERROR: FailureClass.TRANSIENT,
    FailureCode.INSUFFICIENT_FUNDS: FailureClass.CUSTOMER_ACTION_REQUIRED,
    FailureCode.DO_NOT_HONOUR: FailureClass.PERMANENT,
    FailureCode.CARD_EXPIRED: FailureClass.PERMANENT,
    FailureCode.INVALID_VPA: FailureClass.PERMANENT,
    FailureCode.MANDATE_REVOKED: FailureClass.PERMANENT,
    FailureCode.LIMIT_EXCEEDED: FailureClass.CUSTOMER_ACTION_REQUIRED,
    FailureCode.AUTHENTICATION_FAILED: FailureClass.CUSTOMER_ACTION_REQUIRED,
    FailureCode.RISK_BLOCKED: FailureClass.PERMANENT,
    FailureCode.GATEWAY_DEGRADED: FailureClass.SYSTEMIC,
}

BASE_RETRY_SUCCESS: dict[FailureCode, float] = {
    FailureCode.GATEWAY_TIMEOUT: 0.72,
    FailureCode.ISSUER_UNAVAILABLE: 0.66,
    FailureCode.NETWORK_ERROR: 0.70,
    FailureCode.INSUFFICIENT_FUNDS: 0.38,
    FailureCode.DO_NOT_HONOUR: 0.28,
    FailureCode.CARD_EXPIRED: 0.04,
    FailureCode.INVALID_VPA: 0.02,
    FailureCode.MANDATE_REVOKED: 0.00,
    FailureCode.LIMIT_EXCEEDED: 0.31,
    FailureCode.AUTHENTICATION_FAILED: 0.47,
    FailureCode.RISK_BLOCKED: 0.03,
    FailureCode.GATEWAY_DEGRADED: 0.20,
}

FAILURE_CODE_NOTE: dict[FailureCode, str] = {
    FailureCode.GATEWAY_TIMEOUT: "best retry candidate",
    FailureCode.ISSUER_UNAVAILABLE: "favours delay",
    FailureCode.NETWORK_ERROR: "immediate retry ok",
    FailureCode.INSUFFICIENT_FUNDS: "time-of-month effect",
    FailureCode.DO_NOT_HONOUR: "method switch better",
    FailureCode.CARD_EXPIRED: "must change method",
    FailureCode.INVALID_VPA: "must change method",
    FailureCode.MANDATE_REVOKED: "re-mandate required",
    FailureCode.LIMIT_EXCEEDED: "delay helps",
    FailureCode.AUTHENTICATION_FAILED: "link works better",
    FailureCode.RISK_BLOCKED: "do not pursue",
    FailureCode.GATEWAY_DEGRADED: "suppressed during incident",
}

ALTERNATE_RAIL_SUCCESS: dict[tuple[FailureCode, Rail], tuple[Rail, float, int]] = {
    (FailureCode.DO_NOT_HONOUR, Rail.CARD): (Rail.UPI, 0.71, 284),
    (FailureCode.CARD_EXPIRED, Rail.CARD): (Rail.UPI, 0.64, 191),
    (FailureCode.INVALID_VPA, Rail.UPI): (Rail.CARD, 0.58, 132),
    (FailureCode.INSUFFICIENT_FUNDS, Rail.UPI): (Rail.CARD, 0.41, 208),
    (FailureCode.MANDATE_REVOKED, Rail.UPI_AUTOPAY): (Rail.UPI, 0.47, 96),
    (FailureCode.MANDATE_REVOKED, Rail.CARD_EMANDATE): (Rail.CARD, 0.45, 88),
    (FailureCode.LIMIT_EXCEEDED, Rail.CARD): (Rail.NETBANKING, 0.52, 74),
    (FailureCode.AUTHENTICATION_FAILED, Rail.CARD): (Rail.UPI, 0.61, 143),
}
