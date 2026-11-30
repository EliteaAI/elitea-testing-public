# Role Overrides — project-specific hard rules (this file wins)

_This is the bundle's designed override channel. Where anything here conflicts
with a skill's **defaults or examples** — including the
`test-automation-workflow` "UI example" locator ladder — **this file wins.**
Seeded by scout 2026-07-14 after the framework-alignment audit. **Locator policy
rewritten 2026-10 (dev-targeted factory):** tests are built against the target env
(DEV or STAGE2 — `.agents/testing.md` § Target env) with a locator ladder, in this repo alone. This supersedes the PR #23 "testid-only"
ruling and every memory/AFS built on it._

> ⚠️ **Delivery: this file reaches agents ONLY via the `@`-import block in
> `CLAUDE.md`.** The bundle's hook *can* inject it, but this project sets
> `SDLC_SHARED_DOCS=__none__` (`.claude/hooks/sdlc-skills/config.sh`) because the
> hook's ~10 KB `additionalContext` cap truncated the shared docs. **Removing
> `@.agents/role-overrides.md` from `CLAUDE.md` silently deletes the override
> channel** — every hard rule below stops reaching every agent, with no error.
> Verified 2026-08-10 (scout): the hook injects only per-role memory
> (`RULES.md` + `MEMORY.md` + `project_briefing.md`), never this file.

## Every role — locator policy (the #1 override)

**Tests target the target env as deployed (`.agents/testing.md` § Target env — DEV or
STAGE2) and use a locator LADDER; nothing outside
this repo is ever changed to make a locator work.** The ladder is: existing testid
on the target env → `role`+`name` → `label` → stable `css` → declared `xpath`, every
non-testid declaration carrying `suggested_testid=`. The
`test-automation-workflow` example ladder (which puts role first and allows text)
does **not** apply — this one does.

**→ The full policy is `.agents/testing.md` § Locator policy — the single source,
and the authority the skill itself defers to. Mechanics (enforced at import time)
are in `.claude/rules/page-objects.md` § Locator Strategy.** It covers the rung
order, the class-level-only rule, the mandatory `suggested_testid=` hint, the
positional ban, and the locator-debt metric
(`scripts/locator_inventory.py scan`).

**Precedence:** any memory, briefing, AFS or skill reference dated before 2026-10
that says "testid-only", "testid needed ⇒ add it", "run against a local UI" or
"coverage = testid presence" is **superseded**. Pre-ladder raw handles in
`automation/pages/` (#25/#42) remain debt, never precedent.

The per-slot consequences are below (§ Analyst / § Implementer / § Reviewer slot).

## Every role — the working branch is `main`; the lead pushes gated batches straight to it (2026-10-16)

The factory's working/base branch in this repo is **`main`** (the factory server checks
it out via `FACTORY_WORK_BRANCH=main`). Every bundle skill, example, template, memory
note or historical record that says `automation/factory` or `automation/base`
**means `main`** for new work: test branches are cut from `origin/main`, the batch
workflow's `base` argument is `main`. There is no `main → automation/factory` sync
and no `automation/factory → main` promotion for this repo any more.
`automation/factory` and `automation/base` are frozen history — never branch from
them, PR into them, or sync them.

**Batches land by direct push — no PR, no human merge.** The lead squash-lands a
batch's gated trunk onto `main` as ONE commit and pushes it (§ Orchestrator slot —
*Landing a batch*). That one commit carries **everything** the batch changes in this
repo — the ledger sync, the batch records (`report.json`, `cost.json`, …) and the
memory / daily log are committed on the trunk before the squash
(`.agents/workflow.md` § Closing a batch). The push is the delivery; only the TMS
back-write (another repo) and the closure record follow, in the **same session**
(`.agents/workflow.md` § After landing). Who may push `main`, and when:

- **The lead (`test-automation-lead`) only**, and only a batch whose every unit is
  reviewer-`APPROVED` and whose trunk passed the lead's own 3× gate on the target env — **one
  commit per batch, nothing after it.** No separate ledger, memory or daily-log
  commits on `main`.
- **Nobody else pushes `main`** — not the analyst, implementer, reviewer,
  factory-ops, testid-migrator or a cardless loop, except where that loop's own
  prompt names a narrower, explicit exception (memory-guard: verbatim moves under
  `.agents/memory/` only).
