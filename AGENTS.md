# AGENTS.md: how AI coding agents work in this repo

This file is the protocol for **any** AI coding agent (Claude Code, Cursor, Windsurf, …) working in the HealthCore monorepo. Follow it on every task. If something here conflicts with a request, stop and ask the developer.

---

## 1. Session start: read before any edit

Read these files **in this order** before making any change:

1. [`BRIEFING.md`](./BRIEFING.md): the company briefing (source of truth for business facts)
2. [`memory-bank/projectbrief.md`](./memory-bank/projectbrief.md): business context (problems, KPIs, constraints)
3. [`memory-bank/techContext.md`](./memory-bank/techContext.md): technical context (stack, folder map, decisions)
4. [`memory-bank/progress.md`](./memory-bank/progress.md): current state, open questions
5. The `README.md` of **every folder you are about to edit**
6. Every rule in [`.agents/rules/`](./.agents/rules/) whose scope matches the task

Then, before the first edit, state in one or two sentences: the task, and the files or folders you plan to change.

---

## 2. Where things go

Follow the folder map in [`memory-bank/techContext.md` §3](./memory-bank/techContext.md#3-monorepo-folder-map). In short:

| Path | What goes here |
|---|---|
| `uis/website` | Public corporate website (home `/`, brand and copy from `BRIEFING.md`) |
| `uis/backoffice` | Internal company app (own layout; entry view on `/`) |
| `services/` | Backend APIs and services (one centralized FastAPI app; see decision D4) |

- Never create a parallel app tree (`/frontend`, `/backend`, `/api`, `/apps`, `/web`, …).
- `.agents/` is configuration for coding agents. `/agents` and `/skills` are HealthCore **product code**. Don't mix them.

---

## 3. Pre-commit workflow (mandatory, in order)

Run these steps **in order** before every commit. If a step fails, stop at step 7.

1. **Confirm** you are on the task's feature branch, not `main`:
   `git branch --show-current`
2. **Run** the configured formatter, linter, type checker, and tests for every app you changed.
   *Today none are configured (see `techContext.md` §2). If none exist, write "no checks configured" in the commit message. Never invent a command.*
3. **Review** the scope of the change with `git status` and `git diff --stat`, and **confirm** every changed file belongs to the requested task. Stage files **by name**, never with `git add .`.
4. **Verify** that no protected path (section 4) appears in `git diff --cached --name-only`, unless the developer explicitly confirmed that change.
5. **Scan** the added lines for secrets and real patient data (PHI), as HIPAA and UK GDPR require. This must print nothing:
   ```bash
   git diff --cached | grep -iE '^\+.*((password|passwd|api[_-]?key|secret|token)[[:space:]]*[:=]|[0-9]{3}-[0-9]{2}-[0-9]{4}|(date of birth|dob|nhs number|mrn)[[:space:]]*[:=])'
   ```
   It catches credential assignments (a key, password, or token followed by a value), US SSN-format numbers, and date-of-birth / NHS-number / MRN fields. If it prints a line, remove the data, or confirm with the developer that it is a false positive.
6. **Update** [`memory-bank/progress.md`](./memory-bank/progress.md) if behaviour, structure, or decisions changed (status table, change log, open questions). Record new decisions in `techContext.md` §5.
7. **Stop** if any step above failed: do not commit. Report which step failed and why to the developer.

**Only commit or push when the developer asks you to.** Never open, merge, or close a Pull Request on your own.

---

## 4. Protected paths: do not modify without explicit developer confirmation

| Path | Why it is protected |
|---|---|
| `BRIEFING.md` | Source of truth for company context; copied verbatim from 4Geeks |
| `CONTEXT.md`, `CONTEXT.es.md` | Left unchanged by decision D2: company context lives in `BRIEFING.md`, per the milestone instructions |
| `README.md`, `README.es.md`, and every folder's `README.md` / `README.es.md` | Official template guidance |
| `.devcontainer/` | Shared development environment |
| `agents/_template/`, `skills/_template/` | Shared starters for new agents and skills |
| `skills/data-analysis/` | Existing template skill |
| `packages/shared/package.json` | Package metadata for `@repo/shared-types` |
| `.gitignore` | Repo-wide ignore rules |
| `AGENTS.md`, `.agents/` | This protocol and its rules; changes need human approval |
| `.git/` | Git internals: never edit by hand |
| Lockfiles and CI config, once they exist (`pnpm-lock.yaml`, `uv.lock`, `.github/workflows/`) | Generated files and shared pipelines |

Never delete files without confirmation, wherever they are.

---

## 5. Stop and ask the developer when…

- The request is ambiguous, or could be read in more than one way.
- A fact you need is not in `BRIEFING.md` or the memory bank. Don't guess; items marked **Not decided** stay undecided until the developer decides.
- The task would create a new top-level folder or a new app.
- The task touches patient data, or anything related to HIPAA or UK GDPR.
- The task requires changing a protected path (section 4).
- Any pre-commit step fails.

---

## 6. Rules and skills

- **Rules:** [`.agents/rules/`](./.agents/rules/). Each rule states its scope (always active, file-pattern based, or agent-requested). Apply every rule whose scope matches your task.
  - [`monorepo-structure.md`](./.agents/rules/monorepo-structure.md): where new code goes (always active)
- **Skills:** [`.agents/skills/`](./.agents/skills/). Reusable, testable procedures for recurring tasks.
  - [`pre-commit-delivery-check`](./.agents/skills/pre-commit-delivery-check/SKILL.md): runs the section 3 workflow and reports pass/fail per step

---

## 7. Keep the memory bank current

The memory bank is only useful if it is true. When your work changes what is implemented, how the repo is structured, or what has been decided, update the matching file **in the same change**:

| What changed | Update |
|---|---|
| Status, progress, new open questions | `memory-bank/progress.md` |
| Stack, folders, technical decisions | `memory-bank/techContext.md` |
| Business facts | Never change them on your own: they come from `BRIEFING.md` |
