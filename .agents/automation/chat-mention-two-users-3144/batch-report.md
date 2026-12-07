# Batch cost — chat-mention-two-users-3144

Generated: 2026-12-04T07:01:46.366Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3/3 separate invocations green after one earlier attempt where run 1 hit the Keycloak login page (session expiry, infra, not spec) at precondition runs)
- Gate record (script-authored): green at ? (6 run record(s))
- Findings reported: 3  ·  fix rounds: 1

## What it cost

- Total: $6.83  ·  2.1h active (cases 59m · lead 66m · stages 0m)  ·  7 dispatches
- Tokens: total 19,878,771  ·  **real work 149,494** (in 65,450 / out 84,044)  ·  cache 18.1M read / 1.6M write  ·  **cache hit rate 91.5%**  ·  see batch-tokenomics for the full breakdown
- Activity: 29 turns  ·  145 tool calls (6 err, 96% ok)  ·  skills: test-automation-workflow
- Overhead (lead + triage + gate + report, shown once): $2.55 (37%)
  - by stage: lead $2.55 · triage n/a (0m) · report n/a (0m)
- Rework (fix rounds — already inside per-case direct): $0.46  ·  1 dispatch(es)  ·  9m
- **Per delivered case (incl. overhead): $6.83**
- Avg direct per case (excl. overhead): $4.28
- Direct cost spread: avg $4.28 · median $4.28 · min $4.28 · max $4.28
- Loaded cost spread (direct + even overhead share): avg $6.83 · median $6.83 · min $6.83 · max $6.83
- Active-time spread: avg 59m · median 59m · min 59m · max 59m  ·  loaded: avg 125m · median 125m · min 125m · max 125m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2174 | automated | $4.28 | $6.83 | 121,640 (in 50k / out 72k) | 59m | 125m | 5 | 115 (3) | 1 | 3 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $2.77 | 4 | 77,916 (in 31k / out 47k) | 94.5% | 38m | 73 (2) |
| test-automation-lead | $2.55 | 0 | 27,854 (in 15k / out 12k) | 77.7% | 66m | 30 (3) |
| test-automation-engineer | $1.51 | 3 | 43,724 (in 19k / out 24k) | 95.3% | 21m | 42 (1) |
