# Agentic Service Operations Intelligence Platform

**Ask operations questions in plain English and get answers you can trust: a multi-agent system in which no language model produces a figure, and a separate agent independently recalculates each one before you see it.**

## What it does

Organisations without a dedicated analytics team often answer operational questions from intuition or a stale report, because every real answer waits on an analyst. This system lets an operations leader type a question and get a checked answer without waiting on an analyst. It handles three kinds of question: **incidents and service quality** (for example, SLA compliance in a region last month), **customer sentiment** (is negative feedback rising, and what do the comments say), and **expected demand** (how many requests to plan for over the coming weeks). It runs over a synthetic field-service dispatch database, and every answer shows how it was interpreted, whether its figures were checked, and the journey the question took through the system.

<table>
  <tr>
    <td width="50%"><img src="docs/screenshots/demo-session-2026-10-30/01-sla-answer.png" alt="An answer card: SLA compliance in the Northeast last month is 88.13%, with the question as interpreted and a line saying the figures were checked."></td>
    <td width="50%"><img src="docs/screenshots/demo-session-2026-10-30/02-sla-journey.png" alt="The answer journey for the same question: the gateway, the router, the reporting agent and its tool server, the QA agent, and a timeline of each step."></td>
  </tr>
</table>

*Screenshots from October 2026; the interface has had small updates since.*

## How it works, and why

- **Language models only route and read the question.** Every figure comes from SQL and every date from code, so there is no number for a model to invent.
- **A separate QA agent checks the figures.** It recalculates them with its own queries; an answer it cannot check is shown marked "not verified" rather than passed off as checked.
- **Least privilege is enforced by the database.** Each agent reads only the tables and columns it needs through its own database role, and none of them can read customer contact details.
- **Agents talk over A2A, and each specialist reaches its data through its own scoped MCP tool server.** No agent has a general-purpose database connection.
- **Evaluations are written down before they run, and failed results stay on record.** Pass marks are committed first, and a failed attempt is reported as a failure, not quietly replaced.

## Architecture

```mermaid
flowchart LR
    U["Browser<br/>invite link, then session cookie"]

    subgraph CR["Cloud Run, us-central1"]
        GW["ops-gateway<br/>FastAPI + static UI<br/>the only public service"]
        ORC["ops-orchestrator<br/>route + QA loop<br/>120 s deadline, breakers, cost cap"]
        QA["ops-qa<br/>QA agent<br/>recomputes with its own SQL"]
        subgraph REP["ops-reporting"]
            AR["agent_reporting"]
            MI["mcp_incidents"]
        end
        subgraph SEN["ops-sentiment"]
            AS["agent_sentiment"]
            MF["mcp_feedback<br/>stored predictions"]
        end
        subgraph FCT["ops-forecast"]
            AF["agent_forecast"]
            MV["mcp_volume<br/>regression forecast"]
        end
    end

    DB[("Cloud SQL ops-db<br/>PostgreSQL 16<br/>stopped between sessions")]
    GEM["Gemini API<br/>Flash-Lite"]

    U -->|HTTPS| GW
    GW -->|"ID token"| ORC
    ORC -->|A2A| AR
    ORC -->|A2A| AS
    ORC -->|A2A| AF
    ORC -->|"A2A: draft, then verdict"| QA

    AR -->|"MCP, localhost"| MI
    AS -->|"MCP, localhost"| MF
    AF -->|"MCP, localhost"| MV

    MI -->|app_reporting| DB
    MF -->|app_sentiment| DB
    MV -->|app_forecast| DB
    QA -->|app_qa| DB

    ORC -.-> GEM
    AR -.-> GEM
    AS -.-> GEM
    AF -.-> GEM
    QA -.-> GEM
```

- Solid edges are requests (HTTPS, A2A, MCP, SQL); dotted edges are model calls. The gateway and the three MCP servers make none.
- The orchestrator owns the QA loop: specialists return drafts to it and never call QA themselves. Each MCP server runs beside its agent, reached over localhost, and holds only its own database role's credential. QA has no tool server and reads with its own role.
- Only the gateway is open to the public (people sign in with an invite link). Every other service requires an identity token from its caller. No agent's database role has a grant on the customer contacts table, so contact details never reach a model.
- This is the deployed layout. Locally, Docker Compose runs each MCP server as its own container.

## Results at a glance

