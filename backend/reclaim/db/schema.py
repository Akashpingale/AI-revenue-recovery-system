from __future__ import annotations

import logging

from sqlalchemy import Engine, text

from .models import Base
from .session import get_engine, is_postgres

log = logging.getLogger(__name__)

FUNNEL_VIEW = """
CREATE VIEW v_recovery_funnel AS
SELECT
  c.merchant_id AS merchant_id,
  c.batch_run_id AS batch_run_id,
  SUM(c.amount_at_risk_paise) AS at_risk,
  SUM(CASE WHEN c.ineligible_reason IS NULL THEN c.amount_at_risk_paise ELSE 0 END) AS eligible,
  SUM(CASE WHEN c.ineligible_reason IS NULL AND c.incremental_net_paise > 0
           THEN c.recoverable_amount_paise ELSE 0 END) AS worth_attempting,
  SUM(CASE WHEN EXISTS (
        SELECT 1 FROM interventions i
        WHERE i.case_id = c.id
          AND i.status IN ('dispatched','delivered','delivery_unconfirmed')
      ) THEN c.recoverable_amount_paise ELSE 0 END) AS attempted,
  SUM(COALESCE((SELECT SUM(o.amount_recovered_paise) FROM outcomes o
                WHERE o.case_id = c.id AND o.amount_recovered_paise > 0), 0)) AS recovered
FROM recovery_cases c
GROUP BY c.merchant_id, c.batch_run_id
"""

TENANT_TABLES = (
    "customers",
    "transactions",
    "payment_attempts",
    "subscriptions",
    "mandates",
    "invoices",
    "promises_to_pay",
    "checkout_sessions",
    "recovery_cases",
    "diagnoses",
    "decisions",
    "policy_evaluations",
    "interventions",
    "outcomes",
    "attribution_records",
    "fatigue_ledger",
    "recovery_memory",
    "communications",
    "audit_events",
    "events",
    "escalation_packets",
    "offers",
    "graph_edges",
    "policy_tokens",
)


def create_schema(engine: Engine | None = None) -> None:
    eng = engine or get_engine()
    Base.metadata.create_all(eng)
    with eng.begin() as conn:
        exists = conn.execute(
            text(
                "SELECT count(*) FROM information_schema.views WHERE table_name='v_recovery_funnel'"
            )
            if is_postgres(eng)
            else text("SELECT count(*) FROM sqlite_master WHERE type='view' AND name='v_recovery_funnel'")
        ).scalar()
        if not exists:
            conn.execute(text(FUNNEL_VIEW))
    if is_postgres(eng):
        apply_postgres_hardening(eng)


def drop_schema(engine: Engine | None = None) -> None:
    eng = engine or get_engine()
    with eng.begin() as conn:
        conn.execute(text("DROP VIEW IF EXISTS v_recovery_funnel"))
    Base.metadata.drop_all(eng)


def apply_postgres_hardening(engine: Engine) -> None:
    statements: list[str] = []
    for tbl in TENANT_TABLES:
        statements.append(f"ALTER TABLE {tbl} ENABLE ROW LEVEL SECURITY")
        statements.append(f"DROP POLICY IF EXISTS tenant_isolation ON {tbl}")
        statements.append(
            f"CREATE POLICY tenant_isolation ON {tbl} USING "
            "(merchant_id = current_setting('app.merchant_id', true) "
            "OR current_setting('app.merchant_id', true) IS NULL)"
        )
    statements.append("REVOKE UPDATE, DELETE ON audit_events FROM PUBLIC")
    for stmt in statements:
        try:
            with engine.begin() as conn:
                conn.execute(text(stmt))
        except Exception as exc:
            log.warning("postgres hardening skipped: %s (%s)", stmt.split(" ON ")[0], exc)


def truncate_all(engine: Engine | None = None) -> None:
    eng = engine or get_engine()
    with eng.begin() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            conn.execute(table.delete())
