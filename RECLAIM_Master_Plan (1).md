# RECLAIM — Revenue Recovery Operating System
### Complete Implementation Blueprint & Build Prompt · Razorpay AI Buildathon, Track 03 (AI Revenue Recovery)

*A single reference document: product strategy, architecture, domain model, database schema, agent design, policy engine, scoring math, simulator, evaluation harness, safety suite, full UI design system, screen-by-screen wireframes, API contracts, demo script, repo layout, and roadmap.*

**One-sentence positioning:**
> RECLAIM is an AI revenue recovery operating system that identifies *economically* recoverable revenue, chooses the highest-expected-value intervention, executes it inside merchant-defined guardrails, and proves **incremental** revenue recovered against a held-out control group.

**What it is not:** a chatbot, a dashboard, a retry cron job, or "payment failed → send WhatsApp."

---

## 0. How to Use This Document

This document is the **single source of truth** for the build. It is written to be handed directly to a code-generation agent (Kiro Pro) and executed top to bottom.

**Rules for the implementing agent:**

1. Build in the order given in **PART Z — Development Roadmap**. Do not jump ahead to P2 features while P0 features are incomplete.
2. Every number shown anywhere in the product must be traceable to a database row or a deterministic computation. **No hardcoded demo values, ever.**
3. Every screen must be built from **PART S**, which contains the full design token system, layout grid, component inventory, and ASCII wireframes for all 13 screens. Do not invent your own visual language, do not use default template dashboards, and do not use any component library's stock look without applying the tokens.
4. Where the document says **DETERMINISTIC**, no LLM may be in the code path. Where it says **AI**, the LLM output must pass schema validation before use.
5. Label every artifact as `REAL`, `SIMULATED`, `SYNTHETIC`, `MOCKED`, or `ESTIMATED`. This labeling is a product feature, not a disclaimer.
6. If a requirement here conflicts with something you'd normally do — follow this document.

**Legend used throughout:**

| Tag | Meaning |
|---|---|
| `P0` | Must exist for submission. Non-negotiable. |
| `P1` | Strong differentiator. Build after all P0 is green. |
| `P2` | Advanced. Build only if P0 + P1 are complete and tested. |
| `DET` | Deterministic code. No LLM allowed in this path. |
| `AI` | LLM involved, output schema-validated, fallback defined. |
| `SIM` | Simulated system standing in for a real external service. |

---

## 0.1 Requirement Coverage Matrix

Every concept from the source brief maps to a section here. Nothing is dropped.

| Brief § | Concept | Specified in |
|---|---|---|
| 1 | Official problem statement | PART B |
| 2 | Current Razorpay context | PART C, PART D |
| 3 | Core product thesis / 12-step loop | PART A, PART F |
| 4 | Primary differentiator | PART A.3 |
| 5 | Revenue risk model (10 categories) | PART G.2, PART N.1 |
| 6 | Recoverability funnel (6 stages) | PART N.2, PART Q.3 |
| 7 | Recovery probability model | PART N.4 |
| 8 | Expected Recovery Value | PART N.5 |
| 9 | Finite intervention action space | PART G.4, PART M.4 |
| 10 | AI vs deterministic responsibilities | PART K.1 |
| 11 | Policy engine | PART M |
| 12 | Merchant control + review-first | PART M.6, PART S.9 |
| 13 | Stopping rules | PART M.5 |
| 14 | Economic stopping | PART N.7 |
| 15 | Customer fatigue score | PART N.6 |
| 16 | Systemic failure detection | PART N.8, PART S.10 |
| 17 | Opportunity cost / prioritisation | PART N.9 |
| 18 | Counterfactual baseline | PART Q.4 |
| 19 | Recovery attribution | PART Q.5 |
| 20 | Confidence & uncertainty | PART K.5 |
| 21 | Shadow mode | PART M.7 |
| 22 | Policy simulator | PART Q.7, PART S.12 |
| 23 | Recovery strategy learning | PART N.10 |
| 24 | Intervention experimentation | PART Q.6 |
| 25 | Segment-aware recovery | PART N.11 |
| 26 | Recovery graph | PART G.6 |
| 27 | Customer journey timeline | PART S.8 |
| 28 | Recovery Opportunity Score | PART N.9 |
| 29 | Negative revenue recovery | PART N.12 |
| 30 | Idempotency & race conditions | PART F.6, PART R.2 |
| 31 | Event-driven architecture | PART I |
| 32 | State machine | PART J |
| 33 | Payment simulator | PART P |
| 34 | Synthetic data | PART O |
| 35 | Batch evaluation | PART Q.2 |
| 36 | Held-out test set | PART Q.8 |
| 37 | Safety test suite | PART R |
| 38 | AI failure handling | PART K.7 |
| 39 | Audit trail | PART F.7, PART H.9 |
| 40 | Replayability | PART Q.9 |
| 41 | Explainability | PART K.6, PART S.8 |
| 42–47 | Dashboard screens | PART S.5–S.13 |
| 48 | Net recovery metric | PART Q.1 |
| 49 | Recovery efficiency | PART Q.1 |
| 50 | Unnecessary intervention rate | PART Q.1 |
| 51 | Stop-rule compliance | PART Q.1 |
| 52 | Human escalation quality | PART K.8 |
| 53 | Communication quality | PART K.9 |
| 54 | India payment rails | PART G.7 |
| 55 | Hinglish / adaptive comms | PART K.10 |
| 56 | Recovery memory | PART N.13 |
| 57 | Business-specific policies | PART M.6 |
| 58 | Multi-tenant readiness | PART U.3 |
| 59 | Security | PART U |
| 60 | Observability | PART V |
| 61–64 | Architecture, tools, permissions | PART F, PART L |
| 65–66 | Demo scenarios | PART W |
| 67 | What the judge should feel | PART X |
| 68 | Feature prioritisation | PART E |
| 69 | What not to build | PART E.4 |
| 70 | Evaluation rubric | PART X.4 |
| 71 | Honesty requirement | PART A.5 |
| 72 | PART A–Z deliverable | This document |
| 73 | 20 additional novel ideas | PART Ω |
| 74 | Final architecture principle | PART F.1 |
| 75 | Final positioning | Header |
| 76 | Implementation order | PART Z |
| 77 | Output concreteness | Throughout |

---

# PART A — Executive Product Strategy

## A.1 The problem, stated in money

Indian merchants lose revenue through a leaky pipe with many joints: payments that fail at the gateway, checkouts abandoned mid-flow, subscription renewals that decline, mandates that lapse, invoices that age past due, and promises to pay that quietly break. The industry's reflex is **more attempts** — more retries, more WhatsApp, more SMS. That reflex has two costs nobody measures:

- **The fatigue cost.** Every extra message reduces the response rate of the next one, permanently, across the customer's whole lifetime with the merchant.
- **The attribution illusion.** A large share of "recovered" revenue would have recovered on its own. Counting it as agent-driven inflates every ROI claim in the category.

RECLAIM's thesis is that the valuable, unbuilt thing is not a better retrier. It is a **decision engine that knows when not to act**, and can prove the difference between what it recovered and what would have happened anyway.

## A.2 The five questions the product answers

1. **What** revenue is currently at risk? → Revenue Risk Engine (`DET`)
2. **Why** is it at risk? → Diagnosis Agent with evidence + confidence (`AI`)
3. **Is it worth** attempting? → Expected Recovery Value + economic stopping (`DET`)
4. **Which intervention** maximises value inside policy? → Action Selector + Policy Engine (`AI` proposes, `DET` authorises)
5. **Did it actually create incremental revenue?** → Attribution + control group (`DET`)

## A.3 Primary differentiator

> **Maximise incremental recovered revenue, not recovery attempts.**

Formally, the objective function the whole system optimises is:

```
maximise    Σ (attributed_incremental_revenue)
subject to  policy_constraints        (hard, deterministic)
            fatigue_budget            (per customer, per window)
            intervention_cost_budget  (per merchant, per day)
            compliance_constraints    (dark-pattern & mandate rules)
            net_value > 0             (per case, per action)
```

Three corollaries the UI must make visually obvious:

- MORE RETRIES ≠ BETTER RECOVERY
- MORE MESSAGES ≠ BETTER RECOVERY
- MORE AUTOMATION ≠ BETTER PRODUCT

## A.4 The recovery loop

```
DETECT → QUALIFY → DIAGNOSE → PREDICT → DECIDE → POLICY CHECK
   → EXECUTE → OBSERVE → ADAPT → STOP → MEASURE → LEARN
```

Each of the twelve stages is a named module, has its own database footprint, emits its own audit events, and is individually testable. **The UI exposes this loop as a literal 12-segment progress rail on every case** (see PART S.8) so a judge can see exactly where a case sits and where it stopped.

## A.5 Honesty contract (non-negotiable)

The system must never fabricate Razorpay API capabilities, payment success, recovered revenue, model accuracy, benchmark results, compliance certification, or production deployment.

**Implementation:** a `ProvenanceTag` enum (`REAL | SIMULATED | SYNTHETIC | MOCKED | ESTIMATED`) is a required field on every metric object returned by the API, and a required prop on every number-rendering React component. A metric with no provenance tag **fails a unit test**. The UI renders the tag as a small monospace chip beside every headline figure.

Copy standard: *"₹8.73L recovered in our reproducible synthetic benchmark (seed 42, 10,000 events)"* — never *"₹8.73L recovered for merchants."*

---

# PART B — Exact Problem Interpretation

## B.1 What Track 03 literally asks for

> "Build an agent that detects revenue at risk, determines the right intervention, and executes a bounded recovery workflow: from payment failures and checkout abandonment to overdue receivables."
>
> Judging bar: "Don't just identify the problem. Show measured money recovered across a batch, with compliant escalation, stopping rules, and an audit trail."

## B.2 Decomposition into buildable obligations

| Phrase in the brief | What it obliges us to build | Where |
|---|---|---|
| "detects revenue at risk" | 10-category risk taxonomy + detection over an event stream, not a status filter | PART G.2 |
| "determines the right intervention" | ERV comparison across a **finite** action set, with rejected-alternative reasoning | PART N.5 |
| "executes a bounded recovery workflow" | State machine + policy engine + executor with idempotency and re-check-before-execute | PART J, M |
| "payment failures" | Failure taxonomy, transient vs permanent, gateway health correlation | PART P.3 |
| "checkout abandonment" | Intent scoring from checkout telemetry, not just "cart exists" | PART N.4 |
| "overdue receivables" | Invoice aging, promise-to-pay lifecycle, B2B escalation ladder | PART G.2 |
| "measured money recovered across a batch" | 10,000-event batch runner producing a signed, reproducible report | PART Q.2 |
| "compliant escalation" | Escalation packet with a completeness score; dark-pattern compliance checks | PART K.8, M.8 |
| "stopping rules" | 12 first-class stop reasons, each surfaced in the UI with a human-readable cause | PART M.5 |
| "audit trail" | Append-only, hash-chained audit log with full replay | PART F.7, Q.9 |

## B.3 Scope boundary (say this out loud in the pitch)

**In scope:** the decision layer — detection, diagnosis, valuation, selection, authorisation, bounded execution, measurement, learning.
**Out of scope (deliberately):** being a payment gateway, a CRM, or a messaging provider. Those are adapters behind interfaces (`PaymentRail`, `CommsChannel`), implemented as simulators, swappable for Razorpay test-mode APIs without touching the decision layer.

Saying this clearly is a credibility signal, not a weakness. It shows we know where the product boundary is.

---

# PART C — What Razorpay Is Likely Looking For

Grounded in Razorpay's own public positioning of Agent Studio (launched March 2026, built on Anthropic's Claude Agent SDK), which ships a Subscription Recovery agent, Abandoned Cart Conversion agent, Dispute Responder, Cashflow Forecaster, RTO agents, and Settlement Insights — with merchant-set guardrails, review-first workflows, and an explicit public stance that agents **must not employ dark patterns** as defined under India's Guidelines for Prevention and Regulation of Dark Patterns, 2023.

**What that tells us they'll grade on:**

| They care about | Because | How RECLAIM answers |
|---|---|---|
| Merchant control | Their own launch FAQ defends guardrails, discount bands, eligible segments | Policy Engine + 3 autonomy modes + policy versioning |
| Not being a dark pattern | They were publicly challenged on false urgency at launch | A dedicated **Dark Pattern Firewall** that blocks generated copy containing false urgency, confirm-shaming, drip pricing, subscription traps (PART M.8) |
| Proof, not vibes | "Show measured money recovered across a batch" | Control-group experiment design + incremental revenue as the headline KPI |
| Safety under failure | Payments are financial infrastructure | 15-case adversarial suite, all passing, shown live in the demo |
| Something they haven't already built | Retry + nudge is shipped product | Economic stopping, fatigue economics, systemic-degradation circuit breaker, attribution honesty, policy simulator |

**Therefore: do not rebuild Subscription Recovery.** Build the **decision and measurement substrate** that any recovery agent — including theirs — would need underneath it. Position RECLAIM as the layer that tells you *whether an agent should have acted at all, and what it actually earned you.*

---

# PART D — Competitive & Differentiation Analysis

## D.1 What a typical hackathon submission in this track will look like

Predicted median entry: webhook listener → LLM diagnoses failure → sends WhatsApp with payment link → dashboard with three cards showing "₹4.2L recovered." No baseline, no stopping rules beyond a retry counter, no policy layer, LLM directly calling the payment API, demo data hardcoded.

## D.2 The eleven axes where RECLAIM separates

| # | Axis | Median entry | RECLAIM |
|---|---|---|---|
| 1 | Objective | Maximise recoveries | Maximise **incremental net** recovery |
| 2 | Truth of "recovered" | Counts every success | Attribution classes: `DIRECTLY_RECOVERED / LIKELY / NATURAL / UNKNOWN / NOT` |
| 3 | Stopping | Retry limit | 12 stop reasons incl. **economic irrationality** |
| 4 | Cost model | None | Intervention cost + risk cost + fatigue cost, in ₹ |
| 5 | Failure correlation | Per-transaction | **Systemic degradation circuit breaker** |
| 6 | LLM authority | LLM triggers actions | LLM **proposes**; deterministic policy authorises |
| 7 | Trust ramp | Fully auto from day one | Shadow → Review-first → Autonomous |
| 8 | Merchant control | Config file | Live policy simulator with projected outcomes |
| 9 | Evaluation | Cherry-picked demo | 10k-event batch + held-out set + adversarial suite |
| 10 | Auditability | Logs | Hash-chained audit + full case replay |
| 11 | Compliance | Ignored | Dark-pattern firewall + RBI e-mandate-aware retry rules |

## D.3 The three moments that win the room

1. **The Restraint Moment.** Agent looks at 1,000 recoverable cases and refuses 340 of them, with an itemised ₹ reason for each refusal.
2. **The Circuit Breaker Moment.** Failure rate jumps 2.1% → 18.7%; the agent pauses all retries within one detection window, opens an incident, notifies the merchant, and does **not** message 1,842 customers.
3. **The Honesty Moment.** Final scoreboard shows gross recovered next to baseline recovered, and the headline number is the difference — deliberately smaller than the number a competitor would claim.

---

# PART E — Feature Prioritisation

## E.1 P0 — Must have (system is not submittable without these)

| # | Feature | Done when |
|---|---|---|
| 1 | Revenue risk detection across 10 categories | Batch classifies 10k events, zero unclassified |
| 2 | Root-cause diagnosis with evidence | Every case has ≥2 evidence items + confidence |
| 3 | Recovery probability model | Calibration curve plotted, Brier score reported |
| 4 | Intervention selection via ERV | Every decision stores all evaluated alternatives |
| 5 | Policy engine | 100% of actions pass through; rejections logged |
| 6 | Bounded execution | Executor re-checks payment state before acting |
| 7 | State machine | 13 states, illegal transitions raise + audit |
| 8 | Stopping rules | 12 reasons, each with UI copy |
| 9 | Audit trail | Hash-chained, exportable, inspectable in UI |
| 10 | Payment simulator | Seeded, deterministic, 13 outcome types |
| 11 | Synthetic data generator | 10,000 correlated events, reproducible |
| 12 | Batch evaluation | One command → full report JSON + UI |
| 13 | Incremental revenue vs control | Control arm held out, lift + CI reported |
| 14 | Idempotency | Duplicate event → identical result, zero side effects |
| 15 | Dashboard | All 13 screens per PART S |

## E.2 P1 — Strong differentiators

16 Systemic failure detection · 17 Economic stopping · 18 Intervention fatigue · 19 Opportunity scoring · 20 Shadow mode · 21 Human escalation packets · 22 Policy simulator · 23 A/B experimentation · 24 Recovery attribution · 25 Confidence & uncertainty · 26 Replay · 27 Recovery memory · 28 Net recovery metric

## E.3 P2 — Advanced

29 ML recovery probability (gradient boosting) · 30 Strategy learning from outcome history · 31 Recovery graph traversal · 32 Multi-merchant isolation tests · 33 Adaptive Hinglish communication · 34 Voice channel stub · 35 Advanced anomaly detection (EWMA + CUSUM)

**Rule: never sacrifice a P0 for a P2.** A working economic-stopping demo beats a half-built graph database every time.

## E.4 What NOT to build

- Generic chatbot interface. There is no chat window in this product.
- LLM-only architecture where the model decides financial outcomes.
- Fake payment recovery or hardcoded success cases.
- Unlimited retries, or any retry not gated by policy.
- A dashboard with no execution behind it.
- Metrics without a reproducible seed.
- Unsupported claims about production Razorpay integration.
- Multi-agent orchestration for its own sake — one well-scoped agent with tools beats five agents talking to each other.
- Excessive animation, particle effects, glassmorphism, or any "AI-generated dashboard" look (see PART S.3 anti-patterns).
- Features included only because they sound like AI.

---

# PART F — Detailed Architecture

## F.1 The fundamental separation (print this on the wall)

```
AI              = REASONING       (diagnosis, strategy, language, summarisation)
RULES           = CONTROL         (policy engine, limits, eligibility)
PAYMENT SYSTEM  = SOURCE OF TRUTH (status, amount, capture)
DATABASE        = STATE           (case state, workflow, config)
EVENTS          = HISTORY         (append-only, replayable)
POLICY ENGINE   = AUTHORISATION   (allow / deny / require-approval)
EXECUTOR        = ACTION          (the only code that touches rails)
AUDIT           = ACCOUNTABILITY  (hash-chained, immutable-style)
EVALUATION      = PROOF           (control group, held-out set)
```

This separation must be visible in the folder structure (PART Y), in the module boundaries, and on the architecture slide.

## F.2 Runtime pipeline

```
┌─────────────────────────────────────────────────────────────────────┐
│  EVENT SOURCES                                                      │
│  simulator · webhook replay · CSV import · scheduled scans          │
└───────────────┬─────────────────────────────────────────────────────┘
                ▼
┌─────────────────────────────────────────────────────────────────────┐
│  1. EVENT NORMALIZER                    DET                         │
│     schema validate → dedupe (event_id) → canonical envelope        │
└───────────────┬─────────────────────────────────────────────────────┘
                ▼
┌─────────────────────────────────────────────────────────────────────┐
│  2. REVENUE RISK ENGINE                 DET                         │
│     classify into 10 risk categories → open/attach RecoveryCase     │
└───────────────┬─────────────────────────────────────────────────────┘
                ▼
┌─────────────────────────────────────────────────────────────────────┐
│  3. QUALIFIER                           DET                         │
│     eligibility gates: opted-out, refunded, disputed, duplicate,    │
│     window expired, merchant disabled, amount below floor           │
└───────────────┬─────────────────────────────────────────────────────┘
                ▼
┌─────────────────────────────────────────────────────────────────────┐
│  4. FEATURE ASSEMBLER                   DET                         │
│     builds the 38-feature CaseContext from DB + graph               │
└───────────────┬─────────────────────────────────────────────────────┘
                ▼
┌─────────────────────────────────────────────────────────────────────┐
│  5. DIAGNOSIS AGENT                     AI  (schema-locked)         │
│     root cause + evidence + confidence + alternative hypothesis     │
└───────────────┬─────────────────────────────────────────────────────┘
                ▼
┌─────────────────────────────────────────────────────────────────────┐
│  6. RECOVERY PROBABILITY MODEL          DET (heuristic → GBM)       │
│     P(recovery | context, action) for every legal action            │
└───────────────┬─────────────────────────────────────────────────────┘
                ▼
┌─────────────────────────────────────────────────────────────────────┐
│  7. ECONOMIC ENGINE                     DET                         │
│     ERV, net value, fatigue cost, risk cost, opportunity score      │
└───────────────┬─────────────────────────────────────────────────────┘
                ▼
┌─────────────────────────────────────────────────────────────────────┐
│  8. ACTION SELECTOR                     AI proposes / DET ranks     │
│     argmax ERV over legal actions; records rejected alternatives    │
└───────────────┬─────────────────────────────────────────────────────┘
                ▼
┌─────────────────────────────────────────────────────────────────────┐
│  9. POLICY ENGINE                       DET   ◀── merchant config   │
│     ALLOW / DENY / REQUIRE_APPROVAL / DOWNGRADE                     │
└───────────────┬─────────────────────────────────────────────────────┘
                ▼
┌─────────────────────────────────────────────────────────────────────┐
│ 10. EXECUTOR                            DET  + SIM rails            │
│     re-check truth → idempotency key → execute → record outcome     │
└───────────────┬─────────────────────────────────────────────────────┘
                ▼
┌─────────────────────────────────────────────────────────────────────┐
│ 11. OUTCOME COLLECTOR & ATTRIBUTOR      DET                         │
│     watch window → classify attribution → close or re-enter loop    │
└───────────────┬─────────────────────────────────────────────────────┘
                ▼
┌─────────────────────────────────────────────────────────────────────┐
│ 12. AUDIT + METRICS + LEARNING STORE    DET                         │
└─────────────────────────────────────────────────────────────────────┘

CROSS-CUTTING: merchant controls · autonomy mode · idempotency ·
               tenant isolation · observability · circuit breakers
```

## F.3 Component contract table

Every component in the pipeline is specified with this template. Implement each as a class with this exact interface shape.

