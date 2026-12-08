# Batch cost — chat-team-invite-3140

Generated: 2026-12-04T07:44:18.761Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3/3 separate invocations green on STAGE2 (42.7s/40.8s/43.8s) runs)
- Gate record (script-authored): undefined at ? (3 run record(s))
- ⚠️ **GATE DRIFT**: receipt says `green` but the recorded verdict is `undefined` — write the verdict back into report.json
- Findings reported: 0  ·  fix rounds: 1

## What it cost

- Total: $4.68  ·  1.1h active (cases 28m · lead 41m · stages 0m)  ·  8 dispatches
- Tokens: total 10,937,973  ·  **real work 118,694** (in 60,173 / out 58,521)  ·  cache 9.6M read / 1.2M write  ·  **cache hit rate 88.4%**  ·  see batch-tokenomics for the full breakdown
- Activity: 16 turns  ·  91 tool calls (3 err, 97% ok)
- Overhead (lead + triage + gate + report, shown once): $1.52 (33%)
  - by stage: lead $1.52 · triage n/a (0m) · report n/a (0m)
- Rework (fix rounds — already inside per-case direct): $0.39  ·  1 dispatch(es)  ·  6m
- **Per delivered case (incl. overhead): $4.68**
- Avg direct per case (excl. overhead): $3.16
- Direct cost spread: avg $3.16 · median $3.16 · min $3.16 · max $3.16
- Loaded cost spread (direct + even overhead share): avg $4.68 · median $4.68 · min $4.68 · max $4.68
- Active-time spread: avg 28m · median 28m · min 28m · max 28m  ·  loaded: avg 69m · median 69m · min 69m · max 69m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2167 | automated | $3.16 | $4.68 | 96,766 (in 44k / out 52k) | 28m | 69m | 6 | 75 (3) | 1 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $1.78 | 4 | 57,103 (in 27k / out 30k) | 89.5% | 11m | 40 (2) |
| test-automation-lead | $1.52 | 0 | 21,928 (in 16k / out 6k) | 70.1% | 41m | 16 (0) |
| test-automation-engineer | $1.37 | 4 | 39,663 (in 18k / out 22k) | 94.2% | 17m | 35 (1) |
