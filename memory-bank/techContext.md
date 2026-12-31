# Tech Context: HealthCore monorepo

> **Memory bank: technical context.** Read this at the start of every session (see `AGENTS.md`).
> Business context lives in [`projectbrief.md`](./projectbrief.md). Current status lives in [`progress.md`](./progress.md).
> Every statement here can be traced to a file in this repo or to the template's root `README.md`. Anything not yet decided is marked **Not decided**. Do not fill those gaps by guessing: ask the developer.

---

## 1. Decisions taken

| # | Decision | Why |
|---|---|---|
| D1 | `BRIEFING.md` at the repo root is the **source of truth** for company context | Milestone instruction |
| D2 | `CONTEXT.md` (and `CONTEXT.es.md`) is **left unchanged** as the template placeholder. Company context lives only in `BRIEFING.md` | The milestone instructions say to copy the briefing into `BRIEFING.md`; they take precedence over the template's `CONTEXT.md` note (developer decision, 2026-12-10) |
| D3 | No app is created in the AI-driven Engineering milestone, only documented | Milestone: "does not ask you to create the apps" |
| D4 | `services/` follows the root README: **one centralized FastAPI app** with modules per domain. The subfolder is **`services/api/`** (from Milestone 7) | The root README recommends it; `services/README.md` says "one subfolder per service", and the two are reconciled by putting that single app in one subfolder |
| D5 | No real patient data (PHI) and no secrets in the repo; use synthetic or anonymized data only | HIPAA + UK GDPR (`projectbrief.md` §5); `data/raw/README.md` and `data/eval/README.md` |
| D6 | `uis/backoffice` uses **Next.js** | Built that way in Milestone 7 |
| D7 | Python tests live in a top-level `tests/` folder | Kept from Milestone 7 (developer approved, 2026-12-12) |
| D8 | The supplier briefing lives in `docs/suppliers/supplier-directory-briefing.md`, copied word for word. It is the source of truth for supplier business rules (`projectbrief.md` §7) | `BRIEFING.md` is protected and covers only the company; `docs/` already exists, so no new top-level folder (developer approved, 2026-12-16) |
| D9 | **One shared TinyDB file**, path from the `TINYDB_PATH` env var (a file under `services/api/`), opened only in `services/api/core/database.py`. Suppliers in the `suppliers` table; Securing the API adds `users` (and `profiles`) to the same file. The file is git-ignored | Avoids a second database client; keeps changing data and, later, user data out of git (developer approved, 2026-12-16) |
| D10 | **Soft delete:** `DELETE /suppliers/{id}` sets `status = "suspended"` and keeps the record (200, or 404 for an unknown id). No extra `deleted` field | Briefing rule "Suspension, not deletion" (audit history) |
| D11 | **Validation:** `updated_at` is set by the server on create, seed and every rate change (never by the client; unchanged by status changes); `contract_renewal_date` must be a real `YYYY-MM-DD` date, or null (else 422); `contact_email` is plain text (no `EmailStr`); the compliance-agreement rule is **not** validated by the API | Briefing rules + developer decisions (2026-12-16) |
| D12 | **Users (Securing the API):** a user's `id` is a UUID string created by the app and stored in the record (not TinyDB's `doc_id`), so other tables can store it as `user_uuid`. Users stay in TinyDB only, also after Supabase is added. Emails are trimmed and lowercased, with a simple format check (no `EmailStr`, so no extra package). `POST /users` takes no `role`: every new user gets `user`. A duplicate email returns **409**. Passwords must be 1–72 bytes (bcrypt's limit) | 4Geeks README (TinyDB only, JWT carries the TinyDB user id, default role `user`) + developer decisions (2026-12-16 to 2026-12-23) |
| D13 | **Password hashing:** `libpass` with bcrypt, imported as `from passlib.hash import bcrypt`. `bcrypt` is listed separately in `pyproject.toml`, because `libpass` 1.9.6 is only an alias for `passlib` and its `[bcrypt]` extra no longer installs bcrypt | 4Geeks README requires `libpass` with bcrypt; found while installing (2026-12-22) |
| D14 | **Login is a form** (`OAuth2PasswordRequestForm`, email typed in the `username` field), so the **Authorize** button in `/docs` works. Needs `python-multipart` | Developer decision (2026-12-16) |
| D15 | **Login tokens:** JWT signed with **HS256**, carrying `sub` (the TinyDB user id) and `exp`. `JWT_SECRET` and `ACCESS_TOKEN_EXPIRE_MINUTES` come from `.env`; if either is missing or invalid, the API does not start (D18). `POST /auth/login` answers **401** with the same message for an unknown email, a wrong password or a deactivated account | 4Geeks README (`python-jose`, user id in the token, configurable expiry, secret in `.env`); HS256 because one API both creates and checks its own tokens (2026-12-23) |
| D16 | **Route protection:** a route is protected with `Depends(get_current_user)` from `services/api/core/dependencies.py`. It reads the `Authorization: Bearer` header (`OAuth2PasswordBearer`, `tokenUrl="auth/login"`), checks the signature, the expiry and that `sub` and `exp` are present, and loads the user. No header gives **401** `Not authenticated`; every other failure (bad, expired or forged token, unknown or deactivated user) gives the same **401** `Could not validate credentials`. It is not in `core/security.py` because it needs `user_service`, which already imports `core/security.py` (a circular import) | 4Geeks README (protected routes, 401 without a valid token); file placement found while building it (2026-12-25) |
| D17 | **Relational database:** Supabase (PostgreSQL) through **SQLModel**, for the inventory only. The connection string comes from `DATABASE_URL` in `.env`; the API does not start without it. `services/api/core/database.py` holds one engine and `get_db` (one session per request, injected with `Depends`). The driver is `psycopg2-binary`, named in the URL by the code, because SQLAlchemy 2.1 otherwise looks for `psycopg` 3 | Milestone 5 instructions (Supabase, SQLModel); driver detail found while installing (2026-12-26) |
| D18 | **Settings:** `services/api/core/config.py` is the only file in the API that reads settings (`DATABASE_URL`, `TINYDB_PATH`, `JWT_SECRET`, `ACCESS_TOKEN_EXPIRE_MINUTES`, and the optional `SEED_USER_EMAIL` for the example data), with `pydantic-settings`. A missing or wrong setting stops the app at startup with a message that names it and never shows its value. The RAG code in `data/` keeps reading its own settings | One place for all settings, and mistakes show at startup instead of at the first login (developer approved, 2026-12-27) |
| D19 | **Structure of `services/api`:** one folder per feature (`auth/`, `inventory/`, `suppliers/`, `users/`), each with `*_models.py` (stored data and allowed values), `*_schemas.py` (requests and responses), `*_service.py` (rules, decides when to commit) and `*_repository.py` (database queries only). File names keep the feature prefix. All endpoints stay in `routers/`, and shared code is in `core/`. Calls go one way: router → service → repository → `core/database.py`. A feature uses another feature only through its service, model or schema files, never its repository. `core/` does not import features, except `core/dependencies.py`, which uses the user service to find the logged-in user. RAG and knowledge code is not included; it is reorganized in the Milestone 7 project | Same layout for every feature, so code is easy to find; prefixes keep editor tabs and imports distinct (developer decision, 2026-12-27) |
| D20 | **Inventory rules:** stock is always calculated (deliveries minus consumptions), never stored, and counted per supply for the whole company, not per clinic. A consumption locks the supply row, checks the stock, and answers **400** without saving if there is not enough. A used sku returns **409**. `clinic_id` is a plain number from 1 to 12, because there is no clinics table. Supplies cannot be edited or deleted through the API | Milestone 5 instructions (calculated stock, 400 before saving); the briefing's stock formula has no clinic filter; developer decisions (recorded 2026-12-31) |

---

## 2. Repository

| Item | Value |
|---|---|
| Repo type | Monorepo, forked from the official template `4GeeksAcademy/ai-engineering-company-project-monorepo` |
| Remotes | `origin` = the developer's fork · `upstream` = the 4Geeks template |
| Default branch | `main` |
| Branch naming | One feature branch per milestone/task, e.g. `feature/rag-knowledge-base` |
| Delivery | Pull Request from the feature branch into **`main` of the fork** (not the upstream). Merge only after approval |

---

## 3. Stack and tooling (what exists today)

Sources: `.devcontainer/devcontainer.json`, `pyproject.toml`, `docker-compose.yml`, root `README.md`, and each app's `README.md` and `package.json`.

| Area | What the repo defines |
|---|---|
| Dev environment | Dev container image `mcr.microsoft.com/devcontainers/base:ubuntu-24.04`, user `vscode`, with **Python 3.12** and **Node 22** added as features |
| Python tooling | `pip` + **uv** (installed by `postCreateCommand`, which then runs `uv sync`). One root `pyproject.toml` and `uv.lock`, Python >= 3.12 |
| JS/TS tooling | **pnpm** via corepack at the root (enabled by `postCreateCommand`). The three existing Node projects use **npm**, each with its own `package-lock.json` |
| Containers | **Docker** via the `docker-outside-of-docker` dev container feature. `docker-compose.yml` starts Qdrant on port 6333 |
| Forwarded ports | 3000, 8000, 5678 (3000: the Next.js apps; 8000: the API; the use of 5678 is **not documented**) |
| Backend | **FastAPI** in `services/api/`, the single centralized app (D4) |
| AI models | OpenAI: `gpt-4o-mini` (answers) and `text-embedding-3-small` (embeddings), set in `.env` (see `.env.example`) |
| Shared types | `packages/shared/` → `@repo/shared-types` (`types/index.ts` only has placeholder types `Id` and `BaseEntity`) |
| Frontend | Differs per app (see §4) |
| Vector database | **Qdrant**, collection `healthcore_knowledge` |
| Document storage | **TinyDB** (`tinydb` in `pyproject.toml`): one JSON file shared by the `suppliers` and `users` tables (D9) |
| Authentication (in progress) | `libpass` with `bcrypt` for password hashing (D13); `python-jose[cryptography]` for login tokens (JWT, HS256, D15) and `python-multipart` for the form login (D14). Settings in `.env`: `JWT_SECRET`, `ACCESS_TOKEN_EXPIRE_MINUTES` (see `.env.example`) |
| Relational database | **Supabase** (PostgreSQL) through **SQLModel**, for the inventory only (D17). Setting in `.env`: `DATABASE_URL` (see `.env.example`) |

### What does NOT exist yet (do not assume it does)
- No migrations: `create_all` in `services/api/main.py` creates missing tables at startup, but never changes existing ones.
- Protected routes so far: `GET /auth/me` and every `/inventory` route (D16). `POST /knowledge/query` and the `/suppliers` routes do not check the token yet; they are protected in the second part of Securing the API.
- No global scripts. Each app is run from its own folder; see its `README.md`.
- No root `package.json`, and no workspace runner.
- No Python formatter, linter, or type checker. Checks that do exist:
  - Python (repo root): `uv run pytest`. All external calls are mocked and the API tests use temporary databases, so no Docker, API key or `.env` is needed
  - `uis/backoffice`: `npm run lint`, `npx tsc --noEmit`, `npm run build`
  - `uis/talent-pipeline-tracker`: `npm run lint`, `npx tsc --noEmit`, `npm run build`
  - `uis/transversal-project`: `npm run typecheck`, `npm run format:check` (its `npm test` is only a placeholder that fails)
  - `uis/website`: none
- No CI configuration (no `.github/workflows/`).

---

## 4. Monorepo folder map

Each top-level folder has **one responsibility**. Read a folder's `README.md` before adding anything to it.

### Application layer (required mapping for this project)

| Path | What goes here |
|---|---|
| `/uis` | Frontend projects |
| `./uis/website` | Public-facing corporate website (home `/`, brand and copy aligned with [`BRIEFING.md`](../BRIEFING.md)) |
| `./uis/backoffice` | Internal company app (own layout, separate from the public site; entry view on `/`) |
| `/services` | Backend APIs and services |

**What exists today:**

| Folder | What it is | Technology |
|---|---|---|
| `uis/website` | Public website (Milestone 1): 5 pages, English and Spanish. The enquiry form is simulated; nothing is sent or stored | HTML, Tailwind CSS (CDN), vanilla JavaScript, no build step |
| `uis/transversal-project` | Domain models and utility functions for claims, no-shows, and CME (Milestone 2), with a browser test page | TypeScript, Vite |
| `uis/talent-pipeline-tracker` | Recruitment pipeline app for People and Workforce (Milestone 3). Uses an external mock API set in `.env.local` | Next.js 16, React 19, TypeScript, Tailwind CSS 4 |
| `uis/backoffice` | Internal app (Milestone 7): one page where coordinators ask the knowledge base a question | Next.js 16, React 19, TypeScript |
| `services/api` | HealthCore API (Milestone 7): `POST /knowledge/query`. Supplier directory (backend merged, PR #6): `suppliers/` with `supplier_models.py` (enums), `supplier_schemas.py` (request and response classes), `supplier_repository.py` (TinyDB queries) and `supplier_service.py` (rules), `core/database.py` (shared TinyDB, D9, and the Supabase engine and `get_db`, D17), `routers/suppliers.py` (the 6 supplier routes, including the soft delete) and `core/utils.py` (shared helpers: the UTC timestamp for `updated_at`). Securing the API (first part merged, PR #8): `users/` with `user_models.py` (`Role`, `User`), `user_schemas.py` (`UserCreate`, `UserRead`), `user_repository.py` (TinyDB queries) and `user_service.py` (user rules: create, find by email or id), `auth/` with `auth_schemas.py` (`Token`) and `auth_service.py` (check a login; its models and repository files are empty for now), `core/security.py` (password hashing, creating and checking login tokens), `core/dependencies.py` (`get_current_user`, D16), `routers/users.py` (`POST /users`) and `routers/auth.py` (`POST /auth/login`, `GET /auth/me`). Inventory management: `inventory/` with `inventory_models.py` (the three Supabase tables), `inventory_schemas.py` (request checks and response shapes), `inventory_repository.py` (database queries) and `inventory_service.py` (rules: supplies, deliveries, consumptions, the order list, stock calculation and stock check), and `routers/inventory.py` (the `/inventory` router, login required on every route; the product, delivery, consumption and order list endpoints), and `seed_inventory.py` (adds the example data) | FastAPI, Pydantic, SQLModel |
| `data/pipelines/rag.py`, `data/process/rag.py`, `data/eval/` | RAG: search and answer, chunk and index, Recall@3 evaluation | Python, OpenAI, Qdrant |
| `docs/company-knowledge-base/`, `docs/rag/` | The 4 policy documents, and the RAG design document | Markdown |
| `docs/suppliers/` | The supplier directory briefing, copied word for word (D8) | Markdown |

Do **not** create a parallel frontend or API tree anywhere else (e.g. `/frontend`, `/backend`, `/api`, `/apps`, `/web`).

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
| `tests/` | Python tests, run from the repo root (not in the template; see D7) |

### `.agents/` is NOT `/agents` or `/skills`
- **`.agents/`** (`rules/`, `skills/`) = configuration that tells **coding agents** how to work in this repo.
- **`/agents`** and **`/skills`** = **product code**: agents and skills built *for HealthCore*.
They are different things. Never put coding-agent rules in `/agents` or `/skills`, and never put product code in `.agents/`.

---

## 5. Where HealthCore needs will live (cross-reference with `projectbrief.md`)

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
| Semantic search / RAG over technical and compliance docs | `agents/` + `data/`. The patient coordinator policy RAG that exists today is in `data/` + `services/api` |
| Shared domain types (e.g. patient, appointment, claim) | `packages/shared/` |
| Supplier directory (Diane Foster, Claire Whitfield; `projectbrief.md` §7) | API: `services/api/routers/suppliers.py` and `services/api/suppliers/`. Page: `uis/backoffice/app/suppliers/` |
| Login and route protection (Securing the API) | `services/api/`: `routers/users.py`, `routers/auth.py`, `users/`, `auth/`, `core/security.py`, `core/dependencies.py`; users in the shared TinyDB file (D9, D12) |
| Medical supply inventory (Milestone 5) | API: `services/api/routers/inventory.py` and `services/api/inventory/`; tables in Supabase (D17, D20). The page in `uis/backoffice` is the next project |

---

## 6. Technical constraints

1. **Regulated data:** anything that will touch patient data must be designed for **both** HIPAA (US) and UK GDPR (UK).
2. **Two EHR platforms** (US and UK) that cannot talk to each other today. Integration work must handle both.
3. **No shared data layer, telemetry, or centralised logging exists** at HealthCore today. Do not assume any existing internal system or API is available to call.
4. **Only document or run what exists.** Do not reference tools, scripts, or commands that are not in the repo (see §3, "What does NOT exist yet").
