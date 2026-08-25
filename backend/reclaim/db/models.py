from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.types import JSON, DateTime


class Base(DeclarativeBase):
    type_annotation_map = {dict: JSON, list: JSON}


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


ID = String(40)
SHORT = String(64)


class Merchant(Base):
    __tablename__ = "merchants"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    vertical: Mapped[str | None] = mapped_column(Text)
    autonomy_mode: Mapped[str] = mapped_column(SHORT, nullable=False, default="SHADOW")
    agent_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    __table_args__ = (
        CheckConstraint(
            "autonomy_mode IN ('SHADOW','REVIEW_FIRST','AUTONOMOUS')", name="ck_autonomy_mode"
        ),
    )


class MerchantPolicy(Base):
    __tablename__ = "merchant_policies"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    merchant_id: Mapped[str] = mapped_column(ID, ForeignKey("merchants.id"), nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    effective_from: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )
    max_retries: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    max_contacts: Mapped[int] = mapped_column(Integer, nullable=False, default=2)
    recovery_window_hours: Mapped[int] = mapped_column(Integer, nullable=False, default=48)
    min_gap_between_contacts_hours: Mapped[int] = mapped_column(Integer, nullable=False, default=6)
    allowed_channels: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    quiet_hours_start: Mapped[str | None] = mapped_column(SHORT, default="21:00")
    quiet_hours_end: Mapped[str | None] = mapped_column(SHORT, default="09:00")
    business_days_only: Mapped[bool] = mapped_column(Boolean, default=False)
    high_value_threshold_paise: Mapped[int] = mapped_column(
        BigInteger, nullable=False, default=2_000_000
    )
    human_approval_threshold_paise: Mapped[int] = mapped_column(
        BigInteger, nullable=False, default=5_000_000
    )
    max_discount_bps: Mapped[int] = mapped_column(Integer, nullable=False, default=500)
    min_case_value_paise: Mapped[int] = mapped_column(BigInteger, nullable=False, default=20_000)
    fatigue_ceiling: Mapped[float] = mapped_column(Float, nullable=False, default=0.70)
    min_net_value_paise: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    min_confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.60)
    risk_tolerance: Mapped[str] = mapped_column(SHORT, nullable=False, default="balanced")
    allowed_actions: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    daily_cost_budget_paise: Mapped[int] = mapped_column(
        BigInteger, nullable=False, default=2_500_000
    )
    incentive_band_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    cost_model: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    preset: Mapped[str | None] = mapped_column(Text)
    created_by: Mapped[str | None] = mapped_column(Text)
    notes: Mapped[str | None] = mapped_column(Text)
    __table_args__ = (
        UniqueConstraint("merchant_id", "version", name="uq_policy_version"),
        CheckConstraint(
            "risk_tolerance IN ('conservative','balanced','aggressive')", name="ck_risk_tolerance"
        ),
    )


class Customer(Base):
    __tablename__ = "customers"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    merchant_id: Mapped[str] = mapped_column(ID, ForeignKey("merchants.id"), nullable=False)
    external_ref: Mapped[str | None] = mapped_column(SHORT)
    segment: Mapped[str | None] = mapped_column(SHORT)
    lifetime_value_paise: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    historical_success_rate: Mapped[float] = mapped_column(Float, nullable=False, default=0.5)
    engagement_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.5)
    txn_count_90d: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    previous_failures: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    previous_recoveries: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    preferred_language: Mapped[str] = mapped_column(SHORT, nullable=False, default="en")
    preferred_channel: Mapped[str | None] = mapped_column(SHORT)
    opted_out: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    opted_out_at: Mapped[datetime | None] = mapped_column(DateTime)
    first_seen_at: Mapped[datetime | None] = mapped_column(DateTime)
    ltv_percentile: Mapped[float] = mapped_column(Float, nullable=False, default=0.5)
    __table_args__ = (UniqueConstraint("merchant_id", "external_ref", name="uq_customer_ref"),)


