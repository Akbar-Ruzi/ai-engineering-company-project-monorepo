# Progress: HealthCore monorepo

> **Memory bank: current state.** Read this at the start of every session (see `AGENTS.md`).
> This is a **living log**, not a roadmap. Update it whenever behaviour, structure, or decisions change (this is part of the pre-commit workflow in `AGENTS.md`).
> Business context: [`projectbrief.md`](./projectbrief.md) · Technical context: [`techContext.md`](./techContext.md)

---

## 1. Current state (at a glance)

| Area | Status |
|---|---|
| Company context (`BRIEFING.md`) | ✅ Added (HealthCore) |
| Memory bank (`projectbrief.md`, `techContext.md`, `progress.md`) | ✅ Added |
| Agent protocol (`AGENTS.md`) | ✅ Added |
| Development rules (`.agents/rules/`) | ✅ Added: `monorepo-structure.md` (always active) |
| Agent skill (`.agents/skills/`) | ✅ Added: `pre-commit-delivery-check` |
| Product apps (`uis/website`, `uis/backoffice`, `services/`) | ⛔ Not created, **by design**: this milestone only documents where they go |
| Data, agents, workflows for HealthCore | ⛔ None yet |

**Active milestone:** AI-driven Engineering (agent infrastructure)
**Active branch:** `feature/agent-memory-bank` → PR into `main` of the fork

---

## 2. What is implemented today

- The template monorepo structure (all top-level folders with their `README.md`), unchanged from the fork's `main`.
- `BRIEFING.md` at the repo root: the full HealthCore company briefing, copied word for word. It is the source of truth for all business context.
- `memory-bank/` with three files:
  - `projectbrief.md`: company, core problem, the 7 departments with their KPIs and needs, business constraints, and goals.
  - `techContext.md`: stack and tooling, what does not exist yet, the folder map, where each HealthCore need will live, decisions D1–D5, and technical constraints.
  - `progress.md`: this file.
- `AGENTS.md` at the repo root: session-start reads, the 7-step pre-commit workflow, protected paths, stop-and-ask rules, and pointers to `.agents/`.
- `.agents/rules/monorepo-structure.md`: an always-active rule for where new code goes (folder table, no parallel trees, one subfolder + README per unit).
- `.agents/skills/pre-commit-delivery-check/SKILL.md`: runs the `AGENTS.md` §3 workflow on staged changes and reports pass/fail for 6 acceptance criteria (one objective, inputs I1–I6).

**There is no runnable code in the repo.** Nothing can be built, run, or tested yet.

---

## 3. In progress (this milestone)

- [x] `AGENTS.md` at the repo root: session-start reads, a pre-commit workflow (≥4 ordered steps), and protected paths
- [x] At least one scoped rule in `.agents/rules/`
- [x] At least one skill in `.agents/skills/<skill-name>/SKILL.md` with a single objective, documented inputs, and verifiable acceptance criteria
- [x] Self-check against the milestone rubric
- [ ] Pull Request from `feature/agent-memory-bank` into `main` of the fork, with a link to `AGENTS.md`

---

## 4. Next steps (after this milestone)

Only what the sources state. Do not plan features that are not asked for.

- Upcoming course milestones, as listed in the template's root `README.md`: Web, Programming, Backend, Telemetry, RAG, Agents, Workflows, Real-time. Their order and scope come from each milestone's instructions.
- Each future feature must trace back to a department need in `projectbrief.md` §3, and be placed according to `techContext.md` §4.

---

## 5. Open questions (not decided yet)

| # | Question | Where it matters |
|---|---|---|
| Q2 | The name of the FastAPI app subfolder inside `services/` (e.g. `api/`) | Backend milestone |
| Q3 | Frontend framework for `uis/` | Web milestone |
| Q4 | Database | Backend milestone |
| Q5 | Does the patient booking platform live in `uis/website` or a separate `uis/` portal? | When booking is built |
| Q6 | Where the no-show and claims-denial models are served | When the models are built |

When a question is answered, record the decision in `techContext.md` §5 and remove it here.

---

## 6. Change log

Newest first. One line per meaningful change.

| Date | Change |
|---|---|
| 2026-12-12 | Self-check against the rubric: fixed 5 inconsistencies in `AGENTS.md`, the rule, the skill, and the memory bank |
| 2026-12-11 | Added `.agents/skills/pre-commit-delivery-check/SKILL.md` |
| 2026-12-11 | Added `.agents/rules/monorepo-structure.md` (always active) |
| 2026-12-10 | Resolved Q1: follow the milestone, so company context lives only in `BRIEFING.md` and `CONTEXT.md` stays unchanged (D2 updated) |
| 2026-12-09 | Added `AGENTS.md` (session-start reads, 7-step pre-commit workflow, protected paths, stop-and-ask rules) |
| 2026-12-09 | Added `memory-bank/progress.md` |
| 2026-12-08 | Added `memory-bank/projectbrief.md` and `memory-bank/techContext.md` |
| 2026-12-07 | Started this milestone on the fork (forked 2026-09-03); created branch `feature/agent-memory-bank`; added `BRIEFING.md` |
