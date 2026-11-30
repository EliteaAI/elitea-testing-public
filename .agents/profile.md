---
project: elitea-testing
team: elitea-test-automation
issue-tracker: https://github.com/EliteaAI/elitea-testing-public/issues
default-branch: main
languages: [python]
---

# Elitea Test Automation — project card

Playwright/pytest suite automating onetest TMS cases against the Elitea platform,
built and verified against **the target env as deployed** (2026-10; DEV or STAGE2 —
`.agents/testing.md` § Target env). Locators follow a
ladder (existing testid → role+name → label → css → xpath, each non-testid with a
`suggested_testid=` hint). **Team goal: drive locator debt to zero** — measured by
`automation/scripts/locator_inventory.py scan` (locator policy: `.agents/testing.md`).
Currently UI-focused; API tests exist and
other surfaces (mobile, perf) may be added later — nothing in this seed assumes
UI-only.

## Tech Stack
- Playwright 1.61.0 + pytest 9.1.1 (Python 3.13, repo-local `.venv`)
- Page objects with class-level `LocatorDescriptor` / `ScopedLocator` on the locator ladder
- allure-pytest reporting (mandatory install extra)

## Build & Test
- Install: `.venv/bin/pip install -e ".[reporting]"`
- Test (from `automation/`): `../.venv/bin/pytest tests/ui/smoke/test_ui_smoke.py -v`
- Lint: `../.venv/bin/ruff check .`

## Environment & access

- **Primary base URL:** the target env with `APP_PREFIX=/app` — `https://dev.elitea.ai`
  (DEV, default) or `https://stage2.elitea.ai` (STAGE2). In factory sessions the loop
  exports `ELITEA_URL` / `APP_PREFIX` / project ids for it; interactively `.env.test` controls it (template:
  `automation/.env.test.example`).
