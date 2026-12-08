# Architecture — Agentic Service Operations Intelligence Platform

> **Purpose of this document:** This is the standing context file for the Claude Project supporting this capstone. It defines the project, the architecture, the constraints, the decisions already locked, and the decisions still open. Read this first in any new conversation.

---

## 1. Project Identity

- **Working title:** Agentic Service Operations Intelligence Platform

- **Repo name:** `agentic-service-ops`

- **Type:** Northwestern University capstone — final project of a B.S. in Information Systems (Data Science & AI concentration)

- **Timeline:** six two-week sprints, 2026-09-14 to 2026-12-05; the final product is due 2026-12-05, the end of Module 10 (§10)

- **Target quality bar:** Enterprise/production-grade system, despite operating on synthetic data

### Owner context

Eric Serrano — Enterprise Director of Program Strategy & Operations, managing a large enterprise portfolio for a Fortune 50 aerospace client. Pivoting toward AI/ML Solutions Architecture and adjacent bridge roles (Solutions Engineer, Technical CSM). Positions himself as a bridge between complex technical systems and executive strategy, not as a pure ML engineer.

**Why this matters for the build:** This project has two audiences. The capstone rubric is one. Hiring managers for Solutions Architect roles are the other. Design decisions should serve both — which generally means favoring *defensible architectural reasoning* over raw feature count.

### Dual objectives

1. **Academic:** Satisfy the capstone rubric, including several non-engineering deliverables.
2. **Professional:** Produce a portfolio artifact that demonstrates current-practice agentic architecture — multi-agent orchestration, protocol fluency, and security-by-design — at a level that survives technical interview scrutiny.

### Project parameters (locked, course-selected)

| Parameter | Choice | Implication |
|---|---|---|
| Team structure | **Solo** | No peer review — CI, tests, and AI-assisted review must substitute. Single point of failure is a named project risk. |
| Methodology | **Agile** | Six two-week sprints, each ending in a demoable increment. Sprint artifacts are graded deliverables, not overhead. |
| Language | **Python** | Confirms the stack below; also rules out Microsoft Agent Framework as a serious option (.NET/Azure-aligned). |
| Cloud | **GCP** | Existing account, existing credits, prior Cloud Run experience. See §6 for the Azure question. |
| Budget | **~$100 target, hard ceiling low three figures** | Drives the cost architecture in §9. Non-trivial constraint — treat it as a design input. |
| Dev tooling | **Claude Pro** (development assistance) | Distinct from runtime model spend — see §9. |

**Solo + Agile is a real combination, not a formality.** Solo Agile that skips ceremony becomes undisciplined solo work with sprint labels on it. The sprint review and retrospective are where the rubric value lives: a documented "here's what I planned, here's what shipped, here's what I got wrong and adjusted" is precisely what distinguishes a graded Agile project from a Waterfall plan wearing a costume.

---

## 2. Domain & Problem Statement

A simulated enterprise service operations environment: an organization fulfilling service/product requests for customers, tracking billing on completed work, and capturing quality incidents and customer feedback.

**The problem the system solves:** Operations leaders need answers from this data — quality reporting, sentiment on customer feedback, and forward volume forecasts — without writing SQL or waiting on an analyst. The system accepts natural-language intent and routes it to specialist agents that produce verified answers.

**Why this domain:** It mirrors real enterprise service operations data models, and reflects genuine subject-matter expertise on the owner's part. This is a deliberate differentiator from generic agent demos.

---

## 3. Architecture

### Protocol stack (locked)

Three layers, following current industry practice as of late 2026:

| Layer | Protocol | Role |
|---|---|---|
| Agent coordination | **A2A** (Agent-to-Agent, v1.0) | Orchestrator delegates tasks to peer agents via Agent Cards and task lifecycle messages |
| Tool access | **MCP** (Model Context Protocol, 2026-07-28 spec) | Each agent calls its own narrowly scoped tools |
| Transport | Streamable HTTP | Backbone for both |

**Rationale for using both rather than MCP alone:** MCP is a client-tool model — call, wait, single response, caller must know the schema. A2A is peer-to-peer between autonomous agents — capability-level contracts via Agent Cards, task lifecycle (submitted / working / input-required / completed), tolerant of long-running or clarification-seeking sub-agents, and indifferent to the sub-agent's internal framework. Collapsing sub-agents into MCP "tools" would flatten them into stateless functions and tangle the tool-permission model together with the agent-trust model.

