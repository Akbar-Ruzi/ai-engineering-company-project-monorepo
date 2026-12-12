# Tech Context: HealthCore monorepo

> **Memory bank: technical context.** Read this at the start of every session (see `AGENTS.md`).
> Business context lives in [`projectbrief.md`](./projectbrief.md). Current status lives in [`progress.md`](./progress.md).
> Every statement here can be traced to a file in this repo or to the template's root `README.md`. Anything not yet decided is marked **Not decided**. Do not fill those gaps by guessing: ask the developer.

---

## 1. Repository

| Item | Value |
|---|---|
| Repo type | Monorepo, forked from the official template `4GeeksAcademy/ai-engineering-company-project-monorepo` |
| Remotes | `origin` = the developer's fork · `upstream` = the 4Geeks template |
| Default branch | `main` |
| Branch naming | One feature branch per milestone/task, e.g. `feature/agent-memory-bank` (this milestone) |
| Delivery | Pull Request from the feature branch into **`main` of the fork** (not the upstream). Merge only after approval |

---

## 2. Stack and tooling (what exists today)

Sources: `.devcontainer/devcontainer.json`, `.devcontainer/post-create.sh`, root `README.md`.

| Area | What the repo defines |
|---|---|
| Dev environment | Dev container image `mcr.microsoft.com/devcontainers/universal:2`, user `codespace`. Python and Node come from this image; **versions are not pinned in the repo** |
| Python tooling | `pip` + **uv** (installed by `post-create.sh`, which then runs `uv sync`) |
| JS/TS tooling | **pnpm** via corepack (enabled by `post-create.sh`) |
| Containers | **Docker** via the mounted host socket (`/var/run/docker.sock`) |
| Forwarded ports | 3000, 8000, 5678 (their use is **not documented** in the repo) |
| Backend (planned) | **FastAPI**: the root README describes `services/` as "one centralized FastAPI backend for the whole company" |
| Shared types | `packages/shared/` → `@repo/shared-types` (`types/index.ts` only has placeholder types `Id` and `BaseEntity`) |
| Frontend framework | **Not decided** |
| Database | **Not decided** |

### What does NOT exist yet (do not assume it does)
- No runnable apps, and no global scripts (root README: *"It does not include runnable apps or global scripts yet"*).
- No root `package.json`, `pyproject.toml`, or lockfiles, and no workspace runner.
- No `docker-compose.yml`, although the root README says it should live at the repo root once created.
- No formatter, linter, type checker, or test suite is configured.
- No CI configuration (no `.github/workflows/`).
- `.gitignore` is empty.

---

## 3. Monorepo folder map

Each top-level folder has **one responsibility**. Read a folder's `README.md` before adding anything to it.

### Application layer (required mapping for this project)

| Path | What goes here when created |
|---|---|
| `/uis` | Frontend projects |
| `./uis/website` | Public-facing corporate website (home `/`, brand and copy aligned with [`BRIEFING.md`](../BRIEFING.md)) |
| `./uis/backoffice` | Internal company app (own layout, separate from the public site; entry view on `/`) |
| `/services` | Backend APIs and services |

**No apps exist yet.** `uis/` and `services/` exist but contain only their READMEs; `uis/website`, `uis/backoffice`, and the FastAPI app are created in later milestones. Do **not** create a parallel frontend or API tree anywhere else (e.g. `/frontend`, `/backend`, `/api`, `/apps`, `/web`).

### All other folders (from the template's root README)

| Folder | Responsibility |
|---|---|
| `data/raw/` · `data/pipelines/` · `data/process/` · `data/eval/` | Source data → ETL jobs → clean outputs → quality/evaluation sets |
| `agents/` | Product AI agents, one subfolder each (start from `agents/_template/`) |
| `skills/` | Reusable product agent skills (e.g. the existing `skills/data-analysis/`) |
| `mcps/` | MCP servers that give AI access to systems and data |
| `workflows/` | n8n / scheduled automation and notifications |
| `packages/` | Versioned shared libraries (e.g. `@repo/shared-types`) |
| `shared/` | Schemas, templates, static assets |
| `docs/` | Cross-cutting architecture and decisions |
| `infra/` | Dockerfiles, deploy and cloud config, CI/CD |
| `scripts/` | One-off helper scripts |
| `internal/` | Internal developer CLIs and tools |

### `.agents/` is NOT `/agents` or `/skills`
- **`.agents/`** (`rules/`, `skills/`) = configuration that tells **coding agents** how to work in this repo.
- **`/agents`** and **`/skills`** = **product code**: agents and skills built *for HealthCore*.
They are different things. Never put coding-agent rules in `/agents` or `/skills`, and never put product code in `.agents/`.

---

## 4. Where HealthCore needs will live (cross-reference with `projectbrief.md`)

The intended location comes from the template's "Where should I put this?" guide. The exact subfolder is decided when each feature starts.

| Need (owner, from `projectbrief.md`) | Intended location |
|---|---|
| Central API unifying patient, appointment, billing, and staff data across both EHRs (Technology) | `services/` (FastAPI, one router/module per domain) |
| Unified patient record API (Clinical Operations) | `services/` |
| Dashboards: clinical ops, patient experience, billing, compliance, HR KPI, executive | `uis/backoffice` |
| Internal HR portal (People and Workforce) | `uis/backoffice` |
| Public corporate site | `uis/website` |
| Unified online booking platform for patients (Patient Experience) | `uis/` (**Not decided**: `website` vs a separate portal) + `services/` |
| Appointment reminders, Monday 7am weekly report, threshold alerts, denied-claim follow-ups | `workflows/` |
| Data pipeline feeding the dashboards | `data/pipelines/` → `data/process/` |
| No-show prediction model (22% no-show KPI), claims denial risk (14% denial KPI) | Data and evaluation in `data/`; **where the model is served is not decided** |
| HR chatbot, CEO natural-language assistant, AI documentation assistant | `agents/` |
| Semantic search / RAG over technical and compliance docs | `agents/` + `data/` |
| Shared domain types (e.g. patient, appointment, claim) | `packages/shared/` |

---

## 5. Decisions taken

| # | Decision | Why |
|---|---|---|
| D1 | `BRIEFING.md` at the repo root is the **source of truth** for company context | Milestone instruction |
| D2 | `CONTEXT.md` (and `CONTEXT.es.md`) is **left unchanged** as the template placeholder. Company context lives only in `BRIEFING.md` | The milestone instructions say to copy the briefing into `BRIEFING.md`; they take precedence over the template's `CONTEXT.md` note (developer decision, 2026-12-10) |
| D3 | No app is created in this milestone, only documented | Milestone: "does not ask you to create the apps" |
| D4 | `services/` follows the root README: **one centralized FastAPI app** with modules per domain. The subfolder name (e.g. `api/`) is **Not decided** | The root README recommends it; `services/README.md` says "one subfolder per service", and the two are reconciled by putting that single app in one subfolder |
| D5 | No real patient data (PHI) and no secrets in the repo; use synthetic or anonymized data only | HIPAA + UK GDPR (`projectbrief.md` §5); `data/raw/README.md` and `data/eval/README.md` |

---

## 6. Technical constraints

1. **Regulated data:** anything that will touch patient data must be designed for **both** HIPAA (US) and UK GDPR (UK).
2. **Two EHR platforms** (US and UK) that cannot talk to each other today. Integration work must handle both.
3. **No shared data layer, telemetry, or centralised logging exists** at HealthCore today. Do not assume any existing internal system or API is available to call.
4. **Only document or run what exists.** Do not reference tools, scripts, or commands that are not in the repo (see §2, "What does NOT exist yet").