class Transaction(Base):
    __tablename__ = "transactions"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    customer_id: Mapped[str] = mapped_column(ID, nullable=False)
    amount_paise: Mapped[int] = mapped_column(BigInteger, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="INR")
    rail: Mapped[str] = mapped_column(SHORT, nullable=False)
    payment_method: Mapped[str | None] = mapped_column(SHORT)
    issuer_bank: Mapped[str | None] = mapped_column(SHORT)
    gateway_id: Mapped[str | None] = mapped_column(SHORT)
    status: Mapped[str] = mapped_column(SHORT, nullable=False)
    source: Mapped[str] = mapped_column(SHORT, nullable=False, default="SYNTHETIC")
    subscription_id: Mapped[str | None] = mapped_column(ID)
    invoice_id: Mapped[str | None] = mapped_column(ID)
    captured_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    __table_args__ = (
        CheckConstraint("amount_paise > 0", name="ck_txn_amount_positive"),
        CheckConstraint(
            "status IN ('created','attempted','failed','captured','refunded','disputed','cancelled')",
            name="ck_txn_status",
        ),
        Index("ix_txn_merchant_status", "merchant_id", "status"),
    )


class PaymentAttempt(Base):
    __tablename__ = "payment_attempts"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    transaction_id: Mapped[str] = mapped_column(ID, nullable=False)
    attempt_number: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(SHORT, nullable=False)
    failure_code: Mapped[str | None] = mapped_column(SHORT)
    failure_reason: Mapped[str | None] = mapped_column(Text)
    failure_class: Mapped[str | None] = mapped_column(SHORT)
    initiated_by: Mapped[str] = mapped_column(SHORT, nullable=False)
    gateway_id: Mapped[str | None] = mapped_column(SHORT)
    rail: Mapped[str | None] = mapped_column(SHORT)
    issuer_bank: Mapped[str | None] = mapped_column(SHORT)
    latency_ms: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    __table_args__ = (
        UniqueConstraint("transaction_id", "attempt_number", name="uq_attempt_no"),
        CheckConstraint(
            "failure_class IS NULL OR failure_class IN "
            "('transient','permanent','customer_action_required','systemic','unknown')",
            name="ck_failure_class",
        ),
        CheckConstraint(
            "initiated_by IN ('customer','agent','schedule')", name="ck_initiated_by"
        ),
        Index("ix_attempt_gw_time", "gateway_id", "created_at"),
    )


class Subscription(Base):
    __tablename__ = "subscriptions"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    customer_id: Mapped[str] = mapped_column(ID, nullable=False)
    plan_amount_paise: Mapped[int] = mapped_column(BigInteger, nullable=False)
    billing_cycle: Mapped[str] = mapped_column(SHORT, nullable=False)
    mandate_id: Mapped[str | None] = mapped_column(ID)
    status: Mapped[str] = mapped_column(SHORT, nullable=False)
    next_renewal_at: Mapped[datetime | None] = mapped_column(DateTime)
    consecutive_failures: Mapped[int] = mapped_column(Integer, nullable=False, default=0)


class Mandate(Base):
    __tablename__ = "mandates"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    customer_id: Mapped[str] = mapped_column(ID, nullable=False)
    rail: Mapped[str] = mapped_column(SHORT, nullable=False)
    status: Mapped[str] = mapped_column(SHORT, nullable=False)
    max_amount_paise: Mapped[int] = mapped_column(BigInteger, nullable=False)
    category: Mapped[str | None] = mapped_column(SHORT)
    registered_at: Mapped[datetime | None] = mapped_column(DateTime)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime)
    last_pre_debit_notice_at: Mapped[datetime | None] = mapped_column(DateTime)


class Invoice(Base):
    __tablename__ = "invoices"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    customer_id: Mapped[str] = mapped_column(ID, nullable=False)
    amount_paise: Mapped[int] = mapped_column(BigInteger, nullable=False)
    issued_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    due_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    paid_at: Mapped[datetime | None] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(SHORT, nullable=False)
    aging_bucket: Mapped[str | None] = mapped_column(SHORT)


class PromiseToPay(Base):
    __tablename__ = "promises_to_pay"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    invoice_id: Mapped[str] = mapped_column(ID, nullable=False)
    promised_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    promised_for: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    amount_paise: Mapped[int] = mapped_column(BigInteger, nullable=False)
    status: Mapped[str] = mapped_column(SHORT, nullable=False)
    source: Mapped[str | None] = mapped_column(SHORT)
    trust_delta: Mapped[float | None] = mapped_column(Float)
    __table_args__ = (
        CheckConstraint(
            "status IN ('open','kept','broken','renegotiated')", name="ck_ptp_status"
        ),
    )