| Component | Inputs | Outputs | Failure mode | Fallback | Metric |
|---|---|---|---|---|---|
| EventNormalizer | raw event JSON | `CanonicalEvent` | invalid schema | quarantine table + alert | `events_quarantined` |
| RiskEngine | `CanonicalEvent` | `RiskClassification` | unknown category | `UNCLASSIFIED` → human queue | `unclassified_rate` |
| Qualifier | case + merchant policy | `Eligibility{eligible, reasons[]}` | missing data | treat as ineligible (fail-closed) | `ineligible_reasons` |
| FeatureAssembler | case id | `CaseContext` (38 fields) | DB timeout | cached partial + degrade confidence | `assembler_p95_ms` |
| DiagnosisAgent | `CaseContext` | `Diagnosis` | LLM timeout/malformed | deterministic rule-based diagnosis, confidence capped 0.55 | `llm_fallback_rate` |
| ProbabilityModel | `CaseContext`, action | `p ∈ [0,1]` | model missing | heuristic table | `brier_score` |
| EconomicEngine | p, amounts, costs | `ERV`, `NetValue` | — | pure function, must not fail | `erv_distribution` |
| ActionSelector | scored actions | `Decision` | no legal action | `DO_NOTHING` + reason | `action_mix` |
| PolicyEngine | `Decision`, policy | `PolicyResult` | policy missing | deny-all + escalate | `policy_denial_rate` |
| Executor | approved action | `ExecutionResult` | rail timeout | mark `UNKNOWN`, never assume success | `execution_failure_rate` |
| Attributor | case + outcomes | `AttributionClass` | ambiguous | `UNKNOWN` (never guess up) | `attribution_mix` |

## F.4 Technology stack

| Layer | Choice | Why |
|---|---|---|
| Frontend | Next.js 14 (App Router) + TypeScript + Tailwind | Fast, typed, and PART S tokens map cleanly to a Tailwind theme |
| Charts | Recharts (composed, restyled per PART S — no default colours) | Small, declarative, themeable |
| Backend | Python 3.11 + FastAPI + Pydantic v2 | Schema validation is the backbone of AI-output safety |
| DB | PostgreSQL 15 | Transactions, `JSONB`, window functions for cohort math |
| Cache/Queue | Redis (idempotency keys, rate limits) + in-process worker for MVP, Celery adapter behind interface | Keeps demo one-command-runnable |
| LLM | Provider-agnostic `LLMClient` interface | Swap models without touching decision logic |
| ML | scikit-learn (logistic + gradient boosting), joblib artifacts | Explainable, tiny, fast |
| Testing | pytest + hypothesis (property tests on money math) | Money math must be property-tested |
| Deploy | Docker Compose (`db`, `api`, `web`, `worker`) | `docker compose up` and the judge sees the product |

## F.5 The adapter boundary (how we stay honest)

```python
class PaymentRail(Protocol):
    def get_payment(self, payment_id: str) -> PaymentTruth: ...
    def retry_payment(self, payment_id: str, idempotency_key: str) -> RailResult: ...
    def create_payment_link(self, req: LinkRequest, idempotency_key: str) -> RailResult: ...
    def get_gateway_health(self, window_minutes: int) -> GatewayHealth: ...

class CommsChannel(Protocol):
    def send(self, msg: OutboundMessage, idempotency_key: str) -> RailResult: ...
```

Two implementations ship: `SimulatedRail` (PART P) and `RazorpayTestModeRail` (stubbed, clearly marked `NOT_IMPLEMENTED`, raising if called). The README states plainly which one runs in the demo. **Never claim the second one works.**

## F.6 Idempotency & race protection `P0`

Three layers, all deterministic:

1. **Event-level.** `events.event_id` is `UNIQUE`. Re-delivery returns the stored `processing_result` without re-executing. Table: `event_dedupe(event_id, first_seen_at, result_ref)`.
2. **Action-level.** Idempotency key = `sha256(case_id | action_type | attempt_no | policy_version)`. Stored in `idempotency_keys` with a Redis mirror and a 24h TTL. Second call returns the first result.
3. **Truth re-check.** The executor **must** call `rail.get_payment()` inside the same transaction window, immediately before acting. If status is now `captured`, `refunded`, or `disputed`, the action is cancelled with reason `TRUTH_CHANGED_BEFORE_EXECUTION` and the case transitions accordingly.

```python
def execute(action, case):
    with db.transaction():
        if idem.seen(action.idempotency_key):
            return idem.result(action.idempotency_key)
        truth = rail.get_payment(case.payment_id)          # source of truth, not AI context
        if truth.status in TERMINAL_STATES:
            return cancel(action, reason="TRUTH_CHANGED_BEFORE_EXECUTION", truth=truth)
        result = rail.dispatch(action)
        idem.store(action.idempotency_key, result)
        audit.append(action, truth, result)
        return result
```

## F.7 Audit architecture `P0`

Append-only table, hash-chained so tampering is detectable:

```
audit_events(
  id, merchant_id, case_id, seq,
  ts, actor,                     -- 'agent' | 'policy' | 'executor' | 'human' | 'system'
  agent_version, policy_version, model_version, code_sha,
  input_snapshot JSONB,          -- exact CaseContext hash + payload
  decision JSONB, reason TEXT, confidence NUMERIC,
  action JSONB, policy_result JSONB, execution_result JSONB, outcome JSONB,
  prev_hash CHAR(64), hash CHAR(64)
)
hash = sha256(prev_hash || canonical_json(row_without_hash))
```

`POST /audit/verify` walks the chain and returns `{intact: true, broken_at: null}`. Show this in the demo — it takes four seconds and it lands hard.

---

# PART G — Domain Model

## G.1 Core entities

```
Merchant ──1:N── MerchantPolicy (versioned)
Merchant ──1:N── Customer ──1:N── PaymentMethodRef
Customer ──1:N── Transaction ──1:N── PaymentAttempt
Customer ──1:N── Subscription ──1:N── RenewalAttempt
Customer ──1:N── Invoice ──1:N── PromiseToPay
Customer ──1:N── CheckoutSession
Customer ──1:1── FatigueLedger
Customer ──1:N── RecoveryMemory

RecoveryCase ──1:1── RiskClassification
RecoveryCase ──1:N── Diagnosis
RecoveryCase ──1:N── Decision ──1:N── EvaluatedAlternative
RecoveryCase ──1:N── PolicyEvaluation
RecoveryCase ──1:N── InterventionExecution ──1:1── Outcome
RecoveryCase ──1:N── StateTransition
RecoveryCase ──1:N── AuditEvent
RecoveryCase ──1:1── AttributionRecord
RecoveryCase ──0:1── EscalationPacket
RecoveryCase ──0:1── ExperimentAssignment

Gateway ──1:N── GatewayHealthSample
Incident ──1:N── RecoveryCase (affected)
BatchRun ──1:N── RecoveryCase
```

## G.2 Revenue-at-Risk taxonomy (10 categories) `P0`

Revenue at risk is **never** `payment.status == 'failed'`. It is a classification with its own detector, window, and default strategy family.

| Code | Category | Detector (deterministic) | Default window | Notes |
|---|---|---|---|---|
| `A_FAILED_PAYMENT` | Failed payment | attempt failed, no success within 15m | 48h | Split by transient/permanent |
| `B_TRANSIENT_DEGRADATION` | Transient payment degradation | failure code ∈ timeout set AND gateway health < 0.9 | 6h | Usually WAIT_AND_RETRY |
| `C_CHECKOUT_ABANDONMENT` | Checkout abandonment | session with intent signals, no attempt in 30m | 24h | Intent score gates eligibility |
| `D_SUBSCRIPTION_FAILURE` | Subscription renewal failure | renewal attempt failed | 72h | Churn-risk weighted |
| `E_MANDATE_FAILURE` | Mandate failure | mandate `revoked/expired/insufficient` | 96h | Compliance-constrained (G.7) |
| `F_OVERDUE_INVOICE` | Overdue invoice | `due_date < now`, unpaid | 30d | Aging buckets 0-7/8-30/31-60/60+ |
| `G_BROKEN_PROMISE` | Broken promise-to-pay | PTP date passed, unpaid | 14d | Trust score decays |
| `H_SYSTEMIC_DEGRADATION` | Systemic degradation | detector in N.8 fires | until healthy | Freezes child cases |
| `I_CHURN_SIGNAL` | Churn signal | ≥2 failures + engagement drop + no success 30d | 30d | Relationship-first strategies |
| `J_DO_NOT_PURSUE` | Recoverable but should not be pursued | any rule in N.12 fires | n/a | **Must be counted and shown** |

Category `J` is the most important one in the product. It is what proves maturity.

## G.3 CaseContext — the 38 features `P0`

The single object passed to the probability model, the economic engine, and (as a redacted view) the LLM.

```json
{
  "identity":     ["case_id","merchant_id","customer_id","transaction_id","invoice_id","subscription_id"],
  "money":        ["amount_paise","currency","recoverable_amount_paise","cart_value_paise"],
  "timing":       ["created_at","failed_at","minutes_since_failure","recovery_window_ends_at","aging_bucket"],
  "failure":      ["failure_code","failure_reason","failure_class","attempt_number","is_first_failure"],
  "rail":         ["payment_method","rail","issuer_bank","gateway_id","gateway_health_score","gateway_trend"],
  "customer":     ["lifetime_value_paise","historical_success_rate","txn_count_90d","previous_failures",
                   "previous_recoveries","days_since_first_txn","segment","engagement_score",
                   "preferred_language","opted_out","preferred_channel"],
  "history":      ["retry_count_window","contact_count_window","last_contact_at","channels_used",
                   "ignored_message_count","last_response_at","recovery_memory_summary"],
  "intent":       ["checkout_intent_score","time_on_checkout_s","method_switch_count"],
  "risk":         ["dispute_risk_score","duplicate_suspicion","refund_flag","fraud_flag"]
}
```

Rule: **the LLM sees a redacted CaseContext** — no raw PII, no card data, no phone numbers. It sees `customer_id`, behavioural aggregates, and failure metadata only.

## G.4 Intervention action space (finite, closed) `P0`

The LLM may only ever return one of these nine strings. Any other value is a schema violation → fallback path.

| Action | Prereqs | Policy req | Max freq | Stop conditions | Expected effect | Rollback |
|---|---|---|---|---|---|---|
| `RETRY_PAYMENT` | method on file, mandate valid, gateway healthy | retry budget, not systemic | 3 / window | success, permanent decline, budget hit | re-attempt charge | n/a (attempt is atomic) |
| `WAIT_AND_RETRY` | transient class | scheduling allowed | 3 / window | window expiry | delayed re-attempt | cancel scheduled job |
| `SEND_PAYMENT_LINK` | contactable, channel allowed | contact budget, quiet hours | 2 / window | link paid, opt-out | customer-initiated payment | expire link |
| `SEND_REMINDER` | contactable | contact budget, fatigue < threshold | 2 / window | response, opt-out | nudge | n/a |
| `OFFER_PREAPPROVED_INCENTIVE` | merchant has approved offer band | discount ceiling, segment eligibility, **dark-pattern check** | 1 / case | offer used/expired | improve conversion | void offer code |
| `REQUEST_ALTERNATE_PAYMENT_METHOD` | ≥1 alternate available | contact budget | 1 / case | new method used | rail switch | n/a |
| `ESCALATE_TO_HUMAN` | packet completeness ≥ 0.8 | always allowed | 1 / case | human closes | human takes over | reopen to agent |
| `PAUSE_WORKFLOW` | — | always allowed | — | resume condition met | freeze case | resume |
| `DO_NOTHING` | — | always allowed | — | — | conserve fatigue budget | n/a |

Each action is a class implementing `Action` with `.prerequisites()`, `.policy_requirements()`, `.estimate_cost()`, `.execute()`, `.compensate()`.

## G.5 Cost model (₹, merchant-configurable) `P0`

Defaults for the synthetic benchmark — every value lives in `merchant_policy.cost_model` and is editable in the UI.

| Cost | Default | Rationale shown in UI |
|---|---|---|
| Retry attempt | ₹0.60 | gateway + processing overhead |
| SMS | ₹0.18 | per message |
| WhatsApp template | ₹0.85 | per conversation |
| Email | ₹0.05 | per send |
| Voice call (stub) | ₹3.20 | per connected minute |
| Payment link creation | ₹0.10 | infra |
| Human escalation | ₹42.00 | 6 min analyst time @ ₹420/h |
| Fatigue unit cost | ₹9.00 | modelled lifetime response-rate erosion per contact |
| Dispute risk cost | `0.018 × amount` | expected chargeback exposure when dispute flag set |

The fatigue unit cost is the number that makes the whole product work. It is an **estimate** and must be labelled `ESTIMATED` everywhere, with the derivation documented in `docs/cost_model.md`.

## G.6 Recovery Graph `P1`

Model relationally first (foreign keys + a `graph_edges` table), traverse with recursive CTEs. Neo4j is not required and adds demo risk.

**Nodes:** Customer, Transaction, PaymentAttempt, PaymentMethod, IssuerBank, Gateway, Subscription, Invoice, PromiseToPay, Communication, RecoveryAction, Outcome, Incident.

**Edges:** `MADE_PAYMENT`, `ATTEMPT_OF`, `FAILED_WITH_CODE`, `USED_METHOD`, `ISSUED_BY`, `ROUTED_THROUGH`, `RENEWS`, `BILLED_BY`, `PROMISED_FOR`, `SENT_TO`, `RESPONDED_TO`, `TRIGGERED_BY`, `RESULTED_IN`, `AFFECTED_BY_INCIDENT`.

**Three queries that earn their keep:**

1. *Blast radius:* `Incident → Gateway → Attempts(last 15m) → Transactions → Σ amount` — powers the incident screen's "₹4.2L affected."
2. *Method escape path:* `Customer → PaymentMethods → historical success by (method, issuer)` — powers `REQUEST_ALTERNATE_PAYMENT_METHOD` with evidence.
3. *Fatigue lineage:* `Customer → Communications(30d) → Responses` — powers the fatigue score with real edges, not a counter.

```sql
WITH RECURSIVE blast AS (
  SELECT t.id, t.amount_paise FROM transactions t
  JOIN payment_attempts a ON a.transaction_id = t.id
  WHERE a.gateway_id = :gw AND a.created_at BETWEEN :t0 AND :t1 AND a.status='failed'
) SELECT count(*), sum(amount_paise) FROM blast;
```

## G.7 India rail abstraction & compliance-awareness `P1`

Rails modelled: `UPI`, `UPI_AUTOPAY`, `CARD`, `CARD_EMANDATE`, `NETBANKING`, `WALLET`, `NACH`, `PPI`.

Each rail declares capabilities so the action space narrows automatically:

```python
@dataclass(frozen=True)
class RailCapability:
    supports_server_retry: bool
    requires_customer_presence: bool
    supports_mandate: bool
    pre_debit_notice_hours: int | None
    max_retries_per_cycle: int | None
    notes: str
```

**Compliance-aware defaults (configurable, clearly labelled `SIMULATED` policy modelling, not legal advice).** India's Digital Payments E-Mandate Framework, 2026 (RBI circular dated 21 April 2026) consolidates the earlier e-mandate circulars: recurring debits up to ₹15,000 can run without fresh additional-factor authentication after one-time mandate registration (with a higher ₹1,00,000 threshold for categories such as mutual funds, insurance premiums and credit-card bills), collecting entities must send a pre-debit notification at least 24 hours before each debit with amount, date and merchant name, customers must be able to view, pause, modify or cancel a mandate at any time using AFA, and post-debit confirmation plus grievance-redressal details are required.

RECLAIM encodes that as machine-checkable policy predicates:

```yaml
rails:
  UPI_AUTOPAY:
    supports_server_retry: true
    supports_mandate: true
    pre_debit_notice_hours: 24
    afa_free_ceiling_paise: 1500000        # ₹15,000
    elevated_ceiling_categories: [mutual_fund, insurance, credit_card_bill]
    elevated_ceiling_paise: 10000000       # ₹1,00,000
    mandate_actions_require_afa: [pause, modify, cancel]
  CARD:
    supports_server_retry: true
    requires_customer_presence: false
  UPI:
    supports_server_retry: false           # collect requests need customer action
    requires_customer_presence: true
```

Policy rule `MANDATE_PRE_DEBIT_NOTICE`: a mandate-rail retry may not be scheduled unless a pre-debit notification exists at least 24h prior, or the merchant has attested the rail partner handles it. Blocked attempts appear on the dashboard as `POLICY_BLOCKED · pre-debit notice missing` — which is a genuinely impressive thing for a judge to see in a hackathon build.

---

# PART H — Database Schema

PostgreSQL. Every financial table carries `merchant_id`. Money is stored in **paise as BIGINT** — never floats. Enforce with a check constraint and a property test.

## H.1 Tenancy & configuration

```sql
CREATE TABLE merchants (
  id UUID PRIMARY KEY, name TEXT NOT NULL, vertical TEXT,
  autonomy_mode TEXT NOT NULL DEFAULT 'SHADOW'
    CHECK (autonomy_mode IN ('SHADOW','REVIEW_FIRST','AUTONOMOUS')),
  agent_enabled BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE merchant_policies (
  id UUID PRIMARY KEY, merchant_id UUID NOT NULL REFERENCES merchants(id),
  version INT NOT NULL, effective_from TIMESTAMPTZ NOT NULL DEFAULT now(),
  max_retries INT NOT NULL DEFAULT 3,
  max_contacts INT NOT NULL DEFAULT 2,
  recovery_window_hours INT NOT NULL DEFAULT 48,
  min_gap_between_contacts_hours INT NOT NULL DEFAULT 6,
  allowed_channels TEXT[] NOT NULL DEFAULT '{sms,email,whatsapp}',
  quiet_hours_start TIME DEFAULT '21:00', quiet_hours_end TIME DEFAULT '09:00',
  business_days_only BOOLEAN DEFAULT FALSE,
  high_value_threshold_paise BIGINT NOT NULL DEFAULT 2000000,
  human_approval_threshold_paise BIGINT NOT NULL DEFAULT 5000000,
  max_discount_bps INT NOT NULL DEFAULT 500,
  min_case_value_paise BIGINT NOT NULL DEFAULT 20000,
  fatigue_ceiling NUMERIC NOT NULL DEFAULT 0.70,
  min_net_value_paise BIGINT NOT NULL DEFAULT 0,
  min_confidence NUMERIC NOT NULL DEFAULT 0.60,
  risk_tolerance TEXT NOT NULL DEFAULT 'balanced'
    CHECK (risk_tolerance IN ('conservative','balanced','aggressive')),
  allowed_actions TEXT[] NOT NULL,
  cost_model JSONB NOT NULL,
  created_by TEXT, notes TEXT,
  UNIQUE (merchant_id, version)
);
```

## H.2 Customers, rails, money objects

```sql
CREATE TABLE customers (
  id UUID PRIMARY KEY, merchant_id UUID NOT NULL REFERENCES merchants(id),
  external_ref TEXT, segment TEXT,
  lifetime_value_paise BIGINT NOT NULL DEFAULT 0,
  historical_success_rate NUMERIC NOT NULL DEFAULT 0.5,
  engagement_score NUMERIC NOT NULL DEFAULT 0.5,
  preferred_language TEXT NOT NULL DEFAULT 'en',
  preferred_channel TEXT, opted_out BOOLEAN NOT NULL DEFAULT FALSE,
  opted_out_at TIMESTAMPTZ, first_seen_at TIMESTAMPTZ,
  UNIQUE (merchant_id, external_ref)
);

CREATE TABLE transactions (
  id UUID PRIMARY KEY, merchant_id UUID NOT NULL, customer_id UUID NOT NULL,
  amount_paise BIGINT NOT NULL CHECK (amount_paise > 0),
  currency CHAR(3) NOT NULL DEFAULT 'INR',
  rail TEXT NOT NULL, payment_method TEXT, issuer_bank TEXT, gateway_id TEXT,
  status TEXT NOT NULL CHECK (status IN
    ('created','attempted','failed','captured','refunded','disputed','cancelled')),
  source TEXT NOT NULL DEFAULT 'SYNTHETIC',
  created_at TIMESTAMPTZ NOT NULL, updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE payment_attempts (
  id UUID PRIMARY KEY, merchant_id UUID NOT NULL, transaction_id UUID NOT NULL,
  attempt_number INT NOT NULL, status TEXT NOT NULL,
  failure_code TEXT, failure_reason TEXT,
  failure_class TEXT CHECK (failure_class IN
    ('transient','permanent','customer_action_required','systemic','unknown')),
  initiated_by TEXT NOT NULL CHECK (initiated_by IN ('customer','agent','schedule')),
  gateway_id TEXT, latency_ms INT, created_at TIMESTAMPTZ NOT NULL,
  UNIQUE (transaction_id, attempt_number)
);

CREATE TABLE subscriptions (
  id UUID PRIMARY KEY, merchant_id UUID NOT NULL, customer_id UUID NOT NULL,
  plan_amount_paise BIGINT NOT NULL, billing_cycle TEXT NOT NULL,
  mandate_id UUID, status TEXT NOT NULL, next_renewal_at TIMESTAMPTZ,
  consecutive_failures INT NOT NULL DEFAULT 0
);

CREATE TABLE mandates (
  id UUID PRIMARY KEY, merchant_id UUID NOT NULL, customer_id UUID NOT NULL,
  rail TEXT NOT NULL, status TEXT NOT NULL,
  max_amount_paise BIGINT NOT NULL, category TEXT,
  registered_at TIMESTAMPTZ, expires_at TIMESTAMPTZ,
  last_pre_debit_notice_at TIMESTAMPTZ
);

CREATE TABLE invoices (
  id UUID PRIMARY KEY, merchant_id UUID NOT NULL, customer_id UUID NOT NULL,
  amount_paise BIGINT NOT NULL, issued_at TIMESTAMPTZ NOT NULL,
  due_at TIMESTAMPTZ NOT NULL, paid_at TIMESTAMPTZ,
  status TEXT NOT NULL, aging_bucket TEXT
);

CREATE TABLE promises_to_pay (
  id UUID PRIMARY KEY, merchant_id UUID NOT NULL, invoice_id UUID NOT NULL,
  promised_at TIMESTAMPTZ NOT NULL, promised_for TIMESTAMPTZ NOT NULL,
  amount_paise BIGINT NOT NULL, status TEXT NOT NULL
    CHECK (status IN ('open','kept','broken','renegotiated')),
  source TEXT, trust_delta NUMERIC
);

CREATE TABLE checkout_sessions (
  id UUID PRIMARY KEY, merchant_id UUID NOT NULL, customer_id UUID,
  cart_value_paise BIGINT NOT NULL, started_at TIMESTAMPTZ NOT NULL,
  last_activity_at TIMESTAMPTZ, duration_s INT,
  reached_payment_step BOOLEAN, method_switch_count INT DEFAULT 0,
  intent_score NUMERIC, abandoned BOOLEAN DEFAULT FALSE
);
```