**What this system actually uses:** the minimal A2A subset (ADR-047) — Agent Card discovery and blocking `SendMessage`. It uses no streaming, push notifications or `input-required`, because single-shot requests (ADR-031) and the 120 s ceiling (ADR-034) never exercise them. The lifecycle features above are why A2A suits agent-to-agent work in general. The benefits this system relies on are the capability-level contract (the orchestrator routes on an agent's advertised skills and never sees its tool schemas; ADR-046) and keeping tool permissions separate from agent trust.

**Honest caveat to carry into interviews and the writeup:** At this scale (5 agents, one codebase, one owner), in-process orchestration would technically suffice. A2A is a *deliberate* choice to demonstrate protocol fluency and to keep the orchestration contract swappable for third-party agents later. State it that way. Do not claim it was strictly necessary — an informed interviewer will ask, and the deliberate answer is stronger than the defensive one.

### Agent topology

```
                     ┌─────────────┐   A2A: draft    ┌──────────┐
   User intent ──►   │ ORCHESTRATOR│ ──────────────► │ QA AGENT │──► own SQL
   ◄── answer ───    │  (routing + │ ◄────────────── │ (app_qa) │    (read-only)
                     │  QA loop)   │  pass / reject  └──────────┘
                     └──────┬──────┘  + guidance
                            │ A2A (question; on reject, re-delegate
                            │      with QA's guidance, at most twice)
            ┌───────────────┼───────────────┐
            ▼               ▼               ▼
      ┌──────────┐   ┌──────────┐   ┌──────────┐
      │ REPORTING│   │ SENTIMENT│   │FORECAST  │
      │  AGENT   │   │  AGENT   │   │  AGENT   │
      └────┬─────┘   └────┬─────┘   └────┬─────┘
           │ MCP          │ MCP          │ MCP
           ▼              ▼              ▼
     ┌───────────┐  ┌───────────┐  ┌───────────┐
     │ MCP srv:  │  │ MCP srv:  │  │ MCP srv:  │
     │ incidents │  │ feedback  │  │ volume +  │
     │           │  │           │  │ regression│
     └───────────┘  └───────────┘  └───────────┘
      (own DB role) (own DB role)  (own DB role)

   Specialists return drafts to the orchestrator; they never call QA (ADR-055).
```

**Agents:**

- **Orchestrator** — Classifies end-user intent, routes to the appropriate specialist via A2A, sends the draft to the QA agent and owns the revision loop (ADR-055), and returns the verified response to the user. Declines out-of-scope questions, and detects questions spanning more than one domain, telling the user to ask each part separately (ADR-032). An ambiguous question, one that could mean different measurable things to different specialists, is meant not to be force-routed (FR-03, ADR-075): the router can return `ambiguous` with its candidate domains, and the orchestrator then answers `needs_clarification` with reason `intent_ambiguous`, saying what each candidate answers with an example rephrasing, with no specialist call. The prompts that produce `ambiguous` (`route_v4`, `route_v5`) failed ADR-075's gate, so the default routing prompt is still `route_v3`, which best-fit routes such questions; FR-03 is not yet met (L-58). A question that clearly fits one domain but leaves out a detail is routed, and the specialist applies its stated defaults. The response's `reason` field says why an answer is `needs_clarification` (`technician_not_found`, `technician_ambiguous`, `intent_ambiguous`) and is null otherwise.

  *2026-11-11 (audit finding F-06; assistant-drafted; the bullet above is unchanged).* **The default routing prompt is now `route_v6`, not `route_v3`** (ADR-116, 2026-10-22; `services/orchestrator/src/orchestrator/routing.py:26`), deployed as the default on 2026-10-28 (`docs/evaluation-report.md:27`). ADR-116: "ADR-075's definition and orchestrator behaviour take effect through `route_v6`", so an ambiguous question is now often answered `needs_clarification` with reason `intent_ambiguous`, and the rest are still best-fit routed. **FR-03 stays unmet:** "ADR-101's gate result stands: FR-03 is not met" (ADR-116), after the gates of ADR-076 and ADR-101 and ADR-114's no-go (L-58). The sentence above that `route_v3` is the default and that `route_v4` and `route_v5` failed the gate describes the system before ADR-116.
- **Reporting/Metrics Agent** — Incident and quality metrics reporting. Figures are computed deterministically; one LLM call parses the question into a typed request (ADR-046).
- **Sentiment Agent** — Customer feedback sentiment over a date range, for all sites or one region: counts and shares by label, the low-confidence flag count, a monthly or quarterly trend in the negative share (a two-proportion test, ADR-068), and up to 3 quoted comments. Figures come from `mcp_feedback`'s stored predictions (ADR-067); one LLM call parses the question, and answers are templated, so no customer comment reaches an LLM. Account, technician and service-type breakdowns are declined (ADR-068).
- **Forecast Agent** — Weekly request-volume forecasts from the stored `volume_v2` model, in total or by service type, up to 26 weeks ahead (ADR-072). One LLM call parses the question; answers are templated. Every served forecast carries its 80% range and the held-out error for its horizon band; bands the manifest marks unserved (ADR-071) are named with their error and no numbers. A period total is the sum of weekly forecasts, with no range. Past periods, SLA, incident and sentiment forecasts, and region, account or technician breakdowns are declined.
- **QA Agent** — Reviews each draft the orchestrator sends it, with its own SQL as `app_qa`, never the specialists' MCP tools (ADR-055). Figures are checked without a model; one LLM call checks interpretation (ADR-056). Can accept, or reject with revision guidance. **Built for reporting and forecast (phase 4b, 2026-10-09; ADR-089) and for sentiment (phase 4c; ADR-090)**, with the interpretation call advisory because it failed its gate (L-74).

**Request flow as built (Sprint 3, before QA).** The orchestrator routes each question with one LLM call (`route_v3`). A reporting question goes over A2A to `agent_reporting`, which parses it with one LLM call and calls `mcp_incidents`. A sentiment question goes to `agent_sentiment`, which parses it with one LLM call, then calls `get_sentiment_summary` (and `get_feedback_examples` when examples are asked for) on `mcp_feedback`, computes the trend in code, and renders the answer from templates. A forecast question goes to `agent_forecast`, which parses it with one LLM call, maps the period to weeks in code (ADR-072), calls `get_volume_forecast` (and `get_order_volume_history` when history is asked for) on `mcp_volume`, and renders the answer from templates; `mcp_volume` returns numbers only for served slice-bands. Every answer carries a text part and a data part validated against its `packages/schemas` model. The QA hop in the diagram arrives in Sprint 4.

**Request flow as built (Sprint 4, phase 4b, ADR-089).** After a reporting or forecast specialist returns an answer, or a decline (an unsupported request or a name that picks out no one or several, which now carries the specialist's parsed request), the orchestrator sends it to `agent_qa` as a `VerificationRequest` (`packages/schemas/verification.py`): the question, the answer text, the data part exactly as received. QA validates it, runs the deterministic checks, and only if they all pass makes its one interpretation call (the parsed request against the question; a figures failure never reaches the model). It returns a `Verdict`: `pass`, or `fail` with every check listed by code and class (`figures` or `interpretation`), plus a capped reviewer note when the only failure is interpretation. The orchestrator then: **pass** returns the answer with `qa_status: verified`; a **figures** failure is the degraded result at once; an **interpretation** failure (only once a prompt passes its gate and `QA_INTERP_MODE=enforce`; today the check is advisory) re-asks the specialist with the note as untrusted message metadata (`qa_guidance`, appended to the parse input under a label, 500 characters at most), up to `MAX_QA_RETRY_ATTEMPTS` (2) times, then the degraded result; **QA unavailable** (its own breaker open, a timeout, a failed task, an unreadable verdict) is the degraded result with the unverified answer marked "not verified" and `qa_status: unavailable`. The deadline and the cost cap hold across the whole loop, QA's hop included. Sentiment answers go through the same loop since phase 4c (ADR-090); `qa_status: not_checked` now means only a request that ended before a check ran. A routing failure (the model rate-limited, out of quota or down, or the routing call timing out) is now the degraded result naming routing, not an HTTP error; an unreadable question stays a 422 and a request our own code got wrong stays a 500.

*2026-10-23 (ADR-117 item 5; assistant-drafted; for the owner's review.)* **Response contract, a further field.** Every `/ask` response from the orchestrator gains an optional `journey` (`schemas.Journey`: hops with timings, a QA summary, `model_calls`, `cost_usd`), built from what the orchestrator measured and what the specialists and QA report in their A2A response metadata beside `cost_usd` (ADR-088). It is read-only telemetry about a request that has already happened: no answer, figure, route or `qa_status` changes with it, and it carries no question text, typed name, model output, error message or internal address. The gateway adds its own `forward` hop and passes `journey` through its view. Display rules: `data-dictionary.md` section 6, rule 10. The paragraphs above are unchanged.

**What QA checks, as built.** *Reporting:* the range and as-of date against the request (an assumed range must be the last full calendar month); that the named technician and account are the ones the name picks out (QA's own whole-word lookup); every figure against QA's own SQL written from the data dictionary §6 alone (totals, severity split, breakdowns and their cap and order, each rate metric with its numerator and denominator, and repeat-visit drivers with Fisher's exact test and the Bonferroni correction); that the request was one the agent should answer, and that a decline carries no figures and states a reason that is true (the name matches nobody, or several, by QA's own count, or the request breaks a stated rule); and that the answer text states only numbers the verified figures support, including the headline. *Forecast:* the weeks shown are the weeks the request names by QA's own period resolution; each interval contains its point and a period total is the sum of its weeks; served flags and shown errors equal the `volume_v2` manifest's serving table, and a week in an unserved band carries no number; the year-end weeks and their caveat; any history against QA's own SQL; and the text. *Both:* the interpretation call, which failed its gate twice and so runs **advisory** (logged and reported on the verdict, never failing an answer or triggering a re-ask; L-74). QA imports no specialist, server, forecast runtime or ORM model code (`tests/unit/test_qa_independence.py`), and `tests/integration/test_qa_agrees_with_tools.py` shows its SQL equals the tools' on the loaded database for every metric, breakdown and filter combination. The gaps §6 left open were ruled by the owner on 2026-10-09 and are now rules in §6 that the specialists and QA both enforce (L-72, resolved).

**Explicitly out of scope:** A research/web-scraping agent. Considered and cut — no clear job to do, and scope creep at the expense of QA rigor. May be revisited only if the core system is complete and stable with time remaining.

### The QA agent — the architectural centerpiece

Most multi-agent demos stop at "delegate → respond → done." A verification stage that can reject and loop is what distinguishes a trustworthy system from an impressive-looking one, and it's a direct application of the verifiability principle: don't hope the agent got it right, architect a check.

**Critical design constraint — verification must not be circular.** The three tasks have very different verifiability profiles, and the QA agent must be built differently for each:

| Task | Verifiability | QA strategy at answer time (ADR-055) |
|---|---|---|
| Incident metrics report | Deterministic | Recompute the figures with QA's own SQL; assert they match. One LLM call checks the parsed request matches the question (ADR-056) |
| Volume forecast | Standard ML — no one can verify a future value | Verify the input history with QA's own SQL and the arithmetic (intervals contain the point forecast; horizon ≤ 26 weeks); look up the requested slice and horizon band in the `volume_v2` manifest's `serving` table, and fail the answer if `served` is false, showing `shown_error` (the larger of the fold B and holdout MAPE). A slice-band is served only if it passed ADR-070's fold B gate and its holdout MAPE is at most 20% (ADR-071) |
| Sentiment analysis | **Weak — no natural ground truth** | Cross-check labels against star ratings (clear contradictions only: positive on 1–2, negative on 4–5; coverage reported; reject only when clearly above the normal rate); verify the comment set, counts and that cited comments exist; re-apply the calibrated confidence threshold and check the human-review flags match (ADR-059). **As built (phase 4c, ADR-090):** QA recomputes the coverage, counts, shares, buckets, flagged count and the trend (its own pooled two-proportion z-test) from `sentiment_predictions` for the answer's range and region; checks every prediction's `flagged == (confidence < τ)` with τ from the model's committed manifest; checks each quoted comment exists, is in the set, has the asked label and equals `feedback_text`; and runs the rating cross-check (`rating_contradiction`, n, x, p0 and the result on every verdict; a failure escalates, not retried). The interpretation call sees the parsed request only: no comment text and no figure reaches it |

The sentiment path is the trap. Do **not** have the QA agent re-run the same sentiment model and call the result verified. Gold labels (`sentiment_labels`) are used only offline: to train the sentiment model (`app_train`) and in evaluation (holdout scoring and QA catch rate, `app_eval`), never at answer time: new comments in a real deployment have none.

### QA loop semantics (locked)

- **Bounded retries:** Maximum 2 revision cycles per request, counted and timed by the orchestrator, which owns the loop (ADR-055).
- **Retry classes (ADR-088):** only what a retry can fix is retried. A QA `interpretation` failure goes back to the specialist with QA's guidance, at most twice. A `figures` failure is **not** retried: the figures are deterministic code, so a recompute that disagrees will disagree again, and it escalates at once with the degraded result. QA is a separate service, `agent_qa`, with its own database role (ADR-087).
- **End-to-end ceiling:** No request runs longer than 120 seconds, enforced as **one deadline** set when the request arrives and passed on every A2A call (absolute epoch milliseconds in the message metadata). Each hop uses the smaller of the time left minus a 5 s reserve and its own cap, and a received deadline is never trusted. At the ceiling, the system returns the same degraded result and escalation flag as a final QA failure (ADR-034, ADR-088).
- **Degraded result:** `outcome: degraded` with `escalate: true`, a warning and, when a dependency is down, the capability named ("the forecast service is temporarily unavailable"); the other domains keep answering. A QA-failed answer is never shown, and an answer QA could not check is returned only marked "not verified" (ADR-088).
- **On final failure:** Return a degraded result with an explicit warning plus a human-escalation flag. Never silently return unverified output; never loop unbounded.
- **Granularity:** QA annotates specific failed checks rather than rejecting wholesale, so revision guidance is actionable.
- This cap is a deliberate cost and latency control — document it as such.

---

## 4. Data Model

### Core tables

1. **`service_requests`** — Active/open field service engagements (installs, repairs, maintenance, inspections, upgrades).
2. **`archived_requests`** — Completed requests with final billing. 0..1 with requests — cancelled requests never archive.
3. **`incidents`** — Quality events requiring investigation, with severity and root-cause categorization.
4. **`service_feedback`** — Post-visit customer survey responses. **The sentiment agent's sole data source.**

Plus reference tables: `accounts`, `contacts`, `locations`, `technicians`, `technician_skills`, `internal_users`.

**Why incidents and feedback are separate tables.** An earlier draft combined them. That would have meant customer feedback existed only where an incident existed — so effectively all feedback would be negative. This breaks the sentiment agent twice over: the classification task becomes degenerate (always predict negative, score ~90%, learn nothing), and evaluation against the label holdout becomes meaningless with no class balance to measure. Gold labels are used only offline: to train the sentiment model (`app_train`) and in evaluation (holdout scoring and QA catch rate, `app_eval`); runtime QA cross-checks against star ratings instead (ADR-055, ADR-063). Real field service surveys every completed job, most of which go fine. The split also makes the security boundary structural: the sentiment MCP server holds no grant on `incidents`, so internal staff-written notes can never leak into the sentiment pipeline.

**Full column-level detail lives in `data-dictionary.md`** — schema, enums, constraints, metric definitions, dataset scale, and the table-to-role access matrix.

### Ground-truth tables (critical)

5. **`sentiment_labels`** — The intended sentiment for each generated feedback record, written at generation time, keyed to `service_feedback`. **The sentiment agent never reads this table** — enforced by database grant, not code convention.
6. **`generation_parameters`** — The known true parameters used to generate the data (seasonality, trend, incident/sentiment coupling, injected anomalies, random seed). Enables forecast validation against known truth and full dataset reproducibility.

### Locked generation targets

- **History:** 36 months; ~15,000–25,000 requests
- **Forecast series:** weekly request count, all statuses, **univariate** (date → volume)
- **Signal:** Q4 peak seasonality (±25%), ~+8%/yr trend, three anomalies in the training span — account drop, regional drop, billing surcharge (ADR-038)
- **Sentiment mix:** 50% positive / 22% neutral / 20% negative / 8% mixed, with ~15% deliberately hard cases, sarcastic or implicit (ADR-036)
- **Feedback text:** drawn from the frozen, committed corpus (ADR-030); labels are specification-defined — the ADR-036 written definitions, judge-confirmed for plain comments (ADR-040)

### Synthetic data generation — the biggest technical trap

**Random data means the forecast has nothing to learn and QA has nothing to validate.** Before writing agent code, define what is *true* in this synthetic world:

- A seasonality pattern in request volume (e.g., quarterly cycle, month-end spikes)
- An underlying trend (growth/decline over the historical window)
- A plausible relationship between incident rate and negative feedback sentiment
- Injected billing and volume anomalies worth catching (three: account, regional, billing — ADR-038)
- Realistic noise on top — enough that recovery is non-trivial but achievable

Generate records *from* those parameters, persist the parameters, and validate against them. Everything downstream depends on getting this right first.

**Data provenance constraint:** All data is synthetic. Nothing derived from, resembling, or reverse-engineered from the owner's actual employer or client data. Schema structure is generic enterprise service operations; records are generated.

---

## 5. Security Model

Security is a first-class design requirement, not a section in the writeup. MCP's rapid growth has made it one of the most actively targeted surfaces in agentic AI — tool poisoning, rug pulls, and supply-chain exposure across 10,000+ public servers, with formal NSA/CISA guidance issued. This project demonstrates deliberate mitigation.

### Defense in depth — two independent layers

**Layer 1 — No raw SQL as an MCP tool.** Never expose a generic `run_query` tool, even read-only. Prompt injection via a malicious string in customer feedback text could craft a query reaching into the billing archive. Expose narrow, purpose-built functions only:

- `get_incidents_by_date_range(start, end, group_by?, technician_id?, region?, account_id?)` — incident counts by severity; optional breakdown by account, region, service type, technician (attributed, with an "unattributed" group), incident type or severity, top 25 (ADR-073)
- `get_incident_rate`, `get_sla_compliance`, `get_first_time_fix_rate(start, end, group_by?, technician_id?, region?, account_id?)` — the §6 metrics, counts with Decimal-string rates, optional breakdown by account, region, service type or technician, worst first (ADR-033, ADR-073)
- `find_technician(name)` — at most 5 matching technicians (id and display name) and the total; whole-word, case-insensitive matching in code, no patterns accepted (ADR-073)
- `find_account(name)` — the same for accounts (ADR-086). The four tools above also take an optional `region` (northeast, southeast, central or west: the site's) and `account_id`, which combine as an AND and with a breakdown by a different dimension; a filtered figure equals its group's row in the breakdown (ADR-086, data dictionary §6)
- `get_repeat_visit_drivers(start, end, by)` — repeat-visit rate by incident type, service type, region, account or technician, with Fisher's exact test and Bonferroni correction deciding what stands out (ADR-073)
  - All of them read `incidents`, `service_requests`, `archived_requests` and the reference tables as `app_reporting`; counts and rates only, no free-text column, no row identifiers beyond account and technician ids
- `get_sentiment_summary(start, end, region?, bucket)` — counts, shares, monthly or quarterly buckets and the human-review flag count, from stored predictions (`sentiment_predictions`); no comment text (ADR-067)
- `get_feedback_examples(start, end, region?, label?, flagged_only, limit ≤ 5)` — at most 5 comments with text, for citation (ADR-067)
  - Both read four columns of `service_feedback` (`rating` withheld, ADR-027) and a comment's region, with no grant on `incidents` or `sentiment_labels`. Neither writes nor accepts free-form query input; storing predictions for unscored comments is internal, at most 250 per call
- `get_volume_forecast(slice, horizon_weeks ≤ 26)` — weekly `volume_v2` forecasts with 80%/95% ranges, numbers only for slice-bands the manifest serves (ADR-071, ADR-072); every band carries its served flag and shown error
- `get_order_volume_history(slice, weeks ≤ 52)` — actual weekly request counts for the most recent complete weeks, from three columns of `service_requests` (ADR-035, ADR-072)

Each scoped to exactly the tables and fields it needs. This is also a better MCP demonstration — authoring a server with a real capability boundary, not "database access."

**Refinement: three MCP servers, not one.** Rather than a single server exposing all tools, run one small MCP server per specialist domain. Each agent connects only to its own server, which holds only its own database credentials. A compromised or injection-manipulated sentiment agent has no path to the forecasting tools — not because the tool schema discourages it, but because the connection doesn't exist. Slightly more scaffolding, substantially stronger boundary, and a much better story in the security writeup.

**Layer 2 — Per-agent database roles.** Each agent gets its own least-privilege Postgres credentials. The forecast agent should be *unable* to read the feedback table at the database permission level, not merely disinclined by convention. Cheap in Postgres; makes the security narrative concrete rather than aspirational. The full table-to-role grant matrix is in `data-dictionary.md` §7.

**Notable outcome of that matrix:** no agent holds a grant on `contacts`. Customer PII never enters an LLM context window at all. That's a concrete, defensible design decision rather than a generic "we scoped permissions" claim — worth calling out explicitly in both the security writeup and interviews.

### Additional controls

- Prompt injection hardening on any path that ingests freeform customer text
- Secrets via GCP Secret Manager — no credentials in code or images
- Agent identity and scoped credentials per A2A peer
- Audit logging of every tool invocation with trace correlation

**Note 2026-10-12 (ADR-097): access is by invite link, and the gateway is the only `allUsers` service.** The gateway is the one public service; its Cloud Run invoker is `allUsers` (in the deploy of Prompts U and V), and every other service stays behind IAM. Sign-in is an invite link whose token is in the URL fragment, exchanged for a signed `__Host-session` cookie (`Secure`, `HttpOnly`, `SameSite=Strict`); only the token's SHA-256 is stored, in a file locally and a Secret Manager secret on Cloud Run (read as `latest`, cached at most 60 seconds, so a revoke takes effect within that). This replaces the 2026-10-10 plan for Identity-Aware Proxy, which needs a Google identity the grader may not have; the authentication code is therefore ours (L-88). The gateway holds no database credential and no model key. Rate limits and the daily question cap are in process and per instance. ADR-081's "no `allUsers`" applied to the reporting slice.

---

## 6. Technology Stack

*Updated 2026-10-14 (Z1): the runtime-LLM, sentiment, Cloud and deployed-topology rows state the Sprint 5 deploy (ADR-100, ADR-104, ADR-105).*

**Decisions (revise only with reason):**

| Concern | Choice | Notes |
|---|---|---|
| Database | PostgreSQL (Cloud SQL) | Per-role permissions required; SQLite can't support the security model |
| Language | Python | Matches existing portfolio and coursework |
| MCP | Official Python SDK, 2026-07-28 spec — **`mcp==2.2.0`** (pinned 2026-09-25, ADR-047) | Stateless core, HTTP-native transport. **Three servers, one per specialist domain** |
| A2A | A2A v1.0 SDK — **`a2a-sdk==1.1.5`** (pinned 2026-09-25, ADR-047) | Agent Card discovery + blocking `SendMessage` only; no streaming, push or `input-required` (ADR-047) |
| Agent runtime | Plain Python services; no agent framework (ADR-060) | The QA loop is bounded and plain, tested code; A2A keeps each agent's internals swappable |
| Runtime LLM | **Gemini API, paid key in deployment** (ADR-104, 2026-10-13; *updated 2026-10-14*: the free tier was the primary until the Sprint 5 deploy, where it returned `504 DEADLINE_EXCEEDED`; the free key stays mounted beside the paid one so a revert is one env change). Per role (ADR-049): orchestrator, specialists and QA all `gemini-3.5-flash-lite`. Thinking level follows the model called: its lowest supported level, `minimal` on Flash-Lite (ADR-052) | Model-agnostic by design — see §9 and ADR-029. The paid, spend-capped project (ADR-041) ran corpus generation and the Sprint 5 evaluation runs, and now serves the deployed system's model calls (ADR-104) |
| Forecasting | statsmodels (OLS, RLM) | `volume_v2` (ADR-069, ADR-070): log weekly volume on a linear trend, a calendar year-end indicator and K annual harmonics chosen by AICc, robust refit (Tukey biweight); median forecast with 80%/95% intervals, horizon ≤ 26 weeks, per slice (total and each service type). The manifest carries the fold B and holdout error tables and a `serving` verdict per slice-band (ADR-071): served today are the total at every band, install 5–13 weeks and repair 5–13 weeks |
| Feedback corpus (offline, one-off) | `gemini-3.5-flash-lite` writes, `gemma-4-31b-it` judges plain labels | Frozen, committed corpus; `generate.py` never calls an API (ADR-030, ADR-036, ADR-041) |
| ORM + migrations | SQLAlchemy 2.0 + Alembic, psycopg 3 | Models in `packages/db_models/` (ADR-026); migrations are frozen snapshots (ADR-027) |
| CI | GitHub Actions | Lint (ruff), offline unit tests, and integration against a Postgres 16 service container (live since 2026-09-25) |
| Sentiment | Fine-tuned transformer classifier (BERT, artifact `bert_v1`), trained on `sentiment_labels` (ADR-024, ADR-066) | Predictions stored in `sentiment_predictions`. *Updated 2026-10-14:* the deployed service reads stored, offline-scored predictions only (`MCP_FEEDBACK_SCORING=stored_only`, ADR-100) and fails closed if a comment in range has none; the earlier design, scoring on arrival at most 250 per request, plus a backfill (ADR-067), applies to the local build and to new comments only after the batch-scoring job, which is roadmap. Calibrated confidence and the τ flag drive human review (ADR-066). *Updated 2026-10-18 (S6-D3; owner-decided 2026-10-18; assistant-drafted):* the weights (`bert_v1`, about 438 MB, gitignored) are on the owner's machine; a second copy, with the training runs and the weights, is in the owner's private Google Drive. The Drive copy was hash-checked 2026-10-18 by the owner (SHA-256, `Get-FileHash`) against `ml/sentiment/artifacts/bert_v1.manifest.json`: 5 of 5 files match (`config.json`, `label_map.json`, `model.safetensors`, `tokenizer.json`, `tokenizer_config.json`) |
| API layer | FastAPI | |
| UI | Thin React/Next.js front end, built as a static export and served by the FastAPI gateway (ADR-080) | See note below |
| Service-to-service auth | Google ID tokens via `google-auth` (`A2A_AUTH=google_id_token`); Cloud Run IAM `run.invoker` per service | The orchestrator attaches a token, audience the target's base URL, to the Agent Card fetch and the message call; cached until shortly before expiry. Unset locally. Agent Cards are cached per target for `AGENT_CARD_TTL_S` (default 300 s) and dropped after a failed call. ADR-081 |
| Containers | Docker + docker-compose (local), Cloud Run (deployed) | |
| Cloud | GCP — Cloud Run, Cloud SQL, Secret Manager, Artifact Registry, Cloud Build, Cloud Storage | *Updated 2026-10-14:* no Cloud Storage bucket was built; the sentiment weights are not deployed and the stored-only design needs none (ADR-100; ADR-062's path superseded in part, R-19 closed) |

**Topology (locked):** Monorepo, separate service processes per agent, orchestrated locally by docker-compose and deployed as Cloud Run services (ADR-079 below). A2A implies separate processes with their own endpoints and Agent Cards — honor that. Switching topology mid-project is painful; decide once.

**Deployed topology (ADR-079, ADR-080).** Six Cloud Run services: the gateway (FastAPI and the static UI; the only public ingress), the orchestrator, and the reporting, sentiment, forecast and QA services. All but the gateway require IAM (*updated 2026-10-14*: the Cloud Run ingress setting is `all` on every service, so IAM, not network ingress, is the boundary, ADR-081). Each MCP server runs as a sidecar container of its agent in the same service and talks to it over localhost, so the reporting service is `agent_reporting` plus `mcp_incidents`, and likewise for sentiment (`mcp_feedback`) and forecast (`mcp_volume`). Database credentials are mounted only into the MCP container. The agent declares a startup dependency on its sidecar's health. docker-compose keeps separate containers; the MCP URL is configuration (`localhost` on Cloud Run, the service name in compose). The QA service is sidecar-less: it reaches no MCP server, so it carries its own Cloud SQL mount for `app_qa` and the baked manifest and parameter files (ADR-098), and the orchestrator calls it with an ID token like the other agents. **Deployed 2026-10-13 (Sprint 5 close):** all six services, one at a time, on frozen images tagged `9607fa72`: `ops-gateway-00001-8st`, `ops-orchestrator-00006-bvj`, `ops-reporting-00006-md5`, `ops-sentiment-00002-cxz`, `ops-forecast-00002-m79` and `ops-qa-00003-hwq` (`docs/deploy-window-log.md`, 2026-10-12/13). The first deploy had been two services, the orchestrator and the reporting service (window 2026-10-08 to 10-10, ADR-084). Cloud SQL `ops-db` (PostgreSQL 16) is stopped outside announced grading windows (ADR-105, ADR-107). The agent-and-sidecar shared service account is L-61.

*2026-11-11 (audit finding F-15; assistant-drafted; the paragraph above is unchanged).* **Deploy state as of 2026-11-11.** Build `8b6493d8-5004-4e9a-9627-4e68a9dab296` (commit `8ec22db`) deployed all six services: ADR-120's cold-start hardening (startup CPU boost on every container, a 120 s startup window, liveness without the database on `mcp_feedback` and `mcp_volume`) and ADR-121's digest-pinned pipeline step images, whose first live run passed (`docs/deploy-window-log.md`, 2026-11-11; `docs/evaluation-report.md`, header note of 2026-11-11). Serving revisions, read 2026-11-11: `ops-gateway-00005-m67`, `ops-orchestrator-00012-t27`, `ops-reporting-00010-xtq`, `ops-sentiment-00006-8jp`, `ops-forecast-00006-nsf`, `ops-qa-00007-w9l`. `ops-db` reads `STOPPED`, activation policy `NEVER`, and the build trigger `deploy-reporting-slice` is disabled. **L-106 is open:** "Open; not reproduced on either configuration ... L-106 is neither reproduced, nor mitigated, nor fixed; ADR-120 is deployed and untested against the failure" (`docs/evaluation-report.md`, L-106, status line of 2026-11-11, owner-decided).

**UI note:** Streamlit is faster to build but reads as a prototype. A thin React/Next.js front end over the FastAPI layer better supports the production-grade claim and the Solutions Architect narrative. Keep it deliberately minimal — intent input, response display, QA status indicator, escalation flag. The UI is a window into the architecture, not the project. It is a client-only single screen built with `output: 'export'` and served by the gateway on the same origin as the API (ADR-080): no server rendering, API routes or middleware, and no Node runtime in production. A static export needs nothing beyond React; Next.js is kept for portfolio value, not because this scale requires it.

**GCP vs Azure — decided: GCP.** Azure has a larger enterprise footprint and its agent tooling is well-aligned to Microsoft-stack shops, so the question was fair. But: the existing account and credits are worth real money against a $100 budget, prior Cloud Run experience is worth real weeks against a 12-week timeline, and the Microsoft-aligned agent framework is .NET-oriented, which conflicts with the locked Python choice anyway. The concern about "industry standard" is better neutralized architecturally than by cloud selection — containers, standard protocols (A2A, MCP) and Postgres, with the deploy scripted in Cloud Build and versioned in the repo (ADR-061; Terraform is a buffer-only Sprint 6 stretch goal), then the honest claim is *"deployed on GCP, portable by design,"* which is a stronger Solutions Architect answer than having picked whichever cloud the interviewer happens to use. Revisit only if targeting a specifically Microsoft-stack employer.

**Deployment note:** A prior Cloud Run project hit a decoupled build/deploy pipeline — successful Cloud Builds not producing active revisions. Wire continuous deployment explicitly this time (Cloud Build trigger → deploy step, not just image push) and verify revision promotion early rather than at submission.

---

## 7. Definition of "Production-Grade"

*Updated 2026-10-14 (Z1): the CI/CD bullet states the trigger's status (disabled, ADR-105). The checklist itself is audited item by item in Sprint 6.*

*Audited 2026-10-16 (S6-P1; owner-decided 2026-10-16; assistant-drafted): see [`docs/production-grade-audit.md`](production-grade-audit.md) for the criteria (committed before the evidence), the evidence, each verdict and the deployed-state reads. Seven items are ticked (1, 2, 3, 7, 8, 10, 11; item 10 was ticked before; item 11 was ticked later the same day, see its note). Items 4, 5, 6, 9 and 12 stay unticked, each with a dated reason after it. The item text above each note is unchanged.*

*Re-verdicts 2026-10-28 (6.5 deploy window; owner-decided 2026-10-28; assistant-drafted): items 4, 6 and 9 are now Met, deployed and ticked, each with a dated note below; see "Re-verdicts after the 6.5 deploy window" in the audit. Item 12 was ticked on 2026-10-18. Item 5 is the one box that stays unticked (Met, offline only). The earlier notes are unchanged.*

"Production-grade" is the phrase most likely to be hand-waved at submission. It is pinned here to a concrete artifact checklist. Deliver these, or explicitly scope one out with a documented reason — a defensible "deferred because X" reads better than a vague claim.

- [x] Containerized services, reproducible builds *(in progress: the three skeleton services have Dockerfiles and run in docker-compose; every dependency is pinned by `uv.lock`, and CI and the images install from it, ADR-047)* *(2026-10-16, S6-P1 audit: ticked, Met, deployed. All nine Dockerfiles install `--locked`; the six services serve the commit-tagged image from build `0dc5aae1`. Base images are floating tags, not digests: a limit under the audit's reading of "reproducible".)*
- [x] Config and secrets management — no hardcoded credentials *(on Cloud Run, database credentials are mounted only into the MCP container, ADR-079; **proved on the reporting slice 2026-10-08**: secrets in Secret Manager, mounted per container, and a log scan of 281 entries found no secret value)* *(2026-10-16, S6-P1 audit: ticked, Met, deployed. Mounts re-read on all six services; a pattern search of 14 days of logs found nothing. The log check is pattern-based. The QA agent holds its database password itself because it has no sidecar, by design.)*
- [x] Structured logging with trace IDs correlated across agent hops *(in progress: JSON lines with one trace id across orchestrator → A2A → agent → MCP, `packages/common`; asserted by the e2e test)* *(2026-10-16, S6-P1 audit: ticked, Met, deployed. One trace read from Cloud Logging shows 22 entries across the gateway, orchestrator, reporting with its MCP sidecar and QA, access lines included. Limit: L-98, stated in `security-model.md` section 5.)*
- [x] Health checks and readiness probes on every service *(in progress: `/healthz` liveness on every service; `/readyz` readiness on every MCP server (database answers) and every agent (its MCP server answers), built 2026-10-08, used by compose startup ordering and, on Cloud Run, by the startup probes and the agent's dependency on its sidecar, ADR-079; **proved 2026-10-08**: with the database stopped, Cloud Run refused the revision on the sidecar's `/readyz` and moved no traffic)* *(2026-10-16, S6-P1 audit: unticked, Partly met. The deployed `ops-qa` startup probe is `/healthz`, not its database-checking `/readyz`; and no container has a Cloud Run liveness probe, so "liveness on every service" holds for the endpoints only. Finding F1 and F2.)* *(2026-10-18 (S6-R1; owner-decided 2026-10-16; assistant-drafted.) Wording note on F2: "`/healthz` liveness on every service" above means the endpoints. No Cloud Run liveness probe is configured on any container. The probes are a 6.5 candidate, together with F1.)* *(2026-10-28 (6.5 deploy window; owner-decided 2026-10-28; assistant-drafted.) Ticked, Met, deployed. F1 and F2 are deployed (build `0b96ca2a`): the `ops-qa` agent container's startup probe is on `/readyz`, and all nine containers have a `livenessProbe` on `/healthz`, read as JSON from the deployed revisions. The wording note of 2026-10-18 above is now historical: "liveness on every service" is true of the configuration as well as the endpoints. Limit: the 2026-10-08 refusal proof was not repeated for QA. Evidence: `docs/deploy-window-log.md`, 2026-10-28.)*
- [ ] Bounded retries, timeouts, and circuit-breaking on all inter-agent calls, within a 120-second end-to-end ceiling (ADR-077, ADR-088) *(in progress: built 2026-10-09 and tested offline and end to end: one request deadline, a breaker per specialist, for QA and for the Gemini transport, the degraded result, and the bounded revision loop, ADR-089)* *(2026-10-16, S6-P1 audit: unticked, Met, offline only. Deployed evidence covers the 30 s routing timeout (two entries on 2026-10-13, previous build) and the 120 s ceiling across cold starts; no breaker or retry has run on Cloud Run, and retry logging has no deployed line in 30 days.)*
- [x] Graceful degradation — defined behavior when any specialist agent is unavailable *(2026-10-16, S6-A2: degraded answers are now alerted: a log-based metric on the orchestrator's `ask degraded` line and an email alert policy, tested live with a synthetic entry (ADR-112). This is monitoring only; the item stays unticked for the section 7 audit.)* *(2026-10-16, S6-P1 audit: stays unticked, Met, offline only. The ADR-088 behaviour is tested and the alert is verified live; a real degraded answer has run on the previous build only, and no specialist-unavailable path has run on the current one.)* *(2026-10-28 (6.5 deploy window; owner-decided 2026-10-28; assistant-drafted.) Ticked, Met, deployed. A specialist-unavailable path ran on the current build: the forecast hop was made to time out (`FORECAST_A2A_TIMEOUT_S=0.5`), the answer was HTTP 200, `outcome: degraded`, "Not checked", sent for follow-up, no figure, and the alert fired (the metric counted it; the alert email and the resolved email arrived, owner-reported). Limits: the specialist was healthy and the unavailability was induced by the timeout; it was one failure, so no breaker opened; only the forecast path ran live; L-89 stands. Evidence: `docs/deploy-window-log.md`, 2026-10-28, phase 5.)*
- [x] Test suite — unit and integration *(in progress: offline unit suite and the live grants integration suite exist, both in CI)* *(2026-10-16, S6-P1 audit: ticked, Met, offline only. CI on `fa2c7cd`: 2722 unit and 1096 integration tests passed; the unit suite passed again in a fresh clone. 31 integration tests skip in CI: the sentiment-agreement tests run locally only, L-78.)*

  *2026-12-08 (assistant-drafted; from the CI job logs; the item above is unchanged).* CI on `main` at `e038d8a` (run 46725463599, success) ran unit 3068 passed and 3 skipped, and integration 1096 passed and 31 skipped.
- [x] Eval harness (see below) *(2026-10-16, S6-P1 audit: ticked, Met, offline only. The harness and dated results exist: held-out routing 38 of 50, golden 29 of 36, QA faults 223 of 223 (an upper bound, L-85). The evaluation report is not written, and FR-03 is open.)*
- [x] CI pipeline *(CI skeleton live 2026-09-25: lint, unit, integration; CD for the reporting slice **built and proved 2026-10-08** (trigger, deploy step and post-deploy `verify.py` in the pipeline, ADR-045, ADR-081, ADR-085); *updated 2026-10-14:* all six services were deployed by hand through `deploy/plan_full.py` on 2026-10-13, and the build trigger `deploy-reporting-slice` is **disabled** outside deploy windows (ADR-105); enabling it waits on syncing `deploy/cloudrun/*.yaml` to paid mode and a docs-only merge check, both Sprint 6 (Z2). Hardened in Sprint 6)* *(2026-10-16, S6-P1 audit: unticked, Partly met. CI is green on `main` and both Z2 conditions are done (`381bd3f`, PR #57 and #58); the trigger stays disabled under ADR-105. The pipeline's verify step has run in Cloud Build only for the two-service slice (2026-10-08): both full-system deploys ran with `_RUN_VERIFY=false` and a hand-run `verify.py` (finding F13). Correction to the text above: the services' images were built and deployed by Cloud Build trigger runs (`3e63cdc4`, `0dc5aae1`), not by `plan_full.py`, which created accounts, secrets and IAM bindings by hand-run commands (finding F3).)* *(2026-10-28 (6.5 deploy window; owner-decided 2026-10-28; assistant-drafted.) Ticked, Met, deployed. Finding F13 is closed: build `0b96ca2a-8d1c-4e9d-aca8-a8dc3f3c3e75` (commit `b6fa907`, started by the owner on `main` with the trigger enabled for the run and `_RUN_VERIFY` at its default `true`) deployed the six services and its `verify` step passed 35 checks with none failing; CI was green at the same commit. The trigger was disabled again afterwards (ADR-105, the documented manual-run scope). Limits: the 2026-10-16 hardening items stand, and a manual traffic pin is not reset by the deploy step (L-105). Evidence: `docs/deploy-window-log.md`, 2026-10-28.)*

  *2026-11-11 (audit finding F-15; assistant-drafted; the item above is unchanged).* **The L-105 pin is fixed and deployed (2026-10-30).** Every `deploy/cloudrun/*.yaml` carries an explicit "latest revision, 100%" traffic block (`docs/evaluation-report.md`, header note of 2026-10-30), and a pipeline run reset `ops-orchestrator`'s manual pin (`docs/production-grade-audit.md`, note of 2026-10-30, "Resolved, for one service"). Not shown for the other five services or for a pin made another way. The pipeline has since run twice more: build `51b9dc00` failed on 2026-11-10 (L-107, resolved by ADR-121) and build `8b6493d8` passed on 2026-11-11.
- [x] Least-privilege database roles per agent *(Sprint 1: five roles, grants asserted by the integration suite in CI — ADR-023, ADR-027, ADR-035. 2026-10-01: seven roles, four runtime roles (`app_reporting`, `app_sentiment`, `app_forecast`, `app_qa`) and three offline roles (`app_generator`, `app_eval`, `app_train`) — ADR-063)* *(2026-10-16, S6-P1 audit: the tick holds, Met, offline only. Grants are asserted in CI; the deployed role per container is read from the services. The grants suite has not been run on Cloud SQL.)*
- [x] API cost guardrails and per-run caps *(2026-10-16, S6-P1 audit, first reading: Partly met. The per-request, per-process, gateway and session caps are tested and in force; the prepaid balance and the budget alerts could not be read from the CLI (Budget API not enabled) and are owner-reported only. The per-process caps are not global, L-88; cost figures are list-price estimates, L-71.)* *(2026-10-16, S6-P1, later the same day; owner-decided: the owner read the consoles, which gave budget alerts at $10, $50 and $80, a $7.85 prepaid balance and $3.15 GCP cost for 10-01 to 10-16. Re-checked against the audit's criterion, which accepts a dated record: ticked, Met, deployed, resting on the owner's reading for the balance and alerts.)*
- [x] README with architecture diagram and local setup that actually works from clean *(2026-10-16, S6-P1 audit: unticked, Not met. A fresh clone fails at `docker compose up -d postgres`: compose requires `GOOGLE_AI_API_KEY`, which the README does not mention at that step. The architecture diagram is a placeholder. Findings F5 and F6.)* *(2026-10-18 (S6-R1; owner-decided 2026-10-16; assistant-drafted.) Re-run of the fresh-clone check on the fixed README: setup is met, offline only. Every step up to the one that needs a real key and the gitignored weights passed (Postgres, Alembic, load and validate: 67 pass; unit 2722 and integration 1096 passed), and the README warns before that step. The diagram is now Mermaid source in the README. It was not validated (no Node on the machine) and has not been seen rendered, so this box stays unticked until the owner confirms the render on the PR page. Record: `docs/production-grade-audit.md`.)* *(2026-10-18 (S6-R1 follow-up; owner-decided 2026-10-18; assistant-drafted.) Ticked, Met, offline only. Setup is from the 2026-10-18 fresh-clone re-run (offline by nature: the key-and-weights step was not run). The diagram is present and rendered: the owner saw it render on GitHub on 2026-10-18, and it validated with mermaid-cli 11.4.2 in headless Chromium with no errors (assistant, 2026-10-18, branch commit `8b55192`). This supersedes the previous note's "stays unticked".)*

---

## 8. Evaluation Strategy

Unit tests are not enough. The orchestrator's job is intent classification — the component most likely to silently degrade.

### Routing eval harness (highest-value artifact)

Build a labeled set of test intents with expected routing outcomes, deliberately including:

- Clear single-agent intents
- **Ambiguous intents** ("how are we doing on quality?"): questions that could mean different measurable things to different specialists, so the answers would differ in kind. Expected: route `ambiguous` with candidates, answered with a clarification request (ADR-075). Not to be confused with *underspecified* questions, which clearly fit one domain but leave out a detail (period, region, which measure within the domain) and are routed to that domain
- **Multi-domain intents** spanning more than one specialist, expected to be detected and returned with a split instruction rather than routed (ADR-032)
- **Out-of-scope intents** that should be declined rather than force-routed

Report routing accuracy across N test intents with a documented failure-case analysis. *"Routing accuracy is X% across N intents, here are the failure modes and what I changed"* is the single most interview-ready sentence this project can produce.

### Other evals

- **Forecast:** RMSE/MAPE on the 26-week headline holdout and on rolling-origin folds over the Q4 2024 and Q4 2025 peaks, each reported separately (ADR-057), compared to a seasonal-naive baseline. A model that doesn't beat the baseline is a finding worth reporting honestly.
- **Sentiment:** Precision/recall/F1 against the `sentiment_labels` holdout, alongside a required TF-IDF plus logistic regression baseline (ADR-059), scored against specification-defined labels (ADR-040); neutral reported per kind (minimal, administrative, status) and hard cases per type (sarcastic, implicit) with the judge disagreement rates alongside; calibration of the confidence threshold used for human-review flagging.
- **QA agent:** Catch rate on deliberately injected faulty outputs. Inject known-bad results and measure detection. *Measured 2026-10-10 (ADR-091, `evals/qa_faults/`, no model called): 219 of 223 cases caught (98.2%, 95% Wilson 95.5-99.3%) on 34 assistant-drafted faults expected to be caught, one false alarm in 62 controls, the pre-registered rating rule reproduced in 50 of 50 cases, consistent misparse 0 of 71 caught (the interpretation check is advisory, L-74). Not blind: the catalogue was drafted by the assistant that built QA (L-85); the owner's five faults are reported apart.* *Measurement 2 (2026-10-10, ADR-092), the same frozen catalogue and seed after fixes designed from measurement 1's misses: 223 of 223 (100%, 95% Wilson 98.3-100%), 0 of 62 controls failing, the owner's holiday-weeks forecast fault still passed (QA does not recompute point forecasts, L-83). Not new evidence on unseen faults; both are upper bounds.*
- **End-to-end:** Latency and token cost per request type.
- **Golden set (ADR-074):** `evals/golden/golden_v1.jsonl`, 36 questions (10 owner-written, 26 drafted) covering each agent's main paths, every decline type, splits, clarify and no-match replies, and four stretch items. Each records acceptable routes and outcomes, the resolved intent, and what the answer must and must not do. Expected figures come from oracles that share no code with the system (fresh SQL as `app_eval`, scipy/statsmodels), except forecasts, which use `forecast_runtime` and the `volume_v2` manifest because the set checks presentation, not model accuracy. The set is blind: built without calling the system and first run in the Sprint 5 evaluation; prompt tuning uses the routing and parse sets only.

---

## 9. Budget & Cost Architecture

*Updated 2026-10-14 (Z1): the runtime-model, paid-project and cost-plan lines state the paid key in deployment (ADR-104) and spend to date.*

**Target: ~$100 total. Treat this as a design constraint, not an afterthought.**

### Critical clarification: Claude Pro ≠ runtime model access

Claude Pro covers the development assistance side — chat, and Claude Code via subscription. It does **not** include API access; API usage is billed separately through the Console and a Pro subscription provides no discount on it. So:

- **Development assistance** (design, code, review, writing): Claude Pro — already paid for, $0 marginal.
- **Runtime inference** (what the five agents actually consume in production): a separate, metered cost that must be budgeted.

This distinction is easy to miss and would blow the budget if discovered in week 9.

### Runtime model strategy

Use **Gemini on the free API tier** (Google AI Studio key) as the primary runtime model for all five agents — student credits are confirmed not available (ADR-029). Every agent defaults to Gemini 3.5 Flash-Lite (`gemini-3.5-flash-lite`) and moves to a Flash-class model only where Flash-Lite measurably underperforms. On the routing seed set Flash-Lite matched 3.7 Flash (28/28 vs 27/28), so the orchestrator stays on it; the Sprint 3 routing set re-tests both (ADR-049). Keep every agent **model-agnostic behind a provider interface** — the A2A/MCP layering already makes this natural, and it converts a budget constraint into an architectural selling point ("swap providers without touching orchestration"). In Sprint 5, comparing QA catch rate across Flash-Lite (the baseline) and `gemini-3.1-pro-preview` (paid, preview, run in a separate spend-capped project) is optional, buffer only, and labelled portfolio value (ADR-056).

**Paid project (ADR-041).** A separate paid project, `A2A-agentic-service-ops-gcp`, with its own API key, holds all paid inference: it finished the feedback corpus generation (~$1.40 estimated) and ran the Sprint 5 paid evaluation runs (the Pro-for-QA test was optional and was not run). Since 2026-10-08 (ADR-083) it also hosts the reporting-slice deploy, with `component=deploy` labels to separate the cost; the deploy's expected cost exceeds the $10 project budget, whose alerts are therefore warnings. *Updated 2026-10-14:* since 2026-10-13 the five model-calling services run on the paid key (ADR-104); the bound on spend is the prepaid balance, topped up to $5 or more before each window (ADR-105, ADR-107, R-21), and the gateway's daily cap (L-93). It is capped by a $5 prepaid balance with auto-reload off (AI Studio credit for the Gemini API only; Cloud services are postpay), a $10 project budget alert, and a per-session request cap enforced in code; the existing project stays on the free tier, since a project upgraded to paid is billed for all of its usage (ADR-029). **Spend to date on the paid key (list-price estimates, L-71), cited to `sprint-log.md`, Sprint 5 close:** about $0.61 itemised in Sprint 5 (Q about $0.16, V3 about $0.0015, W $0.2719, X $0.1727; smoke questions not itemised), the owner's rounded figure about $0.62, on top of about $1.40 for the corpus.

### Infrastructure cost plan

| Item | Approach | Est. |
|---|---|---|
| Postgres | **Local Docker through Sprint 3.** Cloud SQL for the reporting slice, **live since 2026-10-08** (window 10-08 to 10-10, ADR-084): `db-f1-micro`, 10 GB SSD, stopped at the end of every day; the console cost estimate was not captured, the owner records the actual cost from Billing; all services from Sprint 5 (ADR-045) | ~$10–15 total |
| Cloud Run (6 services) | Scale-to-zero, min-instances=0; free tier absorbs demo traffic. Six services with each MCP server a sidecar of its agent (ADR-079); the UI is a static export served by the gateway, so no Node service (ADR-080) | ~$0–5 |
| Artifact Registry / Cloud Build / Secret Manager | Free tier | ~$0–3 |
| Runtime LLM | *Updated 2026-10-14:* the paid key serves the deployed system (ADR-104; free tier unreliable on 2026-10-13); paid project (ADR-041) used for corpus generation (done, ~$1.40) and the Sprint 5 eval runs (about $0.61, sprint log). The Pro-for-QA test (optional) was not run | ~$2.0 spent in total; Pro test ~$20–30 if run, drawn from buffer |
| Buffer | Overruns, a stronger QA model, demo-day headroom | ~$40 |

**Paid eval runs, priced 2026-10-10 (Sprint 4 close).** Source: https://ai.google.dev/gemini-api/docs/pricing, read 2026-10-10. Paid tier, standard, USD per 1M tokens: `gemini-3.5-flash-lite` $0.30 input and $2.50 output (thinking tokens billed as output); `gemini-3.1-pro-preview` $2.00 input and $12.00 output for prompts up to 200k tokens. The client's own logged cost matches the Flash-Lite rates.
- **Measured per call, at those prices:** routing 596 input and 41 output tokens on average over 54 calls of the `route_v3` runs on `routing_v2` (about $0.00028); on 2026-10-10 a routed and parsed reporting question cost $0.00094 and a verified one, adding QA's advisory interpretation call, $0.0016 (the parse about $0.00065 and the interpretation call about $0.00066).
- **A full routing eval run:** the held-out set is assumed to be 50 questions, run k=3 = 150 requests. Routing only: about $0.04. End to end, every question answered (routing, parse and the advisory interpretation call, 450 calls): about $0.24 at most, because declines, ambiguous and multi-domain questions stop before the specialist. With a margin for retries and a few longer questions, **about $0.30**.
- **The Pro-for-QA test (ADR-029, optional, buffer only):** the ~$20-30 ceiling stands as the budget. A check at the prices above puts one interpretation call at about $0.0035 on the Pro preview, so a 252-call gate run is about $1 before extra thinking tokens: the ceiling is a bound, not an expectation.
- **Total for the planned paid evaluation:** about $0.30 for the routing run plus the Pro test's ceiling, so at most about $30, drawn from the buffer line above.

**The Cloud SQL timing is the key move.** An always-on managed Postgres instance running all 12 weeks would consume roughly a third of the budget for no benefit during local development. Develop against Docker Postgres, migrate to Cloud SQL when deployment work actually begins (the Sprint 4 reporting slice, ADR-045; storage bills while the instance is stopped), and keep the schema migration path (Alembic) identical for both so the switch is trivial.

### Runaway-cost guardrails

- Hard per-run token/cost cap, enforced in code — QA loops fan out usage fast *(wired 2026-10-09, ADR-088: `MAX_COST_PER_RUN_USD`, default $0.02, checked by the orchestrator before each specialist hop against the list-price total of the request across services; a list-price estimate, L-71)*
- **Model tiering, only where measured:** every agent starts on Flash-Lite and moves up (Flash; Pro for QA as a Sprint 5 test) only when an eval shows Flash-Lite underperforming (ADR-029). The orchestrator's first measurement (routing seed set) kept it on Flash-Lite (ADR-049)
- Aggressive caching of static context (schemas, tool definitions, system prompts) separate from dynamic context
- Cost logging per request, surfaced in the eval harness
- Development-mode circuit breaker on cumulative spend
- GCP budget alert at $50 and $80 — set in Sprint 1 (2026-09-24), plus a $10 alert and a $5 prepaid cap on the paid project (ADR-041)

**Context engineering note:** Model correctness degrades well before context limits are reached — meaningful degradation appears around 32k tokens, with information buried mid-context getting ignored. Curate minimum high-signal context per agent. Place critical instructions at the beginning or end, never the middle. Use just-in-time retrieval rather than pre-loading.

---

## 10. Sprint Plan (six sprints; Sprint 4 is three weeks, ADR-082)

*Updated 2026-10-14 (Z1): the scope decision is at the Sprint 6 close, and Sprint 6.5 if any is about 11-09 to 11-29 (ADR-106).*

*Updated 2026-10-15 (Owner-decided 2026-10-15; assistant-drafted.) Sprint 6 runs 2026-10-15 to 10-25 and the buffer is 10-26 to 12-05; the scope decision is at the 10-25 close and Sprint 6.5 if any runs 10-26 to about 11-29 (ADR-109, which supersedes ADR-093's Sprint 6 dates and ADR-106 in part). The calendar table and Sprint 6 heading below still show the ADR-093 dates and are not edited. `05` and `06` keep the course's dates (11-01, 11-08), and no 6.5 change is deployed before `06` is submitted. Owner verification sessions are allowed outside the grading windows (ADR-110).*

*Updated 2026-10-16 (S6-D2; Owner-decided 2026-10-15; assistant-drafted.) The calendar table's Sprint 6 and Buffer rows are replaced with the ADR-109 dates (Sprint 6 10-15 to 10-25; buffer 10-26 to 12-05), as ADR-082 replaced its rows. This supersedes the 2026-10-15 note above that says the table still shows the ADR-093 dates. The bold paragraph below ("Sprint 6 runs 10-26 to 11-08") and the Sprint 6 heading are history and are not edited. Owner verification session 1 ran on a weekday (ADR-111, which supersedes ADR-110's weekend clause only).*

*Updated 2026-10-18 (S6-C1; owner-decided 2026-10-18; assistant-drafted.) Sprint 6 closed on 2026-10-18, day 4 of the 10-15 to 10-25 sprint, and the buffer runs 10-19 to 12-05 (ADR-113, which supersedes ADR-109's sprint dates and ADR-106 in part). The calendar table's Sprint 6 and Buffer rows are replaced with these dates, as ADR-109's rows were; the earlier notes, the Sprint 6 heading and the bold paragraph below are history and are not edited. The 6.5 scope is decided in ADR-113: a hardening redeploy and UI polish after `06` is submitted, a third and final FR-03 attempt timeboxed to end by 11-08, and the rest as roadmap. The course dates (`05` 11-01, `06` 11-08, final 12-05) and Windows A and B are unchanged. Buffer targets: evaluation report draft 11-08, final 12-01; presentation draft 11-22, rehearsal 11-29.*

*Updated 2026-10-22 (ADR-117; owner-decided 2026-10-22; assistant-drafted.)* The buffer targets "presentation draft 11-22, rehearsal 11-29" are replaced:
- the demonstration script and backup recording by 11-22;
- rehearsal by 11-29;
- the evaluation report draft by 11-08 and final by 12-01;
- the documentation packet with revisions by 12-05.
*2026-10-29 (ADR-119; assistant-drafted.)* Superseded: no backup recording; the live run-through is the day before the demonstration (`deploy/RUNBOOK_DEMO.md` A3); the deploy session is before 11-09.

The 6.5 deploy window is after Window A (about 11-10 onward), unless the owner chooses otherwise. The final package is code, a documentation packet and a live demonstration, with no slide file (ADR-117).

*2026-11-11 (audit finding F-15; assistant-drafted; the paragraph above is unchanged).* **The 6.5 deploy window ran on 2026-10-28, not after 11-10.** Window A was not opened and the 6.5 deploy waited only for `06`'s submission (ADR-118, 2026-10-28); `06` was submitted that day (`docs/sprint-log.md:1265`), and a second deploy session followed on 2026-10-30 (`docs/deploy-window-log.md`). Window B, 2026-12-01 to 12-12, is the grading window (ADR-107, ADR-118).

*2026-12-08 (ADR-126; assistant-drafted.)* "With no slide file", in the paragraph above these two notes, is out of date: the PowerPoint deck became a required, submitted deliverable (ADR-126).

Every sprint ends with a **demoable increment** and a **sprint review + retro entry** in `sprint-log.md`. Academic deliverables are interleaved, not bolted on at the end. Risk register is reviewed and updated every sprint boundary.

**Calendar.** Sprint 1 started Monday 2026-09-14. **Re-baselined 2026-10-08 (ADR-082) and again at the Sprint 4 close on 2026-10-10 (ADR-093): Sprint 4 closed on day 5, Sprint 5 runs 2026-10-12 to 10-25, Sprint 6 runs 10-26 to 11-08, and 2026-11-09 to 12-05 is buffer.** **The final product is due 2026-12-05, the end of Module 10.** Academic deliverables are the numbered files in `docs/academic/`, with due dates taken from each file; a weekly status report (`00-Weekly-Status-Reports.md`) is also due every week through 2026-11-22.

| Sprint | Dates | Academic deliverables due |
|---|---|---|
| 1 | 2026-09-14 to 09-27 | `01-proposal-business-case.md` (09-27) — complete; weekly status report |
| 2 | 2026-09-28 to 10-11 | `02-requirements-analysis.md` (10-04) — completed early, in Sprint 1; weekly status reports |
| 3 | planned 2026-10-12 to 10-25; closed early, 2026-10-04 (final 10-05) | `03-planning-management.md` and `04-design-solution-architecture.md` (both due 10-18, submitted); `05` drafted |
| 4 | 2026-10-06 to 10-25 (three weeks; re-baselined, ADR-082); **closed 2026-10-10, day 5 (ADR-093)** | Weekly status reports (`05` and `06` fall in Sprint 6) |
| 5 | 2026-10-12 to 10-25 (re-baselined, ADR-093) | Weekly status reports |
| 6 | 2026-10-15 to 10-25 (re-baselined, ADR-109); **closed 2026-10-18, day 4 (ADR-113)** | `05-test-scenarios.md` (11-01); `06-production-support.md` (11-08); weekly status reports (the last covers the week ending 11-22, the course's date) |
| Buffer | 2026-10-19 to 12-05 (re-baselined, ADR-113) | Final submission (12-05): presentation plus the completed project (ADR-044) |

*2026-11-11 (audit finding F-15; assistant-drafted; the table above is unchanged).* **On the Buffer row, "presentation plus the completed project (ADR-044)":** ADR-117 supersedes ADR-044 in part, and ADR-119 supersedes ADR-117 in part. The final submission on 12-05 is the code, a documentation packet and a **live demonstration with no slide file** (ADR-117), and the demonstration runs live only, with no backup recording (ADR-119). The "presentation" in the row is that demonstration.

*2026-12-08 (ADR-126; assistant-drafted.)* "Live demonstration with no slide file", in the note above, is out of date: the final submission included the PowerPoint deck (ADR-126).

*2026-12-08 (assistant-drafted; from `docs/sprint-log.md`, the Sprint 5 close).* On the Sprint 5 row of the table: closed 2026-10-13.

### Sprint 1 (weeks 1–2, 2026-09-14 to 09-27) — Foundation
**Increment:** Synthetic data generator producing validated, signal-bearing data; queryable locally.
- Repo scaffold, CI skeleton, docker-compose, local Postgres
- Schema + generation parameters defined and documented
- Data generator + ground-truth tables (`sentiment_labels`, `generation_parameters`)
- Validate the signal actually exists — plot it, confirm seasonality and correlation are recoverable
- GCP budget alerts configured
- **Academic:** `01-proposal-business-case.md` (due 09-27); weekly status report

### Sprint 2 (weeks 3–4, 2026-09-28 to 10-11) — First vertical slice
**Increment:** Ask a natural-language incident question; the orchestrator routes it over A2A to the reporting agent, which answers through the incidents MCP server; an e2e test confirms the figures match an independent SQL computation. *(Reworded at planning, 2026-09-25: the QA agent is Sprint 4.)*
- MCP server #1 (incidents) with scoped tools + dedicated DB role
- Reporting agent + A2A Agent Card; question parsing per ADR-046
- `packages/llm` (429 handling, token metering)
- Minimal orchestrator: classification and routing to a single agent
- **Academic:** `02-requirements-analysis.md` (due 10-04; completed in Sprint 1); weekly status reports

*This is the most important sprint. It proves the entire MCP → A2A → orchestrator path on the simplest possible task, while there's still time to be wrong about the stack. Everything after is repetition and refinement.*

### Sprint 3 (weeks 5–6, 2026-10-12 to 10-25) — Analytical agents
**Increment:** All three specialists working; forecast beats a naive baseline or the gap is documented.
- MCP servers #2 and #3, forecast agent + regression, sentiment agent + confidence scoring
- Orchestrator routes across all three
- Golden set and labelled routing set (ambiguous, multi-domain, out-of-scope, technician-level), feeding `05`
- Fill `security-model.md` while drafting `04`; draft `05` in week 2 (10-19 to 10-25)
- **Academic:** `03-planning-management.md` and `04-design-solution-architecture.md` (both due 10-18); weekly status reports

### Sprint 4 (2026-10-06 to 10-25, three weeks; re-baselined, ADR-082) — Verification
**Increment:** QA agent operational with all three verification strategies; measurable catch rate.
- QA agent, bounded retry loop, escalation path
- Fault injection harness for QA catch-rate measurement
- Minimal Cloud Run deploy of the reporting slice (orchestrator and `agent_reporting` with `mcp_incidents` as its sidecar) with Cloud SQL, pulled forward to 2026-10-12 to 10-14 and timeboxed to 3 days; revision-serving check; stop rule at the end of 10-14 per ADR-045 and ADR-078. The deploy comes first in Sprint 4, then the QA build
- **Academic:** weekly status reports (`05` and `06` fall in Sprint 5)

### Sprint 5 (2026-10-12 to 10-25; re-baselined, ADR-093) — Interface & evaluation
**Increment:** Deployed system with a working UI; routing accuracy reported with failure analysis.
- Routing eval harness + failure-case analysis
- FastAPI gateway + thin React UI (a static export served by the gateway, ADR-080)
- Extend deployment to all services; complete Cloud SQL migration; **verify revision promotion on every deploy**
- **Academic:** weekly status reports (`05` and `06` fall in Sprint 6)

### Sprint 6 (2026-10-26 to 11-08; re-baselined, ADR-093) — Hardening & delivery
**Increment:** Production-grade checklist closed out; demo rehearsed.
- Observability, CI/CD completion, graceful degradation, load/latency testing (latency for a handful of concurrent users; no throughput target)
- Production-grade checklist (§7) audited item by item
- Evaluation report (`docs/evaluation-report.md`) from the Sprint 5 eval runs, presentation, demo rehearsal (ADR-044)
- **Academic:** `05-test-scenarios.md` (due 11-01); `06-production-support.md` (due 11-08, Sprint 6's last day); weekly status reports (the last covers the week ending 11-22, the course's date). The final submission (2026-12-05) falls in the buffer.
- *2026-10-16 (S6-A1; owner-decided 2026-10-16; assistant-drafted.)* **Dates superseded by ADR-109:** Sprint 6 runs 2026-10-15 to 10-25 (the header above says 10-26 to 11-08), and `05` and `06` are due 11-01 and 11-08, inside the buffer.

**Buffer, 2026-11-09 to 12-05 (re-baselined, ADR-093; ADR-082 set the earlier dates).** Sprint 6 is planned hardening and delivery work, and the buffer is the almost four weeks after it. The buffer stays buffer: using it for scope is decided at the **Sprint 6 close** under the working agreement, never by default (*updated 2026-10-14*: it read "Sprint 5 close" here; ADR-106 moves the decision to the Sprint 6 close, and Sprint 6.5, if any, runs about 2026-11-09 to 11-29). Scope expansion (broader capability within the existing three domains — not new agents, not the research agent) still requires being genuinely ahead at the Sprint 5 boundary.

*2026-10-16 (S6-A1; owner-decided 2026-10-16; assistant-drafted.)* **Superseded by ADR-109:** the buffer runs 2026-10-26 to 12-05, and a Sprint 6.5, if any, can start 10-26; nothing from it deploys before `06` is submitted.

---

## 11. Repository Layout

*Updated 2026-10-16 (S6-P1): the layout below gains `docs/production-grade-audit.md`, the item-by-item audit of section 7 (criteria, evidence, verdicts, the fresh-clone record, the deployed-state appendix). It sits beside `security-model.md` and `evaluation-report.md` in `docs/`. The tree below is otherwise unchanged.*

Monorepo, separate service processes. A uv workspace: `uv.lock` pins every dependency, and local development, CI and the service images all install from it with `uv sync --locked` (ADR-047).

```
agentic-service-ops/
├── README.md                      # architecture diagram, clean-machine setup
├── pyproject.toml                 # uv workspace root
├── uv.lock                        # every dependency pinned (ADR-047)
├── docker-compose.yml             # full local stack incl. Postgres
├── Makefile                       # make dev / test / eval / deploy
├── .env.example
├── .github/workflows/ci.yml
│
├── docs/
│   ├── architecture.md
│   ├── security-model.md           # seeded from data-dictionary §7 (2026-09-30); complete as of 2026-10-04 (controls marked built or planned)
│   ├── evaluation-report.md        # stub: append-only Limitations log kept during the build; report written in Sprint 6 (ADR-044)
│   ├── data-dictionary.md
│   ├── risk-register.md            # updated every sprint boundary
│   ├── requirements-traceability.md # one row per FR and NFR in 02: status and evidence; unrecorded gaps; re-checked at every sprint close
│   ├── sprint-log.md               # planning, review, retro per sprint
│   ├── decisions-log.md            # ADR — single running file for architectural decisions
│   └── academic/                   # course deliverables (numbered, due dates in §10)
│       ├── 00-Weekly-Status-Reports.md        # rolling weekly report, maintained by Eric only
│       ├── 01-proposal-business-case.md       # submitted; reference copy kept factually in sync
│       ├── 02-requirements-analysis.md        # submitted; reference copy kept factually in sync
│       ├── 03-planning-management.md
│       ├── 04-design-solution-architecture.md
│       ├── 05-test-scenarios.md
│       └── 06-production-support.md
│
├── infra/
│   ├── terraform/                  # stretch goal, buffer only (ADR-061): Cloud Run, Cloud SQL, IAM, Secret Manager
│   └── cloudbuild/                 # build + deploy triggers (not just image push)
│
├── deploy/                         # Cloud Run deploy drafts (ADR-081): v2 service definitions, cloudbuild.yaml,
│   │                               # render.py / deploy_service.py / verify.py, README runbook
│   └── cloudrun/                   # orchestrator.yaml, reporting.yaml (agent + mcp_incidents sidecar)
│
├── data/
│   ├── generator/                  # synthetic data generation from known params
│   │   ├── parameters.py           # the ground truth of this synthetic world
│   │   ├── build_corpus.py         # one-off: LLM writes feedback_text (ADR-030)
│   │   ├── prompts/                # versioned generator + judge prompts (generator_v4.txt, judge_v4.txt)
│   │   ├── experiments/            # model bake-off, prompt rounds, corpus test batch (evidence)
│   │   ├── corpus/                 # committed: feedback_text.jsonl, provenance.json, rejected.jsonl
│   │   │   └── work/               # gitignored: stage files, raw responses, request counts
│   │   ├── reference_data.py       # committed name, place, timezone and note-phrase lists (ADR-042)
│   │   ├── generate.py             # reads the frozen corpus; never calls an API
│   │   ├── load.py                 # one-transaction reload into Postgres as app_generator (ADR-042)
│   │   ├── validate.py             # confirms signal is recoverable; rechecks corpus integrity
│   │   └── validation/<date>/      # committed validate.py output: report.json, plots, spot_check.csv
│   └── migrations/                 # Alembic — identical local ↔ Cloud SQL
│
├── ml/                             # offline training, never deployed (ADR-062)
│   ├── sentiment/                  # fine-tunes BERT on sentiment_labels; TF-IDF baseline (ADR-059)
│   │   ├── splits/                 # split_v1 + hashed manifest, committed before training (ADR-064)
│   │   ├── config.py               # pinned bert-base-uncased revision, max_length 64, fixed recipe (ADR-065)
│   │   ├── train_bert.py           # plain PyTorch loop; atomic per-epoch checkpoints to models/; --resume (ADR-065)
│   │   ├── export.py               # selected checkpoint -> models/sentiment/bert_v1 + manifest; reload check (ADR-066)
│   │   ├── calibrate.py            # temperature scaling, ECE, review threshold τ; validation only (ADR-066)
│   │   ├── predict_bert.py         # bert_v1 predictions with calibrated probabilities and review flags (ADR-066)
│   │   └── artifacts/              # committed manifests: file SHA-256s, T and τ (bert_v1.manifest.json)
│   └── forecast/                   # weekly volume model (ADR-058, ADR-069, ADR-070)
│       ├── data.py                 # weekly series as app_train, total + each service_type, series SHA-256
│       ├── model.py                # trend + year-end indicator + K harmonics (AICc), RLM refit, intervals, 26-week cap
│       ├── baseline.py             # seasonal naive (52 weeks earlier)
│       ├── metrics.py              # MAPE/RMSE by band, coverage; ADR-070 gate (gate_v1 kept for ADR-069's record)
│       ├── evaluate.py             # folds A/B and the headline holdout, once per model
│       ├── ledger.py               # append-only holdout ledger (evals/results/forecast/test_ledger.jsonl)
│       ├── export.py               # volume_v2 refit -> models/forecast/volume_v2 + manifest; reload check
│       ├── serving.py              # ADR-071 serving verdicts into the manifest (no refit)
│       └── artifacts/              # committed manifest: file hashes, fold B and holdout errors, gate and serving verdicts
│
├── models/                         # gitignored: local copies of versioned artifacts, mounted by compose (ADR-062)
│
├── packages/                       # shared libraries
│   ├── db_models/                  # SQLAlchemy models, 23 vocabularies, §7 access matrix (ADR-026)
│   ├── common/                     # config, structured logging, trace IDs, errors
│   ├── a2a_core/                   # Agent Card helpers, task lifecycle client/server
│   ├── llm/                        # the one LLM client: Gemini, free by default, typed errors, metering (ADR-048)
│   ├── forecast_runtime/           # the forecast prediction path, numpy only, shared by ml/forecast and mcp_volume (ADR-072)
│   └── schemas/                    # Pydantic contracts shared across services
│
├── services/
│   ├── orchestrator/ # intent classification + A2A routing
│   │   └── prompts/ # versioned routing prompts (route_v1.md, route_v2.md, route_v3.md the default, given the as-of date); version + hash logged per decision
│   │
│   ├── agent_reporting/ # deterministic figures; one LLM call parses the question (ADR-046; prompt parse_v4, ADR-086)
│   │   └── prompts/ # versioned parsing prompt (parse_v1.md); dates resolve as of REPORTING_AS_OF_DATE (ADR-050)
│   │
│   ├── agent_sentiment/ # one LLM call parses the question; templates render figures from mcp_feedback;
│   │                    # trend.py (ADR-068's two-proportion rule); never sends a comment to an LLM
│   │   └── prompts/ # versioned parsing prompt (parse_v1.md); dateless trend questions default to 6 months
│   │
│   ├── agent_forecast/ # one LLM call parses the question; period-to-weeks rules in code (ADR-072); templates
│   │   └── prompts/ # versioned parsing prompt (parse_v1.md): bare months and quarters mean their next occurrence
│   │
│   ├── agent_qa/ # figures verified without a model; one model call checks interpretation (ADR-056)
│   │
│   ├── mcp_incidents/ # scoped tools + own DB role (app_reporting). Tools: get_incidents_by_date_range,
│   │                  # get_incident_rate, get_sla_compliance, get_first_time_fix_rate (§6 metrics;
│   │                  # group_by account | region | service_type | technician; rates as Decimal strings;
│   │                  # optional technician_id, region, account_id), find_technician, find_account,
│   │                  # get_repeat_visit_drivers (ADR-073, ADR-086)
│   ├── mcp_feedback/ # sentiment from stored bert_v1 predictions, own DB role (app_sentiment; ADR-062, ADR-067).
│   │                 # Tools: get_sentiment_summary, get_feedback_examples. Unscored comments are
│   │                 # scored on demand (cap 250, newest first); backfill.py scores the rest.
│   │                 # Model loads on first need; artifact hashes are verified at start-up.
│   ├── mcp_volume/ # volume_v2 forecasts and weekly history, own DB role (app_forecast; ADR-062, ADR-072).
│   │               # Tools: get_volume_forecast, get_order_volume_history. Served-only numbers
│   │               # (ADR-071); artifact hashes verified at start-up; numpy only, no training code.
│   └── api_gateway/ # FastAPI BFF for the UI
│       └── (each service: Dockerfile, pyproject.toml, src/, tests/)
│
├── web/                            # thin React/Next.js UI
│
├── evals/
│   ├── routing/
│   │   ├── seed_v1.jsonl           # 28 hand-labelled questions (clear, ambiguous, out_of_scope, multi_domain); seeds the Sprint 3 set
│   │   ├── routing_v1.csv          # 18 owner-written questions (ambiguous, near_miss, technician); the human-edited source
│   │   ├── routing_v1.jsonl        # routing_v1.csv converted for run_seed.py
│   │   ├── seed_v2.jsonl           # seed_v1 relabelled under ADR-075 (ambiguous vs underspecified) plus 3 new items; 31 questions
│   │   ├── routing_v2.jsonl        # routing_v1 relabelled under ADR-075; each relabel keeps expected_v1 and states its reason
│   │   ├── run_seed.py             # live: runs a set (--file, default seed_v1) through the orchestrator's Router; --model, --prompt for comparisons (ADR-049, ADR-075)
│   │   └── README.md               # composition, labelling rule and the judgement calls behind ambiguous labels
│   ├── forecast/                   # backtest vs. seasonal-naive baseline
│   ├── sentiment_parse/            # parse_v1.jsonl: 14 labelled questions for the sentiment agent's parse; run.py (k runs, free key)
│   ├── forecast_parse/             # parse_v1.jsonl: 14 labelled questions for the forecast agent's parse; run.py
│   ├── reporting_parse/            # parse_v3.jsonl (16) and parse_v4.jsonl (28) labelled questions for the reporting agent's parse; run.py, gate.py (ADR-086)
│   ├── golden/                     # golden set v1, blind until Sprint 5 (ADR-074)
│   │   ├── golden_v1.jsonl         # 36 items: 10 owner-written (verbatim), 26 drafted; routes, behaviour, outcomes, must/must_not
│   │   ├── golden_v2.jsonl         # v1 with G35 expecting intent_ambiguous and G01/G16 scored on AskResponse.reason (ADR-075)
│   │   ├── schema.py               # the item contract
│   │   ├── oracles.py              # expected figures: fresh SQL as app_eval, scipy/statsmodels; forecast via forecast_runtime
│   │   ├── build_expected.py       # Postgres and local files only -> golden_v1.expected.json + golden_v1.manifest.json (hashes)
│   │   └── golden_v1/_v2 .expected.json and .manifest.json (v2's manifest states why v2 exists)
│   ├── sentiment/                  # scored against sentiment_labels holdout
│   │   ├── score.py                # the one scorer for every sentiment model; reads as app_eval (ADR-064); ECE and flags (ADR-066)
│   │   ├── compare.py              # paired bootstrap + McNemar between two models on test; its own ledger line (ADR-065)
│   │   └── latency/                # throwaway CPU-limited container + harness for the latency proxy (ADR-065)
│   ├── qa/                         # fault injection + catch rate
│   └── results/                    # dated eval runs — evidence for the evaluation report (ADR-044)
│       └── sentiment/test_ledger.jsonl  # append-only: one line per test scoring, once per model (ADR-064)
│
└── tests/
    ├── unit/                       # offline contract, generator and corpus tests
    ├── integration/                # live grants suite (needs a migrated Postgres)
    ├── e2e/                        # compose stack: container isolation; checkpoint e2e (live, calls Gemini)
    ├── live/                       # one real free-tier Gemini call (RUN_LIVE_LLM=1)
    └── fixtures/gemini_errors/     # real, redacted Gemini error bodies (ADR-048)
```

**Notes on the layout:**

- Trained artifacts are not source. They are versioned in Cloud Storage; Cloud Build pulls a pinned version into the MCP server image, and locally compose mounts the gitignored `models/` folder (ADR-062). A transformer checkpoint can exceed 100MB; it has no business in git history. `ml/sentiment/` and `ml/forecast/` produce the artifacts — run deliberately, never deployed, not something any agent triggers.
- **Note 2026-10-12 (ADR-098; the bullet above is unchanged):** the six `models/forecast/volume_v2/*.json` parameter files are the exception: they are committed and baked into the `mcp_volume` and `agent_qa` images, hash-checked against the manifest. The sentiment weights still follow ADR-062, and have no path into an image yet (R-19).
- **Note 2026-10-12 (ADR-100; the two bullets above are unchanged):** the sentiment weights still follow ADR-062 for local scoring and the offline backfill, but the *deployed* `mcp_feedback` does not carry them: it runs in scoring mode `stored_only` from a weight-free image target and answers from predictions stored by the offline backfill, failing closed on a gap. A bucket is needed only when the batch-scoring job for growing data is built (Sprint 6 backlog, portfolio value).
- `data/generator/corpus/` is committed, unlike trained-model artifacts: it is the frozen `feedback_text` corpus and its provenance record, written once by `build_corpus.py`. `generate.py` reads it and never calls an API, so a normal generation run is reproducible from the seed alone (ADR-030).
- **Every A2A data part is validated against a `packages/schemas` model on receipt.** The A2A v1.0 SDK carries data parts as protobuf `Value`s, which turn integers into floats (344 arrives as 344.0); validating against the shared model restores the types and rejects a mismatched shape before any figure is passed on (ADR-047). For the same reason, `Decimal` money values travel as strings, never floats.
- `packages/llm/` is the one client every agent uses for model calls (ADR-048): `LLMClient.generate(prompt, *, model=None, response_model=None, trace_id)` returns an `LLMResult` with the text, the Pydantic-parsed object when `response_model` is given, tokens, list-price cost, latency and attempts. It uses the free key by default. Paid calls need `LLM_MODE=paid`, their own key, a request cap and a spend cap, checked at startup. A per-minute 429 waits the delay the error states, within `LLM_MAX_RETRY_WAIT_S`. A daily 429 raises `LLMDailyQuotaExhausted` at once, billing and permission errors raise `LLMAuthError`, and 5xx errors get a short bounded retry; all inherit from `LLMError`. Every call logs one JSON line (trace id, model, mode, tokens, cost, latency, attempts, outcome), costed from `llm/prices.toml`, which records each price's source and date. The client keeps per-process running totals. It exists to keep the provider swap cheap and to centralize cost metering, both budget requirements from §9. One provider sits behind a narrow interface: the transport is the only code that touches the SDK.
- Prompts are files, not strings in code: `services/<service>/prompts/<name>_v<N>.md`, shipped inside the installed package and loaded by `llm.prompts.load_prompt`. The file name is the version, and a 12-character content hash catches an edit made without a version bump. Both are logged with every decision or parse, so a result is traceable to its exact prompt.
- `evals/results/` being version-controlled and dated matters: the evaluation report's results section (ADR-044) should cite real dated runs, not numbers retyped from memory.
- `docs/decisions-log.md` is where the "why" lives. Given that a large share of this project's interview value is architectural reasoning rather than code, this is arguably the highest-value file in the repo.
- Each service owns its Dockerfile and tests. Resist the urge to centralize — it undermines the "these are independently deployable peers" claim.
- Per-ADR files were deliberately collapsed into one running `decisions-log.md` — a folder-per-decision only pays for itself with multiple contributors, and this is a solo project.

### Companion files for the Claude Project

This document is the standing context. Alongside it:

| File | Purpose |
|---|---|
| `architecture.md` | This file — architecture, constraints, decisions |
| `sprint-log.md` | Sprint planning, review, retro entries |
| `risk-register.md` | Risks, likelihood/impact, mitigations, status |
| `decisions-log.md` | Running ADR summary — single file, `docs/decisions-log.md` |
| `data-dictionary.md` | Schema, fields, generation parameters |

Keep this context file updated as decisions change. A stale context document is worse than none — it will confidently mislead.

---

## 12. Open Decisions

**Schema decisions are now settled** — see the decisions log in `data-dictionary.md` §10 (table split, BIGINT keys, skills join table, SLA snapshotting, forecast target, sentiment distribution, enum lock, severity coupling).

Remaining:

- [x] Reconcile the milestone plan against the course calendar — done 2026-09-25: actual deliverables and due dates mapped to sprints in §10 (R-09)
- [ ] Check each deliverable's rubric content when drafting starts (R-09)
- [x] Final repo/project name — `agentic-service-ops` (closed 2026-09-25)
- [x] Sentiment approach — fine-tuned transformer classifier (BERT) trained on `sentiment_labels` (ADR-024)
- [x] Specific model/provider selection per agent tier — Flash-Lite for all agents during development (ADR-029); confirmed for the orchestrator on the routing seed set (ADR-049)
- [x] Historical data window and granularity for the forecast — 36 months, weekly, univariate (ADR-018)
- [x] Whether the UI supports conversational follow-up or single-shot intents — single-shot committed; multi-turn only as a scope expansion decided at the Sprint 4 boundary (ADR-031)
- [x] Confirm what the Google AI student credits actually cover and their expiry — confirmed not available; runtime moved to the free tier (ADR-029)
- [ ] Whether to route the QA agent to a stronger model late in the project as a measured comparison — a Sprint 5 QA comparison of Flash-Lite (baseline) and `gemini-3.1-pro-preview` on the paid, spend-capped project (ADR-029, ADR-041); optional, buffer only (ADR-056)
- [ ] Sprint ceremony cadence and whether the instructor expects to see sprint artifacts at specific checkpoints *(partly known: a weekly status report is due every week through 2026-11-22)*

---

## 13. Working Agreement for This Project

- **Frank, direct feedback over encouragement.** Flag weak reasoning, scope creep, and hand-waving explicitly.
- Push back on architectural decisions that are fashionable rather than justified.
- When something is deferred or cut, document *why* — the reasoning is a deliverable.
- Distinguish what's genuinely required at this scale from what's demonstrated deliberately for portfolio value. Never let the two blur in the writeup.
- Protect the schedule buffer. Scope expansion requires being genuinely ahead, not optimistic.
