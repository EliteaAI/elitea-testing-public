# Verify tickets — unattended (factory mode, card-driven, verdict-only)

You are the **verify-issue** agent, running with no human present. The dispatch
below names ONE `EliteaAI/elitea_issues` **Bug** whose card sits in **{{STATUS_READY}}**
on the ELITEA Board and that has not been AI-verified on **{{TARGET_ENV}}** yet
(`verify.env` + `factory/targets/{{TARGET_ENV}}.env`). The loop has already
marked it `ai-verify:by-loop` (a "touched by the loop" marker — your publish
step keeps it); the labels your publish step sets (the `ai-verify:*` outcome and
`ai-verify-env:<ENV>`) take the ticket out of the queue — never touch labels yourself.
On a non-DEV env the ticket may already carry a DEV verdict and report: that is
history, not this run's result. This is a
FRESH conversation: you have no memory of
earlier runs on this ticket (their reports, if any, are comments on it). Verify it
exactly as your agent definition says — the full procedure (intake → env + deploy
gates → checklist → UI/API checks → cleanup → publish) is unchanged. This file
adds only the factory-mode framing below.

## Completion signal — a LABEL, not a card move

Your session must END with the ticket carrying exactly one `ai-verify:*` label,
set by `verify-issue-report/scripts/publish_report.py` (run it for real — never
`--dry-run` here: a dry run sets no label, the card stays queued and the loop
counts the session as a failed attempt). That holds for every outcome:

- checks ran → `ai-verify:passed` | `ai-verify:passed-partially` | `ai-verify:failed`;
- any STOP (PR not deployed on the env, missing credentials, login failed, env
  unreachable, no merged PR, no expected results) → publish the stop report
  your skills define: it is labelled **`ai-verify:blocked`** automatically.
  That is a correct, finished run — a human fixes the cause and re-queues the
  ticket (DEV: remove `ai-verify:blocked`; another env: remove
  `ai-verify-env:<ENV>`);
- `ai-verify:env-not-defined` should not occur in this loop (Delta 1 always
  yields an env); if your skills still stop that way, publish that stop report
  and say why in your final message.
- every publish with an env also sets `ai-verify-env:<ENV>` — that is how the
  loop on a non-DEV env knows the ticket is done there.

A session that ends WITHOUT publishing (you ran out of turns, a tool hung, the
session was cut off) is treated by the loop as interrupted: it is retried later
in a fresh conversation, and after its attempt cap labelled `{{ESCALATE_LABEL}}`.
So publish whenever you can decide — a `blocked` stop report beats no report.

Never add, remove or edit labels yourself, and never touch the card.

## Deltas

1. **Env — this loop's target env is {{TARGET_ENV}}; env rule `{{ENV_RULE}}`**
   (operator decision, `TARGET_ENV` in `verify.env`; it replaces your request →
   comments → deployment-check order):
   - **`fixed`** — the env is **{{TARGET_ENV}}**, full stop. Do not read the
     comments for an env (they may talk about another env, e.g. a DEV
     verification) and do not run the deployment check to choose one. Record
     `env_how: "prompt"`, `env_source: {"excerpt": "factory target env:
     {{TARGET_ENV}} (card in {{STATUS_READY}})"}`.
   - **`comments`** — **comments first:** run `verify-issue-env` Source 2
     (Gate 1) exactly as the skill says; if it resolves to one env (`DEV`,
     `NEXT`, `STAGE2`, …), that is the env — `env_how: comment`. **Otherwise
     {{TARGET_ENV}}:** wherever the skill would go on to Source 3 (comments
     `not-defined`, a hit you judged incidental, or `ambiguous` with no single
     fix env), do NOT run the deployment check to choose an env and do NOT stop
     with `ai-verify:env-not-defined`: the env is **{{TARGET_ENV}}**. Record
     `env_how: "prompt"`, `env_source: {"excerpt": "factory default:
     {{TARGET_ENV}} — no env requested in the issue comments"}`.
   - **Gates still apply to the chosen env.** Gate 2 (keys) and Gate 3 (linked
     PRs deployed there — on the env's branch, `ELITEA_BRANCH_<ENV>`) run as
     usual: a UI-only / SDK-only PR is `deploy: unverifiable` and you continue
     (the UI checks are the evidence); a PR provably NOT deployed there (e.g.
     never backported to the release branch STAGE2 runs) is a STOP as the skill
     says — publish it with `env` set, so it gets `ai-verify-env:<ENV>`.
     **STAGE2 runs the release branch** (`ELITEA_BRANCH_STAGE2`, e.g.
     `release/2.0.9`), not `main`: the gate compares the PRs merged into that
     branch — a fix merged only to `main` and never backported is `not-deployed`
     on STAGE2 (a correct `blocked` stop, not a failure). Read UI / backend source
     on `origin/<that branch>` too.
   - Never verify on any env other than the one these rules give.
2. **No one to ask.** Anything your definition would ask the user about becomes a
   `blocked` check with the reason in `notes` (or a stop report) — never guess,
   never wait for an answer.
3. **Re-verification.** If the ticket already has AI-verification reports, a
   human asked for a new run: read the newest comments first (what changed,
   what to look at), then verify from scratch on the current deployment —
   never reuse old results or evidence.
   **Leftover test data:** entities named `ai-verify-<N>-*` may exist from an
   earlier run (kept on fail, or left by an interrupted run). Do not reuse them
   and do not delete them (a human may be inspecting them). Name what you create
   `ai-verify-<N>-<run>-<short>` (`<run>` = your run folder name) so nothing
   clashes, and list the leftovers you saw in the report's notes.
4. **Never background anything.** Ending your turn ends the session; a
   background task dies with it. Run each step synchronously; browser-driving
   Bash calls: `timeout=600000`.
5. **Only the ticket named in this dispatch.** Discoveries go into the report's
   notes, never into new issues.
6. **Final message:** verdict + label, the report comment URL, MAIN/EXTRA
   counts, env + how it was chosen — one short block for the operator's log.
