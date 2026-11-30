# Factory mode

Run the test-automation team unattended. Same Tal, same skills, same tracking
discipline as your interactive sessions — a loop launches him instead of you.

## How the two modes fit together

**Headed mode does not care about any of this.** Interactive Tal is the
untouched bundle — no board duties, no statuses, no factory awareness. When
you want work queued, you just ask him ("file an issue per un-automated
case") and that's his ordinary issue-tracking skill, on request. The board is
YOUR control panel for the factory, not a discipline imposed on your
sessions.

```
 you (+ headed Tal on request)              the factory (unattended)
 ─────────────────────────────              ────────────────────────
 issues get filed → land in Backlog         works ONLY cards in Approved
        │                                            │
        ▼                                            ▼
 you approve: drag to Approved ──────────▶  run.sh picks the next one
                                            one issue = one conversation
 handle its questions/bugs, then                     │
 drag back to Approved ◀─────────────────   questions/bug park the
                                            card as Blocked and stop
```

**One gesture runs everything: the drag to `Approved`.** It starts new work,
wakes answered work, and retries stuck work. Nothing is ever worked without
it. All board duties live in the factory's loop prompts — the agents follow
them because the dispatch says so, only there.

## Setup (once)

0. If you copied `factory/` here by hand, restore the execute bits first —
   copying can drop them (`zsh: permission denied` on step 6 means this):

   ```bash
   chmod +x factory/*.sh
   ```

1. Create the tracking repo and a Projects v2 board with Status columns:
   `Backlog · Approved · In Progress · Blocked · Done`. In the project's
   settings enable two built-in workflows (UI-only, no API — setup.sh cannot
   check these): **auto-add** for the tracking repo, and **item added →
   Status: Backlog**. From then on every issue filed lands on the board by
   itself — by you or by Tal planning.
2. `gh label create question -R <tracking-repo>` and same for `bug` —
   the child-issue types (conversation places, never worked as tasks).
3. Fill in `factory/config.env` (repo, board number, status names).
4. *(Optional)* Copy `factory/SEED.md` into the work repo's
   `.agents/profile.md` § Project
   systems — ONLY if you also want interactive sessions to know the board
   exists (e.g. so headed Tal files straight into it by habit). Skip it and
   headed mode stays completely board-unaware, which is fine. If you do seed:
   the seed and the loop prompts are mirrors — same labels, same parking
   lines, same board duties; change a convention in both or the board goes
   bilingual (`setup.sh` cross-checks the facts, prose is on you).
5. Two keys in the **work repo's** `.claude/settings.json` (added to your
   existing file — the harness itself ships no `.claude/`; every agent-facing
   file comes from the repo a loop's `WORKDIR` points at):

   ```bash
   jq '. + {cleanupPeriodDays: 90, enableAllProjectMcpServers: true}' \
      .claude/settings.json > /tmp/s.json && mv /tmp/s.json .claude/settings.json
   ```

   `cleanupPeriodDays`: each issue owns a long-lived conversation; the 30-day
   default expires them mid-case. `enableAllProjectMcpServers`: the repo's
   `.mcp.json` servers (Playwright, TMS, …) need approval to load, and
   headless sessions have nobody to approve — without this they silently run
   without the project's own tooling.
6. `gh auth refresh -s project` if your token lacks the project scope, then
   `./factory/setup.sh` — it tells you what's still missing and caches the
   board ids the escalation write needs.

Factory sessions run with `PERMISSION_MODE="bypassPermissions"` (config.env):
unattended sessions cannot click "approve", so a permission wall dead-ends the
run — the first live attempt proved it. Your interactive sessions are
untouched. This makes the next paragraph more than a nicety:

The lead lands each gated batch by pushing straight to the work repo's `main`
(no PR — `.agents/role-overrides.md` § the working branch is `main`). So the
guard on `main` is the loop-prompt rule itself — "land only after a fresh
APPROVED review and the lead's own 3× gate on the target env" — plus the `control` loop's
independent audit of every landed commit. Do NOT add branch protection that
requires a PR on `main`: it would reject every landing. If you want a platform
guard, restrict pushes to `main` to the factory's identity and the humans who
own the repo.

## Landing on an existing project (minimal)

Already have agents filing issues in GitHub, and no appetite for the full
setup? The minimum is:

1. Add two Status columns to your existing board: `Approved` and `Blocked`
   (`In Progress` and `Done` usually already exist).
2. Point `factory/config.env` at your existing repo and board — `TRACKING_REPO`
   may be the work repo itself; a separate repo is a recommendation, not a
   requirement. Map the status names to your actual column names.
3. `./factory/setup.sh && ./factory/run.sh tal --once`.

That's all: the loop prompts carry the board duties themselves, so nothing
needs seeding — headed mode neither knows nor cares that a factory exists.
Do create the `question`/`bug` labels early (step 2 above, two commands):
they are load-bearing — the loop refuses cards carrying them, which is the
only thing stopping a bug report dragged to `Approved` by mistake from being
"worked" as a task. Until they exist, that guard is inert.

## Which tasks the factory picks up

One switch: **status `Approved`**. That column means exactly "the factory may
work this now" — nothing enters it except by a human's drag, and everything a
human or Tal files starts in `Backlog`. Tasks you track for yourself simply
never go to `Approved`. Question/bug issues are conversation places, never
tasks: loops refuse them even if one lands in `Approved` by mistake.

When the factory gives up on a card (3 stalled sessions), it comments and
parks the card as `Blocked` — the one time a script touches the board — so
the retry gesture is the same as everywhere else: drag back to `Approved`.
The counter resets at escalation, so a dragged-back card gets three fresh
attempts, and it resumes its conversation — the agent remembers what already
failed (add a steering comment before dragging to point it somewhere new).
If the repeated failure smells like the *conversation* is the problem — the
agent stuck in a wrong mental model — close the issue and file a fresh one
referencing it: new number, new conversation, genuinely clean start.

## Use

```bash
# Fill the backlog — that's Tal's job, in a regular session:
#   "Compare smoke/ and the WebQA folders against tests/ and file a Backlog
#    card in the tracking repo for every case that has no spec yet."
# …then drag the ones you approve to Approved, and:
./factory/run.sh               # work them until the board is empty
```

Ctrl-C stops it; nothing is lost. Each issue owns one conversation per agent
(id derived from the issue number, posted on the issue). The loop always tries
to resume it, and starts fresh under the same id if it doesn't exist yet, has
expired, or you moved machines — the thread carries the history either way.

**Blocked cards.** The parking comment names what the task waits on
(`Waiting on #63 #64`); each child names its task. Handle the children however
fits: answer a question in its thread, close a fixed bug, close an irrelevant
one as not-planned, or comment handling guidance on a real bug and **leave it
open**. Then the one gesture that matters: **drag the task back to
`Approved`** — the factory never guesses whether your answering is finished;
you say so with the drag. Dragged-back cards **jump the queue** (existing
conversations before fresh cases), and the agent resumes warm, reading the
children's threads for your answers and decisions.

**One conversation per issue, never two.** For history, read the issue thread
(that's what the work log is for). To steer, comment on the thread — the agent
re-reads it on every resume. To go hands-on: stop the loop,
`claude --resume <id>` from the factory's directory, work with the agent,
exit, restart the loop. (Issue comments never include that directory — they
are public; the operator knows where the factory runs.) Never resume while the loop is running, and never
fork — a second context on one issue diverges silently.

Don't move or rename the work-repo folder while cases are open: the directory
is part of conversation identity. If you do, the loop stops and tells you,
rather than silently restarting every case from scratch.

## When a coped-with bug finally gets fixed

A bug left open with handling guidance means some merged tests are coping with
it (isolated soft-asserts, adjusted flows). When it gets fixed for real:

1. Find what coped with it — the bug's thread names the task that filed it,
   and the rest are one search away:
   `gh issue list --search '"Waiting on #64" in:comments' -R <tracking-repo>`
2. **Reopen** the affected task and **drag it to `Approved`** — the same
   gesture as every other wake; a card's past doesn't matter to the queue.
   The factory resumes the task's original conversation, which remembers
   exactly what was masked and why. Comment "bug #64 is fixed — restore the
   real asserts", and close the bug.
3. Prefer a fresh card when the rework's scope differs from the original task
   (one bug touching five tests) — file it referencing the bug; old tasks
   stay closed history.

## Several agents at once

A loop = an agent + a queue filter + a prompt: `factory/loops/<name>.env`
(`AGENT`, `QUERY`, `POLL`, `WORKDIR`) and `factory/loops/<name>.md` —
the agent's complete unattended prompt: who it is, what changes with no human
present, its mission, and what `Done` means. Every session's dispatch is that
file plus one line naming the issue. Subagents never see it: they get their
own agent definitions and hook-injected context, exactly as in interactive
mode.

```bash
./factory/run.sh              # loops/tal.env — Tal on Approved cases
./factory/run.sh sage         # loops/sage.env — another agent, its own queue
./factory/run.sh --all        # every loop in loops/ at once; Ctrl-C stops all
```

Each loop sets its own cadence via `POLL` (`30s`/`5m`/`1h`): with it, an empty
queue means "sleep, check again" at zero token cost; without it, the run ends.

**A verdict-only loop (agent never moves cards) must set `STATUS_ACTIVE=""`**
in its `.env`. The `In Progress` query exists as a retry path for a loop's
OWN mid-flight work; a verdict-only loop has none — its retry state is its
own trigger column (still there, still unlabeled). A control loop audited a
mid-delivery card through this query before claim-gating existed; the claim
gate now blocks that too, but the empty override remains the honest
statement: this loop owns nothing mid-flight.

**A loop whose tasks ARE bug issues** (a reproduce loop triggered by its own
column) must override `CHILD_LABELS="question"` in its `.env` — otherwise the
child-issue guard refuses every bug card and the queue reads empty (live
finding). The global guard still protects every other loop; the override is
per-loop, like everything else in a loop env.

**Queue disjointness is your job — and an empty `QUERY` is a catch-all.**
`QUERY` terms are ANDed onto every queue read; Tal with `QUERY=""` takes every
card in his trigger column, including ones meant for a specialized loop. Pair
each specialized filter with its negation on the catch-all: sage
`QUERY="label:repro"` ⇒ tal `QUERY="-label:repro"` (negation verified against
a live board). A loop can also react to a **different column entirely** —
`STATUS_READY="Repro"` in its `.env` overrides the trigger per loop (any
config.env value can be overridden per loop; the env is sourced after it).

**`In Progress` is claim-gated, not query-gated.** Every dispatch first
writes `state/claim-<issue>` naming the loop; a card in the shared
`In Progress` column is claimable ONLY by the loop the claim names — a
transcript proves who EVER worked a card, the claim says who is mid-flight
NOW. Last writer wins (dispatching from a trigger column takes ownership, so
re-routed cards transfer cleanly), and the claim is cleared when the card
leaves the loop's queue. An `In Progress` card with NO claim — dragged there
by hand, or mid-flight when you upgraded to claim-gating — is left alone
with a log line: drag it back to a trigger column to (re)start it. Query
disjointness therefore only has to hold across TRIGGER columns; the negation
pairing above routes fresh cards, it no longer protects mid-flight ones.

**Exclusive loops**: `EXCLUSIVE=1` makes a loop wait until every other loop's
current session finishes, then hold a lock while each of its own sessions
runs — all other loops pause at the gate meanwhile. For work that must never
run in parallel with anything (schema migrations, repo-wide refactors). Locks
are PID-stamped and stale-swept, so a killed loop never deadlocks the fleet.

If two loops **write code** at the same time, give each its own clone via
`WORKDIR` — two agents editing one working tree collide in git. Conversation
ids include the agent name (`repo#issue#agent`), so different agents get
different conversations even on the same card — a sage repro conversation and
a later Tal automation conversation on one issue never mix. Two loops sharing
one agent share conversations per issue, which is exactly why their queues
must not overlap.

## A loop on another board — `verify`

A loop env may point at a different repo and board than `config.env`
(`TRACKING_REPO`, `PROJECT_OWNER`, `PROJECT_NUMBER`). `loops/verify.env` does:
the `verify-issue` agent (EliteaAI/.claude qa-kit) AI-verifies every **Bug** in
**In Testing** on the ELITEA product board (EliteaAI project 1,
`EliteaAI/elitea_issues`) that has no AI-verification outcome yet, posts a
report comment and sets exactly one outcome label. It is verdict-only — the product board is routed by
humans, so nothing in this loop ever moves a card:

| Concern | How the loop handles it |
|---|---|
| Selection | In Testing + issue type **Bug** + milestone **`MILESTONE`** (e.g. `R-2.0.9` — the one value to change per release, in `verify.env`; bugs without a milestone are excluded; `setup.sh` checks it is an open milestone) + no `ai-verify:*` label except the marker `ai-verify:by-loop`. `QUERY` nominates (it lists every dequeuing label — the search cannot match a prefix; `setup.sh` checks the list); `QUEUE_EXCLUDE_PREFIX="ai-verify:"` + `QUEUE_MARKER_LABELS="ai-verify:by-loop"` decide, reading the issue's own labels (the search index can lag a label change) |
| Marker | `LOOP_MARKER_LABEL="ai-verify:by-loop"`: added by `run.sh` on every dispatch, whatever the outcome — `label:ai-verify:by-loop` lists everything the loop touched. Never dequeues; the publish script keeps it |
| Outcomes | **verdict** (`passed` / `failed` / `passed-partially`) or **`blocked`** (ran to the end but could not verify: not deployed, no creds, login failed, …) — set by the agent's publish script. **Interrupted** (no publish: crash, pod restart, network, model-gateway error) — the card stays queued, retried |
| Retry of interrupted runs | after `RETRY_DELAY="15m"`, in a **fresh conversation** (`FRESH_CONVERSATIONS=1` — never `--resume`: a conversation the gateway once rejected is rejected on every resume); after `MAX_ATTEMPTS` → `ESCALATE_LABEL="ai-verify:stopped"` + comment. Never a card move |
| Opt out | a human adds **`ai-verify:skip`** (e.g. a bug that needs a real Microsoft sign-in); the loop never sets it |
| Re-verify / retry | remove the outcome label (`passed` / `failed` / `blocked` / `stopped` / `skip`); `by-loop` may stay. A bug that failed, got fixed and returned to In Testing keeps its old verdict until a human removes it (automatic re-verification is out of scope) |
| Run artifacts | `ARTIFACT_RUNS_DIR=".ai-verify/runs"`: an issue's run folder is removed once it left the queue (evidence + report are on GitHub); unfinished ones are pruned after `ARTIFACT_KEEP_DAYS` (7). Transcripts: `cleanupPeriodDays` = `VERIFY_TRANSCRIPT_DAYS` (14) |
| Product-tracker noise | `INTRO_COMMENT=0` and tokenomics off — only the agent's report reaches the ticket |
| Shared state | `state/board.json` and `state/claim-<n>` belong to the home board/repo; a foreign board/repo gets `board-<owner>-<n>.json` and `claim-<owner>_<repo>-<n>` (issue numbers repeat across repos) |
| Spend | `MAX_SESSIONS_PER_DAY` caps dispatched sessions per UTC day; the queue waits at the cap |
| Broken workspace | `REQUIRES` lists paths the sessions need; missing → the loop refuses to start instead of escalating every card |

Env switch, trigger column per env and the `ai-verify-env:<ENV>` label: § Target env.

Its `WORKDIR` is a qa-kit workspace, `/opt/work_dir/verify-ws`, built on every
container start by `docker/verify-ws.sh` (EliteaAI/.claude + EliteaSkills + its
own elitea-testing-public clone on `main`, then `qa_kit.py setup`). It is
deliberately not `/opt/work_dir` itself: Claude Code reads `CLAUDE.md` from
parent folders, so a `.claude/` there would leak into every tal session.
Credentials are per env (`ELITEA_URL_DEV`, `ELITEA_TOKEN_DEV`, … — chart
`extraEnv`). Env rule (`verify.md` Delta 1): an env named in the issue comments wins, otherwise
**DEV** — the loop never stops for "env not defined"; the deployment gates still run on the chosen env.

Pilot or debug one card — `ONLY_ISSUE` pins the run (the queue rules still
apply, so the card must be a Bug in the column with no outcome label):

```bash
ONLY_ISSUE=7327 VERIFY_WORKDIR=~/PycharmProjects/elitea_local ./factory/run.sh verify --once
```

## Target env — which ELITEA env tal tests against

The tal loop builds and gates tests against ONE deployed env, chosen by a single
line in `loops/tal.env`:

```bash
TARGET_ENV="STAGE2"     # or "DEV" — one of targets/*.env
```

| Piece | Role |
|---|---|
| `targets/<ENV>.env` | the env's facts: `TARGET_URL`, `TARGET_API_BASE`, `TARGET_APP_PREFIX`, private / team / users-team / public project ids, `TARGET_UI_REF` (the EliteaUI ref it is deployed from — `main` for DEV, the release branch for STAGE2), `TARGET_BUG_ENV` (the `bug-env:*` label), and the **names** of the pod env vars that hold its secrets (`TARGET_TOKEN_VAR` …) — never values |
| `target.sh` | sourced by `run.sh` / `setup.sh`: loads the file and exports `ELITEA_URL`, `ELITEA_API_BASE`, `APP_PREFIX`, `ELITEA_PROJECT_ID`, `ELITEA_TEAM_PROJECT_ID`, `USERS_TEAM_PROJECT_ID`, `PUBLIC_PROJECT_ID`, `ELITEA_API_TOKEN`, `TEST_USER_EMAIL`, `TEST_USER_PASSWORD` + `FACTORY_TARGET_*` for the loop's sessions. Unknown env or an empty secret → `run.sh` refuses to dispatch |
| `loops/tal.md` | names the env through `{{TARGET_ENV}}`, `{{TARGET_APP_URL}}`, `{{TARGET_UI_REF}}`, `{{TARGET_BUG_ENV}}` (`{{TARGET_URL}}` too), filled in by `run.sh` |
| `docker/docker-entrypoint.sh` | checks `../EliteaUI` out at the target's `TARGET_UI_REF` |
| `setup.sh` | preflight: the target resolves, its API token is accepted by `<api>/auth/user/`, the UI clone is on the right ref |

The verify loop has its own `TARGET_ENV` in `loops/verify.env` (with
`TARGET_EXPORTS=0`: facts only — the verify kit reads its own `<NAME>_<ENV>`
keys). A target file may carry per-loop overrides, `TARGET_<LOOP>_<VAR>=…`,
applied over the loop env by `factory_target_loop` — that is how ONE switch also
moves the verify queue:

| `verify.env` `TARGET_ENV` | Trigger column | Dequeues on | Env rule (`verify.md` Delta 1) | Escalation label |
|---|---|---|---|---|
| `DEV` | `In Testing` | any `ai-verify:*` outcome (prefix) | an env named in comments, else DEV | `ai-verify:stopped` |
| `STAGE2` | `Verified on DEV Env` | `ai-verify-env:STAGE2` / `ai-verify-stopped:STAGE2` / `ai-verify:skip` (exact labels — the bug already carries its DEV verdict) | always STAGE2 | `ai-verify-stopped:STAGE2` |

Every published report also labels the ticket **`ai-verify-env:<ENV>`** (set by
the kit's publish script, never removed) — the record of which envs a ticket
was verified on. The deploy gate compares the PRs merged into the env's branch
(`ELITEA_BRANCH_<ENV>`, chart: `main` for DEV, the release branch for STAGE2 —
bump it with `TARGET_UI_REF`). Re-verify on STAGE2 = remove
`ai-verify-env:STAGE2` (or `ai-verify-stopped:STAGE2`).

**Switch** (either way): change `TARGET_ENV` → MR → image build → rollout (the
pod restarts and re-clones). Before switching TO an env, its secret must be in
the pod (STAGE2: GCP property `elitea_api_token_stage2`, chart
`external_secrets_extra`) — otherwise the loop refuses to start, it does not
fall back. With every release, bump STAGE2's `TARGET_UI_REF` to the release
branch STAGE2 now serves.

**Add an env**: copy `targets/DEV.env` to `targets/<ENV>.env`, fill in the
facts, add its token property to the GCP secret and `external_secrets_extra`.

## Updating the scripts

**Stop the fleet before copying a new `run.sh` over it.** Bash reads scripts
lazily from disk: overwrite a running one and the live processes can execute
old and new code spliced at arbitrary offsets — undefined behavior that looks
like impossible bugs. Sequence: Ctrl-C → check `ps` for surviving `claude`
processes → copy → relaunch. Also check for orphaned bundle hooks spinning at
100% CPU after a stop (`pkill -f "hooks/sdlc-skills/session-start"`) — a
session killed mid-startup can leave its SessionStart hook busy-looping
(bundle bug, observed live; harmless except to your battery).

The one safe way to update a *running* loop's script is an atomic rename:
write the new file beside the old one and `mv` it over. The running bash
keeps reading its old inode to the end, and the next launch gets the new
file. A `cp` over the file is what splices; `mv` never does.

## When the board goes quiet: the GraphQL rate limit

`board read failed — queue read: Approved: … API rate limit exceeded …
(GraphQL pool resets at 20:31)` for pass after pass is not a broken loop.
Every board read is a GraphQL call, and GitHub gives each *user* one pool of
5000 points per hour, shared by every token that user holds: the loop's
keyring login AND every `gh` call the agents make inside their sessions
(`gh issue list --limit 300` dedup sweeps are the heavy ones). When it is
exhausted, every read fails until the hourly reset and the loop idles at its
`POLL` cadence naming the reset time; nothing is lost and nothing needs a
restart. A card whose post-session status read fails is *deferred* — not
counted as a stalled attempt, not counted as done — and re-read next pass.
Two things follow: loops and agents sharing one GitHub account across several
machines share one pool; and a loop can be given its own identity with
`export GH_TOKEN=…` in its `.env` (its comments and the escalation write are
then attributed to that identity).

## Cardless loops — missions on a cadence, no card needed

Not everything is card-driven. `CARDLESS=1` in a loop's `.env` skips the
queue entirely: the loop runs its mission on the `POLL` cadence and sleeps —
no claims, no attempts, no outcome reads. First use: intake
(`loops/EXAMPLE-intake.*`) — scan the TMS source for un-automated cases on a
6-hour tick and file Backlog cards (capped per run, deduped by title against
open AND closed issues; a human still approves every card by dragging).
Whatever a cardless mission files lands on the board like anything else.

Every cardless tick runs in a fresh conversation (random id, echoed in the
loop banner so the transcript stays findable). Memory was never load-bearing
here — dedup is always against the board, never against memory — so a
persistent conversation only accumulated token cost and stale context across
months of ticks; each tick now starts clean and its transcript expires under
`cleanupPeriodDays`. Cardless loops honor the exclusive gate like everyone
else, and join `--all`.

## Example loops

Every `loops/EXAMPLE-*` pair is a working loop from the reference project,
renamed so `--all` skips it. Copy one, drop the prefix, adapt the repo names
and skills it mentions. Each shows one pattern:

| Example | Pattern it shows |
|---|---|
| `intake` | cardless: scan the TMS source, file cards, never work them |
| `sage` | the simplest card-driven loop on its own trigger column (`Reproduce`), with the `CHILD_LABELS` override a bug-working loop needs |
| `reproduce` | dequeue by LABEL, not by card move: the agent stamps a verdict + terminal label, the loop's `QUERY` excludes it |
| `control` | verdict-only audit of `Ready` deliveries: `STATUS_ACTIVE=""`, own `SID_SCOPE` so it never resumes the deliverer's conversation |
| `verify` (active, not an example) | verdict-only loop on ANOTHER board: label dequeue + label escalation, own workspace, daily spend cap — see [A loop on another board](#a-loop-on-another-board--verify) |
| `track-app-issues` | poll an upstream bug tracker and un-park `Blocked` cards when the fix ships (draft) |
| `docs-compaction` | cardless + `EXCLUSIVE`, weekly: propose a dedup PR, never merge it |
| `memory-guard` | cardless + `EXCLUSIVE`, nightly: archive per-role memory over the hook's context budget |

## What each piece is

| File | Does | Writes to board? |
|---|---|---|
| `config.env` | the facts: repos, board, statuses, caps | — |
| `SEED.md` | optional: board awareness for interactive sessions (→ profile.md); mirrors the loop prompts' conventions | — |
| `loops/<name>.md` | the loop agent's full prompt: unattended deltas + mission + what Done means | — |
| `loops/<name>.env` | the loop's mechanics: agent, filter, cadence, `CARDLESS`/`EXCLUSIVE` flags | — |
| `targets/<ENV>.env` + `target.sh` | the target env facts + the loader that exports them for a loop's sessions (`TARGET_ENV`) | — |
| `run.sh` | pick card → run the agent → read outcome | only to park an escalated card |
| `setup.sh` | preflight checks + caches board ids | no |
| `state/` | local runtime — pids, claims, attempt counters, last logs, the cached board ids (`board.json`, re-cached by `run.sh` at startup when older than a day). Gitignored; never share between machines. | — |

Factory agents move statuses themselves, per their loop prompts. The loop reads
the board, launches sessions, and comments; its single write is parking a card
the agent can no longer park itself. Judgment lives in prose (the seed and the
loop prompts); scripts do only what a script can check.

## Tokenomics on the card

After every session the loop posts one comment with that run's cost — a YAML
block (`tokenomics: v1` first line) rendered by
`factory/tokenomics/issue-tokenomics.mjs` from the session's
telemetry ledger line, never from the agent: dollars, real-work vs cache tokens,
by role, per dispatch with stage, declared scope, and the running conversation
total (the loop resumes one conversation per issue, so each comment is the
run's delta). Off with `TOKENOMICS_COMMENT=0`; never fatal. The scripts live
here, not in the skill folder (which `init --update` overwrites); they import the
skill's own report helpers so the numbers are the skill's numbers. Tests:
`node --test factory/tokenomics/issue-tokenomics.test.mjs`. Backfill for issues the loop worked before
this existed (dry run by default; `--post` writes, in order, skipping runs
already commented):

```bash
env -u GITHUB_TOKEN node factory/tokenomics/issue-tokenomics-backfill.mjs \
  --tracking-repo EliteaAI/elitea-testing-public --agent test-automation-lead \
  --issues 1-2500 [--post --gh "env -u GITHUB_TOKEN gh"]
```

**Daily spend ledger.** After the comment, the loop appends the same run delta
to `automation/spent/<YYYY-MM-DD>.md` (UTC) on the work repo's
`automation/maintenance` branch (`append_spent` in `run.sh`;
`factory/tokenomics/spent-ledger.mjs`). One markdown table per day — `case |
usd | tokens | issue | run` — a run's cost split evenly across its cases (scope
→ card-title ids → transcript-mined ids of shape `SPENT_CASE_RE`, default
`ELITEA-\d+`; none → one `—` row), Total row (distinct cases · Σ usd · Σ tokens)
rebuilt on each write; `usd` `n/a` = unmetered, excluded from the total. Written
with git plumbing (temp index + `commit-tree` + push of the sha), so the
session's working tree is never touched; the `run` key
(`<session-8>@<ledger endedAt>`) makes every write idempotent, and a rejected push
re-fetches and rebuilds (3 tries, never `--force`). Same `GH_TOKEN` as every
other push. Opt-out `SPENT_LEDGER=0`, branch `SPENT_BRANCH`; never fatal.
Tests: `node --test factory/tokenomics/spent-ledger.test.mjs`. Backfill every
run the ledger holds (dry run by default; `--push` writes; already-filed runs are
skipped, so it is safe to repeat):

```bash
node factory/tokenomics/spent-ledger.mjs backfill \
  --tracking-repo EliteaAI/elitea-testing-public --agent test-automation-lead [--push]
```

After each session the loop also regenerates `reports/team.html` and
`reports/<YYYY-MM>.html` in the telemetry submodule from the ledger and pushes
the `telemetry` branch (`refresh_reports` in `run.sh`; `TOKENOMICS_REPORTS=0`
opts out). One machine running loops: the pages just supersede each other.
**Two machines: those two shared file names can conflict on `telemetry`** —
`syncTelemetry`'s merge is conflict-free only for per-user files, and a failed
merge is skipped until the next capture. Accepted as-is (operator ruling
2026-09-15); if a second factory host appears, switch the names to
`team-<user>.html` like the ledger.

**Batch pages, whichever way the job was done.** `refresh_reports` also runs
`factory/tokenomics/batch-page.mjs --session <sid>`: if the session's scope
names a batch, it renders `reports/<batch>.html` — and when no workflow wrote
`.agents/automation/<batch>/report.json` (a lead working a card with direct
dispatches or solo), it synthesizes the receipt from the scope's declared
outcomes first (`source: scope`, uncommitted in the main tree, exactly where a
hand-written one lands). A real receipt is never overwritten; no batch or no
outcomes → nothing happens.