class CheckoutSession(Base):
    __tablename__ = "checkout_sessions"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    customer_id: Mapped[str | None] = mapped_column(ID)
    cart_value_paise: Mapped[int] = mapped_column(BigInteger, nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    last_activity_at: Mapped[datetime | None] = mapped_column(DateTime)
    duration_s: Mapped[int | None] = mapped_column(Integer)
    reached_payment_step: Mapped[bool | None] = mapped_column(Boolean)
    method_switch_count: Mapped[int] = mapped_column(Integer, default=0)
    intent_score: Mapped[float | None] = mapped_column(Float)
    abandoned: Mapped[bool] = mapped_column(Boolean, default=False)
    rail: Mapped[str | None] = mapped_column(SHORT)


class RecoveryCase(Base):
    __tablename__ = "recovery_cases"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    risk_category: Mapped[str] = mapped_column(SHORT, nullable=False)
    subject_type: Mapped[str] = mapped_column(SHORT, nullable=False)
    subject_id: Mapped[str] = mapped_column(ID, nullable=False)
    customer_id: Mapped[str | None] = mapped_column(ID)
    amount_at_risk_paise: Mapped[int] = mapped_column(BigInteger, nullable=False)
    recoverable_amount_paise: Mapped[int] = mapped_column(BigInteger, nullable=False)
    state: Mapped[str] = mapped_column(SHORT, nullable=False)
    stop_reason: Mapped[str | None] = mapped_column(SHORT)
    ineligible_reason: Mapped[str | None] = mapped_column(SHORT)
    opportunity_score: Mapped[float | None] = mapped_column(Float)
    recovery_probability: Mapped[float | None] = mapped_column(Float)
    expected_recovery_value_paise: Mapped[int | None] = mapped_column(BigInteger)
    net_value_paise: Mapped[int | None] = mapped_column(BigInteger)
    incremental_net_paise: Mapped[int | None] = mapped_column(BigInteger)
    fatigue_score: Mapped[float | None] = mapped_column(Float)
    priority_rank: Mapped[int | None] = mapped_column(Integer)
    window_ends_at: Mapped[datetime | None] = mapped_column(DateTime)
    incident_id: Mapped[str | None] = mapped_column(ID)
    experiment_arm: Mapped[str | None] = mapped_column(SHORT)
    batch_run_id: Mapped[str | None] = mapped_column(ID)
    autonomy_mode_at_open: Mapped[str | None] = mapped_column(SHORT)
    policy_version_pinned: Mapped[int | None] = mapped_column(Integer)
    attempt_no: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    counterfactual_erv_paise: Mapped[int | None] = mapped_column(BigInteger)
    cost_avoided_paise: Mapped[int | None] = mapped_column(BigInteger)
    damage_avoided_paise: Mapped[int | None] = mapped_column(BigInteger)
    opened_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime)
    __table_args__ = (
        UniqueConstraint("merchant_id", "subject_type", "subject_id", name="uq_case_subject"),
        Index("ix_case_queue", "merchant_id", "state", "priority_rank"),
        Index("ix_case_batch", "batch_run_id"),
    )


class CaseStateTransition(Base):
    __tablename__ = "case_state_transitions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    case_id: Mapped[str] = mapped_column(ID, nullable=False)
    seq: Mapped[int] = mapped_column(Integer, nullable=False)
    from_state: Mapped[str | None] = mapped_column(SHORT)
    to_state: Mapped[str] = mapped_column(SHORT, nullable=False)
    trigger: Mapped[str] = mapped_column(SHORT, nullable=False)
    reason: Mapped[str | None] = mapped_column(Text)
    actor: Mapped[str] = mapped_column(SHORT, nullable=False)
    at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    __table_args__ = (
        UniqueConstraint("case_id", "seq", name="uq_transition_seq"),
        Index("ix_transition_case", "case_id", "seq"),
    )