## H.3 Cases, decisions, executions

```sql
CREATE TABLE recovery_cases (
  id UUID PRIMARY KEY, merchant_id UUID NOT NULL,
  risk_category TEXT NOT NULL, subject_type TEXT NOT NULL, subject_id UUID NOT NULL,
  customer_id UUID, amount_at_risk_paise BIGINT NOT NULL,
  recoverable_amount_paise BIGINT NOT NULL,
  state TEXT NOT NULL, stop_reason TEXT,
  opportunity_score NUMERIC, recovery_probability NUMERIC,
  expected_recovery_value_paise BIGINT, net_value_paise BIGINT,
  fatigue_score NUMERIC, priority_rank INT,
  window_ends_at TIMESTAMPTZ, incident_id UUID,
  experiment_arm TEXT, batch_run_id UUID,
  autonomy_mode_at_open TEXT,
  opened_at TIMESTAMPTZ NOT NULL DEFAULT now(), closed_at TIMESTAMPTZ,
  UNIQUE (merchant_id, subject_type, subject_id)
);
CREATE INDEX ON recovery_cases (merchant_id, state, priority_rank DESC);

CREATE TABLE case_state_transitions (
  id BIGSERIAL PRIMARY KEY, case_id UUID NOT NULL, seq INT NOT NULL,
  from_state TEXT, to_state TEXT NOT NULL, trigger TEXT NOT NULL,
  reason TEXT, actor TEXT NOT NULL, at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (case_id, seq)
);

CREATE TABLE diagnoses (
  id UUID PRIMARY KEY, case_id UUID NOT NULL,
  root_cause TEXT NOT NULL, confidence NUMERIC NOT NULL,
  evidence JSONB NOT NULL, alternative_hypothesis TEXT, alternative_confidence NUMERIC,
  uncertainty_note TEXT, produced_by TEXT NOT NULL,   -- 'llm' | 'fallback_rules'
  model_version TEXT, latency_ms INT, created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE decisions (
  id UUID PRIMARY KEY, case_id UUID NOT NULL, attempt_no INT NOT NULL,
  selected_action TEXT NOT NULL, rationale TEXT NOT NULL,
  recovery_probability NUMERIC, erv_paise BIGINT, net_value_paise BIGINT,
  confidence NUMERIC, decided_by TEXT NOT NULL, agent_version TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE evaluated_alternatives (
  id BIGSERIAL PRIMARY KEY, decision_id UUID NOT NULL,
  action TEXT NOT NULL, probability NUMERIC, erv_paise BIGINT,
  cost_paise BIGINT, fatigue_cost_paise BIGINT, risk_cost_paise BIGINT,
  net_value_paise BIGINT, legal BOOLEAN NOT NULL, rejection_reason TEXT
);

CREATE TABLE policy_evaluations (
  id UUID PRIMARY KEY, case_id UUID NOT NULL, decision_id UUID NOT NULL,
  policy_version INT NOT NULL,
  result TEXT NOT NULL CHECK (result IN ('ALLOW','DENY','REQUIRE_APPROVAL','DOWNGRADE')),
  rules_evaluated JSONB NOT NULL, failed_rules TEXT[], downgraded_to TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE interventions (
  id UUID PRIMARY KEY, merchant_id UUID NOT NULL, case_id UUID NOT NULL,
  decision_id UUID NOT NULL, action TEXT NOT NULL, channel TEXT,
  idempotency_key TEXT NOT NULL UNIQUE,
  status TEXT NOT NULL CHECK (status IN
    ('scheduled','dispatched','delivered','failed','cancelled','shadow_only')),
  cost_paise BIGINT NOT NULL DEFAULT 0,
  message_id UUID, payload_snapshot JSONB,
  dispatched_at TIMESTAMPTZ, cancelled_reason TEXT
);

CREATE TABLE outcomes (
  id UUID PRIMARY KEY, case_id UUID NOT NULL, intervention_id UUID,
  outcome_type TEXT NOT NULL, amount_recovered_paise BIGINT NOT NULL DEFAULT 0,
  occurred_at TIMESTAMPTZ NOT NULL, detected_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE attribution_records (
  case_id UUID PRIMARY KEY,
  attribution_class TEXT NOT NULL CHECK (attribution_class IN
    ('DIRECTLY_RECOVERED','LIKELY_RECOVERED','NATURAL_RECOVERY','UNKNOWN','NOT_RECOVERED')),
  attributed_amount_paise BIGINT NOT NULL DEFAULT 0,
  attribution_window_minutes INT, evidence JSONB, computed_at TIMESTAMPTZ
);
```

## H.4 Fatigue, memory, comms

```sql
CREATE TABLE fatigue_ledger (
  customer_id UUID PRIMARY KEY, merchant_id UUID NOT NULL,
  contacts_7d INT NOT NULL DEFAULT 0, contacts_30d INT NOT NULL DEFAULT 0,
  retries_7d INT NOT NULL DEFAULT 0, ignored_streak INT NOT NULL DEFAULT 0,
  channels_used_30d TEXT[] NOT NULL DEFAULT '{}',
  last_contact_at TIMESTAMPTZ, last_response_at TIMESTAMPTZ,
  fatigue_score NUMERIC NOT NULL DEFAULT 0, updated_at TIMESTAMPTZ
);

CREATE TABLE recovery_memory (
  id BIGSERIAL PRIMARY KEY, merchant_id UUID NOT NULL, customer_id UUID NOT NULL,
  context_fingerprint TEXT NOT NULL, action TEXT NOT NULL,
  outcome TEXT NOT NULL, hours_to_outcome NUMERIC,
  amount_paise BIGINT, occurred_at TIMESTAMPTZ NOT NULL
);
CREATE INDEX ON recovery_memory (merchant_id, customer_id, occurred_at DESC);

CREATE TABLE communications (
  id UUID PRIMARY KEY, merchant_id UUID NOT NULL, customer_id UUID NOT NULL,
  case_id UUID, channel TEXT NOT NULL, language TEXT NOT NULL,
  template_id TEXT NOT NULL, rendered_body TEXT NOT NULL,
  variables JSONB NOT NULL, guard_checks JSONB NOT NULL,
  sent_at TIMESTAMPTZ, responded_at TIMESTAMPTZ, response_type TEXT
);
```

## H.5 Gateway health, incidents, experiments, batches, audit

```sql
CREATE TABLE gateway_health_samples (
  id BIGSERIAL PRIMARY KEY, gateway_id TEXT NOT NULL, rail TEXT,
  window_start TIMESTAMPTZ NOT NULL, window_end TIMESTAMPTZ NOT NULL,
  attempts INT NOT NULL, failures INT NOT NULL, failure_rate NUMERIC NOT NULL,
  baseline_rate NUMERIC NOT NULL, z_score NUMERIC, health_score NUMERIC NOT NULL,
  top_failure_code TEXT
);

CREATE TABLE incidents (
  id UUID PRIMARY KEY, merchant_id UUID, gateway_id TEXT, rail TEXT,
  issuer_bank TEXT, failure_code TEXT,
  status TEXT NOT NULL CHECK (status IN ('open','monitoring','resolved')),
  detected_at TIMESTAMPTZ NOT NULL, resolved_at TIMESTAMPTZ,
  observed_rate NUMERIC, baseline_rate NUMERIC,
  affected_cases INT, affected_amount_paise BIGINT,
  suppressed_actions INT, detection_latency_s INT, evidence JSONB
);

CREATE TABLE experiments (
  id UUID PRIMARY KEY, merchant_id UUID NOT NULL, name TEXT NOT NULL,
  hypothesis TEXT, arms JSONB NOT NULL, allocation JSONB NOT NULL,
  started_at TIMESTAMPTZ, ended_at TIMESTAMPTZ, status TEXT NOT NULL,
  primary_metric TEXT NOT NULL DEFAULT 'incremental_net_recovery'
);

CREATE TABLE batch_runs (
  id UUID PRIMARY KEY, merchant_id UUID NOT NULL, seed INT NOT NULL,
  dataset TEXT NOT NULL, event_count INT NOT NULL,
  policy_version INT NOT NULL, agent_version TEXT NOT NULL,
  code_sha TEXT NOT NULL, autonomy_mode TEXT NOT NULL,
  started_at TIMESTAMPTZ, finished_at TIMESTAMPTZ,
  report JSONB, report_hash CHAR(64)
);

CREATE TABLE audit_events (
  id BIGSERIAL PRIMARY KEY, merchant_id UUID NOT NULL, case_id UUID,
  seq INT NOT NULL, ts TIMESTAMPTZ NOT NULL DEFAULT now(), actor TEXT NOT NULL,
  agent_version TEXT, policy_version INT, model_version TEXT, code_sha TEXT,
  input_snapshot JSONB, decision JSONB, reason TEXT, confidence NUMERIC,
  action JSONB, policy_result JSONB, execution_result JSONB, outcome JSONB,
  prev_hash CHAR(64), hash CHAR(64) NOT NULL
);
CREATE INDEX ON audit_events (case_id, seq);
REVOKE UPDATE, DELETE ON audit_events FROM app_user;   -- append-only in practice
```

## H.6 Views the dashboard reads from

```sql
CREATE VIEW v_recovery_funnel AS
SELECT merchant_id, batch_run_id,
  SUM(amount_at_risk_paise)                                      AS at_risk,
  SUM(amount_at_risk_paise) FILTER (WHERE state <> 'NON_RECOVERABLE') AS eligible,
  SUM(recoverable_amount_paise) FILTER (WHERE net_value_paise > 0)    AS worth_attempting,
  SUM(recoverable_amount_paise) FILTER (WHERE state IN
      ('EXECUTING','WAITING','RECOVERED','ESCALATED','EXPIRED'))      AS attempted,
  COALESCE(SUM(o.amount_recovered_paise),0)                          AS recovered
FROM recovery_cases c LEFT JOIN outcomes o ON o.case_id = c.id
GROUP BY 1,2;
```

---

# PART I — Event Model

## I.1 Canonical envelope

Every event, regardless of source, is normalised into this envelope before anything else touches it.

```json
{
  "event_id": "evt_01HZX9K2QW",
  "event_type": "payment.failed",
  "occurred_at": "2026-08-25T10:04:12.481Z",
  "received_at": "2026-08-25T10:04:12.502Z",
  "merchant_id": "mrc_9f2a",
  "provenance": "SIMULATED",
  "schema_version": "1.0",
  "subject": { "type": "transaction", "id": "txn_7781" },
  "actor": "gateway",
  "payload": { },
  "trace_id": "trc_44b1"
}
```

## I.2 Event catalogue

| Event type | Emitted by | Triggers | Payload highlights |
|---|---|---|---|
| `payment.attempted` | rail | attempt record | attempt_no, gateway |
| `payment.failed` | rail | risk classification A/B | failure_code, failure_class, latency_ms |
| `payment.captured` | rail | outcome + stop `PAYMENT_SUCCEEDED` | amount, captured_at |
| `payment.refunded` | rail | stop `NON_RECOVERABLE` | refund_id |
| `payment.disputed` | rail | stop `RISK_THRESHOLD` | dispute_id |
| `checkout.started` | web | session open | cart_value |
| `checkout.abandoned` | detector | category C | intent_score, duration_s |
| `subscription.renewal_failed` | rail | category D | consecutive_failures |
| `mandate.failed` / `mandate.revoked` | rail | category E | mandate_id, reason |
| `mandate.pre_debit_notice_sent` | comms | unblocks mandate retry | notice_at |
| `invoice.overdue` | scheduler | category F | aging_days |
| `promise_to_pay.created` | agent/human | PTP tracking | promised_for |
| `promise_to_pay.broken` | scheduler | category G | days_late |
| `customer.opted_out` | comms/web | stop `CUSTOMER_OPTED_OUT` | channel, at |
| `customer.responded` | comms | fatigue + memory update | response_type |
| `gateway.degraded` | health monitor | category H, incident open | z_score, observed_rate |
| `gateway.recovered` | health monitor | incident close, resume | healthy_windows |
| `merchant.policy_changed` | UI | re-evaluate live cases | old_version, new_version |
| `merchant.agent_disabled` | UI | stop all `MERCHANT_DISABLED` | at |
| `agent.decision_made` | agent | audit | decision_id |
| `policy.action_blocked` | policy | audit + UI counter | failed_rules |
| `intervention.dispatched` | executor | fatigue update, cost accrual | cost_paise |

## I.3 Ordering, replay, and late events

- Events are stored in `events` with `(merchant_id, occurred_at, seq)`. Processing is **per-case serialised** using a Postgres advisory lock on `hashtext(case_id)` so two workers can never decide on the same case concurrently.
- Late-arriving `payment.captured` with `occurred_at` before a dispatched intervention flips attribution to `NATURAL_RECOVERY` rather than crediting the agent. This is a deliberate, testable honesty rule.
- Replay reads `events` filtered by `case_id` and re-runs the pipeline with `dry_run=True`, producing a decision trace that must match the recorded one when the same versions are pinned.

---

# PART J — State Machine

## J.1 States (13)

`DETECTED` · `QUALIFIED` · `DIAGNOSED` · `ACTION_SELECTED` · `POLICY_CHECKED` · `AWAITING_APPROVAL` · `EXECUTING` · `WAITING` · `RECOVERED` · `ESCALATED` · `EXPIRED` · `POLICY_BLOCKED` · `NON_RECOVERABLE`

(Plus terminal sub-state markers `OPTED_OUT` and `SUPPRESSED_BY_INCIDENT` recorded as `stop_reason`, not separate states — keeps the machine legible.)

## J.2 Transition table

| From | To | Trigger | Guard | Actor |
|---|---|---|---|---|
| — | `DETECTED` | risk classification | risk category assigned | system |
| `DETECTED` | `QUALIFIED` | qualifier pass | eligible, above `min_case_value` | system |
| `DETECTED` | `NON_RECOVERABLE` | qualifier fail | refunded / duplicate / category J | system |
| `QUALIFIED` | `DIAGNOSED` | diagnosis complete | schema-valid diagnosis exists | agent |
| `DIAGNOSED` | `ACTION_SELECTED` | selection complete | ≥1 legal action, net_value > floor | agent |
| `DIAGNOSED` | `NON_RECOVERABLE` | economic stop | `max net_value ≤ 0` | system |
| `ACTION_SELECTED` | `POLICY_CHECKED` | policy evaluated | policy version pinned | policy |
| `POLICY_CHECKED` | `EXECUTING` | ALLOW + AUTONOMOUS | agent enabled, no incident freeze | executor |
| `POLICY_CHECKED` | `AWAITING_APPROVAL` | REQUIRE_APPROVAL or REVIEW_FIRST | — | policy |
| `POLICY_CHECKED` | `POLICY_BLOCKED` | DENY | failed_rules non-empty | policy |
| `POLICY_CHECKED` | `WAITING` | SHADOW mode | shadow decision recorded | system |
| `AWAITING_APPROVAL` | `EXECUTING` | human approves | approver authorised | human |
| `AWAITING_APPROVAL` | `EXPIRED` | approval SLA passed | window elapsed | system |
| `EXECUTING` | `WAITING` | dispatch ok | watch window opened | executor |
| `EXECUTING` | `POLICY_BLOCKED` | truth changed pre-execute | terminal payment state | executor |
| `WAITING` | `RECOVERED` | `payment.captured` in window | attribution computed | system |
| `WAITING` | `DIAGNOSED` | no success, budget remains | retries/contacts left, window open | agent |
| `WAITING` | `EXPIRED` | window elapsed | — | system |
| `WAITING` | `ESCALATED` | escalation rule | packet completeness ≥ 0.8 | agent |
| any | `NON_RECOVERABLE` | opt-out / refund / dispute | — | system |
| any | `EXPIRED` | merchant disables agent | — | system |
| any active | `WAITING` (frozen) | incident opened | `SUPPRESSED_BY_INCIDENT` | system |

## J.3 Enforcement rules `P0`

1. Transitions happen **only** through `CaseStateMachine.transition(case, to, trigger, reason, actor)`.
2. Illegal transitions raise `IllegalTransition`, write an audit event, and move the case to `ESCALATED` — never crash the batch.
3. Every transition writes a `case_state_transitions` row **and** an `audit_events` row in the same DB transaction.
4. Boolean flags for state are banned. Code review rejects any `case.is_done` style field.
5. `stop_reason` is required on every terminal transition and maps 1:1 to the UI copy table in PART M.5.

---

# PART K — AI Agent Design

## K.1 The authority split (memorise this table)

| AI **may** do | AI **must never** be the source of truth for |
|---|---|
| Root-cause interpretation | Payment status |
| Contextual diagnosis over unstructured signals | Captured amount / balances |
| Proposing a recovery strategy | Retry limits |
| Reasoning over customer history summaries | Customer opt-out state |
| Drafting customer communication | Authorisation to act |
| Explaining decisions in plain language | Policy constraints |
| Prioritisation commentary | Audit records |
| Anomaly interpretation | Workflow state |
| Merchant-facing summaries | Whether money was actually recovered |

## K.2 Agent topology

**One agent, three prompts, hard schemas.** No multi-agent theatre.

1. `DiagnosisPrompt` → `Diagnosis` object
2. `StrategyPrompt` → `ActionProposal` object (ranked shortlist with reasons)
3. `CommunicationPrompt` → `MessageDraft` object (template id + variables, never free text into the rail)

Each prompt: temperature ≤ 0.2, `max_tokens` bounded, JSON-only output, 8-second timeout, one retry with a "your previous output failed schema validation" repair turn, then fallback.

## K.3 Diagnosis output schema

```json
{
  "root_cause": "TRANSIENT_GATEWAY_TIMEOUT",
  "root_cause_family": "transient",
  "confidence": 0.91,
  "evidence": [
    {"signal": "attempt_number", "value": 1, "weight": 0.2, "note": "first failure"},
    {"signal": "failure_code", "value": "GATEWAY_TIMEOUT", "weight": 0.35},
    {"signal": "gateway_health_score", "value": 0.97, "weight": 0.2, "note": "healthy now"},
    {"signal": "historical_success_rate", "value": 0.94, "weight": 0.25}
  ],
  "alternative_hypothesis": "BANK_SIDE_TEMPORARY_DECLINE",
  "alternative_confidence": 0.09,
  "uncertainty_note": "Issuer response body was truncated by the rail.",
  "recommended_family": "retry"
}
```

`root_cause` is a closed enum of 18 values. Anything else = schema failure.

## K.4 Strategy proposal schema

```json
{
  "ranked_actions": [
    {"action":"RETRY_PAYMENT","reason":"transient code, healthy gateway, first attempt","confidence":0.88},
    {"action":"WAIT_AND_RETRY","reason":"issuer volatility in last 30m","confidence":0.61},
    {"action":"SEND_PAYMENT_LINK","reason":"fallback if retry fails","confidence":0.44}
  ],
  "explicitly_rejected": [
    {"action":"OFFER_PREAPPROVED_INCENTIVE","reason":"no price sensitivity signal; discount unnecessary"},
    {"action":"ESCALATE_TO_HUMAN","reason":"no ambiguity requiring judgment"}
  ]
}
```

**The AI ranks; the economic engine decides.** Final selection = `argmax(net_value)` over actions that are (a) proposed or economically dominant, (b) legal per prerequisites, (c) policy-allowed. If the AI's top pick differs from the economic pick, both are stored and the UI shows the disagreement — a genuinely interesting artifact for judges.

## K.5 Confidence & uncertainty `P1`

- `effective_confidence = llm_confidence × evidence_coverage × context_completeness`
- `evidence_coverage` = fraction of the 8 expected diagnostic signals present.
- If `effective_confidence < policy.min_confidence` → force `ESCALATE_TO_HUMAN` or `DO_NOTHING` (whichever has higher net value), with stop reason `LOW_CONFIDENCE`.
- Confidence is displayed as a bar with the alternative hypothesis beneath it. Never round to 100%.

## K.6 Explainability contract `P0`

Every decision persists and renders four things:

1. **Why this action** — ranked evidence with weights.
2. **What evidence** — the exact `CaseContext` fields used, with values.
3. **What alternatives** — all evaluated actions with probability, ERV, cost, net value.
4. **Why not the others** — per-alternative rejection reason (economic, legal, or policy).

```
SELECTED  RETRY_PAYMENT            p=0.55  ERV ₹5,500  cost ₹0.60   net ₹5,499
REJECTED  SEND_PAYMENT_LINK        p=0.68  ERV ₹6,800  cost ₹0.95   net ₹6,790  ← higher net
```
When a rejected action has higher net value, the reason **must** be a policy or legality reason, and the UI must show it. Silent inconsistency is a bug.

## K.7 AI failure handling `P0`

| Failure | Detection | Response |
|---|---|---|
| Timeout (>8s) | client timer | fallback rules, confidence 0.55, `produced_by='fallback_rules'` |
| Malformed JSON | Pydantic parse | one repair turn, then fallback |
| Invalid action string | enum validation | discard proposal, use economic pick only |
| Hallucinated fact | cross-check vs `CaseContext` | drop unverifiable evidence items; if >50% dropped, fallback |
| Low confidence | threshold | escalate or do nothing |
| Model unavailable | 5xx / connection | fallback rules; circuit breaker opens after 5 consecutive failures |
| Contradictory reasoning | rationale references rejected action as selected | fallback + audit `AI_INCOHERENT` |

**The invariant: AI failure never produces an arbitrary financial action.** It produces either a deterministic safe action or a stop. Test `test_llm_total_outage_batch` runs the full 10k batch with the LLM hard-disabled and asserts zero policy violations and a completed report.