All figures are from the committed evaluation records, on synthetic data. [The evaluation report](docs/evaluation-report.md) has the method, the sources and the failures behind each row; [the requirements traceability](docs/requirements-traceability.md) has the evidence for each requirement.

| Measure | Result | Caveat |
|---|---|---|
| Requirements | 15 met, 8 partly met, 1 open, 3 optional and not planned (27 in all) | The open one is handling ambiguous questions |
| Sentiment classifier, test score (macro F1) | 0.9713, against 0.9431 for a TF-IDF baseline | Scored against synthetic labels, so it overstates real-world accuracy |
| Demand forecast, holdout error | 8.8%, against 14.8% for seasonal naive (last 26 weeks) | One holdout period, synthetic data |
| QA catch rate on seeded faults | 219 of 223 (98.2%) | An upper bound: the faults were written by the same author as the QA checks, not independently. Misreadings of the question passed the figure checks (0 of 71 caught) |
| Response time | Warm median about 2.6 s; a typical cold first answer about 51 s | Single rehearsal sessions, not rates; warm needs the services kept running |
| Cost per question | Under $0.002 (about $0.0016 to $0.0017 on average) | Model calls at list price, not a bill; excludes hosting |
| Production-grade checklist | 11 of 12 items ticked | The twelfth (retries, timeouts, circuit breakers) is tested offline; no breaker has been seen to open live |

## Limitations

- **The data is synthetic**, and so are the sentiment labels. Accuracy figures say little about how the models would do on real customers' words.
- **Ambiguous questions are only partly handled.** This is the one requirement not met: the system asks you to rephrase most ambiguous questions and best-fits the rest, and it falls short of its pass mark.
- **The check that the question was understood is advisory.** QA verifies the figures for the question as the system read it; if the question was misread consistently, the figures can be checked and still answer the wrong question. The answer shows its reading so you can see it.
- **The evaluation sets were generated by a model**, not written by hand, so they reflect what a model thought to ask.
- **The first answer after the system has been idle can take about 50 seconds**, while services start in turn.

## Tech stack

- **Backend:** Python 3.12, FastAPI, the A2A and MCP SDKs; Pydantic contracts shared between services; Alembic migrations.
- **Data:** PostgreSQL 16 (Cloud SQL in deployment, Docker locally).
- **Models:** Gemini Flash-Lite for routing, parsing and reading questions; a fine-tuned BERT classifier for sentiment; a regression model for demand forecasts.
- **Front end:** Next.js, built as a static export and served by the gateway.
- **Platform:** Cloud Run, Cloud Build, Secret Manager; dependencies pinned with `uv`.

## Repository layout

```
packages/               shared code: db_models (models, vocabularies, access matrix), common
                        (JSON-line logging, trace IDs), schemas, a2a_core, llm (model client with
                        retries, breakers and spend caps), periods, forecast_runtime
services/               the orchestrator, the gateway, three specialist agents, the QA agent and
                        three MCP tool servers
web/                    the single-screen Next.js front end
data/migrations/        Alembic migrations, identical for local Postgres and Cloud SQL
data/generator/         parameters, the frozen comment corpus, the generator, loader and validation
ml/                     sentiment classifier and volume forecast training
models/                 the serving forecast model files
evals/                  evaluation sets, harnesses and dated results
deploy/                 Cloud Run definitions, the build trigger, runbooks, the verify script
infra/                  placeholders for infrastructure code (empty; the cloud setup is in deploy/)
ops/                    the alert definition for degraded answers
scripts/                invite management, builders for the web data pages, session helpers
tests/                  unit, integration (live grants, MCP figures), end-to-end (opt-in)
docs/                   design, evaluation, audit and decision records (see the map below)
.github/workflows/      CI
docker-compose.yml      the full local stack
```

## Running it locally