class Diagnosis(Base):
    __tablename__ = "diagnoses"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    case_id: Mapped[str] = mapped_column(ID, nullable=False)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    root_cause: Mapped[str] = mapped_column(SHORT, nullable=False)
    root_cause_family: Mapped[str] = mapped_column(SHORT, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    effective_confidence: Mapped[float] = mapped_column(Float, nullable=False)
    evidence: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    alternative_hypothesis: Mapped[str | None] = mapped_column(SHORT)
    alternative_confidence: Mapped[float | None] = mapped_column(Float)
    uncertainty_note: Mapped[str | None] = mapped_column(Text)
    recommended_family: Mapped[str | None] = mapped_column(SHORT)
    produced_by: Mapped[str] = mapped_column(SHORT, nullable=False)
    model_version: Mapped[str | None] = mapped_column(SHORT)
    latency_ms: Mapped[int | None] = mapped_column(Integer)
    dropped_evidence: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    __table_args__ = (Index("ix_diag_case", "case_id"),)


class Decision(Base):
    __tablename__ = "decisions"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    case_id: Mapped[str] = mapped_column(ID, nullable=False)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    diagnosis_id: Mapped[str | None] = mapped_column(ID)
    attempt_no: Mapped[int] = mapped_column(Integer, nullable=False)
    selected_action: Mapped[str] = mapped_column(SHORT, nullable=False)
    selected_channel: Mapped[str | None] = mapped_column(SHORT)
    rationale: Mapped[str] = mapped_column(Text, nullable=False)
    recovery_probability: Mapped[float | None] = mapped_column(Float)
    erv_paise: Mapped[int | None] = mapped_column(BigInteger)
    net_value_paise: Mapped[int | None] = mapped_column(BigInteger)
    incremental_net_paise: Mapped[int | None] = mapped_column(BigInteger)
    confidence: Mapped[float | None] = mapped_column(Float)
    decided_by: Mapped[str] = mapped_column(SHORT, nullable=False)
    agent_version: Mapped[str | None] = mapped_column(SHORT)
    llm_top_action: Mapped[str | None] = mapped_column(SHORT)
    economic_top_action: Mapped[str | None] = mapped_column(SHORT)
    disagreement: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    disagreement_winner: Mapped[str | None] = mapped_column(SHORT)
    context_snapshot: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    __table_args__ = (Index("ix_decision_case", "case_id", "attempt_no"),)


class EvaluatedAlternative(Base):
    __tablename__ = "evaluated_alternatives"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    decision_id: Mapped[str] = mapped_column(ID, nullable=False)
    case_id: Mapped[str] = mapped_column(ID, nullable=False)
    action: Mapped[str] = mapped_column(SHORT, nullable=False)
    channel: Mapped[str | None] = mapped_column(SHORT)
    probability: Mapped[float | None] = mapped_column(Float)
    erv_paise: Mapped[int | None] = mapped_column(BigInteger)
    cost_paise: Mapped[int | None] = mapped_column(BigInteger)
    fatigue_cost_paise: Mapped[int | None] = mapped_column(BigInteger)
    risk_cost_paise: Mapped[int | None] = mapped_column(BigInteger)
    relationship_cost_paise: Mapped[int | None] = mapped_column(BigInteger)
    net_value_paise: Mapped[int | None] = mapped_column(BigInteger)
    incremental_net_paise: Mapped[int | None] = mapped_column(BigInteger)
    legal: Mapped[bool] = mapped_column(Boolean, nullable=False)
    policy_allowed: Mapped[bool | None] = mapped_column(Boolean)
    selected: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    rejection_reason: Mapped[str | None] = mapped_column(Text)
    rejection_kind: Mapped[str | None] = mapped_column(SHORT)
    llm_proposed: Mapped[bool] = mapped_column(Boolean, default=False)
    llm_rank: Mapped[int | None] = mapped_column(Integer)
    __table_args__ = (Index("ix_alt_decision", "decision_id"),)


class PolicyEvaluation(Base):
    __tablename__ = "policy_evaluations"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    case_id: Mapped[str] = mapped_column(ID, nullable=False)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    decision_id: Mapped[str] = mapped_column(ID, nullable=False)
    action: Mapped[str] = mapped_column(SHORT, nullable=False)
    policy_version: Mapped[int] = mapped_column(Integer, nullable=False)
    result: Mapped[str] = mapped_column(SHORT, nullable=False)
    rules_evaluated: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    failed_rules: Mapped[list] = mapped_column(JSON, default=list)
    downgraded_to: Mapped[str | None] = mapped_column(SHORT)
    token_id: Mapped[str | None] = mapped_column(ID)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    __table_args__ = (
        CheckConstraint(
            "result IN ('ALLOW','DENY','REQUIRE_APPROVAL','DOWNGRADE')", name="ck_policy_result"
        ),
        Index("ix_policyeval_case", "case_id"),
    )


class Intervention(Base):
    __tablename__ = "interventions"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    case_id: Mapped[str] = mapped_column(ID, nullable=False)
    decision_id: Mapped[str] = mapped_column(ID, nullable=False)
    action: Mapped[str] = mapped_column(SHORT, nullable=False)
    channel: Mapped[str | None] = mapped_column(SHORT)
    idempotency_key: Mapped[str] = mapped_column(String(80), nullable=False, unique=True)
    token_id: Mapped[str | None] = mapped_column(ID)
    status: Mapped[str] = mapped_column(SHORT, nullable=False)
    cost_paise: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    message_id: Mapped[str | None] = mapped_column(ID)
    payload_snapshot: Mapped[dict] = mapped_column(JSON, default=dict)
    scheduled_for: Mapped[datetime | None] = mapped_column(DateTime)
    dispatched_at: Mapped[datetime | None] = mapped_column(DateTime)
    delivery_confirmed_at: Mapped[datetime | None] = mapped_column(DateTime)
    cancelled_reason: Mapped[str | None] = mapped_column(SHORT)
    attribution_window_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    __table_args__ = (
        CheckConstraint(
            "status IN ('scheduled','dispatched','delivered','failed','cancelled','shadow_only',"
            "'delivery_unconfirmed')",
            name="ck_intervention_status",
        ),
        Index("ix_intervention_case", "case_id"),
    )


class Outcome(Base):
    __tablename__ = "outcomes"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    case_id: Mapped[str] = mapped_column(ID, nullable=False)
    intervention_id: Mapped[str | None] = mapped_column(ID)
    outcome_type: Mapped[str] = mapped_column(SHORT, nullable=False)
    amount_recovered_paise: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    caused_by_intervention: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    occurred_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    detected_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    __table_args__ = (Index("ix_outcome_case", "case_id"),)


class AttributionRecord(Base):
    __tablename__ = "attribution_records"
    case_id: Mapped[str] = mapped_column(ID, primary_key=True)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    attribution_class: Mapped[str] = mapped_column(SHORT, nullable=False)
    attributed_amount_paise: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    gross_recovered_paise: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    attribution_window_minutes: Mapped[int | None] = mapped_column(Integer)
    evidence: Mapped[dict] = mapped_column(JSON, default=dict)
    computed_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    __table_args__ = (
        CheckConstraint(
            "attribution_class IN ('DIRECTLY_RECOVERED','LIKELY_RECOVERED','NATURAL_RECOVERY',"
            "'UNKNOWN','NOT_RECOVERED')",
            name="ck_attribution_class",
        ),
    )


class FatigueLedger(Base):
    __tablename__ = "fatigue_ledger"
    customer_id: Mapped[str] = mapped_column(ID, primary_key=True)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    contacts_7d: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    contacts_30d: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    retries_7d: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    ignored_streak: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    channels_used_30d: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    last_contact_at: Mapped[datetime | None] = mapped_column(DateTime)
    last_response_at: Mapped[datetime | None] = mapped_column(DateTime)
    fatigue_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    attention_budget_spent_paise: Mapped[int] = mapped_column(
        BigInteger, nullable=False, default=0
    )
    updated_at: Mapped[datetime | None] = mapped_column(DateTime)


class RecoveryMemory(Base):
    __tablename__ = "recovery_memory"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    customer_id: Mapped[str] = mapped_column(ID, nullable=False)
    context_fingerprint: Mapped[str] = mapped_column(String(80), nullable=False)
    action: Mapped[str] = mapped_column(SHORT, nullable=False)
    channel: Mapped[str | None] = mapped_column(SHORT)
    outcome: Mapped[str] = mapped_column(SHORT, nullable=False)
    hours_to_outcome: Mapped[float | None] = mapped_column(Float)
    amount_paise: Mapped[int | None] = mapped_column(BigInteger)
    occurred_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    __table_args__ = (
        Index("ix_memory_customer", "merchant_id", "customer_id", "occurred_at"),
        Index("ix_memory_fingerprint", "merchant_id", "context_fingerprint", "action"),
    )


class Communication(Base):
    __tablename__ = "communications"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    customer_id: Mapped[str] = mapped_column(ID, nullable=False)
    case_id: Mapped[str | None] = mapped_column(ID)
    intervention_id: Mapped[str | None] = mapped_column(ID)
    channel: Mapped[str] = mapped_column(SHORT, nullable=False)
    language: Mapped[str] = mapped_column(SHORT, nullable=False)
    template_id: Mapped[str] = mapped_column(SHORT, nullable=False)
    rendered_body: Mapped[str] = mapped_column(Text, nullable=False)
    variables: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    guard_checks: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    blocked: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    blocked_reason: Mapped[str | None] = mapped_column(SHORT)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime)
    responded_at: Mapped[datetime | None] = mapped_column(DateTime)
    response_type: Mapped[str | None] = mapped_column(SHORT)


