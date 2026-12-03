# Batch cost — chat-2131

Generated: 2026-12-03T23:40:40.354Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-02 → 2026-12-04 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (3 run record(s))
- Findings reported: 8  ·  fix rounds: 0

## What it cost

- Total: $4.62  ·  0.4h active (cases 7m · lead 15m · stages 2m)  ·  12 dispatches
- Tokens: total 9,205,326  ·  **real work 133,794** (in 96,389 / out 37,405)  ·  cache 7.8M read / 1.3M write  ·  **cache hit rate 84.6%**  ·  see batch-tokenomics for the full breakdown
- Activity: 16 turns  ·  82 tool calls (3 err, 96% ok)
- Overhead (lead + triage + gate + report, shown once): $1.85 (40%)
  - by stage: lead $0.74 · triage $0.31 (0m) · gate $0.45 (2m) · report $0.36 (0m)
- **Per delivered case (incl. overhead): $4.62**
- Avg direct per case (excl. overhead): $2.77
- Direct cost spread: avg $2.77 · median $2.77 · min $2.77 · max $2.77
- Loaded cost spread (direct + even overhead share): avg $4.62 · median $4.62 · min $4.62 · max $4.62
- Active-time spread: avg 7m · median 7m · min 7m · max 7m  ·  loaded: avg 24m · median 24m · min 24m · max 24m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2131 | automated | $2.77 | $4.62 | 79,213 (in 53k / out 26k) | 7m | 24m | 7 | 50 (2) | 0 | 8 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $2.10 | 7 | 58,711 (in 44k / out 15k) | 83.1% | 5m | 33 (0) |
| qa-engineer | $1.79 | 5 | 52,971 (in 36k / out 17k) | 84.4% | 4m | 32 (2) |
| test-automation-lead | $0.74 | 0 | 22,112 (in 17k / out 5k) | 88.3% | 15m | 17 (1) |
