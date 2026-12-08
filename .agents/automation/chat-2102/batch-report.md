# Batch cost — chat-2102

Generated: 2026-12-04T00:11:24.047Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-02 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Findings reported: 10  ·  fix rounds: 0

## What it cost

- Total: $4.63  ·  0.4h active (cases 4m · lead 15m · stages 3m)  ·  13 dispatches
- Tokens: total 7,221,066  ·  **real work 137,200** (in 105,268 / out 31,932)  ·  cache 5.7M read / 1.4M write  ·  **cache hit rate 78.9%**  ·  see batch-tokenomics for the full breakdown
- Activity: 14 turns  ·  71 tool calls (3 err, 96% ok)
- Overhead (lead + triage + gate + report, shown once): $1.80 (39%)
  - by stage: lead $0.70 · triage $0.32 (0m) · gate $0.40 (2m) · report $0.38 (1m)
- **Per delivered case (incl. overhead): $4.63**
- Avg direct per case (excl. overhead): $2.83
- Direct cost spread: avg $2.83 · median $2.83 · min $2.83 · max $2.83
- Loaded cost spread (direct + even overhead share): avg $4.63 · median $4.63 · min $4.63 · max $4.63
- Active-time spread: avg 4m · median 4m · min 4m · max 4m  ·  loaded: avg 22m · median 22m · min 22m · max 22m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2102 | automated | $2.83 | $4.63 | 81,824 (in 62k / out 20k) | 4m | 22m | 8 | 43 (1) | 0 | 10 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $1.96 | 6 | 57,518 (in 44k / out 13k) | 76.0% | 2m | 30 (0) |
| test-automation-engineer | $1.96 | 7 | 57,145 (in 44k / out 13k) | 77.3% | 5m | 27 (2) |
| test-automation-lead | $0.70 | 0 | 22,537 (in 17k / out 5k) | 86.7% | 15m | 14 (1) |