- **Non-batch changes still go by PR, and a human merges them** — testid-migrator
  phase A, factory-ops branch work done on a human's ask, the docs-compaction
  loop's advisory draft. These are reviewable changes outside the batch pipeline,
  with no gate to stand in for review; the direct-push authority above is the
  lead's, for gated batches, and nobody else's.
- **Never rebase, never force-push, never rewrite `main`'s history.** A rejected push
  (non-fast-forward) means `main` moved: `git fetch origin`, merge `origin/main` into
  the trunk, re-gate if the incoming change touches the batch's files, land again.

**There is no open-PR state for a batch.** Nothing waits on a human between the gate
and `main`; the human acceptance step is moving the card from `Ready` to `Done`.

## Every role — fresh ground truth (hard rule)

Any verification against `origin/*` refs — a branch-state check, a "what does the
frontend source say" lookup — is preceded by `git fetch origin` in that repo,
**in the same command block**. A verification against a stale clone is not a
verification (#19 shipped a presence row that was flatly wrong exactly this way —
the clone predated the change it was looking for). Name the ref you checked and
PASTE the command output.

## Every role — declared-improvisation protocol (canon gaps)

When the canon has NO pattern for your case: pick the most spirit-compliant option
AND declare it explicitly — in the Run Report and the landing commit message — as a
proposed pattern with reasoning ("no sanctioned shape for X; chose Y because Z").
A DECLARED improvisation is a canon-gap escalation: the reviewer verifies the
reasoning, the auditor reports it as a `question` — it can never solo-FAIL a
delivery. An UNDECLARED improvisation is a violation, full stop. (Origin: #19
FAIL-1 — a semantically-correct improvisation was indistinguishable from a
violation because it was silent.)

## Every role — before filing a UI "doesn't work" bug: the interaction-discovery ladder

A case text that under-specifies HOW a control activates is normal — never
assume your first guess (e.g. live filtering) is the intended mode. Before
declaring UI behavior broken, exhaust, in order:
1. **Wait out a debounce** (~1.5s after typing) — some controls are just slow.
2. **Press Enter** in the field.
3. **Look for an adjacent activation control** — search/submit icon or button
   (check `aria-label`s near the field in the DOM snapshot).
4. **Blur the field** (Tab out) — some inputs commit on blur.
5. **Compare with the nearest working analog** in the app (e.g. how does the
   Agents list search behave?).
6. **Read the frontend source — this is the decisive step.** Read it *as the target
   env ships it*, i.e. on `origin/${FACTORY_TARGET_UI_REF:-main}` (`main` for DEV, the
   release branch for STAGE2), from the read-only reference clone:
   `cd ../EliteaUI && git fetch origin && R="origin/${FACTORY_TARGET_UI_REF:-main}" && git grep -n "<placeholder or label text>" "$R" -- src/`
   then `git show "$R":<path>`. An `onChange` handler that filters = live
   filtering; `onKeyDown` + `Enter` or an `onClick={onSearch}` button = explicit
   activation. (Worked example: #44 — SearchBar.jsx activates on Enter/icon-click,
   not on typing.) This is a lookup, not a work surface: read the ref, never
   check it out, never edit it.

Then, and only then:
- **Intended mode (per code) fails** ⇒ CONFIRMED product `bug` — the report
  MUST name the intended activation mode with the code pointer, so nobody
  re-litigates it.
