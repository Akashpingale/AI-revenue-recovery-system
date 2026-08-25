from __future__ import annotations

import argparse
import json
import math
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from ..domain.config import VERTICAL_PRESETS
from ..domain.enums import (
    Channel,
    FailureClass,
    FailureCode,
    Language,
    ProvenanceTag,
    Rail,
)
from ..domain.rails import FAILURE_CODE_CLASS
from ..events.catalogue import EventType
from ..settings import DATA_DIR
from ..sim.outage import Outage, OutageSchedule
from ..sim.rng import choice, clamp, draw, draw_beta, draw_int, draw_lognormal

WORLD_NOW = datetime(2026, 8, 25, 10, 0, 0)
WORLD_DAYS = 30

GATEWAYS = ("gw_axis", "gw_hdfc", "gw_icici")
ISSUERS = ("SBI", "HDFC", "ICICI", "AXIS", "KOTAK", "PNB")

RAIL_WEIGHTS: dict[str, float] = {
    Rail.UPI.value: 0.40,
    Rail.CARD.value: 0.26,
    Rail.UPI_AUTOPAY.value: 0.12,
    Rail.NETBANKING.value: 0.10,
    Rail.WALLET.value: 0.07,
    Rail.CARD_EMANDATE.value: 0.03,
    Rail.NACH.value: 0.015,
    Rail.PPI.value: 0.005,
}

RAIL_FAILURE_CODES: dict[str, dict[str, float]] = {
    Rail.UPI.value: {
        FailureCode.GATEWAY_TIMEOUT.value: 0.26,
        FailureCode.NETWORK_ERROR.value: 0.14,
        FailureCode.ISSUER_UNAVAILABLE.value: 0.13,
        FailureCode.INSUFFICIENT_FUNDS.value: 0.24,
        FailureCode.INVALID_VPA.value: 0.08,
        FailureCode.LIMIT_EXCEEDED.value: 0.07,
        FailureCode.AUTHENTICATION_FAILED.value: 0.06,
        FailureCode.RISK_BLOCKED.value: 0.02,
    },
    Rail.CARD.value: {
        FailureCode.GATEWAY_TIMEOUT.value: 0.20,
        FailureCode.NETWORK_ERROR.value: 0.09,
        FailureCode.ISSUER_UNAVAILABLE.value: 0.11,
        FailureCode.INSUFFICIENT_FUNDS.value: 0.17,
        FailureCode.DO_NOT_HONOUR.value: 0.20,
        FailureCode.CARD_EXPIRED.value: 0.09,
        FailureCode.AUTHENTICATION_FAILED.value: 0.10,
        FailureCode.RISK_BLOCKED.value: 0.04,
    },
    Rail.UPI_AUTOPAY.value: {
        FailureCode.INSUFFICIENT_FUNDS.value: 0.38,
        FailureCode.MANDATE_REVOKED.value: 0.18,
        FailureCode.GATEWAY_TIMEOUT.value: 0.16,
        FailureCode.ISSUER_UNAVAILABLE.value: 0.13,
        FailureCode.LIMIT_EXCEEDED.value: 0.11,
        FailureCode.RISK_BLOCKED.value: 0.04,
    },
    Rail.CARD_EMANDATE.value: {
        FailureCode.INSUFFICIENT_FUNDS.value: 0.30,
        FailureCode.MANDATE_REVOKED.value: 0.20,
        FailureCode.CARD_EXPIRED.value: 0.19,
        FailureCode.DO_NOT_HONOUR.value: 0.16,
        FailureCode.GATEWAY_TIMEOUT.value: 0.15,
    },
    Rail.NETBANKING.value: {
        FailureCode.GATEWAY_TIMEOUT.value: 0.30,
        FailureCode.ISSUER_UNAVAILABLE.value: 0.24,
        FailureCode.AUTHENTICATION_FAILED.value: 0.22,
        FailureCode.INSUFFICIENT_FUNDS.value: 0.18,
        FailureCode.RISK_BLOCKED.value: 0.06,
    },
    Rail.WALLET.value: {
        FailureCode.INSUFFICIENT_FUNDS.value: 0.44,
        FailureCode.GATEWAY_TIMEOUT.value: 0.24,
        FailureCode.NETWORK_ERROR.value: 0.18,
        FailureCode.LIMIT_EXCEEDED.value: 0.14,
    },
    Rail.NACH.value: {
        FailureCode.INSUFFICIENT_FUNDS.value: 0.46,
        FailureCode.MANDATE_REVOKED.value: 0.30,
        FailureCode.ISSUER_UNAVAILABLE.value: 0.24,
    },
    Rail.PPI.value: {
        FailureCode.INSUFFICIENT_FUNDS.value: 0.55,
        FailureCode.LIMIT_EXCEEDED.value: 0.25,
        FailureCode.GATEWAY_TIMEOUT.value: 0.20,
    },
}

BASE_NATURAL_RECOVERY: dict[str, float] = {
    FailureCode.GATEWAY_TIMEOUT.value: 0.34,
    FailureCode.NETWORK_ERROR.value: 0.32,
    FailureCode.ISSUER_UNAVAILABLE.value: 0.28,
    FailureCode.INSUFFICIENT_FUNDS.value: 0.20,
    FailureCode.LIMIT_EXCEEDED.value: 0.16,
    FailureCode.AUTHENTICATION_FAILED.value: 0.19,
    FailureCode.DO_NOT_HONOUR.value: 0.10,
    FailureCode.CARD_EXPIRED.value: 0.02,
    FailureCode.INVALID_VPA.value: 0.015,
    FailureCode.MANDATE_REVOKED.value: 0.008,
    FailureCode.RISK_BLOCKED.value: 0.008,
    FailureCode.GATEWAY_DEGRADED.value: 0.36,
}

AGING_NATURAL_RECOVERY: dict[str, float] = {"0-7": 0.62, "8-30": 0.41, "31-60": 0.23, "60+": 0.11}

LANGUAGE_WEIGHTS: dict[str, float] = {
    Language.EN.value: 0.46,
    Language.HI.value: 0.30,
    Language.HI_EN.value: 0.14,
    Language.MR.value: 0.10,
}


