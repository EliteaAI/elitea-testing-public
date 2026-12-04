# Batch cost — chat-deletion-2114

Generated: 2026-12-04T01:04:50.250Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at 2026-12-04T02:00:00Z (1 run record(s))
- Findings reported: 14  ·  fix rounds: 0

## What it cost

- Total: $5.01  ·  0.5h active (cases 9m · lead 16m · stages 3m)  ·  13 dispatches
- Tokens: total 10,576,684  ·  **real work 144,764** (in 106,259 / out 38,505)  ·  cache 9.0M read / 1.4M write  ·  **cache hit rate 85.8%**  ·  see batch-tokenomics for the full breakdown
- Activity: 17 turns  ·  94 tool calls (2 err, 98% ok)
- Overhead (lead + triage + gate + report, shown once): $2.17 (43%)
  - by stage: lead $1.07 · triage $0.33 (0m) · gate $0.39 (2m) · report $0.39 (1m)
- **Per delivered case (incl. overhead): $5.01**
- Avg direct per case (excl. overhead): $2.84
- Direct cost spread: avg $2.84 · median $2.84 · min $2.84 · max $2.84
- Loaded cost spread (direct + even overhead share): avg $5.01 · median $5.01 · min $5.01 · max $5.01
- Active-time spread: avg 9m · median 9m · min 9m · max 9m  ·  loaded: avg 28m · median 28m · min 28m · max 28m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2114 | automated | $2.84 | $5.01 | 87,912 (in 62k / out 26k) | 9m | 28m | 8 | 64 (0) | 0 | 14 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $2.08 | 6 | 63,808 (in 44k / out 19k) | 87.8% | 6m | 43 (0) |
| test-automation-engineer | $1.87 | 7 | 57,349 (in 44k / out 14k) | 84.8% | 6m | 34 (1) |
| test-automation-lead | $1.07 | 0 | 23,607 (in 18k / out 6k) | 82.6% | 16m | 17 (1) |