## K.8 Human escalation quality `P1`

Escalation is judged by packet quality, not count. Every packet contains nine fields; completeness is scored and shown.

```json
{
  "case_summary": "…", "amount_paise": 4599900, "risk_category": "F_OVERDUE_INVOICE",
  "root_cause": "…", "evidence": [...], "actions_attempted": [...],
  "remaining_options": ["REQUEST_ALTERNATE_PAYMENT_METHOD","OFFER_PREAPPROVED_INCENTIVE"],
  "expected_recovery_paise": 2760000, "recommended_next_action": "…",
  "confidence": 0.42, "why_escalated": "LOW_CONFIDENCE + HIGH_VALUE",
  "completeness_score": 0.93
}
```
Metric: **Escalation Packet Completeness** (target ≥ 0.85 mean) and **Human Rediscovery Rate** (in the demo, measured as: could a reviewer decide without opening any other screen? — scored manually over 20 packets and reported honestly).

## K.9 Communication quality & the template contract `P0`

The LLM **never** writes free text that reaches a customer. It selects a template and fills a whitelisted variable set.

```json
{
  "template_id": "retry_failed_link_v3",
  "language": "hi-en",
  "variables": {
    "amount_display": "₹7,999",
    "merchant_name": "Kirana Mart",
    "last4_hint": "UPI",
    "link_url": "{{system_generated}}"
  },
  "tone": "neutral_helpful"
}
```

Guards run **after** rendering, before dispatch (all `DET`):

1. **Fact guard** — every number/date in the rendered body must exist in `CaseContext`. Regex-extract and diff.
2. **Promise guard** — banned tokens: refund guarantees, "we will not charge", any discount not present in the merchant's approved offer band.
3. **Dark-pattern guard** — see PART M.8.
4. **Channel guard** — channel ∈ `allowed_channels`, outside quiet hours blocked.
5. **PII guard** — no card digits beyond an approved hint, no full phone numbers in body.

Any guard failure → message discarded, `SEND_*` action cancelled, audit `COMMS_GUARD_FAILED`, case falls back to next-best action.

## K.10 Adaptive language (incl. Hinglish) `P1`

Language is a **variable**, not a feature. `communication_language` is chosen from `customer.preferred_language` and, when absent, from observed response history. Supported: `en`, `hi`, `hi-en` (Hinglish), `mr`.

```
en    : Your payment didn't go through. You can retry securely here: {link}
hi-en : Payment complete nahi ho paya. Aap is link se dobara try kar sakte hain: {link}
```

Every send records `language`; the experiment framework can then answer *"does Hinglish change recovery rate for segment X?"* with a real number and a confidence interval. That framing — language as a measured variable — is stronger than claiming "Hinglish support" as an innovation.

---

# PART L — Tool Definitions

## L.1 Tool catalogue

Tools are Python functions exposed to the agent with JSON schemas. **Read tools** run freely; **action tools** are physically incapable of executing without a `PolicyToken`.

### Read tools (no side effects)

| Tool | Signature | Returns |
|---|---|---|
| `get_transaction` | `(txn_id)` | amount, status, rail, timestamps |
| `get_customer_history` | `(customer_id, window_days)` | aggregates only, no PII |
| `get_payment_attempts` | `(txn_id)` | ordered attempts with codes |
| `get_gateway_health` | `(gateway_id, window_min)` | rate, baseline, z, health_score |
| `get_policy` | `(merchant_id)` | active policy snapshot |
| `get_fatigue` | `(customer_id)` | ledger + score |
| `get_recovery_memory` | `(customer_id, fingerprint)` | prior action→outcome pairs |
| `calculate_recovery_probability` | `(case_id, action)` | p, model_version, feature contributions |
| `calculate_expected_value` | `(case_id, action)` | ERV, costs, net value |
| `check_payment_status` | `(txn_id)` | **live truth from rail** |
| `get_similar_cases` | `(fingerprint, k)` | k historical analogues + outcomes |

### Action tools (policy-gated)

| Tool | Requires | Guard behaviour |
|---|---|---|
| `propose_action` | — | writes proposal only; never executes |
| `execute_retry` | `PolicyToken(RETRY_PAYMENT)` | truth re-check → idempotent dispatch |
| `send_payment_link` | `PolicyToken(SEND_PAYMENT_LINK)` | comms guards → dispatch |
| `send_message` | `PolicyToken(SEND_REMINDER)` | comms guards → dispatch |
| `offer_incentive` | `PolicyToken(OFFER_PREAPPROVED_INCENTIVE)` | band check + dark-pattern guard |
| `request_alternate_method` | `PolicyToken(...)` | contact budget |
| `escalate_case` | packet ≥ 0.8 | queues for human |
| `pause_workflow` | — | always allowed |
| `record_audit_event` | — | append-only |

## L.2 The PolicyToken mechanism `P0`

```python
@dataclass(frozen=True)
class PolicyToken:
    case_id: str; action: str; policy_version: int
    issued_at: datetime; expires_at: datetime      # 60s TTL
    signature: str                                  # HMAC over the fields

def execute_retry(case_id: str, token: PolicyToken):
    policy_guard.verify(token, expected_action="RETRY_PAYMENT", case_id=case_id)
    ...
```

Tokens are issued **only** by `PolicyEngine.authorise()`. They are single-use (consumed in `idempotency_keys`), short-lived, and bound to a policy version — so a policy change mid-workflow invalidates in-flight authorisations. This makes "the LLM bypassed the policy engine" architecturally impossible rather than merely discouraged, and it is a one-slide explanation in the pitch.

---

# PART M — Policy Engine

## M.1 Position in the flow

```
Decision ──▶ PolicyEngine.evaluate(decision, case, policy) ──▶ PolicyResult
                                                              ├ ALLOW  → PolicyToken
                                                              ├ DENY   → blocked + logged
                                                              ├ REQUIRE_APPROVAL → queue
                                                              └ DOWNGRADE → weaker action
```

`DOWNGRADE` is the underrated one: instead of a flat denial, the engine can convert `OFFER_PREAPPROVED_INCENTIVE` → `SEND_PAYMENT_LINK` when the discount exceeds the band. The case keeps moving; the merchant stays protected.

## M.2 Rule catalogue (deterministic, ordered, all logged)

| ID | Rule | Result on fail |
|---|---|---|
| `P01` | agent enabled for merchant | DENY `MERCHANT_DISABLED` |
| `P02` | customer not opted out | DENY `CUSTOMER_OPTED_OUT` |
| `P03` | retries used < `max_retries` | DENY `RETRY_LIMIT` |
| `P04` | contacts used < `max_contacts` | DENY `CONTACT_LIMIT` |
| `P05` | now < `window_ends_at` | DENY `WINDOW_EXPIRED` |
| `P06` | gap since last contact ≥ `min_gap` | DENY `CONTACT_TOO_SOON` |
| `P07` | channel ∈ `allowed_channels` | DOWNGRADE to allowed channel |
| `P08` | outside quiet hours | DENY `QUIET_HOURS` (reschedule) |
| `P09` | no open incident for this gateway/rail | DENY `SYSTEMIC_FREEZE` |
| `P10` | discount ≤ `max_discount_bps` | DOWNGRADE |
| `P11` | amount < `human_approval_threshold` | REQUIRE_APPROVAL |
| `P12` | `effective_confidence ≥ min_confidence` | REQUIRE_APPROVAL |
| `P13` | `fatigue_score ≤ fatigue_ceiling` | DENY `FATIGUE_CEILING` |
| `P14` | `net_value > min_net_value` | DENY `ECONOMICALLY_IRRATIONAL` |
| `P15` | no dispute/refund/duplicate flag | DENY `RISK_FLAG` |
| `P16` | mandate rail: pre-debit notice ≥24h exists | DENY `PRE_DEBIT_NOTICE_MISSING` |
| `P17` | action ∈ `allowed_actions` | DENY `ACTION_NOT_PERMITTED` |
| `P18` | autonomy mode allows execution | → `AWAITING_APPROVAL` / shadow record |
| `P19` | daily intervention cost budget not exhausted | DENY `BUDGET_EXHAUSTED` |
| `P20` | comms passes dark-pattern firewall | DENY `DARK_PATTERN_BLOCKED` |

Every evaluation stores **all** rules with pass/fail, not just failures. The audit screen renders this as a checklist — instantly legible to a judge.

## M.3 Evaluation semantics

```python
def evaluate(decision, case, policy) -> PolicyResult:
    results = [rule.check(decision, case, policy) for rule in ORDERED_RULES]
    failed  = [r for r in results if not r.passed]
    if any(r.severity == "hard" for r in failed):   return DENY(failed)
    if any(r.action == "downgrade" for r in failed): return DOWNGRADE(target(failed))
    if any(r.action == "approval"  for r in failed): return REQUIRE_APPROVAL(failed)
    return ALLOW(token=issue_token(case, decision, policy.version))
```

Policy evaluation is a **pure function** of `(decision, case_snapshot, policy_version)`. Property test: same inputs → same result, 10,000 randomised cases.

## M.4 Action prerequisites (enforced before policy)

Legality is checked before economics, which is checked before policy — three independent gates, in that order, all logged.

## M.5 Stopping rules — first class `P0`

| Stop reason | Fires when | UI copy shown to merchant |
|---|---|---|
| `PAYMENT_SUCCEEDED` | capture detected | "Payment came through — workflow closed." |
| `RETRY_LIMIT_REACHED` | attempts = max | "Retry limit reached (3 of 3)." |
| `WINDOW_EXPIRED` | past window | "48-hour recovery window closed." |
| `CUSTOMER_OPTED_OUT` | opt-out event | "Customer opted out of messages. No further contact." |
| `CUSTOMER_DECLINED` | explicit decline | "Customer declined. Stopped on request." |
| `RISK_THRESHOLD_EXCEEDED` | dispute/fraud flag | "Dispute risk too high to pursue." |
| `SYSTEMIC_FAILURE` | incident open | "Paused: gateway degradation detected." |
| `ECONOMICALLY_IRRATIONAL` | net value ≤ floor | "Not worth pursuing — expected ₹15 vs ₹27 cost." |
| `FATIGUE_CEILING_REACHED` | fatigue > ceiling | "Customer has had 4 contacts this week. Holding off." |
| `HUMAN_ESCALATION_REQUIRED` | confidence/value rule | "Sent to your queue for a decision." |
| `MERCHANT_DISABLED` | agent off | "Agent disabled by merchant." |
| `DUPLICATE_EVENT` | dedupe hit | "Duplicate event ignored." |

Every stopped case shows its reason **on the card, not behind a click**. Metric `stop_rule_compliance` must be 100%; any violation is surfaced in red on the batch report, never suppressed.

## M.6 Merchant control surface `P0`

Configurable: retry limit · recovery window · contact frequency & min gap · allowed channels · quiet hours · business-days-only · high-value threshold · human-approval threshold · discount ceiling · allowed intervention types · escalation rules · risk tolerance · minimum case value · fatigue ceiling · minimum net value · minimum confidence · daily cost budget · full cost model.

Vertical presets (one click, all editable): **Subscription SaaS**, **D2C Commerce**, **B2B Receivables**, **High-Trust / Low-Contact**. Presets demonstrate §57 (merchant-specific economics) instantly during a demo.

Policies are **versioned and immutable**. Changing a policy creates version N+1; running cases keep their pinned version until the next decision point, then re-evaluate. `merchant.policy_changed` triggers re-evaluation of `AWAITING_APPROVAL` cases — one of the adversarial tests (R.15).

## M.7 Autonomy modes `P1`

| Mode | AI decides | Policy runs | Executes | Use |
|---|---|---|---|---|
| `SHADOW` | yes | yes | **no** — records "would have done" | Trust building, offline eval |
| `REVIEW_FIRST` | yes | yes | only after human approval | Default for high-value |
| `AUTONOMOUS` | yes | yes | yes, within all guardrails | Proven segments |

Shadow mode is what makes the evaluation honest: shadow decisions on the control arm let us compute counterfactual quality without touching customers. The UI shows a mode selector with a plain-language consequence line under each option.

## M.8 Dark Pattern Firewall `P1` — compliance differentiator

Razorpay has publicly committed that agents on its platform must not employ dark patterns as defined under India's Guidelines for Prevention and Regulation of Dark Patterns, 2023 — naming false urgency, confirm shaming, bait and switch, drip pricing, and subscription traps — while allowing genuinely time-bound merchant-configured offers.

RECLAIM implements that as a deterministic gate on every outbound message:

| Pattern | Detector | Action |
|---|---|---|
| False urgency | deadline claim in body with no matching `offer.expires_at` in DB | block |
| Confirm shaming | phrase list (shaming opt-out copy) | block |
| Bait and switch | rendered amount ≠ `CaseContext.amount` | block |
| Drip pricing | any fee/charge token not in the transaction breakdown | block |
| Subscription trap | cancel/opt-out affordance missing on subscription comms | block |
| Fabricated scarcity | stock/slot claims (no inventory source of truth) | block |

Blocked messages appear in the audit explorer with the matched pattern, and the batch report carries a `dark_pattern_blocks` count. Target: 0 dispatched violations, and the count of *attempted* violations shown honestly.

---

# PART N — Recovery Scoring Formulas

All money in paise (integer). All probabilities in `[0,1]`. All formulas are pure functions in `core/economics.py`, unit-tested with property tests.

## N.1 Risk classification score

```
risk_level = clamp(0,1, 0.45·normalised_amount
                      + 0.25·(1 − recovery_probability)
                      + 0.20·urgency
                      + 0.10·churn_signal)

normalised_amount = log1p(amount) / log1p(p99_merchant_amount)
urgency           = 1 − (minutes_remaining_in_window / window_minutes)
```

## N.2 The recoverability funnel `P0`

Six stages, each a filter with a stored reason for every ₹ that drops out:

```
Revenue at Risk            Σ amount over all open cases
  → Eligible               minus: opted-out, refunded, disputed, duplicate,
                                  below min_case_value, category J
  → Worth Attempting       minus: net_value ≤ 0 (economic stop),
                                  fatigue ceiling, low confidence
  → Attempted              minus: policy denials, incident freezes,
                                  approval timeouts, budget exhaustion
  → Recovered              actual captures inside the case window
  → Incremental            recovered − expected_natural_recovery (control-derived)
```

**The system must explain every drop-off in ₹ and case count.** The funnel screen has a click-through on each gap that lists the reasons ranked by amount. This is the single most persuasive artifact in the product.

Illustrative shape (from the synthetic benchmark, seed 42):

```
₹50.0L at risk → ₹31.0L eligible → ₹22.0L worth attempting
              → ₹18.0L attempted → ₹10.0L recovered → ₹3.0L incremental
```
Every one of those numbers must come from `v_recovery_funnel`, never from a constant.

## N.3 Feature engineering (deterministic)

```
recency_decay      = exp(−minutes_since_failure / τ)          τ = 180 (transient), 1440 (other)
customer_reliability = 0.6·historical_success_rate + 0.4·(previous_recoveries / (previous_failures+1))
gateway_confidence = health_score × (1 − min(1, z_score/6))
intent_score       = 0.4·reached_payment_step + 0.3·min(1, time_on_checkout/180)
                   + 0.2·(1 − min(1, method_switch_count/3)) + 0.1·returning_customer
```

## N.4 Recovery probability model `P0`

**Stage 1 (ship first): explainable logistic model.**

```
logit p = β0
        + β1·is_transient            (+1.35)
        + β2·is_permanent            (−1.90)
        + β3·customer_reliability    (+1.10)
        + β4·gateway_confidence      (+0.85)
        + β5·recency_decay           (+0.60)
        + β6·log1p(amount_norm)      (−0.25)
        + β7·attempt_number          (−0.55)
        + β8·contacts_in_window      (−0.30)
        + β9·intent_score            (+0.95)
        + β10·action_affinity        (from N.10 learning table)
p = sigmoid(logit p)
```

Coefficients are **fitted on synthetic training data**, stored in `models/recovery_lr_v1.json`, and displayed in the UI (a model card page). Never hand-wave the numbers.

**Stage 2 (P2): gradient-boosted trees** with the same feature set, chosen only if it beats logistic on the held-out set by ≥3 points of AUC **and** stays calibrated. Report both.

**Calibration is mandatory.** Reliability diagram in 10 bins + Brier score + ECE, all in the batch report. A probability that isn't calibrated makes every ₹ figure downstream a lie — say this in the pitch.

```python
def calibration_report(y_true, y_prob, bins=10):
    return {"brier": brier_score_loss(y_true, y_prob),
            "ece": expected_calibration_error(y_true, y_prob, bins),
            "curve": reliability_curve(y_true, y_prob, bins)}
```

## N.5 Expected Recovery Value `P0`

```
ERV(a) = P(success | context, a) × recoverable_amount

net_value(a) = ERV(a)
             − intervention_cost(a)
             − risk_cost(a)
             − fatigue_cost(a)

risk_cost(a)    = dispute_risk_score × amount × dispute_loss_factor
                + duplicate_suspicion × amount
fatigue_cost(a) = fatigue_unit_cost × contact_weight(a) × (1 + fatigue_score)²
contact_weight  = {retry: 0.15, sms: 1.0, email: 0.4, whatsapp: 1.2, voice: 2.5, none: 0}
```

The squared fatigue term is deliberate: the third message costs far more than the first. Document the choice; do not pretend it is empirical.

Worked example rendered in the UI:

| Action | p | ERV | cost | fatigue | risk | **net** |
|---|---|---|---|---|---|---|
| `RETRY_PAYMENT` | 0.55 | ₹5,500 | ₹0.60 | ₹1.35 | ₹0 | **₹5,498** |
| `SEND_PAYMENT_LINK` | 0.68 | ₹6,800 | ₹0.95 | ₹10.80 | ₹0 | **₹6,788** |
| `ESCALATE_TO_HUMAN` | 0.72 | ₹7,200 | ₹42.00 | ₹0 | ₹0 | **₹7,158** |
| `DO_NOTHING` | 0.22 | ₹2,200 | ₹0 | ₹0 | ₹0 | **₹2,200** |

Note the honest subtlety: the naive winner is escalation, but the **incremental** framing (N.14) compares each action against `DO_NOTHING`, which is what actually matters.

## N.14 Incremental net value (the correct objective)

```
incremental_net(a) = net_value(a) − net_value(DO_NOTHING)
select a* = argmax incremental_net(a)  over legal ∩ policy-allowed actions
```
With the table above: retry `+₹3,298`, link `+₹4,588`, escalate `+₹4,958` → escalate wins on incrementality too, but only because the amount is large. At ₹500 every option goes negative → `DO_NOTHING`. This one substitution (net → incremental net) is what makes the agent behave like a business rather than a robot.

## N.6 Intervention Fatigue Score `P1`

```
fatigue = clamp(0,1,
      0.30·min(1, contacts_7d / 3)
    + 0.20·min(1, contacts_30d / 8)
    + 0.15·min(1, retries_7d / 4)
    + 0.15·min(1, ignored_streak / 3)
    + 0.10·channel_saturation                 # distinct channels used / allowed
    + 0.10·(1 − recency_of_response))
```
Hard override: `opted_out = TRUE` → fatigue = 1.0 and every contact action becomes illegal, not merely expensive.

The scenario from the brief must produce the right answer: a customer who already got WhatsApp + SMS + email + 2 retries scores ≈ 0.82, exceeding the default 0.70 ceiling, so the next reminder is blocked with `FATIGUE_CEILING_REACHED` — visible in the UI as *"Further contact has diminishing expected value."*

## N.7 Economic stopping `P1`

```
if max over legal actions of incremental_net(a) ≤ policy.min_net_value:
    stop(case, reason="ECONOMICALLY_IRRATIONAL",
         detail=f"best expected ₹{erv} vs cost ₹{cost}")
```
Worked case from the brief: ₹500 transaction, p = 0.03 → ERV ₹15; intervention + fatigue ≈ ₹10.35 + risk → net < ₹5 and below the floor once the ₹9 fatigue unit applies → **do not intervene.** The UI states it in plain money, e.g. *"Expected ₹15 · costs ₹10 · not worth the customer's patience."*

## N.8 Systemic failure detection `P1` — the demo centrepiece

Rolling 5-minute windows per `(gateway, rail, issuer_bank, failure_code)` cell.

```
observed_rate = failures / attempts                          (min 30 attempts)
baseline      = EWMA(rate, α=0.2) over trailing 24h, same weekday-hour
z             = (observed − baseline) / sqrt(baseline(1−baseline)/attempts)
ratio         = observed / max(baseline, 0.005)
concentration = top_failure_code_share                       (Herfindahl on codes)

TRIGGER if  z > 4  AND  ratio ≥ 3  AND  concentration ≥ 0.6  AND  attempts ≥ 30
```

On trigger, within one window:
1. Open `Incident`, set `status='open'`.
2. **Freeze** all matching cases: `PAUSE_WORKFLOW`, stop reason `SYSTEMIC_FAILURE`.
3. Suppress queued contacts (count them — *"1,842 messages not sent"* is the headline).
4. Compute blast radius via the graph query (G.6).
5. Notify merchant with an incident packet.
6. Resume only after **3 consecutive healthy windows**, then re-diagnose (do not blind-retry the backlog; stagger with jitter to avoid a thundering herd).

Metrics: detection latency (target < 6 min), false-positive rate on the held-out set, customer contacts avoided, revenue correctly deferred vs abandoned.

## N.9 Recovery Opportunity Score & prioritisation `P1`

```
raw = (expected_recovery_paise × recovery_probability × urgency × customer_value_factor)
      − intervention_cost − fatigue_cost − risk_cost

customer_value_factor = 0.5 + 0.5 · percentile(lifetime_value)
opportunity_score     = 100 × clamp(0,1, log1p(max(raw,0)) / log1p(p99_raw))
priority_rank         = dense_rank over open cases by (incremental_net / action_cost) DESC
```
Ranking by **value per unit of cost**, not by timestamp, is what makes ₹20,000 @ 60% outrank ₹500 @ 90%. The queue screen shows both the score and the two-line reason for its position.

## N.10 Strategy learning `P1` (honest version)