@dataclass
class GeneratorConfig:
    seed: int = 42
    dataset: str = "benchmark"
    customers: int = 2000
    transactions: int = 12000
    checkout_sessions: int = 3500
    subscriptions: int = 900
    invoices: int = 700
    promises: int = 210
    outage_episodes: int = 3
    duplicate_event_rate: float = 0.007
    race_window_rate: float = 0.012
    opt_out_rate: float = 0.03
    max_events: int | None = None
    min_events: int = 10000
    now: datetime = WORLD_NOW
    days: int = WORLD_DAYS
    holdout_mode: bool = False


MERCHANT_SPLIT = (
    ("mrc_saas0001", "Northwind SaaS", "saas", "Subscription SaaS", 0.30),
    ("mrc_d2c00001", "Kirana Mart", "d2c", "D2C Commerce", 0.55),
    ("mrc_b2b00001", "Bharat Components", "b2b", "B2B Receivables", 0.15),
)

AMOUNT_PARAMS = {
    "saas": (math.log(4500), 0.60),
    "d2c": (math.log(1800), 0.85),
    "b2b": (math.log(65000), 0.80),
}


@dataclass
class Dataset:
    meta: dict[str, Any]
    merchants: list[dict[str, Any]] = field(default_factory=list)
    policies: list[dict[str, Any]] = field(default_factory=list)
    customers: list[dict[str, Any]] = field(default_factory=list)
    subscriptions: list[dict[str, Any]] = field(default_factory=list)
    mandates: list[dict[str, Any]] = field(default_factory=list)
    invoices: list[dict[str, Any]] = field(default_factory=list)
    promises: list[dict[str, Any]] = field(default_factory=list)
    checkout_sessions: list[dict[str, Any]] = field(default_factory=list)
    transactions: list[dict[str, Any]] = field(default_factory=list)
    offers: list[dict[str, Any]] = field(default_factory=list)
    oracle: list[dict[str, Any]] = field(default_factory=list)
    outages: list[dict[str, Any]] = field(default_factory=list)
    events: list[dict[str, Any]] = field(default_factory=list)
    distribution: dict[str, Any] = field(default_factory=dict)

    def to_json(self) -> dict[str, Any]:
        return {
            "meta": self.meta,
            "merchants": self.merchants,
            "policies": self.policies,
            "customers": self.customers,
            "subscriptions": self.subscriptions,
            "mandates": self.mandates,
            "invoices": self.invoices,
            "promises": self.promises,
            "checkout_sessions": self.checkout_sessions,
            "transactions": self.transactions,
            "offers": self.offers,
            "oracle": self.oracle,
            "outages": self.outages,
            "events": self.events,
            "distribution": self.distribution,
        }


def _iso(dt: datetime) -> str:
    return dt.isoformat()


def _amount_paise(seed: int, vertical: str, key: str, holdout: bool) -> int:
    mu, sigma = AMOUNT_PARAMS[vertical]
    if holdout:
        mu += 0.35
        sigma += 0.15
    rupees = draw_lognormal(seed, "amount", mu, sigma, key)
    rupees = min(240000.0, max(120.0, rupees))
    return int(round(rupees * 100))


def _pick_rail(seed: int, vertical: str, key: str) -> str:
    if vertical == "saas":
        return choice(
            seed,
            "rail:saas",
            [Rail.UPI_AUTOPAY.value, Rail.CARD_EMANDATE.value, Rail.CARD.value, Rail.NACH.value],
            [0.55, 0.20, 0.18, 0.07],
            key,
        )
    if vertical == "b2b":
        return choice(
            seed,
            "rail:b2b",
            [Rail.NETBANKING.value, Rail.UPI.value, Rail.NACH.value, Rail.CARD.value],
            [0.45, 0.30, 0.15, 0.10],
            key,
        )
    options = list(RAIL_WEIGHTS.keys())
    weights = [RAIL_WEIGHTS[o] for o in options]
    return choice(seed, "rail:d2c", options, weights, key)


def _pick_failure_code(seed: int, rail: str, key: str) -> str:
    table = RAIL_FAILURE_CODES[rail]
    options = list(table.keys())
    weights = [table[o] for o in options]
    return choice(seed, "failcode", options, weights, key)


def _aging_bucket(days_overdue: int) -> str:
    if days_overdue <= 7:
        return "0-7"
    if days_overdue <= 30:
        return "8-30"
    if days_overdue <= 60:
        return "31-60"
    return "60+"


def _intent_score(reached_payment: bool, duration_s: int, switches: int, returning: bool) -> float:
    return round(
        clamp(
            0.4 * (1.0 if reached_payment else 0.0)
            + 0.3 * min(1.0, duration_s / 180.0)
            + 0.2 * (1.0 - min(1.0, switches / 3.0))
            + 0.1 * (1.0 if returning else 0.0)
        ),
        4,
    )


def _build_outages(cfg: GeneratorConfig, start: datetime) -> OutageSchedule:
    outages: list[Outage] = []
    for i in range(cfg.outage_episodes):
        gw = GATEWAYS[i % len(GATEWAYS)]
        rail = Rail.CARD if i == 0 else (Rail.UPI if i == 1 else Rail.NETBANKING)
        offset_h = 6 + draw_int(cfg.seed, "outage:offset", 0, cfg.days * 24 - 12, i)
        duration = draw_int(cfg.seed, "outage:dur", 12, 26, i)
        severity = 0.62 + 0.28 * draw(cfg.seed, "outage:sev", i)
        outages.append(
            Outage(
                gateway=gw,
                rail=rail,
                start=start + timedelta(hours=offset_h),
                duration_min=duration,
                failure_code=FailureCode.GATEWAY_DEGRADED,
                severity=round(severity, 3),
                ramp_min=2,
                partial=(i == cfg.outage_episodes - 1),
            )
        )
    outages.sort(key=lambda o: o.start)
    return OutageSchedule(outages)


