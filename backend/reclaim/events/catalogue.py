from __future__ import annotations

from ..domain.enums import StrEnum


class EventType(StrEnum):
    PAYMENT_ATTEMPTED = "payment.attempted"
    PAYMENT_FAILED = "payment.failed"
    PAYMENT_CAPTURED = "payment.captured"
    PAYMENT_REFUNDED = "payment.refunded"
    PAYMENT_DISPUTED = "payment.disputed"
    CHECKOUT_STARTED = "checkout.started"
    CHECKOUT_ABANDONED = "checkout.abandoned"
    SUBSCRIPTION_RENEWAL_FAILED = "subscription.renewal_failed"
    MANDATE_FAILED = "mandate.failed"
    MANDATE_REVOKED = "mandate.revoked"
    MANDATE_PRE_DEBIT_NOTICE_SENT = "mandate.pre_debit_notice_sent"
    INVOICE_OVERDUE = "invoice.overdue"
    PROMISE_TO_PAY_CREATED = "promise_to_pay.created"
    PROMISE_TO_PAY_BROKEN = "promise_to_pay.broken"
    CUSTOMER_OPTED_OUT = "customer.opted_out"
    CUSTOMER_RESPONDED = "customer.responded"
    GATEWAY_DEGRADED = "gateway.degraded"
    GATEWAY_RECOVERED = "gateway.recovered"
    MERCHANT_POLICY_CHANGED = "merchant.policy_changed"
    MERCHANT_AGENT_DISABLED = "merchant.agent_disabled"
    AGENT_DECISION_MADE = "agent.decision_made"
    POLICY_ACTION_BLOCKED = "policy.action_blocked"
    INTERVENTION_DISPATCHED = "intervention.dispatched"


SUBJECT_TYPE_BY_EVENT: dict[EventType, str] = {
    EventType.PAYMENT_ATTEMPTED: "transaction",
    EventType.PAYMENT_FAILED: "transaction",
    EventType.PAYMENT_CAPTURED: "transaction",
    EventType.PAYMENT_REFUNDED: "transaction",
    EventType.PAYMENT_DISPUTED: "transaction",
    EventType.CHECKOUT_STARTED: "checkout_session",
    EventType.CHECKOUT_ABANDONED: "checkout_session",
    EventType.SUBSCRIPTION_RENEWAL_FAILED: "transaction",
    EventType.MANDATE_FAILED: "mandate",
    EventType.MANDATE_REVOKED: "mandate",
    EventType.MANDATE_PRE_DEBIT_NOTICE_SENT: "mandate",
    EventType.INVOICE_OVERDUE: "invoice",
    EventType.PROMISE_TO_PAY_CREATED: "promise_to_pay",
    EventType.PROMISE_TO_PAY_BROKEN: "promise_to_pay",
    EventType.CUSTOMER_OPTED_OUT: "customer",
    EventType.CUSTOMER_RESPONDED: "customer",
    EventType.GATEWAY_DEGRADED: "gateway",
    EventType.GATEWAY_RECOVERED: "gateway",
    EventType.MERCHANT_POLICY_CHANGED: "merchant",
    EventType.MERCHANT_AGENT_DISABLED: "merchant",
    EventType.AGENT_DECISION_MADE: "recovery_case",
    EventType.POLICY_ACTION_BLOCKED: "recovery_case",
    EventType.INTERVENTION_DISPATCHED: "recovery_case",
}

RISK_TRIGGERING_EVENTS: frozenset[EventType] = frozenset(
    {
        EventType.PAYMENT_FAILED,
        EventType.CHECKOUT_ABANDONED,
        EventType.SUBSCRIPTION_RENEWAL_FAILED,
        EventType.MANDATE_FAILED,
        EventType.MANDATE_REVOKED,
        EventType.INVOICE_OVERDUE,
        EventType.PROMISE_TO_PAY_BROKEN,
        EventType.GATEWAY_DEGRADED,
    }
)

TERMINATING_EVENTS: frozenset[EventType] = frozenset(
    {
        EventType.PAYMENT_CAPTURED,
        EventType.PAYMENT_REFUNDED,
        EventType.PAYMENT_DISPUTED,
        EventType.CUSTOMER_OPTED_OUT,
        EventType.MERCHANT_AGENT_DISABLED,
    }
)