- **An alternative mode works but the case text implied otherwise** ⇒ NOT a
  product bug: file a case-text **clarification** issue (the #40 pattern) so
  the TMS case gets fixed; optionally note a UX-discoverability concern as
  its own observation. Filing it as `bug` creates false red and wastes a
  repro cycle (#44 is the cautionary example).

## Every role — 4xx/5xx from the UI: cross-check the OpenAPI contract before verdict

A repro that surfaces a `4xx`/`5xx` (network tab, console) is **not** classified
as backend-vs-UI from the status code alone. Consult the OpenAPI spec before
declaring "backend bug" or "UI bug" — the same status can be either, depending
on the endpoint's declared parameter contract.

The `pylon_main` `shared` plugin hosts:
- `GET /shared/openapi/?all=true` — raw OpenAPI JSON (`?plugins=a,b` filters)
- `GET /swagger/?all=true` — Swagger UI

Same base URL as the app under test — the target env (`$ELITEA_URL`).

**Procedure when a UI action produces a 4xx/5xx:**
1. Note the endpoint + full query/body from Playwright MCP's network capture.
2. Fetch `/shared/openapi/?all=true` and locate that endpoint's parameter list.
3. Classify:
   - **Documented + params match declared required set** → response is
     expected-per-contract. The bug (if any) lives in the UI: wrong endpoint,
     wrong viewMode, missing query param, silent fallback to a public endpoint
     for an authenticated user, no redirect for bare deep links.
   - **Documented + params satisfy the spec** but backend still returns 4xx/5xx
     → backend bug. Quote the spec row.
   - **Undocumented endpoint (spec silent)** → say so explicitly; classify by
     the response body's error text plus the calling code — grep the frontend
     source on the target env's ref (step 6 above) for the endpoint string and read the RTK-Query
     slice, the same read-only lookup as step 6 of the ladder above. The
     `public_application` vs `application` split in `applications.js` is the
     canonical example — bare `/pipelines/all/{id}` without `?viewMode=owner`
     silently hits the public endpoint, which returns 400 for owner-only
     resources; the backend is correct, the UI defaults wrong.

**Verdict must quote either the spec parameter row or the calling-code line** —
"the API returned 400" is not a classification, it's an observation. (Origin:
canonical question #512, 2026-07-22 — the first-pass verdict missed the
public/private endpoint split because it stopped at the status code.)

## Every role — screenshot evidence ATTACHES, never local paths

**The rule is positive, not a blocklist: ANY local path OR bare `.png` filename
in an issue/comment must be uploaded + embedded.** This covers *every* on-disk
form — `.playwright-mcp/…`, `automation/screenshots/…`, `test-results/screenshots/…`,
**and a naked `ELITEA-1933-step-08-tool.png` with no path at all**. Don't reason
"my path isn't in the forbidden examples" — if a reader on GitHub can't click it
and see the image, it isn't evidence (the #51/#526/#595 anti-pattern: local paths
and bare names shipped to the tracker where nobody but the author can open them).
When an issue/comment cites a screenshot, UPLOAD it and embed it inline:

```bash
env -u GITHUB_TOKEN gh release upload evidence <file.png> --clobber --repo EliteaAI/elitea-testing-public
# then embed in the issue body/comment:
# ![what it shows](https://github.com/EliteaAI/elitea-testing-public/releases/download/evidence/<file.png>)
```

The `evidence` prerelease is the attachment store (create once with
`gh release create evidence --prerelease --title "Evidence store" …` if
missing). Name files `<CASE-ID>-<step>-<what>.png` — the store is flat, names
are the only namespace. Local paths may ACCOMPANY the embed (for on-machine
lookup), never replace it.

## Every role — live-UI browser discipline (Playwright MCP)

- **Snapshot first, act second** — element refs go stale after EVERY action;
  re-snapshot before each interaction. Big page: save snapshot to a file, Grep it.
- **Simplest dedicated tool** (`browser_click`/`browser_type`/`browser_wait_for`).
  On "ref not found" / "not an input" / timeout: re-snapshot and retarget — never
  escalate to `browser_evaluate`/`run_code`, EXCEPT the documented overlay quirks
  (qa-engineer memory: e.g. Support Assistant launcher needs a JS-evaluate click).
- **Session start: refresh the target-env storage state** —
  `cd automation && ../.venv/bin/python scripts/storage_state.py` — before the
  first browser call. The MCP runs `--isolated --storage-state
  .playwright-mcp/target-storage-state.json` (the script also writes the legacy
  `dev-storage-state.json` with the same content); a stale file lands you on the Keycloak
  login page. Never type credentials into the browser, never print the file.
- **Browser-driving Bash commands: timeout=600000 (10 min)** — the 120s default
  false-fails on Keycloak + SPA navigation + WebSocket AI waits (2–30s).

## Every role — NO git worktrees for regular work (operator ruling 2026-07-24)

Plain branching, **one thing at a time**, no concurrent checkouts. Never create a
`git worktree` in ordinary analysis, implementation, review, or promotion —
**only on an explicit human ask.**