def generate(cfg: GeneratorConfig) -> Dataset:
    seed = cfg.seed
    start = cfg.now - timedelta(days=cfg.days)
    schedule = _build_outages(cfg, start)

    ds = Dataset(
        meta={
            "dataset": cfg.dataset,
            "seed": seed,
            "provenance": ProvenanceTag.SYNTHETIC.value,
            "world_now": _iso(cfg.now),
            "world_start": _iso(start),
            "days": cfg.days,
            "generator_version": "1.0.0",
            "holdout_mode": cfg.holdout_mode,
        }
    )
    ds.outages = schedule.to_json()

    for mid, name, vertical, preset, _share in MERCHANT_SPLIT:
        ds.merchants.append(
            {
                "id": mid,
                "name": name,
                "vertical": vertical,
                "autonomy_mode": "AUTONOMOUS",
                "agent_enabled": True,
                "created_at": _iso(start - timedelta(days=400)),
            }
        )
        overrides = dict(VERTICAL_PRESETS[preset])
        ds.policies.append({"merchant_id": mid, "preset": preset, "overrides": _jsonable(overrides)})
        ds.offers.append(
            {
                "id": f"off_{mid[-6:]}",
                "merchant_id": mid,
                "code": f"RECOVER{mid[-3:].upper()}",
                "discount_bps": int(overrides.get("max_discount_bps", 500)),  # type: ignore[arg-type]
                "eligible_segments": ["HIGH_VALUE_REPEAT", "PREVIOUSLY_RECOVERED", "STANDARD"],
                "expires_at": _iso(cfg.now + timedelta(days=14)),
                "approved": bool(overrides.get("incentive_band_enabled", False)),
            }
        )

    customers = _gen_customers(cfg, ds, start)
    by_merchant: dict[str, list[dict[str, Any]]] = {m["id"]: [] for m in ds.merchants}
    for c in customers:
        by_merchant[c["merchant_id"]].append(c)

    events: list[dict[str, Any]] = []
    _gen_opt_outs(cfg, ds, customers, start, events)
    _gen_subscriptions(cfg, ds, by_merchant["mrc_saas0001"], start)
    _gen_invoices_and_promises(cfg, ds, by_merchant["mrc_b2b00001"], start)
    _gen_checkouts(cfg, ds, by_merchant["mrc_d2c00001"], start, events)
    _gen_transactions(cfg, ds, by_merchant, schedule, start, events)
    _gen_gateway_events(cfg, ds, schedule, events)
    _gen_mandate_events(cfg, ds, start, events)

    events.sort(key=lambda e: (e["occurred_at"], e["event_id"]))
    events = _inject_duplicates(cfg, events)
    if cfg.max_events is not None and len(events) > cfg.max_events:
        events = events[: cfg.max_events]
    ds.events = events
    ds.meta["event_count"] = len(events)
    ds.distribution = _distribution_report(ds)
    return ds