You need Python 3.12 and [uv](https://docs.astral.sh/uv/); the database steps also need Docker. The commands use Windows paths (`.venv\Scripts\python`); on macOS or Linux use `.venv/bin/python`. On Windows, clone to a short path such as `C:\asops`, because some dependency paths exceed the 260-character limit in a deep one.

```
uv sync --locked --all-packages --all-extras --python 3.12

# Offline unit tests: no Docker, no key, no model weights
.venv\Scripts\python -m pytest tests/unit services -q

# Database layer: copy .env.example to .env and fill it in, then
docker compose up -d postgres
.venv\Scripts\python -m alembic upgrade head
.venv\Scripts\python data/generator/load.py --corpus data/generator/corpus/feedback_text.jsonl
.venv\Scripts\python data/generator/validate.py
.venv\Scripts\python -m pytest tests/integration -q
```

Compose checks the whole `.env`, so give `GOOGLE_AI_API_KEY` any placeholder value for the database-only steps. Running the full stack so that questions are answered needs a real Gemini API key and the sentiment model weights, which are not distributed with this repository. [docs/local-development.md](docs/local-development.md) covers the full stack, recovering the local Docker environment, and a walk through the database permission boundaries.

## Tests and CI

GitHub Actions ([ci.yml](.github/workflows/ci.yml)) runs on every push and on pull requests to `main`: lint and format checks with `ruff`; the offline unit suite (about 3,000 tests); and the integration suite, which runs the migrations and `alembic check` against a PostgreSQL 16 service container, loads the dataset, and then probes every database role for every table and column against the access matrix (about 1,100 tests). On pull requests a fourth job builds the UI in the gateway's image (install, helper tests, the static export, `npm audit`) and runs the gateway tests against the real export. Nothing in CI calls a model or needs a secret. Test counts are as of December 2026; `main` is protected and requires these checks to pass (read from the branch protection settings on 2026-11-11).

## Deployment

The six services run on Cloud Run over one Cloud SQL instance, with credentials in Secret Manager mounted only into the container that needs them. A Cloud Build trigger deploys on a push to `main`; it is kept disabled except during a deploy session, and the images its steps use are pinned by digest. The pipeline ends with a verification step that checks the deployed state (who may invoke each service, its service account, that it serves the new revision) and asks one live question before the build counts as passed. Access is by invite link only, and the database is stopped between sessions. The runbooks are in [deploy/](deploy/): [the deploy guide](deploy/README.md), [the full-system runbook](deploy/RUNBOOK_V.md), [the access runbook for reviewers](deploy/RUNBOOK_GRADING.md) and [the demo runbook](deploy/RUNBOOK_DEMO.md).

## Documentation map

- [docs/architecture.md](docs/architecture.md): the design, agent by agent: data flow, the layers of defence, the definition of production-grade, and the evaluation strategy.
- [docs/decisions-log.md](docs/decisions-log.md): why each design decision was made, with the alternatives considered. Entries are superseded, never rewritten.
- [docs/data-dictionary.md](docs/data-dictionary.md): every table, column and controlled vocabulary, and which database role may read what.
- [docs/security-model.md](docs/security-model.md): each security control, marked built or planned, with its evidence.
- [docs/evaluation-report.md](docs/evaluation-report.md): how each part was measured, the results, and what failed.
- [docs/requirements-traceability.md](docs/requirements-traceability.md): every requirement with its status and evidence.
- [docs/production-grade-audit.md](docs/production-grade-audit.md): the production-grade checklist audited item by item, with the criteria written before the evidence.
- [docs/risk-register.md](docs/risk-register.md): risks and known limitations, each with a status and dated updates.
- [docs/sprint-log.md](docs/sprint-log.md): what was planned, shipped and changed, sprint by sprint.
- [docs/deploy-window-log.md](docs/deploy-window-log.md): a record of each deploy session: what ran, what was observed, what it cost.
- [docs/local-development.md](docs/local-development.md): the full local setup, the local stack, environment recovery, and the permission-boundary walkthrough.
- [docs/final-pass-checklist.md](docs/final-pass-checklist.md): the checklist for the final read-through of the evaluation report.
- [docs/session-plan-2026-10-17.md](docs/session-plan-2026-10-17.md): the run sheet for the first hands-on verification session.
- [docs/ui-claims-2026-10-22.md](docs/ui-claims-2026-10-22.md): each claim the interface makes about itself, with the document that supports it.
- [docs/audits/](docs/audits/): a read-only audit of the whole project (2026-11-11).
- [docs/academic/](docs/academic/): the project's written documents: proposal and business case, requirements, planning, design, test scenarios and production support.
- [docs/screenshots/](docs/screenshots/): interface screenshots, by date.

## Notes

- All data is synthetic and describes no real company or person.
- Built as a Northwestern University capstone project.
- **Live demo on request:** the system is invite-only and its database is stopped between sessions, so there is no public link. Contact me on **[LinkedIn](https://www.linkedin.com/in/eric-serrano-exec/)**.
- MIT licence; see [LICENSE](LICENSE).