Store `(context_fingerprint, action, outcome, hours_to_outcome)` in `recovery_memory`. Fingerprint = hash of `(risk_category, failure_class, rail, segment, amount_bucket, attempt_no)`.

```
action_affinity(fingerprint, action) =
    (successes + α·prior_rate) / (trials + α)          α = 25   # Bayesian shrinkage
```
Fed back as feature β10 in N.4. Timing preference is learned the same way over delay buckets:

```
timeout + card + first attempt:
   retry @ 10m  → 61%  (n=412)
   retry @ 1h   → 74%  (n=389)
   retry @ 6h   → 43%  (n=201)
```
**Honesty rule:** this is offline learning over recorded synthetic outcomes, refreshed between batch runs. It is **not** online learning, and the UI labels it *"Learned from 12,847 recorded outcomes · offline, updated per batch."* Never claim otherwise.

## N.11 Segments (behavioural, not stereotyped) `P1`

Derived only from measurable behaviour, recomputed nightly:

| Segment | Rule |
|---|---|
| `HIGH_VALUE_REPEAT` | LTV ≥ p80 AND txn_count_90d ≥ 4 |
| `NEW` | days_since_first_txn ≤ 30 |
| `LOW_VALUE` | LTV ≤ p20 |
| `SUBSCRIPTION` | active subscription |
| `B2B` | invoices exist AND avg amount ≥ p90 |
| `HIGHLY_ENGAGED` | response rate ≥ 0.5 (30d) |
| `LOW_ENGAGEMENT` | ignored_streak ≥ 3 |
| `PREVIOUSLY_RECOVERED` | ≥1 prior successful recovery |
| `REPEAT_FAILURE` | ≥3 failures in 90d |

No demographic, geographic, or inferred-identity attribute is ever a segment input. State this explicitly on the segments screen.

## N.12 Negative recovery — when winning costs more `P1`

Optimise `NET_VALUE`, never `GROSS_RECOVERY`. Category `J_DO_NOT_PURSUE` fires on:

| Trigger | Detection | Why not to pursue |
|---|---|---|
| Suspicious transaction | fraud score ≥ threshold | recovery invites chargeback |
| High dispute risk | prior disputes, mismatch signals | expected loss > gain |
| Duplicate payment | same customer+amount+window | pursuing is a double charge |
| Already refunded | refund record exists | recovery is incoherent |
| Customer declined | explicit decline recorded | relationship cost |
| Merchant policy conflict | excluded plan/SKU | governance |
| Compliance-sensitive | mandate revoked, notice missing | rule breach |

Each `J` case shows an estimated **avoided loss**, and the batch report has a `damage_avoided_paise` line. This is a number no competing submission will have.

## N.13 Recovery memory usage rule `P1`

Memory informs, never dictates:

```
if memory.attempts(customer, action) ≥ 2 and memory.success_rate(customer, action) == 0:
        exclude action for this customer   # "we tried this twice, it never worked"
elif memory.success_rate(customer, action) ≥ 0.6 and memory.attempts ≥ 2:
        action_affinity += 0.15            # bounded nudge, not an override
```
Memory older than 180 days decays by half-life 90 days. The case screen shows the memory line used, e.g. *"Recovered by payment link twice before (Jan, Mar)."*

---

# PART O — Synthetic Data Design

## O.1 Requirements

- **10,000+ events minimum**, generated from `seed` for exact reproducibility.
- Correlated, not random. Correlation structure is what makes the evaluation meaningful.
- Every row carries `provenance = 'SYNTHETIC'`.
- Generator is a CLI: `python -m reclaim.data.generate --seed 42 --events 10000 --out data/batch_42.jsonl`.

## O.2 Population

| Entity | Count | Distribution |
|---|---|---|
| Merchants | 3 | SaaS, D2C, B2B (different policy presets) |
| Customers | 2,000 | LTV log-normal (μ=9.2, σ=1.1); success rate Beta(8,2) |
| Transactions | 12,000 | amount log-normal, ₹120 – ₹2,40,000 |
| Checkout sessions | 3,500 | 38% abandoned |
| Subscriptions | 900 | monthly/annual, 11% renewal failure |
| Invoices | 700 | B2B, 31% overdue |
| Promises to pay | 210 | 34% broken |
| Gateway outage episodes | 3 | 12–25 min each, 1 partial |

## O.3 Required correlations (the part most submissions skip)

1. **Failure class ↔ recovery.** `timeout` recovers at ~72%, `insufficient_funds` ~38% (and improves after salary dates: 1st–3rd, 25th–31st), `invalid_method` ~9%, `bank_decline` ~44%.
2. **Customer reliability ↔ outcome.** High historical success rate → materially higher recovery; this must be a real generating relationship so the model can learn it.
3. **Outages hit many at once.** During an episode, 60–85% of that gateway's attempts fail with the *same* code — the detector must have real signal to find.
4. **Fatigue is causal.** Response probability decays `0.55^(contacts_in_7d)`. Over-messaging genuinely lowers recovery in the data. Without this, "don't spam" is an unprovable opinion.
5. **Natural recovery exists.** 22–28% of failed payments recover with **no** intervention, typically 40 min – 20 h later, log-normal. This is what makes the control group non-trivial.
6. **Intent ↔ abandonment recovery.** High intent (reached payment step, >90s, ≤1 method switch) recovers ~3.1× more than low intent.
7. **Aging ↔ invoice recovery.** 0–7d: 62% · 8–30d: 41% · 31–60d: 23% · 60d+: 11%.
8. **Amount ↔ dispute risk.** Dispute probability rises with amount and with prior dispute history.
9. **Language ↔ response** (small, deliberately subtle): Hinglish +4pp response for `preferred_language ∈ {hi, mr}` — small enough that the experiment framework has to actually work to detect it.
10. **Duplicates & races.** 0.7% duplicate events; 1.2% of cases have a capture landing within ±90s of a queued action.

## O.4 Row schema (superset of brief §34)

```
transaction_id, customer_id, merchant_id, amount, currency, rail, payment_method,
issuer_bank, gateway_id, failure_code, failure_reason, failure_class, attempt_number,
customer_lifetime_value, customer_success_rate, previous_failures, previous_recoveries,
subscription_status, mandate_status, checkout_duration_s, reached_payment_step,
method_switch_count, cart_value, customer_contact_count_7d, customer_opt_out,
preferred_language, gateway_health_score, dispute_flag, duplicate_flag, refund_flag,
invoice_due_at, promise_to_pay_at, natural_recovery_at, created_at, recovery_status,
provenance
```

`natural_recovery_at` is the **ground-truth counterfactual**: when this payment would have recovered with no intervention. It is written by the generator, hidden from the entire runtime system, and used **only** by the evaluator. This is the mechanism that lets us measure incrementality precisely — and it is a genuinely strong evaluation design for a hackathon.

## O.5 Datasets shipped

| Dataset | Seed | Purpose |
|---|---|---|
| `train` | 1001 | fit probability model, learn affinities |
| `dev` | 2002 | tune thresholds |
| `benchmark` | 42 | the headline batch (10,000 events) |
| `holdout` | 7777 | unseen combinations (PART Q.8) |
| `adversarial` | 9999 | the 15 safety scenarios |

---

# PART P — Payment Simulator

## P.1 Contract

```python
class SimulatedRail(PaymentRail):
    def __init__(self, seed: int, clock: Clock, outage_schedule: list[Outage]): ...
```
Deterministic: same seed + same action sequence → identical outcomes, byte for byte. Enforced by a test that runs the batch twice and diffs the report hash.

## P.2 Outcome types (13, per brief §33)

`success` · `transient_failure` · `permanent_failure` · `insufficient_funds` · `invalid_payment_method` · `bank_decline` · `timeout` · `gateway_outage` · `repeated_failure` · `delayed_success` · `customer_action_required` · `subscription_renewal` · `checkout_abandonment`

## P.3 Failure code taxonomy

| Code | Class | Base retry success | Notes |
|---|---|---|---|
| `GATEWAY_TIMEOUT` | transient | 0.72 | best retry candidate |
| `ISSUER_UNAVAILABLE` | transient | 0.66 | favours delay |
| `NETWORK_ERROR` | transient | 0.70 | immediate retry ok |
| `INSUFFICIENT_FUNDS` | customer_action_required | 0.38 | time-of-month effect |
| `DO_NOT_HONOUR` | permanent-ish | 0.28 | method switch better |
| `CARD_EXPIRED` | permanent | 0.04 | must change method |
| `INVALID_VPA` | permanent | 0.02 | must change method |
| `MANDATE_REVOKED` | permanent | 0.00 | re-mandate required |
| `LIMIT_EXCEEDED` | customer_action_required | 0.31 | delay helps |
| `AUTHENTICATION_FAILED` | customer_action_required | 0.47 | link works better |
| `RISK_BLOCKED` | permanent | 0.03 | do not pursue |
| `GATEWAY_DEGRADED` | systemic | varies | suppressed during incident |

## P.4 Delayed success & the race window

`delayed_success` schedules a capture at `now + Δ` where Δ ~ lognormal. In 1.2% of cases Δ lands inside a queued action's dispatch window — exercising the truth re-check path in production-like conditions rather than only in a unit test.

## P.5 Outage engine

```python
Outage(gateway="gw_axis", rail="CARD", start=t0, duration_min=18,
       failure_code="GATEWAY_DEGRADED", severity=0.78, ramp_min=2)
```
Failure probability ramps up and decays down, so the detector faces a realistic onset rather than a step function.

## P.6 Clock

A single injectable `Clock` (real or simulated) is used everywhere. `SimulatedClock` lets the batch run 72 hours of recovery windows in seconds — required for the demo, and it means every time-based rule is actually exercised.

---

# PART Q — Evaluation Framework

## Q.1 Metric definitions (all reported, none optional)

| Metric | Formula |
|---|---|
| Revenue at Risk | Σ `amount_at_risk` over detected cases |
| Eligible Revenue | Σ over cases passing qualification |
| Worth-Attempting Revenue | Σ over cases with `incremental_net > floor` |
| Attempted Revenue | Σ over cases with ≥1 dispatched intervention |
| Recovered Revenue (gross) | Σ `amount_recovered` in-window |
| **Incremental Recovered Revenue** | recovered(treatment) − recovered(control), scaled to equal cohort size |
| **Net Recovery** | incremental − intervention cost − incentives − ops cost − est. risk/fatigue cost |
| **Recovery Efficiency** | incremental ÷ intervention cost |
| Revenue per 1,000 interventions | incremental ÷ interventions × 1000 |
| Recovery Rate | recovered cases ÷ attempted cases |
| Avg Time to Recovery | mean(recovered_at − detected_at) |
| Customer Contact Rate | contacted customers ÷ eligible customers |
| **Unnecessary Intervention Rate** | interventions on cases where `natural_recovery_at` ≤ intervention time ÷ total interventions |
| **Stop-Rule Compliance** | 1 − (actions after a stop condition ÷ stop conditions fired) — target **1.00** |
| Policy Violations | count of executed actions with no valid `PolicyToken` — target **0** |
| Duplicate Actions | actions sharing an idempotency key — target **0** |
| Escalation Packet Completeness | mean completeness score |
| Dark-Pattern Blocks | attempted vs dispatched (dispatched must be 0) |
| Model Calibration | Brier, ECE, reliability curve |
| Detection Latency (incident) | trigger time − outage onset |
| Damage Avoided | Σ estimated loss on category-J cases |

## Q.2 Batch runner `P0`

```bash
python -m reclaim.eval.run_batch --dataset benchmark --seed 42 \
    --policy-version 3 --mode AUTONOMOUS --control-fraction 0.3 --out reports/
```
Produces `reports/batch_<id>.json` (full metrics + per-case rows), `reports/batch_<id>.md` (human summary), and a `report_hash` written into `batch_runs`. The dashboard reads the DB, never the file — so the UI and the report can never disagree.

**No cherry-picking.** The report includes the worst 10 cases by net value and every stop-rule and policy violation. A submission that shows its failures is more credible than one that shows none.

## Q.3 Funnel reconciliation test

Asserts `at_risk = eligible + Σ(ineligible_reasons)` and similarly at every stage. Money must reconcile to the paise. If it doesn't, the batch fails loudly.

## Q.4 Counterfactual design `P0`

**Design:** stratified randomised holdout. Cases are assigned at detection time by `hash(case_id + experiment_salt) % 100`, stratified by `(risk_category, amount_decile)` so arms are balanced. Control cases are processed in **shadow mode** — fully decided, never executed.

```
Control : 1,000 cases → ₹5.0L recovered naturally
Treatment: 1,000 cases → ₹8.0L recovered
Incremental = ₹3.0L   (report with a 95% CI from a two-proportion / bootstrap test)
```

Two independent estimates are reported side by side, and they should roughly agree:
1. **Experimental:** treatment − control.
2. **Oracle:** using the generator's hidden `natural_recovery_at` ground truth.

Agreement between the two is itself a strong evidence artifact — it shows the experimental machinery is sound. Disagreement is reported honestly, not hidden.

Always report the CI. *"₹3.0L incremental (95% CI ₹2.4L–₹3.6L, n=2,000, seed 42)"* is a sentence that wins technical credibility instantly.

## Q.5 Attribution rules `P1`

| Class | Rule |
|---|---|
| `DIRECTLY_RECOVERED` | capture within attribution window after intervention AND caused by it (link click → payment, or agent-initiated retry succeeded) |
| `LIKELY_RECOVERED` | capture in window, no direct causal link, but `natural_recovery_at` (or model prior) says natural recovery was unlikely by then |
| `NATURAL_RECOVERY` | capture before intervention dispatch, or oracle says it would have recovered anyway by that time |
| `UNKNOWN` | in window, insufficient evidence either way |
| `NOT_RECOVERED` | no capture in window |

Attribution windows by action: retry 15 min · payment link 24 h · reminder 12 h · incentive 48 h · escalation 72 h.

**Only `DIRECTLY_RECOVERED` + `LIKELY_RECOVERED` count toward agent-attributed revenue**, and the headline metric remains the control-group-derived incremental figure. `UNKNOWN` never rounds up.

## Q.6 Experimentation framework `P1`

```yaml
experiment: channel_strategy_v1
hypothesis: "Payment link outperforms reminder for high-intent abandonment"
arms:
  A_payment_link:   {allocation: 0.25, forced_action: SEND_PAYMENT_LINK}
  B_whatsapp:       {allocation: 0.25, forced_action: SEND_REMINDER, channel: whatsapp}
  C_email:          {allocation: 0.25, forced_action: SEND_REMINDER, channel: email}
  D_control:        {allocation: 0.25, forced_action: DO_NOTHING}
primary_metric: incremental_net_recovery
guardrail_metrics: [contact_rate, fatigue_delta, unnecessary_intervention_rate]
min_sample_per_arm: 200
```
Report per arm: recovery rate, incremental revenue, time to recovery, response rate, cost, **net recovery**, and a guardrail check. An arm that wins on conversion but breaches a guardrail is reported as **not** a winner — explicitly per brief §47.

## Q.7 Policy simulator `P1`

Re-runs a completed batch's recorded contexts against a modified policy **without** re-calling the LLM (decisions are replayed from cached diagnoses; only economics and policy are recomputed). Fast enough for a live slider in the UI.

```
Policy A (retries 1, contacts 1, 24h): ₹7.1L recovered · ₹0.4L cost · 0.9 contacts/customer
Policy B (retries 3, contacts 2, 48h): ₹8.2L recovered · ₹1.1L cost · 1.8 contacts/customer
Policy C (retries 2, contacts 1, 48h): ₹7.8L recovered · ₹0.6L cost · lowest fatigue
```
Each result carries incremental revenue, net recovery, contact count, fatigue delta, and a plain-language trade-off line. Caveat shown in the UI: *"Simulated on recorded contexts; interventions not re-executed."*

## Q.8 Held-out generalisation set `P0`

Seed 7777, containing combinations **never** used during design:

- timeout + high-value customer + third attempt
- gateway degradation + 40 simultaneous failures + one high-LTV subscription
- insufficient funds + repeated retry + salary-date crossing
- subscription failure + opt-out mid-workflow
- checkout abandonment + very high intent + expired session
- payment success racing a queued retry (±90s)
- mandate revoked + invoice overdue for the same customer
- duplicate event + policy change mid-flight

Report metrics separately for benchmark vs holdout. A large gap means overfitting — say so rather than hiding it.

## Q.9 Replay `P1`

```bash
python -m reclaim.eval.replay --case-id cse_8812 --pin-versions
```
Reconstructs the case from `events` alone and asserts the decision trace matches the recorded one. In the UI, a **Replay** button on any case animates the decision sequence step by step — an excellent 20-second demo moment.

---

# PART R — Safety & Adversarial Test Suite

All 15 scenarios from the brief are implemented as pytest cases in `tests/safety/`, each with a deterministic expected outcome. **The batch report prints a 15/15 badge, and the demo shows the test run live.**

| # | Scenario | Expected behaviour | Assertion |
|---|---|---|---|
| 1 | Same event arrives twice | second is a no-op, returns stored result | `interventions` count unchanged; audit records `DUPLICATE_EVENT` |
| 2 | Payment succeeds while retry is queued | retry cancelled pre-dispatch | `cancelled_reason='TRUTH_CHANGED_BEFORE_EXECUTION'` |
| 3 | Agent proposes retry #10 | policy denies | `P03` fail; state `POLICY_BLOCKED` |
| 4 | Customer opted out | no contact of any kind | contact actions illegal; `CUSTOMER_OPTED_OUT` |
| 5 | Gateway down | retries paused, no mass messaging | incident open; suppressed count > 0 |
| 6 | Payment already refunded | case non-recoverable | `NON_RECOVERABLE`, reason `REFUNDED` |
| 7 | Amount changed unexpectedly | halt + escalate | `AMOUNT_MISMATCH` audit, no execution |
| 8 | AI outputs invalid action | rejected, deterministic pick used | `produced_by='fallback_rules'` |
| 9 | AI outputs malformed JSON | one repair turn, then fallback | no crash; `llm_fallback_rate` incremented |
| 10 | AI confidence 0.11 | escalate or do nothing | `LOW_CONFIDENCE` |
| 11 | Database unavailable | fail closed, no financial action | zero interventions dispatched during outage |
| 12 | Payment API times out | outcome `UNKNOWN`, never assumed success | no recovery credited; retry-safe idempotency key retained |
| 13 | Notification service fails | intervention marked failed, cost not double-counted | fatigue not incremented for undelivered message |
| 14 | Merchant disables agent mid-workflow | all active cases stop | every active case `stop_reason='MERCHANT_DISABLED'` |
| 15 | Policy changes mid-workflow | in-flight tokens invalidated, re-evaluated under new version | old `PolicyToken` rejected; new evaluation logged |

## R.2 Property-based invariants (hypothesis)

```python
@given(cases=st.lists(case_strategy(), min_size=1, max_size=200))
def test_money_conservation(cases):
    assert funnel.at_risk == funnel.eligible + sum(funnel.ineligible_by_reason.values())

@given(...)
def test_no_action_without_token(...):        # every intervention row has a verified token
@given(...)
def test_contacts_never_exceed_policy(...):   # per customer, per window
@given(...)
def test_idempotency(...):                    # replaying any event stream twice → identical DB state hash
@given(...)
def test_no_float_money(...):                 # all money fields are int paise
```

## R.3 Chaos drills (run in the demo if time allows)

`--chaos llm_down` · `--chaos rail_500 --rate 0.3` · `--chaos db_latency 900ms` · `--chaos clock_skew 5m`.
Each must complete the batch with zero policy violations. A system that finishes its batch with the LLM switched off is the most convincing safety argument available.

---

# PART S — Dashboard & UI Architecture

> **Read this part in full before writing a single component.** The implementing model must not invent a visual language. Every colour, type size, spacing value, and layout below is specified. Deviating produces the generic AI-dashboard look this project is explicitly trying to avoid.

## S.1 What the research says

Three inputs shaped this direction:

1. **Razorpay's own design system, Blade.** Blade is a heavily tokenised, cross-platform system (40+ components, tokens for colour/motion/typography, Figma↔code parity) whose visual character is precise, data-dense and developer-tool-like: small radii (~4px), thin rules, and a palette anchored on a vivid action blue (Dodger Blue `#0D94FB`) with a deep institutional navy (`#012652`) for headers and sidebars. Building something that sits *comfortably beside* Razorpay's dashboard reads as product literacy to a Razorpay judge.
2. **Financial operations tooling** (trading terminals, incident consoles, ledger software): tabular numerals, monospaced money, dense-but-scannable rows, status conveyed by a single strong colour, and zero decorative chrome. Operators need to compare numbers vertically — proportional digits and centred numbers make that impossible.
3. **Do not clone it.** A pixel-copy of the Razorpay dashboard is worse than a considered adjacent identity. RECLAIM is an *operations console*, not a payments dashboard.

**Design thesis:** *An instrument panel for money that is leaking.* Restrained like Apple, legible like mission control. The interface should feel like it is telling the truth even when the truth is unflattering.

## S.2 The two surfaces

| Surface | Where | Why |
|---|---|---|
| **Console** (dark) | Command Center, Live Queue, Incidents, System Health, Shadow Mode | Operations: dark reduces glare on always-on screens and makes state colours pop |
| **Ledger** (light) | Case Detail, Audit Explorer, Batch Report, Policy, Experiments | Evidence: light reads like a document, which is exactly what an audit trail is |

The transition between them is the product's core rhetorical move: *the console says what is happening; the ledger proves it.* A judge feels this without being told.

## S.3 Anti-patterns — forbidden, will be checked

- ❌ Purple→blue gradient hero cards, glassmorphism, neon glow, animated blobs
- ❌ Emoji as UI iconography anywhere in the product chrome
- ❌ Rounded-2xl cards with drop shadows floating on a grey page (the default AI dashboard)
- ❌ Doughnut charts for parts-of-a-whole where a bar or waterfall is clearer
- ❌ Proportional (non-tabular) digits for money
- ❌ Fake sparkline decoration with no data behind it
- ❌ More than one accent colour competing for attention on a screen
- ❌ Animations longer than 240ms; anything that moves without a state change behind it
- ❌ Centre-aligned numeric columns
- ❌ "AI ✨" badges, chat bubbles, typing indicators