def _jsonable(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    return value


def _gen_customers(cfg: GeneratorConfig, ds: Dataset, start: datetime) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    shares = [s for *_x, s in MERCHANT_SPLIT]
    ids = [m[0] for m in MERCHANT_SPLIT]
    counts = [int(cfg.customers * s) for s in shares]
    counts[0] += cfg.customers - sum(counts)
    idx = 0
    ltvs: list[int] = []
    for mid, count in zip(ids, counts, strict=True):
        vertical = next(v for i, _n, v, _p, _s in MERCHANT_SPLIT if i == mid)
        for _ in range(count):
            idx += 1
            key = f"cus{idx:05d}"
            mu, sigma = (9.2, 1.1)
            if cfg.holdout_mode:
                mu, sigma = (9.6, 1.25)
            ltv_rupees = draw_lognormal(cfg.seed, "ltv", mu, sigma, key)
            ltv = int(min(4_000_000.0, max(200.0, ltv_rupees)) * 100)
            success = round(draw_beta(cfg.seed, "succ", 8, 2, key), 4)
            first_seen_days = draw_int(cfg.seed, "firstseen", 1, 900, key)
            engagement = round(clamp(draw_beta(cfg.seed, "eng", 5, 4, key)), 4)
            lang = choice(
                cfg.seed,
                "lang",
                list(LANGUAGE_WEIGHTS.keys()),
                list(LANGUAGE_WEIGHTS.values()),
                key,
            )
            pref_channel = choice(
                cfg.seed,
                "prefchan",
                [Channel.WHATSAPP.value, Channel.SMS.value, Channel.EMAIL.value],
                [0.45, 0.30, 0.25],
                key,
            )
            if vertical == "b2b":
                pref_channel = Channel.EMAIL.value
            txn_90d = draw_int(cfg.seed, "txn90", 0, 14, key)
            prev_failures = draw_int(cfg.seed, "prevfail", 0, 5, key)
            prev_recoveries = draw_int(cfg.seed, "prevrec", 0, max(1, prev_failures), key)
            row = {
                "id": f"cus_{idx:06d}",
                "merchant_id": mid,
                "external_ref": key,
                "lifetime_value_paise": ltv,
                "historical_success_rate": success,
                "engagement_score": engagement,
                "txn_count_90d": txn_90d,
                "previous_failures": prev_failures,
                "previous_recoveries": prev_recoveries,
                "preferred_language": lang,
                "preferred_channel": pref_channel,
                "opted_out": False,
                "opted_out_at": None,
                "first_seen_at": _iso(cfg.now - timedelta(days=first_seen_days)),
                "vertical": vertical,
            }
            ltvs.append(ltv)
            out.append(row)
    ordered = sorted(ltvs)
    n = len(ordered)
    for row in out:
        rank = _rank(ordered, row["lifetime_value_paise"])
        row["ltv_percentile"] = round(rank / max(1, n - 1), 4)
    ds.customers = out
    return out


def _rank(sorted_values: list[int], value: int) -> int:
    lo, hi = 0, len(sorted_values)
    while lo < hi:
        mid = (lo + hi) // 2
        if sorted_values[mid] < value:
            lo = mid + 1
        else:
            hi = mid
    return lo


def _gen_opt_outs(
    cfg: GeneratorConfig,
    ds: Dataset,
    customers: list[dict[str, Any]],
    start: datetime,
    events: list[dict[str, Any]],
) -> None:
    for c in customers:
        if draw(cfg.seed, "optout", c["id"]) >= cfg.opt_out_rate:
            continue
        at = start + timedelta(hours=draw_int(cfg.seed, "optout:at", 1, cfg.days * 24, c["id"]))
        c["opted_out"] = True
        c["opted_out_at"] = _iso(at)
        events.append(
            _event(
                cfg,
                EventType.CUSTOMER_OPTED_OUT,
                at,
                c["merchant_id"],
                "customer",
                c["id"],
                actor="comms",
                payload={"channel": "all", "at": _iso(at)},
            )
        )


def _gen_subscriptions(
    cfg: GeneratorConfig, ds: Dataset, customers: list[dict[str, Any]], start: datetime
) -> None:
    if not customers:
        return
    for i in range(cfg.subscriptions):
        c = customers[i % len(customers)]
        key = f"sub{i:05d}"
        plan = _amount_paise(cfg.seed, "saas", key, cfg.holdout_mode)
        cycle = "monthly" if draw(cfg.seed, "sub:cycle", key) < 0.82 else "annual"
        rail = _pick_rail(cfg.seed, "saas", key)
        mandate_id = f"mnd_{i:06d}"
        status = choice(
            cfg.seed, "mnd:status", ["active", "active", "active", "expired", "revoked"],
            [0.62, 0.15, 0.13, 0.06, 0.04], key,
        )
        notice_hours = draw_int(cfg.seed, "mnd:notice", 0, 60, key)
        has_notice = draw(cfg.seed, "mnd:hasnotice", key) < 0.72
        ds.mandates.append(
            {
                "id": mandate_id,
                "merchant_id": c["merchant_id"],
                "customer_id": c["id"],
                "rail": rail if rail in (Rail.UPI_AUTOPAY.value, Rail.CARD_EMANDATE.value, Rail.NACH.value) else Rail.UPI_AUTOPAY.value,
                "status": status,
                "max_amount_paise": max(plan * 2, 1_500_000),
                "category": choice(
                    cfg.seed, "mnd:cat",
                    ["general", "mutual_fund", "insurance", "credit_card_bill"],
                    [0.72, 0.10, 0.11, 0.07], key,
                ),
                "registered_at": _iso(start - timedelta(days=draw_int(cfg.seed, "mnd:reg", 30, 500, key))),
                "expires_at": _iso(cfg.now + timedelta(days=draw_int(cfg.seed, "mnd:exp", -20, 400, key))),
                "last_pre_debit_notice_at": _iso(cfg.now - timedelta(hours=notice_hours)) if has_notice else None,
            }
        )
        ds.subscriptions.append(
            {
                "id": f"sbs_{i:06d}",
                "merchant_id": c["merchant_id"],
                "customer_id": c["id"],
                "plan_amount_paise": plan,
                "billing_cycle": cycle,
                "mandate_id": mandate_id,
                "status": "active",
                "next_renewal_at": _iso(
                    cfg.now + timedelta(days=draw_int(cfg.seed, "sub:next", -28, 28, key))
                ),
                "consecutive_failures": 0,
            }
        )


def _gen_invoices_and_promises(
    cfg: GeneratorConfig, ds: Dataset, customers: list[dict[str, Any]], start: datetime
) -> None:
    if not customers:
        return
    overdue_ids: list[tuple[str, dict[str, Any]]] = []
    for i in range(cfg.invoices):
        c = customers[i % len(customers)]
        key = f"inv{i:05d}"
        amount = _amount_paise(cfg.seed, "b2b", key, cfg.holdout_mode)
        issued = start - timedelta(days=draw_int(cfg.seed, "inv:issued", 0, 70, key))
        terms = draw_int(cfg.seed, "inv:terms", 7, 45, key)
        due = issued + timedelta(days=terms)
        overdue = due < cfg.now and draw(cfg.seed, "inv:overdue", key) < 0.385
        days_overdue = max(0, (cfg.now - due).days)
        row = {
            "id": f"inv_{i:06d}",
            "merchant_id": c["merchant_id"],
            "customer_id": c["id"],
            "amount_paise": amount,
            "issued_at": _iso(issued),
            "due_at": _iso(due),
            "paid_at": None if overdue else _iso(due - timedelta(days=1)),
            "status": "overdue" if overdue else "paid",
            "aging_bucket": _aging_bucket(days_overdue) if overdue else None,
        }
        ds.invoices.append(row)
        if overdue:
            overdue_ids.append((row["id"], row))

    for i in range(cfg.promises):
        if not overdue_ids:
            break
        inv_id, inv = overdue_ids[i % len(overdue_ids)]
        key = f"ptp{i:05d}"
        promised_at = datetime.fromisoformat(inv["due_at"]) + timedelta(
            days=draw_int(cfg.seed, "ptp:at", 1, 12, key)
        )
        promised_for = promised_at + timedelta(days=draw_int(cfg.seed, "ptp:for", 3, 21, key))
        broken = promised_for < cfg.now and draw(cfg.seed, "ptp:broken", key) < 0.45
        ds.promises.append(
            {
                "id": f"ptp_{i:06d}",
                "merchant_id": inv["merchant_id"],
                "invoice_id": inv_id,
                "customer_id": inv["customer_id"],
                "amount_paise": inv["amount_paise"],
                "promised_at": _iso(promised_at),
                "promised_for": _iso(promised_for),
                "status": "broken" if broken else "open",
                "source": "email_thread",
                "trust_delta": -0.15 if broken else 0.0,
            }
        )


def _gen_checkouts(
    cfg: GeneratorConfig,
    ds: Dataset,
    customers: list[dict[str, Any]],
    start: datetime,
    events: list[dict[str, Any]],
) -> None:
    if not customers:
        return
    for i in range(cfg.checkout_sessions):
        c = customers[i % len(customers)]
        key = f"cko{i:05d}"
        cart = _amount_paise(cfg.seed, "d2c", key, cfg.holdout_mode)
        started = start + timedelta(
            minutes=draw_int(cfg.seed, "cko:start", 0, cfg.days * 24 * 60, key)
        )
        duration = draw_int(cfg.seed, "cko:dur", 15, 420, key)
        reached = draw(cfg.seed, "cko:reached", key) < 0.58
        switches = draw_int(cfg.seed, "cko:switch", 0, 4, key)
        returning = c["txn_count_90d"] > 1
        intent = _intent_score(reached, duration, switches, returning)
        abandoned = draw(cfg.seed, "cko:abandon", key) < 0.38
        rail = _pick_rail(cfg.seed, "d2c", key)
        row = {
            "id": f"cko_{i:06d}",
            "merchant_id": c["merchant_id"],
            "customer_id": c["id"],
            "cart_value_paise": cart,
            "started_at": _iso(started),
            "last_activity_at": _iso(started + timedelta(seconds=duration)),
            "duration_s": duration,
            "reached_payment_step": reached,
            "method_switch_count": switches,
            "intent_score": intent,
            "abandoned": abandoned,
            "rail": rail,
        }
        ds.checkout_sessions.append(row)
        events.append(
            _event(
                cfg,
                EventType.CHECKOUT_STARTED,
                started,
                c["merchant_id"],
                "checkout_session",
                row["id"],
                actor="web",
                payload={"cart_value_paise": cart, "rail": rail},
            )
        )
        if not abandoned:
            continue
        abandoned_at = started + timedelta(seconds=duration + 1800)
        events.append(
            _event(
                cfg,
                EventType.CHECKOUT_ABANDONED,
                abandoned_at,
                c["merchant_id"],
                "checkout_session",
                row["id"],
                actor="detector",
                payload={
                    "cart_value_paise": cart,
                    "intent_score": intent,
                    "duration_s": duration,
                    "reached_payment_step": reached,
                    "method_switch_count": switches,
                    "rail": rail,
                    "customer_id": c["id"],
                },
            )
        )
        p_nat = clamp((0.06 + 0.26 * intent) * (0.25 + 1.25 * c["historical_success_rate"]))
        _oracle(cfg, ds, "checkout_session", row["id"], c["merchant_id"], p_nat, cart, abandoned_at, key)


def _gen_transactions(
    cfg: GeneratorConfig,
    ds: Dataset,
    by_merchant: dict[str, list[dict[str, Any]]],
    schedule: OutageSchedule,
    start: datetime,
    events: list[dict[str, Any]],
) -> None:
    alloc = {"mrc_d2c00001": 0.55, "mrc_saas0001": 0.22, "mrc_b2b00001": 0.23}
    counts = {mid: int(cfg.transactions * share) for mid, share in alloc.items()}
    counts["mrc_d2c00001"] += cfg.transactions - sum(counts.values())

    subs_by_merchant = [s for s in ds.subscriptions]
    invoices_overdue = [i for i in ds.invoices if i["status"] == "overdue"]
    idx = 0
    for mid, count in counts.items():
        customers = by_merchant[mid]
        if not customers:
            continue
        vertical = next(v for i, _n, v, _p, _s in MERCHANT_SPLIT if i == mid)
        for j in range(count):
            idx += 1
            key = f"txn{idx:06d}"
            c = customers[draw_int(cfg.seed, "txn:cust", 0, len(customers), key)]
            created = start + timedelta(
                minutes=draw_int(cfg.seed, "txn:at", 0, cfg.days * 24 * 60, key)
            )
            subscription_id = None
            invoice_id = None
            amount = _amount_paise(cfg.seed, vertical, key, cfg.holdout_mode)
            rail = _pick_rail(cfg.seed, vertical, key)
            if vertical == "saas" and subs_by_merchant and j < cfg.subscriptions:
                sub = subs_by_merchant[j % len(subs_by_merchant)]
                subscription_id = sub["id"]
                amount = sub["plan_amount_paise"]
                c = next((x for x in customers if x["id"] == sub["customer_id"]), c)
            elif vertical == "b2b" and invoices_overdue and j < len(invoices_overdue):
                inv = invoices_overdue[j]
                invoice_id = inv["id"]
                amount = inv["amount_paise"]
                c = next((x for x in customers if x["id"] == inv["customer_id"]), c)
            gateway = GATEWAYS[draw_int(cfg.seed, "txn:gw", 0, len(GATEWAYS), key)]
            issuer = ISSUERS[draw_int(cfg.seed, "txn:issuer", 0, len(ISSUERS), key)]

            intensity, outage = schedule.intensity(gateway, rail, created)
            base_fail = 0.140 + 0.34 * (1.0 - c["historical_success_rate"])
            if vertical == "saas":
                base_fail += 0.030
            if vertical == "b2b":
                base_fail += 0.020
            if subscription_id is not None:
                base_fail = 0.080 + 0.15 * (1.0 - c["historical_success_rate"])
            failed = False
            code: str | None = None
            if intensity > 0 and draw(cfg.seed, "txn:outagefail", key) < (0.60 + 0.25 * intensity):
                failed = True
                code = FailureCode.GATEWAY_DEGRADED.value
            elif draw(cfg.seed, "txn:fail", key) < base_fail:
                failed = True
                code = _pick_failure_code(cfg.seed, rail, key)
            dispute_risk = clamp(
                0.004
                + 0.05 * min(1.0, amount / 12_000_000)
                + 0.03 * min(1.0, c["previous_failures"] / 4.0)
            )
            dispute_flag = draw(cfg.seed, "txn:dispute", key) < dispute_risk * 0.55
            refund_flag = draw(cfg.seed, "txn:refund", key) < 0.014
            fraud_flag = draw(cfg.seed, "txn:fraud", key) < (
                0.003 + 0.012 * min(1.0, amount / 20_000_000)
            )
            duplicate_flag = draw(cfg.seed, "txn:dup", key) < 0.006
            txn = {
                "id": f"txn_{idx:06d}",
                "merchant_id": mid,
                "customer_id": c["id"],
                "amount_paise": amount,
                "currency": "INR",
                "rail": rail,
                "payment_method": _method_for_rail(rail),
                "issuer_bank": issuer,
                "gateway_id": gateway,
                "status": "failed" if failed else "captured",
                "source": "SYNTHETIC",
                "subscription_id": subscription_id,
                "invoice_id": invoice_id,
                "created_at": _iso(created),
                "captured_at": None if failed else _iso(created + timedelta(seconds=3)),
                "failure_code": code,
                "failure_class": FAILURE_CODE_CLASS[FailureCode(code)].value if code else None,
                "dispute_flag": dispute_flag,
                "refund_flag": refund_flag,
                "fraud_flag": fraud_flag,
                "duplicate_flag": duplicate_flag,
                "dispute_risk_score": round(dispute_risk, 4),
                "gateway_health_at_failure": round(1.0 - intensity, 4),
                "attempt_number": 1,
                "latency_ms": draw_int(cfg.seed, "txn:lat", 90, 2600, key),
            }
            ds.transactions.append(txn)

            if not failed:
                events.append(
                    _event(
                        cfg,
                        EventType.PAYMENT_CAPTURED,
                        created,
                        mid,
                        "transaction",
                        txn["id"],
                        payload={
                            "amount_paise": amount,
                            "rail": rail,
                            "gateway_id": gateway,
                            "attempt_number": 1,
                            "captured_at": txn["captured_at"],
                            "customer_id": c["id"],
                        },
                    )
                )
                continue

            failed_at = created + timedelta(seconds=txn["latency_ms"] / 1000.0)
            event_type = (
                EventType.SUBSCRIPTION_RENEWAL_FAILED
                if subscription_id
                else EventType.PAYMENT_FAILED
            )
            payload = {
                "amount_paise": amount,
                "rail": rail,
                "payment_method": txn["payment_method"],
                "issuer_bank": issuer,
                "gateway_id": gateway,
                "failure_code": code,
                "failure_class": txn["failure_class"],
                "attempt_number": 1,
                "latency_ms": txn["latency_ms"],
                "customer_id": c["id"],
                "gateway_health_score": txn["gateway_health_at_failure"],
                "dispute_flag": dispute_flag,
                "refund_flag": refund_flag,
                "fraud_flag": fraud_flag,
                "duplicate_flag": duplicate_flag,
                "dispute_risk_score": txn["dispute_risk_score"],
            }
            if subscription_id:
                payload["subscription_id"] = subscription_id
                payload["consecutive_failures"] = draw_int(cfg.seed, "sub:consec", 1, 4, key)
            if invoice_id:
                payload["invoice_id"] = invoice_id
            events.append(
                _event(cfg, event_type, failed_at, mid, "transaction", txn["id"], payload=payload)
            )
            if refund_flag:
                events.append(
                    _event(
                        cfg,
                        EventType.PAYMENT_REFUNDED,
                        failed_at + timedelta(minutes=draw_int(cfg.seed, "txn:refat", 5, 240, key)),
                        mid,
                        "transaction",
                        txn["id"],
                        payload={"refund_id": f"rfn_{idx:06d}", "amount_paise": amount},
                    )
                )
            if dispute_flag:
                events.append(
                    _event(
                        cfg,
                        EventType.PAYMENT_DISPUTED,
                        failed_at + timedelta(hours=draw_int(cfg.seed, "txn:dispat", 2, 60, key)),
                        mid,
                        "transaction",
                        txn["id"],
                        payload={"dispute_id": f"dsp_{idx:06d}", "amount_paise": amount},
                    )
                )
            base_nat = BASE_NATURAL_RECOVERY.get(code or "", 0.15)
            if code == FailureCode.GATEWAY_DEGRADED.value and outage is not None:
                base_nat = 0.45
            p_nat = clamp(base_nat * (0.25 + 1.25 * c["historical_success_rate"]))
            if code == FailureCode.INSUFFICIENT_FUNDS.value and (
                failed_at.day <= 3 or failed_at.day >= 25
            ):
                p_nat = clamp(p_nat * 1.35)
            _oracle(cfg, ds, "transaction", txn["id"], mid, p_nat, amount, failed_at, key)

    for inv in invoices_overdue:
        due = datetime.fromisoformat(inv["due_at"])
        detected = max(due + timedelta(hours=6), start + timedelta(hours=1))
        if detected > cfg.now:
            continue
        days_overdue = max(0, (cfg.now - due).days)
        events.append(
            _event(
                cfg,
                EventType.INVOICE_OVERDUE,
                detected,
                inv["merchant_id"],
                "invoice",
                inv["id"],
                actor="scheduler",
                payload={
                    "amount_paise": inv["amount_paise"],
                    "aging_days": days_overdue,
                    "aging_bucket": inv["aging_bucket"],
                    "customer_id": inv["customer_id"],
                    "due_at": inv["due_at"],
                },
            )
        )
        p_nat = AGING_NATURAL_RECOVERY.get(inv["aging_bucket"] or "8-30", 0.41) * 0.55
        _oracle(
            cfg, ds, "invoice", inv["id"], inv["merchant_id"], p_nat, inv["amount_paise"], detected, inv["id"]
        )

    for ptp in ds.promises:
        created_at = datetime.fromisoformat(ptp["promised_at"])
        events.append(
            _event(
                cfg,
                EventType.PROMISE_TO_PAY_CREATED,
                created_at,
                ptp["merchant_id"],
                "promise_to_pay",
                ptp["id"],
                actor="human",
                payload={
                    "promised_for": ptp["promised_for"],
                    "amount_paise": ptp["amount_paise"],
                    "invoice_id": ptp["invoice_id"],
                    "customer_id": ptp["customer_id"],
                },
            )
        )
        if ptp["status"] != "broken":
            continue
        broke_at = datetime.fromisoformat(ptp["promised_for"]) + timedelta(hours=12)
        if broke_at > cfg.now:
            continue
        events.append(
            _event(
                cfg,
                EventType.PROMISE_TO_PAY_BROKEN,
                broke_at,
                ptp["merchant_id"],
                "promise_to_pay",
                ptp["id"],
                actor="scheduler",
                payload={
                    "days_late": (cfg.now - datetime.fromisoformat(ptp["promised_for"])).days,
                    "amount_paise": ptp["amount_paise"],
                    "invoice_id": ptp["invoice_id"],
                    "customer_id": ptp["customer_id"],
                },
            )
        )
        _oracle(
            cfg, ds, "promise_to_pay", ptp["id"], ptp["merchant_id"], 0.18,
            ptp["amount_paise"], broke_at, ptp["id"],
        )


def _method_for_rail(rail: str) -> str:
    return {
        Rail.CARD.value: "card_token",
        Rail.CARD_EMANDATE.value: "card_token",
        Rail.UPI.value: "upi_handle",
        Rail.UPI_AUTOPAY.value: "upi_mandate",
        Rail.NETBANKING.value: "netbanking",
        Rail.WALLET.value: "wallet",
        Rail.NACH.value: "nach_mandate",
        Rail.PPI.value: "prepaid",
    }[rail]


def _gen_gateway_events(
    cfg: GeneratorConfig, ds: Dataset, schedule: OutageSchedule, events: list[dict[str, Any]]
) -> None:
    for i, o in enumerate(schedule.outages):
        events.append(
            _event(
                cfg,
                EventType.GATEWAY_DEGRADED,
                o.start + timedelta(minutes=o.ramp_min),
                ds.merchants[0]["id"],
                "gateway",
                o.gateway,
                actor="health_monitor",
                payload={
                    "gateway_id": o.gateway,
                    "rail": o.rail.value,
                    "severity": o.severity,
                    "failure_code": o.failure_code.value,
                    "onset_at": _iso(o.start),
                    "partial": o.partial,
                },
                suffix=f"deg{i}",
            )
        )
        events.append(
            _event(
                cfg,
                EventType.GATEWAY_RECOVERED,
                o.end + timedelta(minutes=1),
                ds.merchants[0]["id"],
                "gateway",
                o.gateway,
                actor="health_monitor",
                payload={"gateway_id": o.gateway, "rail": o.rail.value, "healthy_windows": 3},
                suffix=f"rec{i}",
            )
        )


def _gen_mandate_events(
    cfg: GeneratorConfig, ds: Dataset, start: datetime, events: list[dict[str, Any]]
) -> None:
    for m in ds.mandates:
        if m["status"] == "revoked":
            at = start + timedelta(hours=draw_int(cfg.seed, "mnd:revat", 1, cfg.days * 24, m["id"]))
            events.append(
                _event(
                    cfg,
                    EventType.MANDATE_REVOKED,
                    at,
                    m["merchant_id"],
                    "mandate",
                    m["id"],
                    payload={
                        "mandate_id": m["id"],
                        "reason": "customer_revoked",
                        "customer_id": m["customer_id"],
                        "amount_paise": m["max_amount_paise"] // 2,
                        "rail": m["rail"],
                    },
                )
            )
        elif m["status"] == "expired":
            at = start + timedelta(hours=draw_int(cfg.seed, "mnd:expat", 1, cfg.days * 24, m["id"]))
            events.append(
                _event(
                    cfg,
                    EventType.MANDATE_FAILED,
                    at,
                    m["merchant_id"],
                    "mandate",
                    m["id"],
                    payload={
                        "mandate_id": m["id"],
                        "reason": "expired",
                        "customer_id": m["customer_id"],
                        "amount_paise": m["max_amount_paise"] // 2,
                        "rail": m["rail"],
                    },
                )
            )
        if m["last_pre_debit_notice_at"]:
            events.append(
                _event(
                    cfg,
                    EventType.MANDATE_PRE_DEBIT_NOTICE_SENT,
                    datetime.fromisoformat(m["last_pre_debit_notice_at"]),
                    m["merchant_id"],
                    "mandate",
                    m["id"],
                    actor="comms",
                    payload={"mandate_id": m["id"], "notice_at": m["last_pre_debit_notice_at"]},
                    suffix="notice",
                )
            )


def _oracle(
    cfg: GeneratorConfig,
    ds: Dataset,
    subject_type: str,
    subject_id: str,
    merchant_id: str,
    p_natural: float,
    amount: int,
    reference: datetime,
    key: str,
) -> None:
    race = draw(cfg.seed, "oracle:race", subject_type, subject_id) < cfg.race_window_rate
    would = race or draw(cfg.seed, "oracle:would", subject_type, subject_id) < p_natural
    at: datetime | None = None
    if would:
        if race:
            minutes = 3.0 + 12.0 * draw(cfg.seed, "oracle:racemin", subject_id)
        else:
            minutes = draw_lognormal(cfg.seed, "oracle:when", math.log(150), 1.05, subject_id)
            minutes = min(1200.0, max(40.0, minutes))
        at = reference + timedelta(minutes=minutes)
    ds.oracle.append(
        {
            "subject_type": subject_type,
            "subject_id": subject_id,
            "merchant_id": merchant_id,
            "would_recover_naturally": would,
            "natural_recovery_at": _iso(at) if at else None,
            "natural_recovery_amount_paise": amount if would else 0,
            "race_window": bool(would and race),
            "notes": f"p_natural={round(p_natural, 4)}",
        }
    )


def _event(
    cfg: GeneratorConfig,
    event_type: EventType,
    occurred_at: datetime,
    merchant_id: str,
    subject_type: str,
    subject_id: str,
    payload: dict[str, Any] | None = None,
    actor: str = "gateway",
    suffix: str = "",
) -> dict[str, Any]:
    base = f"{cfg.seed}:{event_type.value}:{subject_id}:{suffix}"
    eid = "evt_" + _short_hash(base)
    return {
        "event_id": eid,
        "event_type": event_type.value,
        "occurred_at": _iso(occurred_at),
        "merchant_id": merchant_id,
        "provenance": ProvenanceTag.SYNTHETIC.value,
        "schema_version": "1.0",
        "subject": {"type": subject_type, "id": subject_id},
        "actor": actor,
        "payload": payload or {},
    }


def _short_hash(value: str) -> str:
    import hashlib

    return hashlib.sha256(value.encode()).hexdigest()[:16]


def _inject_duplicates(cfg: GeneratorConfig, events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for e in events:
        out.append(e)
        if draw(cfg.seed, "dupe", e["event_id"]) < cfg.duplicate_event_rate:
            out.append(dict(e))
    return out


def _distribution_report(ds: Dataset) -> dict[str, Any]:
    txns = ds.transactions
    failed = [t for t in txns if t["status"] == "failed"]
    codes = Counter(t["failure_code"] for t in failed)
    oracle_by_subject = {(o["subject_type"], o["subject_id"]): o for o in ds.oracle}
    txn_oracle = [
        oracle_by_subject[("transaction", t["id"])]
        for t in failed
        if ("transaction", t["id"]) in oracle_by_subject
    ]
    natural = sum(1 for o in txn_oracle if o["would_recover_naturally"])
    event_types = Counter(e["event_type"] for e in ds.events)
    dup = len(ds.events) - len({e["event_id"] for e in ds.events})
    reliability_buckets: dict[str, list[int]] = {"low": [], "high": []}
    cust_by_id = {c["id"]: c for c in ds.customers}
    for t in failed:
        o = oracle_by_subject.get(("transaction", t["id"]))
        if not o:
            continue
        c = cust_by_id.get(t["customer_id"])
        if not c:
            continue
        bucket = "high" if c["historical_success_rate"] >= 0.8 else "low"
        reliability_buckets[bucket].append(1 if o["would_recover_naturally"] else 0)
    return {
        "transactions": len(txns),
        "failed_transactions": len(failed),
        "failure_rate": round(len(failed) / max(1, len(txns)), 4),
        "failure_code_mix": {k: round(v / max(1, len(failed)), 4) for k, v in codes.most_common()},
        "natural_recovery_rate": round(natural / max(1, len(txn_oracle)), 4),
        "natural_recovery_by_reliability": {
            k: round(sum(v) / max(1, len(v)), 4) for k, v in reliability_buckets.items()
        },
        "race_window_rate": round(
            sum(1 for o in ds.oracle if o["race_window"]) / max(1, len(ds.oracle)), 5
        ),
        "duplicate_events": dup,
        "duplicate_event_rate": round(dup / max(1, len(ds.events)), 5),
        "event_type_mix": dict(event_types.most_common()),
        "customers": len(ds.customers),
        "opted_out_customers": sum(1 for c in ds.customers if c["opted_out"]),
        "checkout_sessions": len(ds.checkout_sessions),
        "abandoned_sessions": sum(1 for c in ds.checkout_sessions if c["abandoned"]),
        "subscriptions": len(ds.subscriptions),
        "invoices": len(ds.invoices),
        "overdue_invoices": sum(1 for i in ds.invoices if i["status"] == "overdue"),
        "promises": len(ds.promises),
        "broken_promises": sum(1 for p in ds.promises if p["status"] == "broken"),
        "outages": len(ds.outages),
    }


DATASETS: dict[str, dict[str, Any]] = {
    "train": {"seed": 1001},
    "dev": {"seed": 2002},
    "benchmark": {"seed": 42},
    "holdout": {"seed": 7777, "holdout_mode": True},
    "adversarial": {"seed": 9999, "customers": 200, "transactions": 900, "checkout_sessions": 300,
                    "subscriptions": 120, "invoices": 90, "promises": 40, "outage_episodes": 2,
                    "min_events": 0},
}


def dataset_path(dataset: str, seed: int) -> Path:
    return DATA_DIR / f"{dataset}_{seed}.json"


def write_dataset(ds: Dataset) -> Path:
    path = dataset_path(ds.meta["dataset"], ds.meta["seed"])
    path.write_text(json.dumps(ds.to_json(), indent=None, separators=(",", ":")), encoding="utf-8")
    events_path = path.with_suffix(".events.jsonl")
    with events_path.open("w", encoding="utf-8") as fh:
        for e in ds.events:
            fh.write(json.dumps(e, separators=(",", ":")) + "\n")
    manifest = path.with_suffix(".manifest.json")
    manifest.write_text(
        json.dumps({"meta": ds.meta, "distribution": ds.distribution}, indent=2), encoding="utf-8"
    )
    return path


def load_dataset(dataset: str, seed: int) -> Dataset:
    path = dataset_path(dataset, seed)
    raw = json.loads(path.read_text(encoding="utf-8"))
    ds = Dataset(meta=raw["meta"])
    for key in (
        "merchants",
        "policies",
        "customers",
        "subscriptions",
        "mandates",
        "invoices",
        "promises",
        "checkout_sessions",
        "transactions",
        "offers",
        "oracle",
        "outages",
        "events",
    ):
        setattr(ds, key, raw.get(key, []))
    ds.distribution = raw.get("distribution", {})
    return ds


def build(dataset: str, seed: int | None = None, max_events: int | None = None) -> Dataset:
    if dataset not in DATASETS:
        raise SystemExit(f"unknown dataset '{dataset}'. choose from {sorted(DATASETS)}")
    params = dict(DATASETS[dataset])
    if seed is not None:
        params["seed"] = seed
    params["dataset"] = dataset
    if max_events is not None:
        params["max_events"] = max_events
    cfg = GeneratorConfig(**params)
    ds = generate(cfg)
    if len(ds.events) < cfg.min_events:
        raise SystemExit(
            f"generated {len(ds.events)} events, below the {cfg.min_events} minimum for '{dataset}'"
        )
    return ds


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="reclaim.data.generate")
    ap.add_argument("--dataset", default="benchmark", choices=sorted(DATASETS))
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--max-events", type=int, default=None)
    ap.add_argument("--all", action="store_true", help="generate every dataset")
    args = ap.parse_args(argv)

    targets = sorted(DATASETS) if args.all else [args.dataset]
    for name in targets:
        ds = build(name, args.seed if not args.all else None, args.max_events)
        path = write_dataset(ds)
        d = ds.distribution
        print(
            f"{name:12s} seed={ds.meta['seed']:5d} events={len(ds.events):6d} "
            f"txns={d['transactions']} fail_rate={d['failure_rate']} "
            f"natural={d['natural_recovery_rate']} -> {path.name}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