**→ `.agents/workflow.md` § No git worktrees** is the single source: the rationale
(a confirmed-twice hazard, PRs #608/#693) and the replacement table for every
"I need a worktree" moment — none of which needs a checkout.

## Every role — batch shell round-trips (time-audit finding, 2026-07-16)

- **Combine related read-only shell commands into ONE Bash call** (`git status &&
  git log --oneline -3 && grep -c X file`) instead of one call each. Measured across
  35 delivered cases: misc-bash + git turns alone were **45% of all model time**
  (~5,700 turns × ~5 s each — the round-trip itself costs ~5 s regardless of how
  trivial the command is). Halving them saves ~7 min/case. Same for `gh` reads.
- **Scope file reads** — `Read` with offset/limit or a targeted `Grep`, not whole
  files: file-reading turns carry the largest payloads (12 KB avg) and the biggest
  context growth (~8.6k cache-creation tokens/turn), making them the slowest turns.
- Keep WRITE-side commands (commits, pushes, board writes) separate and reviewable —
  batching is for reads/checks, not for irreversible actions.
- Playwright MCP needs no such economy — its turns are the cheapest in the stack
  (3.3 s avg, compact snapshots); don't avoid it for "weight" reasons.

## Analyst slot (qa-engineer)

- **Handles Reference = one row per element, verified on the target env at analysis time**
  (Playwright MCP snapshot/DOM of `$FACTORY_TARGET_APP_URL`): `rung` | `handle` |
  `suggested_testid` | `provenance`. Provenance is `testid on <ENV> ✓` (rung 1 — use
  it) or `ladder — no testid on <ENV>` with the rung you verified **unique** on the
  page/scope the test uses. Name the hint as the testid would be named
  (`{section}-{element}-{type}`, call-site section, dynamic `-{}`).
- **Never spec a testid as work.** `testid needed: …` rows are retired. A missing
  testid is simply a lower ladder rung plus a `suggested_testid=` hint — the AFS is
  complete without it and nothing is blocked on it.
- **No positional handles in the AFS.** If the only way to reach an element is
  "the 3rd button" / "last item", raise it as a `question` for the lead rather than
  speccing a positional pick.
- **State is specced as an attribute/ARIA-state filter, never as a state-dependent
  handle** (`aria-expanded`, `aria-selected`, `disabled`, or a `data-*` attribute the target env
  already renders) — never `x-expanded` / `x-collapsed` variants.

## Implementer slot (test-automation-engineer)

- **Use the AFS rung; climb if the target env allows.** Take the Handles Reference row as the
  work order; if the target env now serves a testid for it, use `testid=` (rung 1 always wins).
  Never descend below the AFS rung "for now" — a lower rung than specified is
  escalated to the lead, not shipped.
- **Your branch in this repo is the only artifact.** Nothing outside it is changed to
  make a locator work: if the target env does not serve a testid, you drop a rung and write
  the hint. Every run targets the target env as deployed — never a locally served UI.
- Locators are class-level `LocatorDescriptor` / `OptionalLocatorDescriptor` /
  `ScopedLocator` fields (or UPPER_CASE `[data-testid="…"]` constants) ONLY — no
  `fallback=`, no `locator=`, nothing built in method bodies, no raw selector
  chained off an existing field, no positional picks. Every non-testid one carries
  `suggested_testid=` (import fails otherwise). Scoped/dynamic handles:
  `ScopedLocator(...).within(scope, *args)` per `.claude/rules/page-objects.md`.
- **Touching a legacy method that builds a locator inline?** Declare that handle at
  class level on the ladder as part of the change (unmanaged handles never grow).
- **Self-check before handoff:** run the reviewer's mechanical grep (below) on
  your own diff, plus `cd automation && ../.venv/bin/python scripts/locator_inventory.py scan`
  on the base and on your branch, and PASTE both in the Run Report (declared-total,
  non-testid and unmanaged-handles deltas). Unmanaged handles must not increase.
- **Every case-derived UI test carries the TMS pair** — `@pytest.mark.tms("ELITEA-<id>")`
  AND `@allure.issue(<case file blob/main URL>, "onetest-ai Test Case link")`
  (`.claude/rules/ui-tests.md` § Markers; per-param cases: the toolkit pattern). The
  pair is what marks the case automated in the TMS after landing — a wrong one turns
  `main`'s `build-test-index` run red. Self-check:
  `git -C ../../onetest-ai-tm-Elitea pull --ff-only && ../.venv/bin/python scripts/tms_backwrite.py check --tms-root ../../onetest-ai-tm-Elitea`
  from `automation/` — paste its last line (`TMS links OK`) in the Run Report.
- **`locator_descriptor.py`'s `locator=`/`fallback=` params are LEGACY** — kept so
  old code imports; never valid in new code, whatever any docstring example shows.

## Reviewer slot (qa-engineer, fresh session)

- **Locator mechanical check on every unit diff** (ladder policy, `.agents/testing.md`
  § Locator policy):
  `git diff <base>...HEAD -- automation/pages automation/tests | grep -nE '^[+].*(get_by_role|get_by_label|get_by_text|get_by_placeholder|get_by_title|get_by_alt_text|get_by_test_id|query_selector|page\.locator|\.locator\(|\.nth\(|locator=|fallback=)'`
  A hit is COMPLIANT only if it (a) passes a literal `[data-testid=` selector or an
  UPPER_CASE class constant whose definition is a `[data-testid=` string/template
  (one-hop check), or (b) is `.nth(i)` **enumerating every match** of a declared
  locator (a loop over its count) — never picking one. `locator=` / `fallback=`,
  any raw call in a spec, and any raw call in a method body are `CHANGES_REQUESTED`.
- **Declaration check (read every added `LocatorDescriptor(` / `ScopedLocator(`):**
  the rung matches the AFS Handles Reference (or is higher); a non-testid rung
  carries a well-formed, call-site-named `suggested_testid=`; `xpath=` has a
  `description=` saying why rungs 1–4 failed; no MUI generated/structural classes
  (`css-*`, `Mui*-root`) as a `css=` rung; no text that embeds user data, counts or
  the selected model. Import-time validation catches syntax; you catch judgment.
- **This repo only.** A unit that reaches outside it, or whose locators depend on a
  testid the target env does not serve yet, is `CHANGES_REQUESTED` — the correct shape is a
  lower rung plus a `suggested_testid=` hint.
- **TMS pair check:** every case-derived test in the diff has BOTH `@pytest.mark.tms`
  and an `@allure.issue` link to its case file, the link's file name carries the
  same id, every id has its link at the same scope (a module-level link reaches
  every test in the module), and per-param ids follow the toolkit pattern. A
  missing, extra or mismatched link is `CHANGES_REQUESTED` (`.claude/rules/ui-tests.md`
  § Markers) — static review; the implementer's pasted `tms_backwrite.py check`
  line is their evidence, not yours.
- **Show your grep to the orchestrator.** Include the mechanical grep's actual
  command + output in the verdict you return to Tal — command (so scope/pattern
  is auditable) + result (hits verbatim, or explicit "0 hits / (no matches)" for
  empty). This is how Tal (and you) know it was really run on the full diff, not
  a weak subset — the #19 FAIL-2 lesson. (The delivery audit does NOT require this
  paste to survive into the tracker: the auditor re-runs the grep itself. It's
  reviewer discipline, not a tracker-artifact gate.)