- **API base:** `ELITEA_API_BASE` (the target env's backend).
- **Browser exploration auth:** `cd automation && ../.venv/bin/python scripts/storage_state.py`
  at session start — writes the Playwright MCP storage state (Keycloak sessions expire).
- **One target at a time** (`.agents/testing.md` § Target env). Nothing is built or served
  locally; the other deployed envs stay CI's job.

### Repo access map

| Repo | Access | Role |
|---|---|---|
| `EliteaAI/elitea-testing-public` | admin | this repo — tests, tracker, board. The only repo work is committed to |
| `EliteaAI/onetest-ai-tm-Elitea` | admin | TMS — cases, runs, defects |
| `EliteaAI/EliteaUI` | read | frontend source — **read-only reference**, grepped at the target env's ref (`main` for DEV, the release branch for STAGE2) to answer "how is this control wired as the target env ships it". Never edited, never built, never run |

### Roles & sample users

Env-var names only — **never secrets**. All resolve from `automation/.env.test`
(symlink to the master file in the parent folder).

| Role key | Purpose | Credential env vars |
|----------|---------|--------------------|
| `${TEST_USER}` | Standard authenticated user (Keycloak) | `TEST_USER_EMAIL`, `TEST_USER_PASSWORD` |
| API token | Direct API calls | `ELITEA_API_TOKEN` |
| GitHub toolkit test data | Fed INTO the Elitea UI/API to create GitHub toolkits & credentials (toolkit tests, `github_credential` fixture, guardrails tests — they SKIP without it) | `GIT_HUB_TOKEN` (in `.env.test`) |
| Jira toolkit test data | Same pattern for Jira toolkits | `JIRA_USERNAME`, `JIRA_API_KEY` |

**Do not confuse the GitHub tokens.** `GIT_HUB_TOKEN` (`.env.test`) is *test data for
the system under test* — it configures toolkits inside Elitea and must stay. The
shell's `GITHUB_TOKEN` is infra (github MCP server) and is exactly the token the
Identity rule below excludes from `gh` tracker writes. Neither is a tracker identity.

## Project systems

### Issue tracker
- **System**: github-issues
- **Project / board key**: `EliteaAI/elitea-testing-public` + GitHub Projects board **#9** (owner `EliteaAI`)
- **URL**: https://github.com/EliteaAI/elitea-testing-public/issues · https://github.com/orgs/EliteaAI/projects/9
- **Board status machine**: `Todo` → `Approved` (HUMAN-ONLY) → `In Progress` →
  **`Ready`** (agent-terminal: batch reviewed APPROVED, gated 3× on the target env, pushed to
  `main` by the lead as ONE commit carrying its ledger sync + records, TMS back-write
  done, closure record with *verified*
  facts posted, issue OPEN, awaiting human acceptance) → `Done` (HUMAN-ONLY: a human
  accepts the landed work and closes the issue). `Blocked`
  is a side state for REAL blockers only (`Waiting on #N`). Agents never set
  `Approved` or `Done` — humans own both ends. New issues auto-add
  to the entry column — file them unassigned, set no status.
- **Load-bearing labels**: `question` (parked decision) and `bug` (product defect) mark
  issues the factory must NEVER work as tasks; body must name origin ("Found while working #N").
- **Identity rule — NEVER write to the tracker as the shared token.** The shell /
  `.env` exports `GITHUB_TOKEN` (a shared token, wrong attribution, no `project`
  scope) which overrides the keyring login. **Every `gh` command that writes issues,
  comments, or board items MUST be prefixed with `env -u GITHUB_TOKEN`** so it runs
  as **the operator's own keyring account** — whoever is running the agents on this
  machine, not any specific person and not the shared token:
  `env -u GITHUB_TOKEN gh issue create …`, `env -u GITHUB_TOKEN gh project item-edit …`.
  Per-machine setup (once): `gh auth login` with your own account (scopes: `repo`,
  `project`, `read:org`), then `env -u GITHUB_TOKEN gh auth status` must show YOUR
  account as active. The shared `GITHUB_TOKEN` stays exported only for `.mcp.json`'s
  github MCP server.
- **Board #9 holds ONLY `EliteaAI/elitea-testing-public` issues.** Never
  `gh project item-add` an issue from another repo (`elitea_issues`,
  `elitea_support`, …) — it duplicates a defect the originating card
  already tracks, in a repo this board has no workflow states for, and lands in
  `Todo` (the reproduce loop's trigger column). Cross-repo visibility comes from a
  **back-link comment**, never a second card. (Two real incidents: elitea_support#1231
  via a stale support-agent config; elitea_issues#6039 via `file-app-bug` Step 4 —
  both removed.)
- **Dedup rule (intake cards)**: never `--search` — the index lags minutes and
  causes duplicate filings (#17/#18). Exact command:
  `.agents/test-automation.yaml` § `intake.dedup` (single source).
  *Bug* dedup is a different, wider check — see § Bug filing below.

### Test Management System (TMS)
- **System**: onetest (custom — markdown cases + GitHub-issue executions, MCP server `onetest-tms`)
- **Cases repo**: `EliteaAI/onetest-ai-tm-Elitea` (clone must sit as sibling `../onetest-ai-tm-Elitea`,
  aka `$OT_REPO_ROOT` — several scripts read `.onetest/` relative to cwd)
- **Configured in**: `.agents/test-automation.yaml` (adapter + transport + intake/back-write policy)

### Task source (where work to automate comes from)
- **Intake**: tms-folder — cases as `.md` files in
  `onetest-ai-tm-Elitea/tests/automated-full-regression-ui/` (other folders may come later)
- **Selector**: tag `automated:UI:regression`, status `draft`
- **Intake rules**: see `.agents/test-automation.yaml` § intake (dedup key
  `[Automate][ELITEA-<id>]` in title, already-automated exclusion,
  contradictory-metadata → report not guess). **No per-run card cap** — retired
  2026-08-10 by operator ruling; file the whole qualifying set in one sweep. Wave
  sizing is a planning decision made *after* intake, on the campaign card.

### Knowledge base
- **System**: readme-only + `docs/` (mkdocs) + `onetest-ai-tm-Elitea/docs/` for TMS docs
- **Elitea domain knowledge — installed skills** (from `bermudas/EliteaSkills`):
  `elitea-platform` (REST API reference, auth, endpoints — **load first** for any
  Elitea API question), `elitea-pipeline` (pipeline YAML/node types),
  `elitea-toolkit` (toolkit creation/linking), `elitea-testing` (predict endpoint,
  agent/pipeline run & debug). Use them to find exact endpoint paths, payload
  shapes, and platform semantics instead of reverse-engineering.

### Bug filing (defects discovered during analysis/runs)
- **Style**: github-issue, labelled **`bug`**, in `EliteaAI/elitea-testing-public`
- **Bundling policy**: strict-per-bug
- **Link originating case**: yes — body names the TMS case ID and "Found while working #<task>"
- **Dedup before filing (light — one command, not a research project).** Before
  filing a bug, check whether it is already tracked. Use the real-time list API,
  never `--search` (index lags → the #17/#18 dup filings):
  `env -u GITHUB_TOKEN gh issue list --repo EliteaAI/elitea-testing-public --label bug
  --state all --limit 300 --json number,title,state` then keyword-match the
  component + symptom locally. One pass; if nothing obvious matches, file and move on.
  - **Duplicate = same object + same trigger + same expected/actual.** Anything less
    is NOT a duplicate:
    - *Same pattern, different object/case/surface* ⇒ **sibling**, not duplicate.
      File it, and cross-link both ways (`sibling of #N — same pattern, different
      <object>`). Bucket-delete-toast vs files-delete-toast are siblings, not dupes —
      collapsing siblings destroys coverage.
    - *Match is CLOSED and it reproduces again* ⇒ **regression**, not duplicate. New
      issue, body says "regression of #M". Never re-mark a closed issue as a dupe.
    - *Unsure* ⇒ **file it**, with "possible duplicate of #N" in the body. A lost bug
      costs far more than a linked maybe-dupe a human merges in seconds. Dedup is
      never a filter that silently drops a finding.
  - **A real duplicate found BEFORE filing ⇒ do not file.** Instead comment the new
    occurrence on the existing issue (which case/step hit it + embedded evidence) so
    evidence consolidates instead of splitting, and say "not filed — already tracked
    as #N" in your Run Report / AFS.
  - **Two issues already exist ⇒ mark, never close.** Survivor is the **lower issue
    number** (oldest wins; migrate the newer's better evidence onto it first if any).
    On the newer: add the `duplicate` label + a comment "Duplicate of #M — <why>",
    and leave it **OPEN**. Agents never close issues (`Done` is human-only) — the
    `duplicate` label IS the human's sweep queue (`gh issue close <n> --reason duplicate`).
- **Never mask**: no `test.fail()`/skip/weakened asserts; isolated defect →
  `expect.soft()` with ticket linked; blocking defect → natural fail + `blocked`
- **Two trackers, two purposes** — do not conflate:
  - *This repo's `bug` issues* (`EliteaAI/elitea-testing-public`) — the lightweight,
    filed-during-analysis defect notes above (observed on the target env since 2026-10). **Unchanged — stays light;
    analysis is not distracted by target-env verification.**
  - *Application-bug tracker* `EliteaAI/elitea_issues` — the externally-visible tracker
    the dev team reads. A defect reaches it only after verification on the target env + an explicit ask.
- **Escalation path (know it exists; act only on an explicit ask).** A confirmed bug
  (verified on the target env via the `reproduce-elitea-bug` skill, verdict `repro:confirmed`) is
  escalated to `elitea_issues` via the `file-app-bug` skill — **ONLY on an explicit
  user request.** Agents NEVER file to `elitea_issues` on their own initiative: surface
  the confirmed bug and the escalation option, and wait. The *procedure* lives in those
  two on-demand skills (not here) so automation-analysis sessions never load it.

### Test case storage
- **Source of truth**: tms (onetest markdown files in `onetest-ai-tm-Elitea`)
- **AFS location**: `test-specs/<feature>/` in this repo (analyst output, git-tracked)

### Status reporting
- **TMS execution back-write**: yes — the case file in `onetest-ai-tm-Elitea` gets
  `execution_type: automated`, `status: ready`, `automation_test_id: <dotted
  tests.-rooted path>` (NOT the `.py::` node-id form, NOT `automation.`-prefixed; both
  fail CI correlation) and `automation_pr`. **UI cases: written by CI** — the
  `build-test-index.yml` run on the landed commit, from the tests' `@pytest.mark.tms` +
  `@allure.issue` pair; the orchestrator verifies it in the same session. Non-UI cases:
  the orchestrator edits by hand (`.agents/workflow.md` § After landing,
  `.agents/test-automation.yaml` § backwrite_on_done)
- **Comment the landed commit on the originating issue**: yes — work-log comments
  (🔧 started / 📝 update / 🚫 blocked / ✅ landed) + the `main` commit link on the
  tracking card
- **Board tracking**: assign self, move to `In Progress` when starting; `Blocked` +
  "Waiting on #N" when parked; `Ready` once the batch is landed on `main` and the
  closure record is posted (verified locator delta — see workflow.md § Closure record;
  never copy the implementer's claim); `Done` is human-only
- **Gating**: no automated result reporters wired into pytest; back-writes are never
  per-local-run — only the `main` push workflow (UI) or an explicit orchestrator
  action (non-UI) writes the TMS

### Automation PR policy
_(Heading kept for the many `§ Automation PR policy` references. Since 2026-10-16
there is no PR: this is the **landing** policy.)_
- **Base branch**: `main` (since 2026-10-16; `automation/factory` and
  `automation/base` are frozen history). A ticket's cases run as one batch; the
  batch trunk `tests/batch-<slug>` is cut from a fresh `origin/main` and lands as
  **one squash commit per batch** (a single case = a batch of one).
- **Merge policy**: **direct push by the lead — no PR, no human merge.** Once every
  unit is review-APPROVED and the lead's own 3× gate on the target env is green on the trunk, the
  lead squash-lands the trunk on `main` and runs `env -u GITHUB_TOKEN git push origin
  main` (`.agents/role-overrides.md` § Orchestrator slot — *Landing a batch*). Only the
  lead pushes `main`; never `--force`, never a rebase. There is NO CI before `main`;
  the gate run in the closure record is the evidence. Human acceptance = `Done`.
- **Branch protection**: `main` has none (rulesets `[]`, `protected: false`, checked
  2026-10-16). Adding a "require a pull request" rule would block every landing — change
  this policy first.
- **One commit, one repo.** A batch's commit touches this repo only — nothing outside
  it is changed, and nothing in it waits on another repo's review.
- **No promotion step for this repo** — batches land on `main` directly.
  `batch-promote` remains only for the `automation/testids` branches in the frontend
  repos. See `.agents/workflow.md` § Promotion.
- **Squash / rebase / merge**: **squash** — `git merge --squash` of the trunk, one
  commit on `main` per batch (subject `test: batch <slug> — <N> cases (<IDs>)`, body
  one line per case + `Refs #<card>`, never `Closes`).

### Additional notes
- Parent folder of this clone = the workspace (plain directory, NOT a git
  repo — never `git init` it; the sibling layout is load-bearing).
- No `env.sh` — paths are repo-relative (`../onetest-ai-tm-Elitea`);
  `GITHUB_TOKEN` comes from the master `.env` when needed by `.mcp.json`.
- Repos sit on OneDrive — git operations are slow, background them, don't assume hangs.
- Never shallow-clone any of the sibling repos (`test -f .git/shallow` to check;
  `git fetch --unshallow origin` to fix) — shallow clones break history-walking merges.