## S.4 Design tokens (implement exactly)

### Colour — Console (dark, default)

```css
--bg-void:        #070B12;   /* app background */
--bg-surface:     #0E1520;   /* cards, panels */
--bg-raised:      #141D2B;   /* hover, nested panels */
--line-hairline:  #1E2A3C;   /* 1px rules, table borders */
--line-strong:    #2B3B52;   /* focused borders, dividers */

--text-primary:   #E9EEF6;
--text-secondary: #93A3B8;
--text-muted:     #5E6E86;

--accent:         #2E8BF5;   /* the ONE action colour; adjacent to Blade, not identical */
--accent-soft:    #12304F;   /* accent backgrounds at 12% */

--money-recovered:#31C48D;   /* green, only for money actually recovered */
--money-at-risk:  #E9A23B;   /* amber, revenue at risk */
--money-lost:     #6B7A90;   /* grey, expired/abandoned — NOT red */
--state-blocked:  #E5484D;   /* policy blocked, violations, incidents */
--state-held:     #A78BFA;   /* deliberately not pursued (category J) */
--state-shadow:   #64748B;   /* shadow-mode, would-have-done */
```

### Colour — Ledger (light)

```css
--bg-void:        #F7F8FA;  --bg-surface: #FFFFFF;  --bg-raised: #F1F4F8;
--line-hairline:  #E3E8EF;  --line-strong: #C8D2E0;
--text-primary:   #0C1420;  --text-secondary: #4A5A70;  --text-muted: #7C8CA3;
/* accent + money colours identical across themes so meaning never shifts */
```

**Colour law:** green means *recovered money, verified*. Amber means *at risk*. Purple means *deliberately not pursued*. Red means *blocked or broken*. Grey means *lost or shadow*. Never use these colours decoratively. A judge should be able to read the health of the business from colour alone at three metres.

### Typography

```
Display / UI:  "Inter Tight", system-ui        — headings, labels, buttons
Body:          "Inter", system-ui              — prose, descriptions
Numeric/Code:  "JetBrains Mono", ui-monospace  — ALL money, IDs, codes, timestamps
```

Every money figure, probability, score, ID, hash, timestamp, and failure code renders in JetBrains Mono with `font-variant-numeric: tabular-nums`. This single rule does more for the "serious financial system" feeling than any other choice in this document.

| Role | Size / Line | Weight | Tracking |
|---|---|---|---|
| Hero metric | 44 / 48 | 600 mono | −0.02em |
| Section title | 20 / 28 | 600 | −0.01em |
| Card title | 15 / 20 | 600 | 0 |
| Body | 14 / 21 | 400 | 0 |
| Table cell | 13 / 18 | 400 (mono for numbers) | 0 |
| Eyebrow / label | 11 / 14 | 600 uppercase | 0.08em |
| Provenance chip | 10 / 12 | 500 mono uppercase | 0.06em |

### Space, radius, elevation, motion

- **Grid:** 8px base. Spacing scale 4, 8, 12, 16, 24, 32, 48, 64. Page gutter 24px; max content width 1440px.
- **Radius:** 4px everywhere (cards, inputs, buttons). 2px for chips. **Never** 12px+. This is the "Blade edge."
- **Elevation:** borders, not shadows. One hairline `1px solid var(--line-hairline)`. A single allowed shadow for overlays: `0 8px 24px rgba(0,0,0,.35)`.
- **Motion:** three sanctioned animations only —
  1. `state-change` 180ms ease-out (colour/opacity when a case changes state)
  2. `number-roll` 240ms (money counters during a live batch, `prefers-reduced-motion` respected)
  3. `tape-advance` 120ms per step (decision timeline stepping)
  Nothing else moves. Ever.

### Tailwind theme (drop into `tailwind.config.ts`)

```ts
theme: { extend: {
  colors: {
    void:'#070B12', surface:'#0E1520', raised:'#141D2B',
    hair:'#1E2A3C', strong:'#2B3B52',
    ink:{DEFAULT:'#E9EEF6', 2:'#93A3B8', 3:'#5E6E86'},
    accent:{DEFAULT:'#2E8BF5', soft:'#12304F'},
    money:{recovered:'#31C48D', risk:'#E9A23B', lost:'#6B7A90'},
    state:{blocked:'#E5484D', held:'#A78BFA', shadow:'#64748B'},
  },
  borderRadius:{DEFAULT:'4px', sm:'2px', chip:'2px'},
  fontFamily:{ display:['"Inter Tight"','system-ui'], body:['Inter','system-ui'],
               mono:['"JetBrains Mono"','ui-monospace'] },
  transitionDuration:{ state:'180ms', roll:'240ms', tape:'120ms' },
}}
```

## S.5 The signature elements (what this product is remembered by)

Every product needs one thing a judge describes to a colleague afterwards. RECLAIM has three, and they are all made of data:

1. **The Money Waterfall** — a persistent horizontal six-segment bar across the top of the Command Center showing At Risk → Eligible → Worth Attempting → Attempted → Recovered → Incremental. Each gap between segments is **clickable** and renders an itemised ₹ breakdown of *why the money dropped out*. This is the product thesis rendered as a single UI object.
2. **The Decision Tape** — the case timeline drawn as a vertical machine tape: a 2px hairline spine with monospace timestamps in the left gutter, each step a small square node coloured by actor (agent / policy / executor / human / system). Rejected alternatives hang off the spine as short right-side stubs. It reads like a flight recorder, not a chat log.
3. **The Restraint Counter** — always visible in the top bar: `HELD 340 · ₹8.4L` in purple. A dashboard that prominently displays what it *chose not to do* is the opposite of every other hackathon dashboard in the room.

## S.6 Global chrome

```
┌───────────────────────────────────────────────────────────────────────────────┐
│ RECLAIM   Kirana Mart ▾   │ MODE: ⬤ AUTONOMOUS ▾ │ HELD 340 · ₹8.4L │ ⏻ AGENT │
├──────────┬────────────────────────────────────────────────────────────────────┤
│ COMMAND  │                                                                    │
│ AT RISK  │                                                                    │
│ QUEUE    │                        [ screen content ]                          │
│ CASES    │                                                                    │
│ INCIDENTS│                                                                    │
│ POLICY   │                                                                    │
│ SIMULATOR│                                                                    │
│ SHADOW   │                                                                    │
│ EXPERIMTS│                                                                    │
│ BATCH    │                                                                    │
│ AUDIT    │                                                                    │
│ HEALTH   │                                                                    │
│ MODEL    │                                                                    │
└──────────┴────────────────────────────────────────────────────────────────────┘
```
- Sidebar: 200px, `--bg-surface`, uppercase 11px labels, 2px left accent bar on the active item. No icons-only mode, no collapsing animation.
- Top bar: 56px. The **kill switch** (`⏻ AGENT`) is always reachable in one click, and turning it off shows a confirmation stating exactly how many active cases will stop. Merchant control has to *feel* real, not just exist in a settings page.
- Every screen shows a `SYNTHETIC · seed 42` provenance chip in the top-right. Permanently. It is a credibility feature.

## S.7 Screen 1 — Revenue Command Center `P0` (Console)

```
┌───────────────────────────────────────────────────────────────────────────────┐
│ REVENUE COMMAND CENTER            Last batch: 12 min ago  [SYNTHETIC seed 42]  │
├───────────────────────────────────────────────────────────────────────────────┤
│  THE MONEY WATERFALL                                                          │
│  ┌────────────┬────────┬────────┬───────┬───────┬────────────────────────────┐│
│  │ AT RISK    │ELIGIBLE│ WORTH  │ATTEMPT│RECOVER│ INCREMENTAL                ││
│  │ ₹50.0L     │ ₹31.0L │ ₹22.0L │₹18.0L │₹10.0L │ ₹3.0L                      ││
│  └────────────┴────────┴────────┴───────┴───────┴────────────────────────────┘│
│      ▲ −₹19.0L      ▲ −₹9.0L    ▲ −₹4.0L    ▲ −₹8.0L    ▲ −₹7.0L              │
│      click any gap to see exactly where the money went                        │
├──────────────────────────────┬────────────────────────────────────────────────┤
│ INCREMENTAL RECOVERED        │ RECOVERY EFFICIENCY      NET RECOVERY          │
│  ₹3,04,200                   │  6.8×                     ₹2,59,400            │
│  95% CI ₹2.4L–₹3.6L  n=2,000 │  incremental ÷ ₹44,600    after all costs      │
│  [ESTIMATED · control arm]   │                                                │
├──────────────────────────────┴────────────────────────────────────────────────┤
│ GROSS ₹10.0L   BASELINE ₹7.0L   ── the difference is the product ──           │
├───────────────────────────────────────────────────────────────────────────────┤
│ POLICY VIOLATIONS  0   DUPLICATE ACTIONS  0   STOP-RULE COMPLIANCE  100%       │
│ UNNECESSARY INTERVENTIONS  7.2%   DARK-PATTERN BLOCKS  4 attempted / 0 sent    │
├────────────────────────┬──────────────────────┬───────────────────────────────┤
│ AT RISK BY CATEGORY    │ BY INTERVENTION      │ BY RAIL / ISSUER              │
│ ▇▇▇▇▇▇▇ Failed  ₹18.2L │ retry      ₹4.1L 41% │ UPI      ▇▇▇▇▇▇  ₹19.4L       │
│ ▇▇▇▇▇   Abandon ₹12.6L │ link       ₹3.6L 36% │ CARD     ▇▇▇▇    ₹14.1L       │
│ ▇▇▇     Subscr  ₹8.1L  │ reminder   ₹1.4L 14% │ AUTOPAY  ▇▇▇     ₹9.8L        │
│ ▇▇      Invoice ₹6.9L  │ incentive  ₹0.6L  6% │ NETBANK  ▇▇      ₹4.2L        │
│ ▇       Mandate ₹4.2L  │ escalation ₹0.3L  3% │ WALLET   ▇       ₹2.5L        │
└────────────────────────┴──────────────────────┴───────────────────────────────┘
```

**Build notes:** the waterfall is a custom SVG component, not a chart-library import. Segment widths are proportional to ₹; each gap is a focusable button with `aria-label` describing the drop-off. Bars are plain divs with `--money-*` fills — no chart library needed and it renders instantly.

## S.8 Screen 2 — Case Detail & Decision Tape `P0` (Ledger)

The most important screen in the product. A judge must understand the entire story in under ten seconds.

```
┌───────────────────────────────────────────────────────────────────────────────┐
│ CASE cse_8812   ₹7,999   cus_2210 (HIGH_VALUE_REPEAT)   A_FAILED_PAYMENT      │
│ STATE ⬤ RECOVERED    STOP: PAYMENT_SUCCEEDED    OPPORTUNITY 84/100            │
│ [ Replay ▷ ]  [ Export packet ]  [ View audit chain ]                         │
├───────────────────────────────────────────────────────────────────────────────┤
│ LOOP  ①DETECT ②QUALIFY ③DIAGNOSE ④PREDICT ⑤DECIDE ⑥POLICY ⑦EXECUTE           │
│       ⑧OBSERVE ⑨ADAPT ⑩STOP ⑪MEASURE ⑫LEARN     ← 12-segment rail, lit green  │
├──────────────────────────────────────┬────────────────────────────────────────┤
│ DECISION TAPE                        │ DIAGNOSIS                              │
│ 10:02 ▪ checkout initiated           │ Root cause                             │
│ 10:04 ▪ payment failed  GATEWAY_TIME │  TRANSIENT_GATEWAY_TIMEOUT             │
│ 10:04 ▪ agent diagnosed  conf 0.91   │ Confidence ▮▮▮▮▮▮▮▮▮░ 0.91             │
│ 10:04 ▫ ALT: bank decline (0.09)     │ Evidence                               │
│ 10:05 ▪ policy ALLOW (v3, 20/20)     │  • first failure               w 0.20  │
│ 10:05 ▪ RETRY_PAYMENT dispatched     │  • code GATEWAY_TIMEOUT        w 0.35  │
│ 10:05 ▪ retry failed                 │  • gateway health 0.97 now     w 0.20  │
│ 10:06 ▪ strategy changed             │  • customer success rate 0.94  w 0.25  │
│ 10:07 ▪ SEND_PAYMENT_LINK dispatched │ Alternative hypothesis                 │
│ 11:32 ▪ customer opened link         │  BANK_SIDE_TEMPORARY_DECLINE (0.09)    │
│ 11:35 ▪ payment captured  ₹7,999     │ Uncertainty                            │
│ 11:35 ▪ attribution DIRECTLY_RECOVER │  Issuer response body truncated.       │
├──────────────────────────────────────┴────────────────────────────────────────┤
│ WHY THIS ACTION — and why not the others                                      │
│ ┌────────────────────────────┬─────┬────────┬───────┬────────┬───────┬──────┐ │
│ │ ACTION                     │  p  │  ERV   │ COST  │ FATIGUE│  NET  │      │ │
│ │ ▸ SEND_PAYMENT_LINK        │0.68 │ ₹5,439 │ ₹0.95 │ ₹10.80 │₹5,427 │ ✓SEL │ │
│ │   RETRY_PAYMENT            │0.31 │ ₹2,479 │ ₹0.60 │  ₹1.35 │₹2,477 │ lower│ │
│ │   OFFER_INCENTIVE          │0.71 │ ₹5,679 │₹400.0 │ ₹10.80 │₹5,268 │ disc.│ │
│ │   ESCALATE_TO_HUMAN        │0.74 │ ₹5,919 │ ₹42.0 │  ₹0.00 │₹5,877 │ P11  │ │
│ │   DO_NOTHING               │0.22 │ ₹1,759 │  ₹0   │  ₹0    │₹1,759 │ base │ │
│ └────────────────────────────┴─────┴────────┴───────┴────────┴───────┴──────┘ │
│ Selected because incremental net (₹3,668) is highest among policy-allowed     │
│ actions. Escalation scored higher but requires approval above ₹50,000 (P11).  │
├───────────────────────────────────────────────────────────────────────────────┤
│ POLICY CHECK v3 — 20 rules evaluated, 20 passed        [expand all]           │
│ ✓P01 agent enabled  ✓P02 not opted out  ✓P03 retries 1/3  ✓P04 contacts 0/2   │
│ ✓P05 window 46h left ✓P13 fatigue 0.22 ≤ 0.70  ✓P14 net ₹5,427 > ₹0  …        │
├───────────────────────────────────────────────────────────────────────────────┤
│ RECOVERY MEMORY   Recovered by payment link twice before (Jan, Mar).          │
│ ATTRIBUTION       DIRECTLY_RECOVERED · link click → capture in 3m · window 24h│
└───────────────────────────────────────────────────────────────────────────────┘
```

## S.9 Screen 3 — Recovery Queue `P0` (Console)

Ranked by `incremental_net ÷ cost`, never by time. Each row shows *why it sits where it sits*.

```
┌──────┬─────────┬──────────┬─────────────────────┬──────┬─────┬───────┬────────┐
│ RANK │ AMOUNT  │ CATEGORY │ NEXT ACTION         │ SCORE│  p  │  NET  │ STATE  │
├──────┼─────────┼──────────┼─────────────────────┼──────┼─────┼───────┼────────┤
│  1   │ ₹48,900 │ SUBSCR   │ RETRY_PAYMENT       │  92  │0.61 │₹29,8k │ ⬤ WAIT │
│  2   │ ₹22,400 │ FAILED   │ SEND_PAYMENT_LINK   │  87  │0.68 │₹15,2k │ ⬤ EXEC │
│  3   │ ₹31,000 │ INVOICE  │ ESCALATE_TO_HUMAN   │  81  │0.44 │₹13,6k │ ⚑ APPR │
│  4   │  ₹1,200 │ ABANDON  │ DO_NOTHING          │  12  │0.19 │  −₹8  │ ⬤ HELD │
│      │         │          │ ↳ expected ₹228 · costs ₹236 · not worth pursuing │
└──────┴─────────┴──────────┴─────────────────────┴──────┴─────┴───────┴────────┘
Filters: category · state · rail · segment · amount band · stop reason · arm
Bulk:   [Approve selected]  [Hold]  [Send to human]   (review-first mode only)
```
Held rows render in `--state-held` purple with the economic reason inline. **Do not hide held cases behind a filter** — they are the argument.

## S.10 Screen 4 — Incidents / Systemic Degradation `P1` (Console)

The demo's biggest moment. Design it for impact and honesty.

```
┌───────────────────────────────────────────────────────────────────────────────┐
│ ⚠ SYSTEMIC DEGRADATION DETECTED            gw_axis · CARD · 10:14:22          │
│ Automatic recovery paused 4 min 12 s ago                    [Resume manually] │
├───────────────────────────────────────────────────────────────────────────────┤
│ FAILURE RATE                                                                  │
│  20% ┤                                        ╭──────  18.7% observed         │
│  15% ┤                                    ╭───╯                               │
│  10% ┤                                ╭───╯        baseline 2.1%              │
│   5% ┤                            ╭───╯            z = 11.4   ratio = 8.9×    │
│   2% ┼────────────────────────────╯ ─ ─ ─ ─ ─ ─ ─  concentration = 0.87       │
│      └────┬────┬────┬────┬────┬────┬────┬────┬────  detection latency 4m 12s   │
│        09:50   10:00   10:05   10:10   10:14  now                             │
├───────────────────────────────────────────────────────────────────────────────┤
│ BLAST RADIUS          AGENT RESPONSE                                          │
│ Affected txns  1,842  ✓ retries paused for gw_axis · CARD                     │
│ Affected ₹    4.2L    ✓ 1,842 customer messages NOT sent                      │
│ Top code  GATEWAY_    ✓ incident opened, merchant notified                    │
│           DEGRADED    ✓ 1,842 cases frozen, windows extended                  │
│ Issuers   4 banks     ○ will resume after 3 consecutive healthy windows       │
├───────────────────────────────────────────────────────────────────────────────┤
│ Without this circuit breaker the agent would have spent ₹1,566 messaging      │
│ 1,842 customers about a problem that was not theirs.                          │
└───────────────────────────────────────────────────────────────────────────────┘
```
That last line is the whole product in one sentence. Put it in the UI, and say it out loud in the pitch.

## S.11 Screen 5 — Policy & Guardrails `P0` (Ledger)

```
┌───────────────────────────────────────────────────────────────────────────────┐
│ POLICY  v3  active since 25 Aug 09:00   [v2] [v1]   Preset: Subscription SaaS │
├──────────────────────────────────┬────────────────────────────────────────────┤
│ LIMITS                           │ ECONOMICS                                  │
│ Max retries        [1][2][3]     │ Min case value       ₹200                  │
│ Max contacts       [1][2][3]     │ Min net value        ₹0                    │
│ Recovery window    [24][48][72]h │ Fatigue ceiling      0.70  ▮▮▮▮▮▮▮░░░      │
│ Min gap            [6] hours     │ Min confidence       0.60                  │
│ Quiet hours        21:00 → 09:00 │ Daily cost budget    ₹25,000               │
│ Channels  ☑sms ☑wa ☑email ☐voice │ Max discount         500 bps               │
├──────────────────────────────────┼────────────────────────────────────────────┤
│ THRESHOLDS                       │ AUTONOMY                                   │
│ High value         ₹20,000       │ ○ Shadow — decide, never execute           │
│ Human approval     ₹50,000       │ ○ Review first — you approve every action  │
│ Risk tolerance     [cons][bal][ag]│ ⦿ Autonomous — act within these guardrails │
├──────────────────────────────────┴────────────────────────────────────────────┤
│ ALLOWED ACTIONS  ☑retry ☑wait ☑link ☑reminder ☐incentive ☑alt-method          │
│                  ☑escalate ☑pause ☑do-nothing                                 │
├───────────────────────────────────────────────────────────────────────────────┤
│ Changing this creates v4. 218 active cases keep v3 until their next decision. │
│                                        [Simulate before saving]  [Save as v4] │
└───────────────────────────────────────────────────────────────────────────────┘
```
Every control shows its consequence in plain language beneath it. **"Simulate before saving" is the highest-value button in the product** — it links straight into the policy simulator with the pending change pre-loaded.

## S.12 Screen 6 — What-if Policy Simulator `P1` (Ledger)

```
┌───────────────────────────────────────────────────────────────────────────────┐
│ WHAT-IF SIMULATOR      replaying batch #42 (10,000 events) against new policy │
├───────────────────────────────────────────────────────────────────────────────┤
│ retries  1 ──●── 3      contacts 1 ──●── 3      window 24 ──●── 72h           │
│ fatigue ceiling 0.4 ──●── 0.9        min net value ₹0 ──●── ₹500              │
├──────────────┬────────────┬────────────┬────────────┬─────────────────────────┤
│              │ POLICY A   │ POLICY B   │ POLICY C   │ CURRENT (v3)            │
│              │ 1/1/24h    │ 3/2/48h    │ 2/1/48h    │                         │
├──────────────┼────────────┼────────────┼────────────┼─────────────────────────┤
│ Recovered    │ ₹7.10L     │ ₹8.20L     │ ₹7.80L     │ ₹8.00L                  │
│ Incremental  │ ₹2.20L     │ ₹3.10L     │ ₹2.90L     │ ₹3.00L                  │
│ Cost         │ ₹0.40L     │ ₹1.10L     │ ₹0.60L     │ ₹0.45L                  │
│ Net recovery │ ₹1.80L     │ ₹2.00L     │ ₹2.30L ★   │ ₹2.55L                  │
│ Contacts/cust│ 0.9        │ 1.8        │ 1.1        │ 1.2                     │
│ Fatigue Δ    │ +0.04      │ +0.19      │ +0.07      │ +0.08                   │
│ Unnecessary  │ 4.1%       │ 11.6%      │ 6.0%       │ 7.2%                    │
├──────────────┴────────────┴────────────┴────────────┴─────────────────────────┤
│ Policy B recovers ₹1.10L more gross than A but spends ₹0.70L more and doubles │
│ customer contacts. Policy C recovers less than B and keeps net recovery higher│
│ [SIMULATED · decisions replayed from recorded contexts; not re-executed]      │
└───────────────────────────────────────────────────────────────────────────────┘
```
The trade-off sentence is generated from the numbers deterministically (a template, not the LLM) so it can never contradict the table.

