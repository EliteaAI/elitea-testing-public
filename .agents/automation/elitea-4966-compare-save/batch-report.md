# Batch cost — elitea-4966-compare-save

Generated: 2026-12-08T16:09:13.632Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5

_window 2026-12-07 → 2026-12-09 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (3 run record(s))
- Findings reported: 21  ·  fix rounds: 1

## What it cost

- Total: $5.81  ·  0.8h active (cases 21m · lead 26m · stages 4m)  ·  9 dispatches
- Tokens: total 13,622,362  ·  **real work 164,375** (in 94,973 / out 69,402)  ·  cache 12.0M read / 1.5M write  ·  **cache hit rate 88.3%**  ·  see batch-tokenomics for the full breakdown
- Activity: 24 turns  ·  114 tool calls (3 err, 97% ok)
- Overhead (lead + triage + gate + report, shown once): $2.41 (42%)
  - by stage: lead $1.28 · triage $0.33 (0m) · gate $0.40 (3m) · report $0.41 (1m)
- Rework (fix rounds — already inside per-case direct): $0.58  ·  1 dispatch(es)  ·  6m
- **Per delivered case (incl. overhead): $5.81**
- Avg direct per case (excl. overhead): $3.40
- Direct cost spread: avg $3.40 · median $3.40 · min $3.40 · max $3.40
- Loaded cost spread (direct + even overhead share): avg $5.81 · median $5.81 · min $5.81 · max $5.81
- Active-time spread: avg 21m · median 21m · min 21m · max 21m  ·  loaded: avg 51m · median 51m · min 51m · max 51m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-4966 | automated | $3.40 | $5.81 | 106,560 (in 53k / out 54k) | 21m | 51m | 6 | 74 (0) | 1 | 21 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $2.41 | 5 | 75,796 (in 44k / out 32k) | 88.9% | 15m | 49 (1) |
| qa-engineer | $2.12 | 4 | 64,963 (in 36k / out 29k) | 88.0% | 10m | 40 (0) |
| test-automation-lead | $1.28 | 0 | 23,616 (in 15k / out 8k) | 87.7% | 26m | 25 (2) |
