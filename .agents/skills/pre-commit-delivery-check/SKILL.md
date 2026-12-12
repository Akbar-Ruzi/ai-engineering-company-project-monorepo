---
name: pre-commit-delivery-check
description: Run the AGENTS.md pre-commit workflow on the currently staged changes and report pass/fail per step. Use before every commit in the HealthCore monorepo, and before opening a Pull Request.
---

# Skill: pre-commit delivery check

## Objective

Verify that the currently staged changes pass every step of the `AGENTS.md` §3 pre-commit workflow, and report a pass/fail result for each step.

## When to use

- Before **every** commit in this repository (`AGENTS.md` §3).
- Before the final commit of a feature branch, prior to opening a Pull Request.

## Out of scope

- This skill **checks**. It does not commit, push, stage, unstage, or fix anything. The developer decides what to do with the report (`AGENTS.md`: "Only commit or push when the developer asks you to").
- It does not review code quality or design.

---

## Inputs

The developer (or the calling agent) must provide all of these before the check starts. If any is missing, **ask for it**. Do not assume a value.

| # | Input | Example |
|---|---|---|
| I1 | **Expected branch**: the task's feature branch | `feature/agent-memory-bank` |
| I2 | **Intended files**: the exact list of files this commit should contain | `.agents/skills/pre-commit-delivery-check/SKILL.md`, `memory-bank/progress.md` |
| I3 | **Planned commit message** | `Add pre-commit-delivery-check skill` + `No checks configured` |
| I4 | **Structure changed?** Did behaviour, structure, or decisions change? (`yes` / `no`) | `yes` (a new skill was added) |
| I5 | **Confirmed protected paths**: protected paths the developer explicitly approved for this commit (may be empty) | `.agents/` |
| I6 | **Confirmed false positives**: scan matches the developer already confirmed are not real secrets or PHI (may be empty) | (empty) |

Precondition: the intended files are already **staged** by the developer (`git add <files>` by name). If nothing is staged, stop and report that.

---

## Steps

Run from the repo root, in this order. Run every step, even after a failure, so the report is complete.

1. **Branch:** run `git branch --show-current`.
2. **Checks configured:** run `ls package.json pyproject.toml 2>/dev/null`. If either exists, run that app's formatter, linter, type checker, and tests as defined in that file. If neither exists, no checks are configured.
3. **Scope:** run `git diff --cached --name-only | sort` and compare it with I2.
4. **Protected paths:** run
   ```bash
   git diff --cached --name-only | grep -E '^(BRIEFING\.md|CONTEXT(\.es)?\.md|(.*/)?README(\.es)?\.md|\.devcontainer/|agents/_template/|skills/_template/|skills/data-analysis/|packages/shared/package\.json|\.gitignore|AGENTS\.md|\.agents/|pnpm-lock\.yaml|uv\.lock|\.github/workflows/)'
   ```
   and compare every printed path with I5.
5. **Secrets / PHI scan:** run the exact command from `AGENTS.md` §3 step 5:
   ```bash
   git diff --cached | grep -iE '^\+.*((password|passwd|api[_-]?key|secret|token)[[:space:]]*[:=]|[0-9]{3}-[0-9]{2}-[0-9]{4}|(date of birth|dob|nhs number|mrn)[[:space:]]*[:=])'
   ```
6. **Memory bank:** if I4 is `yes`, run `git diff --cached --name-only | grep -x 'memory-bank/progress.md'`.
7. **Verdict:** combine the results into the report below.

---

## Acceptance criteria

Each criterion is a yes/no check with a command. The commit is **ready** only if **all** pass.

- [ ] **AC1, branch:** the output of step 1 equals I1, and is not `main`.
- [ ] **AC2, checks:** if step 2 found a `package.json` or `pyproject.toml`, all its checks exit with code 0. If it found neither, I3 contains the text `no checks configured` (case-insensitive).
- [ ] **AC3, scope:** the staged file list from step 3 is **exactly** the I2 list, with no extra and no missing files.
- [ ] **AC4, protected paths:** every path printed in step 4 is covered by I5. An empty output also passes.
- [ ] **AC5, secrets / PHI:** the step 5 command prints **nothing**, or only lines listed in I6.
- [ ] **AC6, memory bank:** if I4 is `yes`, step 6 prints `memory-bank/progress.md`. If I4 is `no`, AC6 passes automatically.

---

## Output

Reply with this table, then one verdict line:

| Criterion | Result | Evidence |
|---|---|---|
| AC1 branch | ✅ PASS / ❌ FAIL | `feature/agent-memory-bank` |
| AC2 checks | ✅ / ❌ | "no checks configured" found in I3 |
| AC3 scope | ✅ / ❌ | extra: … / missing: … (or "matches I2") |
| AC4 protected paths | ✅ / ❌ | `.agents/…` (covered by I5) |
| AC5 secrets / PHI | ✅ / ❌ | no matches / the matching line(s) |
| AC6 memory bank | ✅ / ❌ | `memory-bank/progress.md` staged |

**Verdict:** `READY TO COMMIT` if all six pass. Otherwise `NOT READY`, followed by the failed criteria and what to fix. On `NOT READY`, do not commit (`AGENTS.md` §3 step 7).