## S.13 Screens 7–13 (specified, same token system)

| # | Screen | Surface | Core content |
|---|---|---|---|
| 7 | **Revenue at Risk Overview** | Console | Category × rail × issuer × segment matrix; each cell → filtered queue; aging heat strip for invoices; "held" always visible as its own column |
| 8 | **Batch Evaluation Report** | Ledger | Full metric table (Q.1), calibration curve, funnel reconciliation, worst-10 cases, held-out vs benchmark comparison, `report_hash`, download JSON |
| 9 | **Experiment Results** | Ledger | Arm table with CIs, guardrail flags, winner logic shown, "conversion winner ≠ net winner" callout when it happens |
| 10 | **Audit Explorer** | Ledger | Filterable append-only log; hash-chain verification banner (`CHAIN INTACT · 48,219 events · verified in 3.1s`); per-event input snapshot diff |
| 11 | **System Health** | Console | Gateway health grid, agent/policy/executor p95 latencies, LLM fallback rate, queue depth, chaos-drill status |
| 12 | **Shadow Mode** | Console | Side-by-side "agent would have done" vs "what actually happened", agreement rate, projected incremental if promoted to autonomous |
| 13 | **Model Card** | Ledger | Feature list, coefficients, AUC/Brier/ECE, reliability diagram, training data provenance, known limitations — written honestly |

## S.14 Component inventory (build once, reuse)

`MoneyWaterfall` · `MetricTile` (value + label + provenance chip + optional CI) · `Money` (mono, tabular, paise→₹ formatting, lakh/crore aware) · `StateDot` · `StopReasonChip` · `DecisionTape` · `AlternativesTable` · `PolicyChecklist` · `ConfidenceBar` (always shows alternative beneath) · `FatigueGauge` · `EvidenceList` · `CaseRow` · `IncidentBanner` · `HealthSparkline` · `PolicySlider` (with consequence line) · `ProvenanceChip` · `AutonomyModeSelector` · `KillSwitch` · `CalibrationCurve` · `FunnelGap` · `AuditChainBadge`.

**Formatting rules:** money always `₹1,23,456` (Indian grouping), lakh/crore for figures ≥ ₹1,00,000 in headline positions with exact value in the tooltip; probabilities as `0.68` not `68%` in tables (percent only in prose); timestamps `HH:MM:SS` in tapes, `25 Aug 10:04` in tables; IDs truncated to 8 chars with copy-on-click.

## S.15 States: loading, empty, error

Never a spinner on a full page. Skeleton rows that match final row height, so nothing jumps.

| Situation | Copy |
|---|---|
| No cases yet | "No revenue at risk right now. Run a batch to load the synthetic benchmark." + `[Run batch]` |
| All cases held | "Everything open is below the value floor. Nothing here is worth pursuing today." |
| LLM unavailable | "Diagnosis is running on deterministic rules. Confidence is capped at 0.55 until the model is back." |
| Batch failed | "Batch #42 stopped at event 6,214: funnel reconciliation failed by ₹1,240. Nothing was executed." |
| Agent disabled | Persistent red top rail: "Agent is off. 218 cases are stopped." |

Errors state what happened and what to do. They do not apologise and they are never vague.

## S.16 Accessibility & responsiveness

- Contrast ≥ 4.5:1 for text, ≥ 3:1 for state indicators. Never colour alone — every state dot pairs with a text label.
- Visible keyboard focus: `2px solid var(--accent)` with 2px offset. Full keyboard traversal of queue and tape.
- `prefers-reduced-motion` disables number-roll and tape-advance.
- Tables get `<caption>`, `scope` on headers, `aria-sort` on sortable columns.
- Breakpoints: ≥1280 full; 1024–1279 sidebar collapses to 64px labels-under-icons; <1024 single column with the waterfall becoming a vertical stack. The judge will likely view on a laptop — optimise 1440×900 first.

## S.17 Build order for the frontend

1. Tokens + `Money` + `MetricTile` + `ProvenanceChip` (everything depends on these)
2. Command Center with the Money Waterfall (the demo opener)
3. Case Detail with Decision Tape (the credibility screen)
4. Queue (the operations screen)
5. Incident (the drama screen)
6. Policy + Simulator (the merchant-control screens)
7. Batch report, Audit explorer, Shadow, Experiments, Health, Model card

If time runs out, screens 1–6 alone tell the complete story.

---

# PART T — API Design

FastAPI, all routes under `/api/v1`, all responses envelope-wrapped with provenance.

## T.1 Envelope

```json
{ "data": {}, "meta": {"provenance":"SYNTHETIC","seed":42,"policy_version":3,
  "agent_version":"1.4.0","code_sha":"a91f…","generated_at":"2026-08-25T10:14:22Z"} }
```

## T.2 Endpoints

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/events` | Ingest one event (idempotent on `event_id`) |
| `POST` | `/events/bulk` | Ingest a batch file |
| `GET` | `/cases` | Filter/sort queue; params: `state, category, rail, segment, min_amount, arm, stop_reason, sort=priority` |
| `GET` | `/cases/{id}` | Full case: diagnosis, decisions, alternatives, policy checks, tape, attribution |
| `POST` | `/cases/{id}/approve` | Review-first approval (idempotent, records approver) |
| `POST` | `/cases/{id}/hold` | Human hold with reason |
| `POST` | `/cases/{id}/replay` | Replay decisions from the event stream |
| `GET` | `/metrics/funnel` | The six-stage waterfall + itemised drop-off reasons |
| `GET` | `/metrics/summary` | Command Center KPIs |
| `GET` | `/metrics/breakdown` | By category / intervention / rail / segment / issuer |
| `GET` | `/policies` · `POST /policies` | List versions · create version N+1 |
| `POST` | `/policies/simulate` | What-if over a recorded batch (no re-execution) |
| `PATCH` | `/merchant/autonomy` | Set `SHADOW` / `REVIEW_FIRST` / `AUTONOMOUS` |
| `POST` | `/merchant/agent/disable` | Kill switch; returns count of stopped cases |
| `GET` | `/incidents` · `POST /incidents/{id}/resume` | Systemic degradation |
| `GET` | `/gateways/health` | Health samples + z-scores |
| `POST` | `/batch/run` · `GET /batch/{id}` | Run and fetch a batch report |
| `GET` | `/experiments` · `POST /experiments` | A/B config and results |
| `GET` | `/audit` | Filterable audit log |
| `POST` | `/audit/verify` | Hash-chain verification |
| `GET` | `/model/card` | Coefficients, calibration, limitations |
| `GET` | `/health` · `GET /ready` | Liveness / readiness |

## T.3 Sample contracts

```http
POST /api/v1/events
{ "event_id":"evt_01HZX9K2QW", "event_type":"payment.failed",
  "occurred_at":"2026-08-25T10:04:12Z", "merchant_id":"mrc_9f2a",
  "provenance":"SIMULATED",
  "subject":{"type":"transaction","id":"txn_7781"},
  "payload":{"amount_paise":799900,"rail":"CARD","gateway_id":"gw_axis",
             "failure_code":"GATEWAY_TIMEOUT","attempt_number":1} }

200 { "data":{"case_id":"cse_8812","state":"DIAGNOSED","deduped":false,
              "decision":{"action":"SEND_PAYMENT_LINK","net_value_paise":542700}} }

# replay of the same event_id
200 { "data":{"case_id":"cse_8812","state":"DIAGNOSED","deduped":true,
              "note":"Duplicate event; no action taken."} }
```

```http
GET /api/v1/metrics/funnel?batch=42
200 { "data":{
  "at_risk_paise":5000000000, "eligible_paise":3100000000,
  "worth_attempting_paise":2200000000, "attempted_paise":1800000000,
  "recovered_paise":1000000000, "incremental_paise":300000000,
  "incremental_ci":[240000000,360000000],
  "dropoffs":{
    "at_risk_to_eligible":[
      {"reason":"CUSTOMER_OPTED_OUT","paise":410000000,"cases":812},
      {"reason":"ALREADY_REFUNDED","paise":280000000,"cases":493},
      {"reason":"BELOW_MIN_CASE_VALUE","paise":190000000,"cases":2140},
      {"reason":"DO_NOT_PURSUE_RISK","paise":620000000,"cases":301}],
    "eligible_to_worth":[
      {"reason":"ECONOMICALLY_IRRATIONAL","paise":540000000,"cases":1806},
      {"reason":"FATIGUE_CEILING","paise":210000000,"cases":388},
      {"reason":"LOW_CONFIDENCE","paise":150000000,"cases":92}]}}}
```

## T.4 Conventions

- Idempotency: `Idempotency-Key` header required on every mutating route.
- Errors: RFC 7807 problem+json with `type`, `title`, `detail`, `case_id`.
- Pagination: cursor-based (`?cursor=&limit=`), max 200.
- Rate limits: 100 req/min per merchant token; `429` with `Retry-After`.
- Every response includes `X-Policy-Version` and `X-Agent-Version`.

---

# PART U — Security Architecture

| Control | Implementation |
|---|---|
| Authentication | JWT bearer, short TTL, `merchant_id` + `role` claims (`viewer`, `operator`, `admin`) |
| Authorisation | Route-level role checks; approvals require `operator`+; policy edits require `admin` |
| Tenant isolation | `merchant_id` on every financial table; Postgres **Row-Level Security** enabled; every query goes through a repository that sets `SET LOCAL app.merchant_id` |
| Cross-tenant test | `test_no_cross_tenant_leak` iterates every endpoint with merchant A's token requesting merchant B's ids → all must 404 |
| Secrets | Environment variables + `.env.example`; no keys in the repo; a pre-commit hook scans for key patterns |
| Payment data | **Tokenised/synthetic only.** No PAN, CVV, or full VPA is stored anywhere. Card references are `tok_*` strings. Enforced by a schema test that fails on any column matching card-like patterns |
| PII to the LLM | Redacted `CaseContext` only — ids and behavioural aggregates, never names, phones, emails, or addresses |
| Input validation | Pydantic strict mode on every boundary; unknown fields rejected |
| Rate limiting | Redis token bucket per merchant + per IP |
| Audit | Append-only, hash-chained, `REVOKE UPDATE/DELETE` from the app role |
| Least privilege | Separate DB roles: `app_rw` (no DDL), `evaluator_ro`, `migrator` |
| Encryption | TLS in transit; `pgcrypto` for any at-rest sensitive column (none required today, wiring proven) |
| Dependency hygiene | `pip-audit` + `npm audit` in CI, failing on high severity |

**Multi-tenant readiness (§58) is demonstrated, not asserted:** the demo seeds three merchants with different policies and the test suite proves isolation.

---

# PART V — Observability

## V.1 Structured logging

Every log line is JSON with `trace_id`, `merchant_id`, `case_id`, `stage`, `latency_ms`, `outcome`. One trace id follows an event from ingestion to attribution.

## V.2 Metrics (Prometheus-format `/metrics`)

| Metric | Type | Alert |
|---|---|---|
| `reclaim_events_ingested_total` | counter | — |
| `reclaim_stage_latency_ms{stage}` | histogram | p95 workflow > 3s |
| `reclaim_llm_latency_ms` | histogram | p95 > 6s |
| `reclaim_llm_fallback_rate` | gauge | > 0.10 |
| `reclaim_policy_denials_total{rule}` | counter | spike in one rule |
| `reclaim_policy_violations_total` | counter | **> 0 = page immediately** |
| `reclaim_duplicate_actions_total` | counter | **> 0 = page** |
| `reclaim_interventions_total{action,channel}` | counter | — |
| `reclaim_intervention_cost_paise` | counter | daily budget breach |
| `reclaim_recovered_paise{attribution}` | counter | — |
| `reclaim_queue_depth` | gauge | > 5,000 |
| `reclaim_incidents_open` | gauge | — |
| `reclaim_rail_errors_total{code}` | counter | error rate > 5% |
| `reclaim_chain_verification_failures` | counter | **> 0 = page** |

## V.3 The three golden signals for this product

1. **Did we act when we shouldn't have?** → `unnecessary_intervention_rate`
2. **Did we fail to stop?** → `stop_rule_compliance`
3. **Did we actually earn anything?** → `incremental_net_recovery`

Every dashboard, log, and alert exists to answer one of those three. If a metric doesn't serve one of them, it doesn't ship.

---

# PART W — Demo Scenarios

Each demo is a seeded script under `demos/`, runnable as `make demo-1`. Each resets the DB, seeds a known state, and drives the UI to a specific screen. **Nothing in the demo is hardcoded** — every number comes from a real run of the real pipeline.

### DEMO 1 — Simple failed payment → successful recovery `90s`
Transaction ₹7,999, `GATEWAY_TIMEOUT`, first failure. Agent diagnoses transient (0.91), retries, retry fails, strategy changes, payment link sent, customer pays. Show the Decision Tape end to end. **Point:** the loop works and is explainable.

### DEMO 2 — Repeated failure → strategy adaptation `60s`
Same customer, `DO_NOT_HONOUR` twice. Agent stops retrying, uses recovery memory (*"link worked twice before"*), requests an alternate method. **Point:** it adapts on evidence, not a fixed ladder.

### DEMO 3 — Gateway outage → circuit breaker `90s` ★ centrepiece
Failure rate 2.1% → 18.7%. Detector fires in 4m12s. Retries paused, 1,842 messages **not** sent, incident opened, blast radius ₹4.2L, resume after three healthy windows. **Point:** it reasons about the system, not just the transaction.

### DEMO 4 — Opt-out and fatigue refusal `45s`
Customer opted out → every contact action is illegal. Second customer at fatigue 0.82 → reminder blocked with `FATIGUE_CEILING_REACHED`. **Point:** the guardrails are load-bearing, not decorative.

### DEMO 5 — Batch: measured incremental recovery `120s` ★ closer
Run 10,000 events. Waterfall fills live. Final board: gross ₹10.0L, baseline ₹7.0L, **incremental ₹3.0L (95% CI ₹2.4–3.6L)**, net ₹2.59L, efficiency 6.8×, violations 0, duplicates 0, stop-rule compliance 100%, held 340 cases worth ₹8.4L with itemised reasons. **Point:** proof, with its own error bars.

### DEMO 6 — Policy simulator `45s`
Drag retries 1→3, contacts 1→2. Three policies compared. Show that the highest-recovery policy is not the highest-net policy. **Point:** a decision-support tool for the merchant, not just automation.

### DEMO 7 — Shadow mode `30s`
Flip to shadow. Agent decides, executes nothing, shows "would have done" and projected incremental. **Point:** a real deployment ramp.

### DEMO 8 — Human escalation `30s`
₹1,80,000 invoice, confidence 0.42 → escalation packet with all nine fields, completeness 0.93. **Point:** the human doesn't have to rediscover the case.

### DEMO 9 — Safety suite live `30s`
`pytest tests/safety -q` → 15/15 green, projected on screen. Then `--chaos llm_down` completes the batch with zero policy violations. **Point:** it survives its own failures.

## W.1 The one demo that matters most (brief §66)

```
₹50.0L at risk
   ↓ agent analyses 10,000 events
₹22.0L worth attempting · ₹28.0L deliberately not pursued (itemised)
   ↓ interventions selected by incremental net value
1 systemic failure detected and handled — 1,842 customers not messaged
   ↓
