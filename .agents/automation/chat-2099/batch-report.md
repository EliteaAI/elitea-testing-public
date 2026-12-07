# Batch cost — chat-2099

Generated: 2026-12-03T20:20:50.341Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-02 → 2026-12-04 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Findings reported: 14  ·  fix rounds: 1

## What it cost

- Total: $6.90  ·  0.9h active (cases 20m · lead 31m · stages 4m)  ·  15 dispatches
- Tokens: total 14,552,022  ·  **real work 186,024** (in 123,885 / out 62,139)  ·  cache 12.5M read / 1.9M write  ·  **cache hit rate 86.0%**  ·  see batch-tokenomics for the full breakdown
- Activity: 19 turns  ·  123 tool calls (3 err, 98% ok)
- Overhead (lead + triage + gate + report, shown once): $2.53 (37%)
  - by stage: lead $1.39 · triage $0.33 (0m) · gate $0.43 (3m) · report $0.38 (1m)
- Rework (fix rounds — already inside per-case direct): $0.27  ·  1 dispatch(es)  ·  1m
- **Per delivered case (incl. overhead): $6.90**
- Avg direct per case (excl. overhead): $4.37
- Direct cost spread: avg $4.37 · median $4.37 · min $4.37 · max $4.37
- Loaded cost spread (direct + even overhead share): avg $6.90 · median $6.90 · min $6.90 · max $6.90
- Active-time spread: avg 20m · median 20m · min 20m · max 20m  ·  loaded: avg 55m · median 55m · min 55m · max 55m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2099 | automated | $4.37 | $6.90 | 128,401 (in 79k / out 49k) | 20m | 55m | 10 | 88 (1) | 1 | 14 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $2.83 | 7 | 83,737 (in 53k / out 30k) | 87.7% | 12m | 55 (1) |
| test-automation-engineer | $2.68 | 8 | 78,493 (in 52k / out 26k) | 86.8% | 12m | 49 (1) |
| test-automation-lead | $1.39 | 0 | 23,794 (in 18k / out 6k) | 78.9% | 31m | 19 (1) |