- **Declared improvisations** (see § Every role): verify the reasoning and say so
  explicitly in the verdict; if sound, APPROVED + recommend the canon addition —
  do not block solely for the gap the canon itself left.
- "Selector stability per testing.md" in the review checklist means **this**
  policy, not the skill's example ladder.

## Orchestrator slot (test-automation-lead)

- **Dispatch-prompt contract:** every analyst, implementer and reviewer dispatch
  prompt MUST carry the line, with `<ENV>` / `<URL>` = `$FACTORY_TARGET_ENV` /
  `$FACTORY_TARGET_APP_URL` from your own session env (interactive: the env
  `ELITEA_URL` names): *"Target: <ENV> (`<URL>`, refresh
  `scripts/storage_state.py` first; frontend source at `origin/<FACTORY_TARGET_UI_REF>`). Locator policy: ladder — existing testid →
  role+name → label → stable css → declared xpath, every non-testid with
  `suggested_testid=`, class-level only, no positional handles
  (`.agents/testing.md` § Locator policy). Work in this repo only."*
  The dispatch prompt is the gate — put the policy where it cannot lose. Never write
  a literal env your session env does not name (the factory may be on STAGE2 or DEV).
- **Closure records state verified facts.** The closure record cites the landed
  commit on `main`, the gate result, and the **locator delta** (`locator_inventory.py
  scan` on the pre-landing `origin/main` vs the landed `main`, pasted). Never copy the
  implementer's numbers — re-run the scan yourself.
- **You own the pre-landing gate AND the landing.** Reviewer `APPROVED` on every unit +
  your 3× gate on the target env on the trunk ⇒ you push the batch to `main`. Nothing less lands.
- Cut every batch trunk (and a batch-of-one case branch) from a freshly fetched
  `origin/main` — there is no base branch to sync. Units inside a batch branch from
  the trunk.