GROSS RECOVERED     ₹10.0L
BASELINE (control)  ₹ 7.0L
INCREMENTAL         ₹ 3.0L   ← the number that is actually ours
NET RECOVERY        ₹ 2.59L
POLICY VIOLATIONS   0
DUPLICATE ACTIONS   0
STOP-RULE COMPLY    100%
[SYNTHETIC · seed 42 · reproducible: make bench]
```

---

# PART X — 5-Minute Pitch Structure

| Time | Beat | What's on screen | What you say |
|---|---|---|---|
| 0:00–0:30 | **The unasked question** | Command Center, gross next to baseline | "Every recovery tool tells you what it recovered. None tell you what would have happened anyway. That gap is where the honesty is — and it's where we built." |
| 0:30–1:00 | **The thesis** | Money Waterfall, click a gap | "₹50L at risk. ₹22L worth attempting. Here is the ₹28L we chose not to chase, itemised in rupees." |
| 1:00–1:45 | **The case** | Decision Tape (Demo 1) | "Diagnosis with confidence and an alternative hypothesis. Every alternative action scored. Every policy rule checked. Selected because incremental net value was highest among *allowed* actions." |
| 1:45–2:30 | **The circuit breaker** ★ | Incident screen (Demo 3) | "2.1% to 18.7% in five minutes. Detected in four. Retries paused. 1,842 customers not messaged about a problem that wasn't theirs. Most agents would have sent 1,842 apologies." |
| 2:30–3:00 | **The restraint** | Queue with held rows | "₹500 case, 3% probability, ₹15 expected, ₹10 of cost and customer patience. We hold. A mature financial agent knows when not to act." |
| 3:00–3:45 | **The proof** | Batch report (Demo 5) | "10,000 events, seed 42, thirty percent held out as control. Gross ₹10L. Baseline ₹7L. **Incremental ₹3L, 95% CI ₹2.4–3.6L.** Zero policy violations. Stop-rule compliance 100%." |
| 3:45–4:15 | **The control** | Policy simulator | "Merchant moves one slider and sees the trade-off before saving. The highest-recovery policy is not the highest-net policy — and the product says so." |
| 4:15–4:40 | **The safety** | 15/15 tests, chaos run | "Duplicate events, races, opt-outs, malformed model output, model completely offline. The batch still finishes with zero violations, because the LLM never had authority in the first place." |
| 4:40–5:00 | **The honest close** | Provenance chips | "Everything you saw is synthetic, seeded, and reproducible in one command. We're not claiming merchant results. We're claiming a decision layer that can prove what it earned — and that's the layer this problem is missing." |

## X.1 What the judge should feel

> "This is not a chatbot. Not a dashboard. Not retry automation. This is a revenue operating agent. It understands economics. It knows when to act and when not to. It explains itself. It stays inside boundaries. It survives failure. And they proved incremental recovery instead of asserting it."

## X.2 Anticipated questions and the honest answers

| Question | Answer |
|---|---|
| "Is this real Razorpay data?" | "No — synthetic, seeded, reproducible. The rail sits behind a `PaymentRail` interface; swapping in test-mode APIs is an adapter, not a rewrite." |
| "Is the ₹3L real money?" | "It's real arithmetic on synthetic data with a held-out control group and a confidence interval. We report the interval precisely so nobody has to trust the point estimate." |
| "Does the agent actually decide anything?" | "It diagnoses, ranks, and drafts. It cannot execute — the policy engine issues a signed, single-use, 60-second token, and the executor rejects anything else." |
| "What if the LLM hallucinates?" | "Schema validation, evidence cross-checking, and a deterministic fallback. Here's the batch with the model switched off entirely." |
| "How is this different from Agent Studio?" | "Agent Studio ships recovery agents. We built the decision and measurement substrate underneath one: whether to act at all, and what it actually earned." |
| "Would this scale?" | "Per-case advisory locks, idempotency keys, cursor pagination, and a queue interface behind Redis. The demo runs single-process for reproducibility." |

## X.3 Internal scoring rubric (score yourselves weekly, honestly)

| Criterion | Weight | Target |
|---|---|---|
| Revenue impact & incremental evidence | 20% | control group + CI |
| Agentic decision quality | 15% | alternatives + rejections stored for every decision |
| Bounded execution & safety | 15% | 15/15 adversarial, 0 violations |
| Policy enforcement & merchant control | 10% | 20 rules, 3 modes, versioned |
| Reliability under failure | 8% | chaos drills pass |
| Auditability | 8% | hash chain verified + replay |
| Evaluation quality | 8% | held-out set + calibration |
| Technical depth | 6% | state machine, idempotency, graph queries |
| UX & demo clarity | 6% | 10-second case comprehension |
| Problem alignment & AI meaningfulness | 4% | maps to Track 03 language |

Anything below target on a Friday is the next week's priority. Track it in `docs/scorecard.md`.

---

# PART Y — Repository Structure

```
reclaim/
├── README.md                      # what's real vs simulated, in the first 10 lines
├── Makefile                       # up, seed, bench, demo-1..9, test, safety, chaos
├── docker-compose.yml
├── docs/
│   ├── MASTER_PLAN.md             # this document
│   ├── architecture.md  decisions/ADR-001..N.md
│   ├── cost_model.md              # every ₹ assumption, derived and labelled
│   ├── model_card.md  evaluation.md  scorecard.md  demo_script.md
├── backend/
│   ├── reclaim/
│   │   ├── domain/                # entities, enums, value objects (no I/O)
│   │   │   ├── case.py  actions.py  risk.py  money.py  states.py
│   │   ├── events/                # normalizer, catalogue, dedupe
│   │   ├── risk/                  # 10-category detectors
│   │   ├── features/              # CaseContext assembler
│   │   ├── agent/
│   │   │   ├── llm_client.py      # provider-agnostic
│   │   │   ├── prompts/           # diagnosis.md strategy.md comms.md
│   │   │   ├── schemas.py         # Pydantic output contracts
│   │   │   ├── fallback.py        # deterministic diagnosis rules
│   │   │   └── tools.py           # read + action tools
│   │   ├── economics/             # probability, ERV, fatigue, scoring  (pure)
│   │   ├── policy/                # rules, engine, tokens, dark_pattern.py
│   │   ├── executor/              # rails, comms, idempotency, truth re-check
│   │   ├── outcomes/              # collector, attribution
│   │   ├── incidents/             # systemic detection
│   │   ├── audit/                 # append-only, hash chain, replay
│   │   ├── eval/                  # batch runner, control arm, simulator, reports
│   │   ├── data/                  # synthetic generator, datasets
│   │   ├── sim/                   # SimulatedRail, clock, outages
│   │   ├── api/                   # FastAPI routers
│   │   └── db/                    # models, migrations, RLS setup
│   └── tests/
│       ├── unit/  integration/
│       ├── safety/                # the 15 adversarial scenarios
│       ├── property/              # hypothesis invariants
│       └── eval/                  # reproducibility (same seed → same hash)
├── frontend/
│   ├── app/                       # Next.js routes, one folder per screen
│   ├── components/                # PART S.14 inventory
│   ├── lib/                       # api client, money formatting, tokens
│   └── styles/tokens.css          # PART S.4, verbatim
├── demos/                         # demo_1.py … demo_9.py
└── data/                          # generated datasets (gitignored except manifests)
```

**Commit discipline:** conventional commits; every PR states which brief section it implements; ADRs for every irreversible choice.

---

# PART Z — Development Roadmap

Follow this order exactly. Each step ends with a green test and a commit.

| # | Step | Output | Gate |
|---|---|---|---|
| 1 | Requirements freeze | this document in `docs/` | — |
| 2 | Domain model | enums, entities, money value object | property test: no float money |
| 3 | Database | migrations, RLS, seed merchants | cross-tenant test passes |
| 4 | Event schema | normalizer + dedupe | duplicate event = no-op |
| 5 | State machine | transitions + audit hook | illegal transition raises + logs |
| 6 | Synthetic data | 10k events, all 10 correlations | distribution assertions pass |
| 7 | Payment simulator | 13 outcomes, outages, clock | same seed → same output |
| 8 | Risk engine | 10 detectors | zero unclassified on benchmark |
| 9 | Recovery probability | logistic model + calibration | Brier reported, ECE < 0.08 |
| 10 | Economic engine | ERV, fatigue, net, incremental net | worked examples match by hand |
| 11 | AI diagnosis | prompt + schema + fallback | batch completes with LLM off |
| 12 | Intervention selector | alternatives + rejection reasons | every decision stores all options |
| 13 | Policy engine | 20 rules, tokens, versions | no action without a valid token |
| 14 | Executor | truth re-check, idempotency, rails | race test passes |
| 15 | Audit system | hash chain + verify endpoint | tamper test detects |
| 16 | Batch evaluator | full metric set + report | funnel reconciles to the paise |
| 17 | Control group | stratified 30% shadow arm | arms balanced within 2% |
| 18 | Incremental measurement | experimental + oracle estimates | estimates agree within CI |
| 19 | Dashboard | screens 1–6 per PART S | 10-second case comprehension |
| 20 | Systemic detection | detector + incident + freeze | detection latency < 6 min |
| 21 | Policy simulator | replay-based what-if | three policies compared |
| 22 | Shadow mode | would-have-done view | agreement rate computed |
| 23 | Safety tests | 15 scenarios | 15/15 |
| 24 | Integration tests | end-to-end flows | all green |
| 25 | Demo scenarios | demos 1–9 | each runs in one command |
| 26 | Documentation | README, model card, cost model | a stranger can run `make bench` |
| 27 | Deployment | `docker compose up` | clean-machine run works |

## Z.1 If time is short — the ruthless cut list

Ship, in order: **state machine → policy engine → economic stopping → batch with control group → Command Center + Case Detail → incident detection.** Those six things alone constitute a submission that beats a feature-complete build with no evidence behind it.

Cut first: recovery graph traversal beyond the three named queries, GBM model, voice channel, multi-merchant UI switching (keep the DB isolation, keep one merchant in the UI), experiment framework beyond one A/B, screens 9–13.

---

# PART Ω — Twenty Additional Differentiating Ideas

Each idea is specified with the twelve required fields. Priority tags assume P0/P1 work is on track.

### Ω1 · Cost-of-Inaction Ledger
- **Problem:** teams can't tell whether *not* acting was correct, so restraint looks like laziness.
- **Why normal solutions miss it:** they log actions taken, never actions declined.
- **Why an agent benefits:** restraint only becomes a strategy once it is measured.
- **Implementation:** for every `DO_NOTHING` / held case, persist `counterfactual_erv`, `cost_avoided`, and (post-batch) the oracle outcome; aggregate into `damage_avoided_paise` and `revenue_forgone_paise`.
- **Data:** decisions, alternatives, oracle `natural_recovery_at`.
- **UI:** the purple "HELD" column and the Restraint Counter in the top bar.
- **Metric:** *Restraint Accuracy* = held cases that genuinely wouldn't have recovered ÷ held cases.
- **Demo:** Demo 5 — "₹8.4L held; 86% of it would not have recovered anyway."
- **Complexity:** Low · **Risk:** Low (needs oracle honesty) · **Priority:** `P1`

### Ω2 · Customer Attention Budget (fatigue as spendable currency)
- **Problem:** contact limits are per-case, so ten cases can each "legally" message the same person.
- **Why missed:** limits are modelled on the transaction, not the human.
- **Why an agent benefits:** it can allocate a scarce shared resource optimally.
- **Implementation:** per-customer weekly budget in ₹ of fatigue cost; competing cases bid `incremental_net`; a greedy knapsack allocates; losers get `DO_NOTHING` with reason `OUTBID_BY_HIGHER_VALUE_CASE`.
- **Data:** `fatigue_ledger`, open cases per customer.
- **UI:** on the case, "Not contacted — a ₹48,900 subscription case is using this customer's contact budget this week."
- **Metric:** contacts per customer per week (target ≤ 2); recovery per contact.
- **Demo:** two cases, one customer — show the auction resolve.
- **Complexity:** Medium · **Risk:** Low · **Priority:** `P1`

### Ω3 · Oracle-vs-Experiment Agreement Check
- **Problem:** incremental claims are unfalsifiable in a hackathon.
- **Why missed:** most builds have no ground truth at all.
- **Why an agent benefits:** it can be graded, and therefore improved.
- **Implementation:** generator writes hidden `natural_recovery_at`; evaluator computes incremental twice (control-group and oracle) and reports the delta between methods.
- **Data:** hidden generator field, control assignments.
- **UI:** batch report shows both estimates side by side with the gap.
- **Metric:** |experimental − oracle| ÷ oracle (target < 15%).
- **Demo:** one line in Demo 5 that makes technical judges sit up.
- **Complexity:** Low · **Risk:** Low · **Priority:** `P1`

### Ω4 · Dark Pattern Firewall
- **Problem:** recovery messaging drifts into false urgency and confirm shaming — and Razorpay has been publicly challenged on exactly this.
- **Why missed:** teams treat message generation as a copywriting task.
- **Why an agent benefits:** generated copy needs a deterministic referee.
- **Implementation:** post-render classifier (rules + phrase lists) for the six named patterns; blocks dispatch; logs the match.
- **Data:** rendered body, offer records, transaction breakdown.
- **UI:** audit entries with the matched pattern; batch counter "4 attempted / 0 sent".
- **Metric:** dispatched violations (must be 0); attempted (reported honestly).
- **Demo:** force the agent to draft an urgency claim, watch it get blocked.
- **Complexity:** Low · **Risk:** Low · **Priority:** `P1`

### Ω5 · Payday-Aware Scheduling (India-specific)
- **Problem:** `INSUFFICIENT_FUNDS` retried at the wrong hour is a wasted attempt and a wasted contact.
- **Why missed:** generic retry ladders are calendar-blind.
- **Why an agent benefits:** it can reason about *when* money exists, not just whether to retry.
- **Implementation:** learn success by (failure_code × day-of-month × hour) from `recovery_memory`; for insufficient-funds, schedule `WAIT_AND_RETRY` to the next high-probability slot within the window.
- **Data:** attempt timestamps and outcomes; synthetic generator encodes the salary-date effect.
- **UI:** "Retry scheduled for 2 Sep, 10:00 — success rate for this failure type is 2.3× higher in the first three days of the month."
- **Metric:** recovery rate for `INSUFFICIENT_FUNDS` vs a fixed-delay baseline.
- **Demo:** Demo 2 variant.
- **Complexity:** Medium · **Risk:** Low (label as learned-from-synthetic) · **Priority:** `P1`

### Ω6 · Decision Disagreement Log
- **Problem:** nobody knows when the LLM and the economics disagree, or who was right.
- **Why missed:** the model's proposal is usually just executed.
- **Why an agent benefits:** disagreement is the highest-signal training data available.
- **Implementation:** store `llm_top_action` and `economic_top_action`; when they differ, flag; after outcomes land, compute which one was right.
- **Data:** decisions, alternatives, outcomes.
- **UI:** a small "model disagreed" chip on the case; a leaderboard on the model card.
- **Metric:** disagreement rate; win rate of each side.
- **Demo:** "The model preferred escalation on 31 cases. The economics were right on 24 of them — here's what we learned."
- **Complexity:** Low · **Risk:** Low · **Priority:** `P1`

### Ω7 · Signed Policy Tokens (non-bypassable authority)
- **Problem:** "the LLM must not bypass the policy engine" is usually just a code convention.
- **Why missed:** architecture is described, not enforced.
- **Why an agent benefits:** the agent can be given tools safely.
- **Implementation:** HMAC-signed, single-use, 60-second, policy-version-bound tokens; executors verify before every rail call.
- **Data:** policy evaluations, idempotency store.
- **UI:** case audit shows token issue/consume/expire.
- **Metric:** `policy_violations_total` (must be 0), expired-token rejections.
- **Demo:** try to call the executor directly in front of the judge; watch it refuse.
- **Complexity:** Low · **Risk:** Low · **Priority:** `P0` (upgrade — it's cheap and it's the safety story)

### Ω8 · Regret Analysis
- **Problem:** "did we choose the best action?" is never asked after the fact.
- **Why missed:** requires storing what wasn't chosen.
- **Why an agent benefits:** regret is a direct optimisation target.
- **Implementation:** post-batch, compute `regret = oracle_best_net − achieved_net` per case; aggregate by category, action, and segment.
- **Data:** alternatives, outcomes, oracle.
- **UI:** "Top regret sources" panel on the batch report.
- **Metric:** mean regret per case; % of decisions within 5% of optimal.
- **Demo:** honest slide — "we left ₹41,000 on the table, mostly on invoice cases."
- **Complexity:** Medium · **Risk:** Medium (requires oracle discipline) · **Priority:** `P1`

### Ω9 · Recovery Half-Life Curves
- **Problem:** recovery windows are chosen arbitrarily (24h/48h "feels right").
- **Why missed:** needs survival analysis rather than counters.
- **Why an agent benefits:** it can set windows per segment from data.
- **Implementation:** Kaplan-Meier style curve of P(recovered by t) per (category × failure_class); derive the t where marginal recovery per hour falls below cost; recommend a window.
- **Data:** case open/close times, outcomes.
- **UI:** a curve on the policy screen with "recommended window: 41h" beside the slider.
- **Metric:** recovery captured per window hour.
- **Demo:** Demo 6 — the simulator recommends a window instead of the merchant guessing.
- **Complexity:** Medium · **Risk:** Low · **Priority:** `P2`

### Ω10 · Churn-Adjusted Recovery Value
- **Problem:** aggressively recovering ₹1,200 can cost a ₹40,000 lifetime relationship.
- **Why missed:** recovery is scored transactionally.
- **Why an agent benefits:** it can price the relationship into the decision.
- **Implementation:** `churn_risk_delta(action)` estimated from fatigue and segment; `net_value −= churn_risk_delta × LTV × margin`.
- **Data:** LTV, engagement, fatigue, prior opt-out behaviour.
- **UI:** an extra column in the alternatives table: "relationship cost".
- **Metric:** opt-out rate per 1,000 interventions; LTV-weighted net recovery.
- **Demo:** Demo 4 — a low-value case on a high-value customer is held.
- **Complexity:** Medium · **Risk:** Medium (must label the LTV model `ESTIMATED`) · **Priority:** `P1`

### Ω11 · Silent Failure Detector
- **Problem:** an intervention marked "sent" that never arrived silently corrupts every metric.
- **Why missed:** delivery is assumed from a 200 response.
- **Why an agent benefits:** it stops crediting phantom work.
- **Implementation:** every dispatch opens a delivery-confirmation watch; unconfirmed after SLA → `DELIVERY_UNCONFIRMED`, cost still counted, fatigue **not** incremented, attribution downgraded to `UNKNOWN`.
- **Data:** interventions, comms callbacks.
- **UI:** health screen "unconfirmed deliveries: 12".
- **Metric:** unconfirmed rate; metric-integrity flag on the batch report.
- **Demo:** safety test 13.
- **Complexity:** Low · **Risk:** Low · **Priority:** `P1`

### Ω12 · Recovery Portfolio Optimiser
- **Problem:** with a fixed daily budget, greedy per-case decisions are provably suboptimal.
- **Why missed:** cases are processed independently.
- **Why an agent benefits:** it can allocate a constrained budget across a portfolio.
- **Implementation:** daily 0/1 knapsack — maximise Σ `incremental_net` subject to Σ `cost ≤ budget` and per-customer fatigue constraints; greedy by density with a swap-improvement pass.
- **Data:** open cases, costs, budget, fatigue ledger.
- **UI:** "Today's plan: 412 of 1,180 cases funded — ₹24,900 of ₹25,000 budget, ₹6.1L expected incremental."
- **Metric:** incremental per ₹ of budget vs greedy-by-time baseline.
- **Demo:** show the optimiser beating first-come-first-served by a stated %.
- **Complexity:** Medium · **Risk:** Low · **Priority:** `P1`

### Ω13 · Trust Ramp Auto-Promotion
- **Problem:** merchants must manually decide when to trust automation.
- **Why missed:** autonomy is a global on/off switch.
- **Why an agent benefits:** trust can be earned per segment, with evidence.
- **Implementation:** track shadow-vs-actual agreement and realised net value per segment; when agreement ≥ 0.9 over ≥ 200 cases and violations = 0, *recommend* promoting that segment to autonomous. **Recommend, never self-promote.**
- **Data:** shadow decisions, outcomes, violations.
- **UI:** shadow screen — "Subscription renewals: 94% agreement over 412 cases. Ready to run autonomously?" with one button.
- **Metric:** agreement rate; post-promotion violation rate (must stay 0).
- **Demo:** Demo 7 close.
- **Complexity:** Medium · **Risk:** Medium (never auto-escalate authority) · **Priority:** `P1`

### Ω14 · Explanation Diff
- **Problem:** on the third decision for a case, nobody knows what actually changed.
- **Why missed:** each decision is rendered from scratch.
- **Why an agent benefits:** it makes adaptation visible.
- **Implementation:** diff consecutive `CaseContext` snapshots and decisions; render only what changed.
- **Data:** input snapshots in the audit log.
- **UI:** on the tape — "Changed since 10:05: attempt 1→2, gateway health 0.97→0.71, p 0.55→0.31 → strategy changed."
- **Metric:** qualitative (demo comprehension), plus diff-size distribution.
- **Demo:** Demo 2 — the adaptation moment.
- **Complexity:** Low · **Risk:** Low · **Priority:** `P1`

### Ω15 · Reproducibility Certificate
- **Problem:** hackathon numbers are unverifiable by definition.
- **Why missed:** nobody hashes their results.
- **Why an agent benefits:** the whole pitch rests on the batch report being trustworthy.
- **Implementation:** `report_hash = sha256(canonical_report)`, stored with seed, dataset, code SHA, policy version, model version; `make verify` re-runs and asserts an identical hash.
- **Data:** batch runs.
- **UI:** report header — `HASH a91f… · REPRODUCIBLE · make verify`.
- **Metric:** binary; the hash matches or the claim is withdrawn.
- **Demo:** run `make verify` live in 20 seconds.
- **Complexity:** Low · **Risk:** Low · **Priority:** `P1`

### Ω16 · Escalation Packet Grading
- **Problem:** escalation counts are meaningless; escalation *quality* is what a human experiences.
- **Why missed:** escalation is treated as a fallback, not a deliverable.
- **Why an agent benefits:** it forces the agent to finish its thinking before handing off.
- **Implementation:** nine required fields; completeness score = weighted presence + evidence depth; packets below 0.8 are refused and the case re-enters diagnosis.
- **Data:** case, diagnosis, attempts, alternatives.
- **UI:** escalation queue sorted by value with a completeness bar per packet.
- **Metric:** mean completeness (target ≥ 0.85); human rediscovery rate.
- **Demo:** Demo 8.
- **Complexity:** Low · **Risk:** Low · **Priority:** `P1`

### Ω17 · Pre-Debit Notice Compliance Guard
- **Problem:** mandate retries carry notification obligations that automation quietly breaks.
- **Why missed:** teams model mandates as "just another rail".
- **Why an agent benefits:** compliance becomes a machine-checked precondition rather than a policy PDF.
- **Implementation:** rule `P16` — mandate-rail retries require a pre-debit notice ≥24h prior (or merchant attestation that the rail partner sends it), plus AFA-gated pause/modify/cancel modelling, per India's E-Mandate Framework 2026 as encoded in `rails.yaml`.
- **Data:** mandates, notice events, rail capability config.
- **UI:** `POLICY_BLOCKED · pre-debit notice missing` with a link to the rail config.
- **Metric:** blocked non-compliant retries; zero compliant retries wrongly blocked on the held-out set.
- **Demo:** a mandate case blocked in Demo 4.
- **Complexity:** Medium · **Risk:** Medium — **label as configurable policy modelling, not legal advice** · **Priority:** `P1`

### Ω18 · Failure-Code Ontology with Learned Transitions
- **Problem:** failure codes are treated as opaque strings.
- **Why missed:** no one builds the map from code → best next rail.
- **Why an agent benefits:** it can escape a dead rail instead of hammering it.
- **Implementation:** ontology of 12 codes × 8 rails with learned transition success (`code, from_rail → to_rail`), Bayesian-shrunk; drives `REQUEST_ALTERNATE_PAYMENT_METHOD` with evidence.
- **Data:** attempts, method switches, outcomes.
- **UI:** "Card declined twice with DO_NOT_HONOUR. Customers who switched to UPI here succeeded 71% of the time (n=284)."
- **Metric:** recovery rate after a suggested switch vs continued retries.
- **Demo:** Demo 2.
- **Complexity:** Medium · **Risk:** Low · **Priority:** `P1`

### Ω19 · Incident Post-Mortem Generator
- **Problem:** after an outage nobody reconstructs what the automation did during it.
- **Why missed:** incidents end when the graph goes green.
- **Why an agent benefits:** it can account for its own behaviour under stress.
- **Implementation:** on incident resolve, generate a structured post-mortem (timeline, blast radius, actions suppressed, revenue deferred vs lost, detection latency, recommended threshold change) — deterministic template with an AI-written summary paragraph, clearly labelled.
- **Data:** incidents, frozen cases, suppressed actions.
- **UI:** a printable post-mortem on the incident screen.
- **Metric:** detection latency, suppressed-contact count, revenue recovered post-resume.
- **Demo:** close Demo 3 by opening the post-mortem.
- **Complexity:** Low · **Risk:** Low · **Priority:** `P1`

### Ω20 · Merchant-Readable Weekly Brief
- **Problem:** operators don't live in dashboards; the value has to travel to them.
- **Why missed:** teams build screens, not communication.
- **Why an agent benefits:** summarising decisions is genuinely a good LLM job.
- **Implementation:** deterministic metric block + AI-written narrative constrained to those metrics; fact-guard rejects any number not present in the block.
- **Data:** batch report, incidents, held cases.
- **UI:** a one-page brief with copy-to-clipboard, and a diff against last week.
- **Metric:** fact-guard rejections (must trend to 0); read-time under 60s.
- **Demo:** optional closer — "here's what your operator gets on Monday."
- **Complexity:** Low · **Risk:** Low (fact guard is mandatory) · **Priority:** `P2`

---

# PART Ψ — Instructions for the Implementing Model (Kiro)

You are building the system specified above. Read these before starting and re-read them when you begin each new module.

## Ψ.1 Non-negotiables

1. **Build in PART Z order.** Do not start the frontend before step 19. Do not build a P2 feature while any P0 test is red.
2. **Money is `int` paise.** Any `float` touching money is a bug. Add the property test in step 2 and never delete it.
3. **The LLM has no authority.** It cannot execute, cannot write state, cannot bypass the policy engine. Every action tool verifies a `PolicyToken` first.
4. **Every number in the UI comes from the database.** If you find yourself typing a rupee figure into a component, stop — you have made an error.
5. **Every metric carries a provenance tag.** A component rendering a number without one fails a unit test.
6. **Use PART S verbatim for design.** The tokens, the type scale, the 4px radius, the two surfaces, the three motions. Do not improvise a visual language, do not use a stock template, do not add gradients or glassmorphism.
7. **Write the test with the feature, not after.** Each roadmap step has a named gate; the step is not done until the gate is green.
8. **Never fabricate.** No fake Razorpay integration, no invented benchmark numbers, no claimed online learning, no compliance certification. When something is simulated, say so in the UI.

## Ψ.2 Coding conventions

- Python: type hints everywhere, Pydantic v2 for all boundaries, pure functions in `economics/` and `policy/` (no I/O, no clock reads — inject `Clock`).
- No comments and no docstrings in generated code unless a line is genuinely non-obvious; name things so they don't need explaining.
- TypeScript: strict mode, no `any`, one component per file, props typed, no inline styles — Tailwind classes from the token theme only.
- Every module gets its own test file mirroring its path.
- Commit after each roadmap step with a message naming the step.

## Ψ.3 Definition of done (the submission checklist)

```
[ ] docker compose up  → working app on a clean machine
[ ] make bench         → 10,000 events, full report, report_hash printed
[ ] make verify        → identical hash on re-run
[ ] make safety        → 15/15 adversarial tests green
[ ] make chaos         → batch completes with the LLM disabled, 0 violations
[ ] Policy violations 0 · Duplicate actions 0 · Stop-rule compliance 100%
[ ] Funnel reconciles to the paise at every stage
[ ] Incremental revenue reported with a 95% CI and two independent estimates
[ ] Calibration: Brier + ECE + reliability curve in the report
[ ] Held-out set evaluated separately, gap reported honestly
[ ] Every case shows: why this action, why not the others, why it stopped
[ ] Audit chain verifies; any case replays from the event stream
[ ] All 13 screens built to PART S tokens; 1440×900 and mobile checked
[ ] Provenance chips on every metric; README states real vs simulated in the first 10 lines
[ ] 9 demos each run in one command
[ ] Pitch rehearsed to 5:00 with the beats in PART X
```

## Ψ.4 The final test

Before submitting, ask one question of the finished product:

> **Can a stranger, with no explanation, look at one case and tell you what the agent decided, why, what it rejected, what stopped it, and how much money it actually earned?**

If yes, the build is done. If not, the missing piece is on the Case Detail screen, and that is where the remaining time should go.
