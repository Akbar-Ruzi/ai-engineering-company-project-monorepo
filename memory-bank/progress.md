# Progress: HealthCore monorepo

> **Memory bank: current state.** Read this at the start of every session (see `AGENTS.md`).
> This is a **living log**, not a roadmap. Update it whenever behaviour, structure, or decisions change (this is part of the pre-commit workflow in `AGENTS.md`).
> Business context: [`projectbrief.md`](./projectbrief.md) · Technical context: [`techContext.md`](./techContext.md)

---

## 1. Open questions (not decided yet)

| # | Question | Where it matters |
|---|---|---|
| Q5 | Does the patient booking platform live in `uis/website` or a separate `uis/` portal? | When booking is built |
| Q6 | Where the no-show and claims-denial models are served | When the models are built |

When a question is answered, record the decision in `techContext.md` §1 and remove it here.

---

## 2. Current state (at a glance)

| Area | Status |
|---|---|
| Company context (`BRIEFING.md`) | ✅ Added (HealthCore) |
| Memory bank (`projectbrief.md`, `techContext.md`, `progress.md`) | ✅ Added |
| Agent protocol (`AGENTS.md`) | ✅ Added |
| Development rules (`.agents/rules/`) | ✅ Added: `monorepo-structure.md` (always active) |
| Agent skill (`.agents/skills/`) | ✅ Added: `pre-commit-delivery-check` |
| Public website (`uis/website`, Milestone 1) | ✅ Merged (PR #4) |
| Domain models and scripts (`uis/transversal-project`, Milestone 2) | ✅ Merged (PR #2) |
| Talent Pipeline Tracker (`uis/talent-pipeline-tracker`, Milestone 3) | ✅ Merged (PR #3) |
| Agent infrastructure (Milestone 4) | ✅ Merged (PR #1) |
| RAG knowledge base (`services/api`, `uis/backoffice`, `data/`, `docs/`, `tests/`, Milestone 7) | ✅ Merged (PR #5) |
| Supplier directory API (`services/api`, milestone 09) | 🚧 Backend part merged (PR #6); seeder and the backoffice page still to do |
| Securing the API (`services/api`, login and route protection) | 🚧 First part merged (PR #8): register (`POST /users`), login (`POST /auth/login`) and the first protected route (`GET /auth/me`) work; the second part comes later |
| Inventory management, backend (`services/api`, Milestone 5, first project) | 🚧 In progress: the three tables are created in Supabase when the API starts, the `/inventory` router requires login, all six inventory endpoints work, and a script adds the example data; `services/api/README.md` explains how to run it; only the pull request is still to do. The code in `services/api` is organized in one folder per feature (D19) |
| Inventory management, backoffice interface (`uis/backoffice`, Milestone 5, second project) | ⛔ Not started; comes after the backend is merged |
| Agents, workflows for HealthCore | ⛔ None yet |

**Current work:** Milestone 5, inventory management, backend project: medical supplies, deliveries and consumptions under `/inventory`, stored in Supabase (PostgreSQL). Users stay in TinyDB (D12), and every inventory route uses the existing login (D16).
**Later:** the second part of Securing the API: profiles, the rest of user CRUD and protecting the `/suppliers` routes.
**Active branch:** `feature/backend-inventory-management`

---

## 3. What is implemented today

- The template monorepo structure (all top-level folders with their `README.md`), with the newer 4Geeks dev container (PRs #2 and #3).
- `uis/website/`: the public website, copied unchanged from `Akbar-Ruzi/healthcore-public-website` (commit `029230c`). Its commit history stays in that repo.
- `uis/transversal-project/`: TypeScript domain models and utility functions.
- `uis/talent-pipeline-tracker/`: the Next.js recruitment pipeline app.
- RAG knowledge base, copied unchanged from `4GeeksAcademy/RAG-Knowledge-Base` (commit `f573c6e`): coordinators ask a question in `uis/backoffice`, and `services/api` answers it from 4 policy documents. Design and evaluation: `docs/rag/rag-design.md`. Its commit history stays in that repo.
- Root setup files from the same project: `pyproject.toml`, `uv.lock`, `docker-compose.yml`, `.env.example`, and `.gitignore` (ignores `.env`).
- `BRIEFING.md` at the repo root: the full HealthCore company briefing, copied word for word. It is the source of truth for all business context.
- `docs/suppliers/supplier-directory-briefing.md`: the supplier directory briefing, copied word for word (D8). Its business rules are summarised in `projectbrief.md` §7.
- Supplier directory, backend part (merged in PR #6): `tinydb` added to `pyproject.toml`; `services/api/suppliers/supplier_models.py` has the enums (10 categories, status, country, currency, compliance agreement); `supplier_schemas.py` in the same folder has `SupplierCreate` with the briefing's validation rules (D11), plus `SupplierOut` (adds `id`, `updated_at`), `RateUpdate` and `StatusUpdate`. `services/api/core/database.py` opens the shared TinyDB file (`TINYDB_PATH`, default `services/api/data/healthcore_db.json`, git-ignored). `suppliers/supplier_repository.py` has the supplier queries (insert, list with filters, get, update, exists), and `suppliers/supplier_service.py` has the rules (when `updated_at` changes, suspend instead of delete). `services/api/routers/suppliers.py` is connected in `main.py` and has `POST /suppliers`, `GET /suppliers` (filters: `country`, `category`), `GET /suppliers/{id}`, `PATCH /suppliers/{id}/rate`, `PATCH /suppliers/{id}/status` and the soft `DELETE /suppliers/{id}` (suspends, never removes). `services/api/core/utils.py` holds `current_utc_timestamp`, shared with the future seeder.
- Securing the API, first part (merged in PR #8): `python-jose[cryptography]`, `libpass[bcrypt]`, `bcrypt` and `python-multipart` added to `pyproject.toml` (D13, D14); `JWT_SECRET` and `ACCESS_TOKEN_EXPIRE_MINUTES` placeholders in `.env.example`. `services/api/users/user_models.py` has `Role` (`admin`, `manager`, `user`) and the stored `User`; `user_schemas.py` in the same folder has `UserCreate` (email and password, no role) and `UserRead` (never the hash). `services/api/core/security.py` hashes and checks passwords with bcrypt. `services/api/users/user_repository.py` has the `users` table and its queries, which keep the UUID `id` (D12). `services/api/users/user_service.py` creates users (duplicate email blocked, password hashed, role `user`) and finds them by email or id. `services/api/routers/users.py` has `POST /users` (public; 201, 409 for a used email, 422 for invalid input), connected in `main.py`. `core/security.py` also creates login tokens (JWT, HS256, D15) with the user id as `sub` and an expiry from `.env`. `services/api/auth/auth_service.py` checks a login (`authenticate_user`), and `services/api/routers/auth.py` has `POST /auth/login` (a form with the email in `username`; returns `access_token` and `token_type`, or 401 with one message for every failure). `core/security.py` also checks tokens (`decode_access_token`), and `services/api/core/dependencies.py` has `get_current_user` (D16), used by `GET /auth/me` (returns the logged-in user without the hash; 401 without a valid token).
- Inventory management, database connection: `sqlmodel` and `psycopg2-binary` in `pyproject.toml`, and a `DATABASE_URL` placeholder in `.env.example`. `services/api/core/database.py` creates one engine for Supabase and `get_db`, which gives each request its own session (D17). The API now needs `DATABASE_URL` in `.env` to start.
- Inventory management, models: `services/api/inventory/inventory_models.py` has `MedicalSupply`, `SupplyDelivery` and `SupplyConsumption`. Stock is not a column; it will be calculated. `main.py` creates the missing tables when the API starts (`create_all`). It never changes a table that already exists.
- Inventory management, router: `services/api/routers/inventory.py` (prefix `/inventory`) is connected in `main.py`. The login check (`get_current_user`, D16) is on the whole router. It has `GET /inventory/products`, `POST /inventory/products` (201; 409 for a used sku) and `GET /inventory/products/{supply_id}` (404 for an unknown id), each returning `current_stock`. `POST /inventory/orders/inbound` records a delivery (201; 404 for an unknown supply) with the logged-in user's id as `user_uuid`. `POST /inventory/orders/outbound` records a consumption the same way; if there is not enough stock it answers 400 and saves nothing. The supply row is locked during the check, so two requests cannot take the same stock. `GET /inventory/orders` lists deliveries and consumptions together, newest first, each with its supply and `user_uuid`; it always runs two joined queries, however many orders exist.
- Inventory management, schemas: `services/api/inventory/inventory_schemas.py` checks the data sent to the API (allowed categories, units, countries and consumption types, clinic 1–12, quantity above 0) and defines the responses, including `current_stock`. The product endpoints use them.
- Inventory management, queries: `services/api/inventory/inventory_repository.py` holds the database queries; the service decides when to commit.
- Inventory management, stock: `services/api/inventory/inventory_service.py` calculates stock as deliveries minus consumptions, in two separate queries: `get_stock` for one supply, `get_stock_by_supply` for all. A supply with no orders has 0.
- API tests in `tests/api/`: they call only the API's addresses, so they keep working when files move. `tests/conftest.py` points the API at temporary databases, so tests never reach Supabase or the real users file.
- Inventory management, example data: `services/api/seed_inventory.py` adds the 6 supplies from the briefing, 4 deliveries and 3 consumptions, owned by the registered user in `SEED_USER_EMAIL`. Run it with `uv run python -m services.api.seed_inventory`. If there are already supplies, it adds nothing.
- Settings: `services/api/core/config.py` reads and checks the API's settings from `.env` when the app starts, with `pydantic-settings` (D18).
- `memory-bank/` with three files:
  - `projectbrief.md`: company, core problem, the 7 departments with their KPIs and needs, business constraints, goals, and the supplier directory business rules (§7).
  - `techContext.md`: stack and tooling, what does not exist yet, the folder map, where each HealthCore need will live, decisions D1–D20, and technical constraints.
  - `progress.md`: this file.
- `AGENTS.md` at the repo root: session-start reads, the 7-step pre-commit workflow, protected paths, stop-and-ask rules, and pointers to `.agents/`.
- `.agents/rules/monorepo-structure.md`: an always-active rule for where new code goes (folder table, no parallel trees, one subfolder + README per unit).
- `.agents/skills/pre-commit-delivery-check/SKILL.md`: runs the `AGENTS.md` §3 workflow on staged changes and reports pass/fail for 6 acceptance criteria (one objective, inputs I1–I6).

Each app runs on its own; see its `README.md`. For the knowledge base, see `docs/rag/rag-design.md`. Users can register and log in. Only `GET /auth/me` checks the token so far; the other routes are protected later (Securing the API, second part).

**Known gaps:**

- `uis/backoffice/README.md` is still the default Next.js one.
- `AGENTS.md` §3 step 2 still says no checks are configured, but they now exist (`techContext.md` §3).
- `uis/website/README.md` mentions `REVIEW.md` and `tests/validation.test.mjs`, but neither file is in the source repo's commit.

---

## 4. In progress

AI-driven Engineering milestone:

- [x] `AGENTS.md` at the repo root: session-start reads, a pre-commit workflow (≥4 ordered steps), and protected paths
- [x] At least one scoped rule in `.agents/rules/`
- [x] At least one skill in `.agents/skills/<skill-name>/SKILL.md` with a single objective, documented inputs, and verifiable acceptance criteria
- [x] Self-check against the milestone rubric
- [x] Pull Request from `feature/agent-memory-bank` into `main` of the fork, with a link to `AGENTS.md` (PR #1)

Bringing earlier milestones into this repo:

- [x] Milestone 2 (PR #2) and Milestone 3 (PR #3)
- [x] Milestone 1 (PR #4)
- [x] Milestone 7 (PR #5)

Supplier Directory, backend part (branch `feature/supplier-directory`, merged in PR #6):

- [x] TinyDB dependency
- [x] Enums and `SupplierCreate` (`services/api/models.py`)
- [x] `SupplierOut`, `RateUpdate`, `StatusUpdate`
- [x] `database.py` (shared TinyDB, D9)
- [x] The 6 `/suppliers` routes, including the soft delete (D10)
- Later: the `uv run seed` seeder and the backoffice page (tests added on 2026-12-27)

Securing the API, first part (branch `feature/securing-api`, merged in PR #8):

- [x] Packages and JWT environment variables
- [x] User model, roles and password hashing
- [x] User service and TinyDB user helpers
- [x] `POST /users` (register)
- [x] Login tokens (JWT) and `POST /auth/login`
- [x] `get_current_user` and `GET /auth/me`
- [x] Pull Request into `main` (PR #8)
- Later (second part): profiles, the rest of user CRUD, and protecting at least 5 existing routes (the `/suppliers` routes)

Inventory management, Milestone 5, backend (branch `feature/backend-inventory-management`):

- [x] Supabase project, packages and settings
- [x] Database engine and session
- [x] The three models
- [x] Create the three tables at startup
- [x] The `/inventory` router, with login required
- [x] Request and response schemas
- [x] Stock calculation
- [x] The 3 product endpoints
- [x] The delivery endpoint (inbound)
- [x] Tests for the login, user, supplier and inventory endpoints (`tests/api/`)
- [x] Reorganize `services/api` into one folder per feature (D19; RAG and knowledge code not included)
- [x] The consumption endpoint (outbound)
- [x] The order list
- [x] The script for the example data (`seed_inventory.py`)
- [x] Final checks by hand and documentation (`services/api/README.md`)
- [ ] Pull Request into `main`

---

## 5. Next steps

Only what the sources state. Do not plan features that are not asked for.

- Upcoming course milestones, as listed in the template's root `README.md`: Web, Programming, Backend, Telemetry, RAG, Agents, Workflows, Real-time. Their order and scope come from each milestone's instructions.
- Each future feature must trace back to a department need in `projectbrief.md` §3, and be placed according to `techContext.md` §5.

---

## 6. Change log

Newest first. One line per meaningful change.

| Date | Change |
|---|---|
| 2026-12-31 | Inventory management: added `services/api/README.md` (how to run the API, endpoints, inventory rules, structure) and recorded decision D20 |
| 2026-12-30 | Inventory management: added the script for the example data (`services/api/seed_inventory.py`), the optional `SEED_USER_EMAIL` setting, and tests |
| 2026-12-30 | Inventory management: added `GET /inventory/orders` (deliveries and consumptions in one list), and its tests |
| 2026-12-30 | Inventory management: added `POST /inventory/orders/outbound` (consumptions) with the stock check, and its tests |
| 2026-12-27 | Finished reorganizing `services/api` into one folder per feature and recorded decision D19; the API description is identical to the one before |
| 2026-12-27 | Moved the supplier code into `services/api/suppliers/`: the queries are in `supplier_repository.py` and the rules in `supplier_service.py`; `core/database.py` now holds connections only; no behaviour change |
| 2026-12-27 | Created `services/api/auth/` with the login check and the `Token` response; `auth_models.py` and `auth_repository.py` are empty for now, because the login stores no data of its own; no behaviour change |
| 2026-12-27 | Moved the user code into `services/api/users/`: request and response classes are now in `user_schemas.py` and the TinyDB user queries in `user_repository.py`; no behaviour change |
| 2026-12-27 | Moved the inventory code into `services/api/inventory/` and its database queries into `inventory_repository.py`; no behaviour change |
| 2026-12-27 | Added `services/api/core/config.py` and the `pydantic-settings` package; the API now checks all its settings at startup (D18) |
| 2026-12-27 | Moved the shared API code (`database.py`, `dependencies.py`, `security.py`, `utils.py`) into `services/api/core/`, and added `__init__.py` files; no behaviour change |
| 2026-12-27 | Added tests for the login, user, supplier and inventory endpoints (`tests/api/`), as a safety net before reorganizing `services/api` into one folder per feature |
| 2026-12-27 | Inventory management: added `POST /inventory/orders/inbound` (deliveries) |
| 2026-12-27 | Inventory management: added the three product endpoints (list, create, get by id) with calculated stock |
| 2026-12-26 | Inventory management: added the stock calculation (`services/api/inventory_service.py`) |
| 2026-12-26 | Inventory management: added the request and response schemas (`services/api/inventory_schemas.py`) |
| 2026-12-26 | Inventory management: added the `/inventory` router with login required on every route (`routers/inventory.py`) |
| 2026-12-26 | Inventory management: the API creates the three tables in Supabase at startup (`main.py`) |
| 2026-12-26 | Inventory management: added the three SQLModel models (`services/api/inventory_models.py`) |
| 2026-12-26 | Inventory management: connected the API to Supabase (engine and `get_db` in `database.py`); resolved Q4 (relational database) and recorded decision D17 |
| 2026-12-25 | Milestone 5 is two projects (backend, then backoffice), each with its own branch: renamed `feature/inventory-management` to `feature/backend-inventory-management`; the backoffice branch is created when that project starts |
| 2026-12-25 | Started Milestone 5 (inventory management) on `feature/inventory-management` |
| 2026-12-25 | Merged the first part of Securing the API (PR #8) into `main` |
| 2026-12-26 | Renamed the branch `feature/auth-api` to `feature/securing-api`, so it matches the project folder like the other projects |
| 2026-12-25 | Securing the API: added `get_current_user` (`dependencies.py`) and the protected `GET /auth/me`; recorded decision D16 |
| 2026-12-23 | Securing the API: added login tokens (JWT) and `POST /auth/login`; recorded decision D15 |
| 2026-12-23 | Securing the API: added the user model, password hashing, the user service and `POST /users` on `feature/auth-api`; recorded decisions D12–D14 |
| 2026-12-22 | Merged the Supplier Directory backend part (PR #6) into `main` |
| 2026-12-22 | Finished the 6 `/suppliers` routes (create, list with filters, get by id, rate, status, soft delete) and added `services/api/utils.py` |
| 2026-12-20 | Moved decisions (`techContext.md`) and open questions (`progress.md`) to §1 so they are read first; updated section references in `AGENTS.md`, `.agents/rules/monorepo-structure.md` and `projectbrief.md` (developer approved) |
| 2026-12-16 | Started the Supplier Directory on `feature/supplier-directory`: added TinyDB, the supplier models, the supplier briefing in `docs/suppliers/` (D8), the supplier business rules (`projectbrief.md` §7), and decisions D8–D11 |
| 2026-12-12 | Merged Milestone 7 (PR #5) into `main` |
| 2026-12-12 | Copied the Milestone 7 RAG knowledge base into the repo; resolved Q2 (`services/api`, D4) and Q3 (Next.js, D6); added D7 (`tests/`) |
| 2026-12-12 | Merged Milestone 1 (PR #4) into `main` |
| 2026-12-12 | Copied the Milestone 1 public website into `uis/website`; updated the memory bank to match the repo (apps, dev container, checks) |
| 2026-12-12 | Merged Milestone 2 (PR #2) and Milestone 3 (PR #3) into `main`, including the newer 4Geeks dev container |
| 2026-12-12 | Merged the agent infrastructure (PR #1) |
| 2026-12-12 | Self-check against the rubric: fixed 5 inconsistencies in `AGENTS.md`, the rule, the skill, and the memory bank |
| 2026-12-11 | Added `.agents/skills/pre-commit-delivery-check/SKILL.md` |
| 2026-12-11 | Added `.agents/rules/monorepo-structure.md` (always active) |
| 2026-12-10 | Resolved Q1: follow the milestone, so company context lives only in `BRIEFING.md` and `CONTEXT.md` stays unchanged (D2 updated) |
| 2026-12-09 | Added `AGENTS.md` (session-start reads, 7-step pre-commit workflow, protected paths, stop-and-ask rules) |
| 2026-12-09 | Added `memory-bank/progress.md` |
| 2026-12-08 | Added `memory-bank/projectbrief.md` and `memory-bank/techContext.md` |
| 2026-12-07 | Started this milestone on the fork (forked 2026-09-03); created branch `feature/agent-memory-bank`; added `BRIEFING.md` |