class GatewayHealthSample(Base):
    __tablename__ = "gateway_health_samples"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    gateway_id: Mapped[str] = mapped_column(SHORT, nullable=False)
    rail: Mapped[str | None] = mapped_column(SHORT)
    window_start: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    window_end: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    attempts: Mapped[int] = mapped_column(Integer, nullable=False)
    failures: Mapped[int] = mapped_column(Integer, nullable=False)
    failure_rate: Mapped[float] = mapped_column(Float, nullable=False)
    baseline_rate: Mapped[float] = mapped_column(Float, nullable=False)
    z_score: Mapped[float | None] = mapped_column(Float)
    ratio: Mapped[float | None] = mapped_column(Float)
    concentration: Mapped[float | None] = mapped_column(Float)
    health_score: Mapped[float] = mapped_column(Float, nullable=False)
    top_failure_code: Mapped[str | None] = mapped_column(SHORT)
    __table_args__ = (Index("ix_health_gw_window", "gateway_id", "window_end"),)


class Incident(Base):
    __tablename__ = "incidents"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    merchant_id: Mapped[str | None] = mapped_column(ID)
    gateway_id: Mapped[str | None] = mapped_column(SHORT)
    rail: Mapped[str | None] = mapped_column(SHORT)
    issuer_bank: Mapped[str | None] = mapped_column(SHORT)
    failure_code: Mapped[str | None] = mapped_column(SHORT)
    status: Mapped[str] = mapped_column(SHORT, nullable=False)
    detected_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    onset_at: Mapped[datetime | None] = mapped_column(DateTime)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime)
    observed_rate: Mapped[float | None] = mapped_column(Float)
    baseline_rate: Mapped[float | None] = mapped_column(Float)
    z_score: Mapped[float | None] = mapped_column(Float)
    ratio: Mapped[float | None] = mapped_column(Float)
    concentration: Mapped[float | None] = mapped_column(Float)
    affected_cases: Mapped[int] = mapped_column(Integer, default=0)
    affected_amount_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    affected_transactions: Mapped[int] = mapped_column(Integer, default=0)
    affected_issuers: Mapped[int] = mapped_column(Integer, default=0)
    suppressed_actions: Mapped[int] = mapped_column(Integer, default=0)
    suppressed_cost_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    detection_latency_s: Mapped[int | None] = mapped_column(Integer)
    healthy_windows: Mapped[int] = mapped_column(Integer, default=0)
    evidence: Mapped[dict] = mapped_column(JSON, default=dict)
    postmortem: Mapped[dict] = mapped_column(JSON, default=dict)
    __table_args__ = (
        CheckConstraint("status IN ('open','monitoring','resolved')", name="ck_incident_status"),
    )