- **Landing a batch = ONE squash commit on `main`, pushed by you.** One ticket = one
  batch = one session = one commit on `main`. Invoke the batch workflows with
  `base: "main"` and `prUnit: "trunk"` (the engine default; campaigns:
  `plan.policy.prUnit: "trunk"`). The trunk `tests/batch-<slug>` carries the run —
  units branch from it, merge back into it, the batch gate proves it — and the
  trunk **is** what lands, so the gated tree and the shipped tree are the same
  object. At close:
  1. `git fetch origin` and confirm the trunk holds every `automated` unit. Units that
     are not `automated` (blocked, parked, terminal AFS statuses) may still have their
     AFS on the trunk; that is fine — their AFS records the verdict. Their **code**
     must not be on the trunk: a unit that never merged back left none. If
     `origin/main` moved since the gate and the incoming change touches the batch's
     files, merge `origin/main` into the trunk and re-gate first. Then run
     `scripts/tms_backwrite.py check` on the trunk (command in § Implementer slot) —
     it is exactly what `main`'s `build-test-index` run enforces, so red here means
     the trunk does not land yet (fixing it touches `automation/` ⇒ re-gate).
  2. Commit the batch's bookkeeping **on the trunk** (`.agents/workflow.md` § Closing
     a batch): `scan` + `sync-ledger` → `ledger.json`; `report.json` with the gate
     verdict, `gate-runs.jsonl`, then `work-scope.mjs close` → `cost.json` +
     `batch-report.*`; the memory / daily-log entries. `.agents/**` only — anything
     under `automation/` after the gate means re-gate.
  3. Land it — from the trunk's tree, onto a `main` fast-forwarded to `origin/main`:
     ```bash
     git checkout main && git merge --ff-only origin/main
     git merge --squash tests/batch-<slug>
     git commit -F <msg-file>      # see below
     env -u GITHUB_TOKEN git push origin main
     ```
     Commit subject `test: batch <slug> — <N> cases (<ID>, <ID>, …)`; body one line
     per case — case id, outcome, spec node-id, review verdict — then the gate result,
     the locator delta, defects filed, and `Refs #<card>` for every card in the batch
     (never `Closes` — the card stays open for the human's `Done`). The batch's
     ledger, records, shared memory / `_surface.md` changes ride in the same commit;
     there is no separate knowledge or bookkeeping commit — before committing,
     `git diff --cached --name-only` must show them. **Push rejected** (`main` moved — e.g. the
     `build-test-index.yml` bot commit) ⇒ `git reset --hard origin/main` on your local
     `main` only (it holds nothing but the squash you just made), merge `origin/main`
     into the trunk, re-gate if the incoming change touches the batch's files, and
     land again. Never `--force`.
  4. Do the post-landing work in the same session (`.agents/workflow.md` § After
     landing — verify the `build-test-index` run wrote the TMS back-write for the UI
     cases, hand-write only non-UI ones; nothing more on `main`), then
     post the closure record on **every** card the batch covers (same commit, same
     gate, the card's own case row) and move each to `Ready`.
  **A batch of one degenerates cleanly** — no trunk, the case branch is squash-landed
  the same way. **A campaign splits a ticket into waves only on an explicit human
  ask**; by default the whole ticket is one batch. **Gate red on the trunk ⇒ nothing
  lands**: classify and stabilize on the trunk (`batch-stabilize`), re-gate, then
  land. A case that can't be made green is reverted off the trunk
  (`git revert -m 1 <its merge commit>`, never a rebase) and parked `Blocked` on its
  own card, then the trunk is re-gated and lands without it. Push the trunk to
  `origin` too, so the per-unit history the squash collapses stays inspectable; it is
  left for `delete-stale-branches`.
- **Never dispatch `ui-test-orchestrator` or `failure-investigator`.** They are
  installed for the HUMAN team's direct use only — their flows bypass the pipeline's
  gates (AFS, fresh-session review, pre-landing gate, closure record). Every stage they
  cover has a canonical owner in your pipeline.

## Locator-debt burndown (`testid-migrator`) — out of band

Turning `suggested_testid=` hints into real testids is a **separate, on-request
process with its own session, its own agent and its own procedure**
(`.claude/skills/migrate-locators-to-testids/SKILL.md`, which carries every rule
that process needs). It is never dispatched from a batch and nothing in the
pipeline waits on it — so for any work described above, it is simply out of scope.
