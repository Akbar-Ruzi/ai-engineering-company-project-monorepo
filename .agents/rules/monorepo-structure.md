# Rule: monorepo structure (where new code goes)

**Scope: always active.** Apply this rule to every task in this repository, whatever files it touches.

**Why:** the HealthCore monorepo gives each top-level folder one responsibility. Code in the wrong place, or in a parallel folder tree, breaks that map for every future agent and developer.
**Sources:** the template's root `README.md` ("Where should I put this?" and "How to start"), and the folder map in [`memory-bank/techContext.md`](../../memory-bank/techContext.md) §3–§4.

---

## 1. Put new code in the folder that owns it

Decide with this table, which follows the root `README.md` decision guide:

| If the new thing… | It goes in |
|---|---|
| has screens or buttons, and is public-facing (corporate site, home `/`) | `uis/website/` |
| has screens or buttons, and is internal (dashboards, HR portal; entry view on `/`) | `uis/backoffice/` |
| exposes an API or runs on a server / queue | `services/`, inside the single centralized FastAPI app (decision D4) |
| is raw or exported data | `data/raw/` |
| moves or transforms data | `data/pipelines/` (outputs go to `data/process/`) |
| measures AI or pipeline quality | `data/eval/` |
| is an AI assistant with a goal (product agent) | `agents/<agent-name>/`, starting from `agents/_template/` |
| is a reusable AI capability for a product agent | `skills/<skill-name>/` |
| gives an AI model access to tools or APIs | `mcps/<server-name>/` |
| is n8n or scheduled automation (reminders, Monday 7am report, alerts) | `workflows/` |
| is code imported by 2+ folders | `packages/` |
| is a schema, template, or asset (not a library) | `shared/` |
| is architecture or team-wide documentation | `docs/` |
| is Docker, deploy, or cloud config | `infra/` (`docker-compose.yml` stays at the repo root) |
| is a one-off script | `scripts/` |
| is a CLI tool with its own package | `internal/` |

If nothing in the table fits, **stop and ask** the developer. Do not invent a new location.

## 2. Never create a parallel tree

- **Do not create** new top-level folders such as `/frontend`, `/backend`, `/api`, `/apps`, `/web`, `/server`, `/client`, or `/src`.
- **Do not create** a second frontend or a second API outside `uis/` and `services/`.
- Creating **any** new top-level folder requires explicit developer confirmation (`AGENTS.md` §5).

## 3. Read the folder's README first

Before adding a file to a folder, **read** that folder's `README.md` and follow it. Folder READMEs are protected (`AGENTS.md` §4): follow them, don't rewrite them.

## 4. One subfolder + README per new unit

Every new app, service, agent, MCP server, workflow, or pipeline **gets its own subfolder with a `README.md`** that states: its goal, the technology used, and how to run it (root `README.md`, "How to start", step 6). A new skill gets its own subfolder with a `SKILL.md` instead. Never drop loose files into the root of a top-level folder.

## 5. `.agents/` is not `/agents` or `/skills`

| Folder | Contains | Example |
|---|---|---|
| `.agents/rules/`, `.agents/skills/` | Instructions for **coding agents** working in this repo | This rule |
| `/agents`, `/skills` | HealthCore **product code** | A future HR chatbot |

Never put coding-agent rules or skills in `/agents` or `/skills`, and never put product code in `.agents/`.

## 6. Record structural changes

When you create a new app, service, or other unit (§4), **update** `memory-bank/progress.md` (status and change log). If you made a structural decision, such as naming the FastAPI subfolder (open question Q2), **record** it in `memory-bank/techContext.md` §5 in the same change.

---

## Check before finishing

These must all be true. Each one can be checked with a command:

- [ ] No unapproved new top-level folder or root file. This prints every top-level entry that does not exist on `main`, and it must print nothing except entries the developer confirmed:
  ```bash
  comm -13 <(git ls-tree --name-only main | sort) <(git diff --cached --name-only --diff-filter=A | cut -d/ -f1 | sort -u)
  ```
- [ ] Every new unit folder has a `README.md` (or a `SKILL.md`, for skills).
- [ ] Nothing new under `/agents` or `/skills` is an agent instruction, and nothing under `.agents/` is product code.
- [ ] `memory-bank/progress.md` is updated if a new unit was created.