class Experiment(Base):
    __tablename__ = "experiments"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    hypothesis: Mapped[str | None] = mapped_column(Text)
    arms: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    allocation: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    guardrail_metrics: Mapped[list] = mapped_column(JSON, default=list)
    min_sample_per_arm: Mapped[int] = mapped_column(Integer, default=200)
    started_at: Mapped[datetime | None] = mapped_column(DateTime)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(SHORT, nullable=False)
    primary_metric: Mapped[str] = mapped_column(
        SHORT, nullable=False, default="incremental_net_recovery"
    )
    results: Mapped[dict] = mapped_column(JSON, default=dict)


class ExperimentAssignment(Base):
    __tablename__ = "experiment_assignments"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    experiment_id: Mapped[str] = mapped_column(ID, nullable=False)
    case_id: Mapped[str] = mapped_column(ID, nullable=False)
    arm: Mapped[str] = mapped_column(SHORT, nullable=False)
    stratum: Mapped[str | None] = mapped_column(SHORT)
    __table_args__ = (UniqueConstraint("experiment_id", "case_id", name="uq_exp_case"),)


class BatchRun(Base):
    __tablename__ = "batch_runs"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    merchant_id: Mapped[str | None] = mapped_column(ID)
    seed: Mapped[int] = mapped_column(Integer, nullable=False)
    dataset: Mapped[str] = mapped_column(SHORT, nullable=False)
    event_count: Mapped[int] = mapped_column(Integer, nullable=False)
    policy_version: Mapped[int] = mapped_column(Integer, nullable=False)
    agent_version: Mapped[str] = mapped_column(SHORT, nullable=False)
    code_sha: Mapped[str] = mapped_column(SHORT, nullable=False)
    autonomy_mode: Mapped[str] = mapped_column(SHORT, nullable=False)
    control_fraction: Mapped[float] = mapped_column(Float, nullable=False, default=0.3)
    llm_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    chaos: Mapped[list] = mapped_column(JSON, default=list)
    started_at: Mapped[datetime | None] = mapped_column(DateTime)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(SHORT, nullable=False, default="running")
    report: Mapped[dict] = mapped_column(JSON, default=dict)
    report_hash: Mapped[str | None] = mapped_column(String(64))


class AuditEvent(Base):
    __tablename__ = "audit_events"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    case_id: Mapped[str | None] = mapped_column(ID)
    seq: Mapped[int] = mapped_column(Integer, nullable=False)
    ts: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    actor: Mapped[str] = mapped_column(SHORT, nullable=False)
    event: Mapped[str] = mapped_column(SHORT, nullable=False)
    agent_version: Mapped[str | None] = mapped_column(SHORT)
    policy_version: Mapped[int | None] = mapped_column(Integer)
    model_version: Mapped[str | None] = mapped_column(SHORT)
    code_sha: Mapped[str | None] = mapped_column(SHORT)
    input_snapshot: Mapped[dict] = mapped_column(JSON, default=dict)
    decision: Mapped[dict] = mapped_column(JSON, default=dict)
    reason: Mapped[str | None] = mapped_column(Text)
    confidence: Mapped[float | None] = mapped_column(Float)
    action: Mapped[dict] = mapped_column(JSON, default=dict)
    policy_result: Mapped[dict] = mapped_column(JSON, default=dict)
    execution_result: Mapped[dict] = mapped_column(JSON, default=dict)
    outcome: Mapped[dict] = mapped_column(JSON, default=dict)
    prev_hash: Mapped[str | None] = mapped_column(String(64))
    hash: Mapped[str] = mapped_column(String(64), nullable=False)
    __table_args__ = (Index("ix_audit_case", "case_id", "seq"), Index("ix_audit_seq", "seq"))


class EventRow(Base):
    __tablename__ = "events"
    event_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    seq: Mapped[int] = mapped_column(Integer, nullable=False)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    event_type: Mapped[str] = mapped_column(SHORT, nullable=False)
    occurred_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    received_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    provenance: Mapped[str] = mapped_column(SHORT, nullable=False)
    schema_version: Mapped[str] = mapped_column(SHORT, nullable=False)
    subject_type: Mapped[str] = mapped_column(SHORT, nullable=False)
    subject_id: Mapped[str] = mapped_column(ID, nullable=False)
    actor: Mapped[str] = mapped_column(SHORT, nullable=False)
    payload: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    trace_id: Mapped[str | None] = mapped_column(SHORT)
    batch_run_id: Mapped[str | None] = mapped_column(ID)
    __table_args__ = (
        Index("ix_event_stream", "merchant_id", "occurred_at", "seq"),
        Index("ix_event_subject", "subject_type", "subject_id"),
    )


class EventDedupe(Base):
    __tablename__ = "event_dedupe"
    event_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    first_seen_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    result_ref: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)


class IdempotencyKey(Base):
    __tablename__ = "idempotency_keys"
    key: Mapped[str] = mapped_column(String(80), primary_key=True)
    scope: Mapped[str] = mapped_column(SHORT, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    result: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)


class PolicyTokenRow(Base):
    __tablename__ = "policy_tokens"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    case_id: Mapped[str] = mapped_column(ID, nullable=False)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    action: Mapped[str] = mapped_column(SHORT, nullable=False)
    policy_version: Mapped[int] = mapped_column(Integer, nullable=False)
    issued_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    signature: Mapped[str] = mapped_column(String(64), nullable=False)
    consumed_at: Mapped[datetime | None] = mapped_column(DateTime)
    invalidated_at: Mapped[datetime | None] = mapped_column(DateTime)
    invalidated_reason: Mapped[str | None] = mapped_column(SHORT)


class EscalationPacket(Base):
    __tablename__ = "escalation_packets"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    case_id: Mapped[str] = mapped_column(ID, nullable=False, unique=True)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    packet: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    completeness_score: Mapped[float] = mapped_column(Float, nullable=False)
    why_escalated: Mapped[str] = mapped_column(Text, nullable=False)
    accepted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)


class Offer(Base):
    __tablename__ = "offers"
    id: Mapped[str] = mapped_column(ID, primary_key=True)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    code: Mapped[str] = mapped_column(SHORT, nullable=False)
    discount_bps: Mapped[int] = mapped_column(Integer, nullable=False)
    eligible_segments: Mapped[list] = mapped_column(JSON, default=list)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime)
    approved: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)


class GraphEdge(Base):
    __tablename__ = "graph_edges"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    src_type: Mapped[str] = mapped_column(SHORT, nullable=False)
    src_id: Mapped[str] = mapped_column(ID, nullable=False)
    edge: Mapped[str] = mapped_column(SHORT, nullable=False)
    dst_type: Mapped[str] = mapped_column(SHORT, nullable=False)
    dst_id: Mapped[str] = mapped_column(ID, nullable=False)
    at: Mapped[datetime | None] = mapped_column(DateTime)
    attrs: Mapped[dict] = mapped_column(JSON, default=dict)
    __table_args__ = (
        Index("ix_edge_src", "merchant_id", "src_type", "src_id", "edge"),
        Index("ix_edge_dst", "merchant_id", "dst_type", "dst_id", "edge"),
    )


class ActionAffinity(Base):
    __tablename__ = "action_affinity"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    context_fingerprint: Mapped[str] = mapped_column(String(80), nullable=False)
    action: Mapped[str] = mapped_column(SHORT, nullable=False)
    trials: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    successes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    affinity: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    updated_at: Mapped[datetime | None] = mapped_column(DateTime)
    __table_args__ = (
        UniqueConstraint("merchant_id", "context_fingerprint", "action", name="uq_affinity"),
    )


class TimingAffinity(Base):
    __tablename__ = "timing_affinity"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    failure_code: Mapped[str] = mapped_column(SHORT, nullable=False)
    day_of_month_bucket: Mapped[str] = mapped_column(SHORT, nullable=False)
    delay_bucket: Mapped[str] = mapped_column(SHORT, nullable=False)
    trials: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    successes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    rate: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    __table_args__ = (
        UniqueConstraint(
            "merchant_id",
            "failure_code",
            "day_of_month_bucket",
            "delay_bucket",
            name="uq_timing_affinity",
        ),
    )


class OracleGroundTruth(Base):
    """Generator-written counterfactual. Readable ONLY by reclaim.sim.world and reclaim.eval.oracle.

    No decision-path module (risk, features, economics, agent, policy, executor) may import or
    query this table. tests/property/test_oracle_isolation.py enforces that.
    """

    __tablename__ = "oracle_ground_truth"
    subject_type: Mapped[str] = mapped_column(SHORT, primary_key=True)
    subject_id: Mapped[str] = mapped_column(ID, primary_key=True)
    merchant_id: Mapped[str] = mapped_column(ID, nullable=False)
    would_recover_naturally: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    natural_recovery_at: Mapped[datetime | None] = mapped_column(DateTime)
    natural_recovery_amount_paise: Mapped[int] = mapped_column(BigInteger, default=0)
    race_window: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    notes: Mapped[str | None] = mapped_column(Text)


ALL_TABLES = tuple(Base.metadata.sorted_tables)
