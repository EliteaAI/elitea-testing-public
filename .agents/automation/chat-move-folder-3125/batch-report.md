# Batch cost — chat-move-folder-3125

Generated: 2026-12-04T05:45:38.617Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (1 run record(s))
- Findings reported: 8  ·  fix rounds: 0

## What it cost

- Total: $4.49  ·  0.4h active (cases 8m · lead 15m · stages 2m)  ·  12 dispatches
- Tokens: total 7,087,568  ·  **real work 127,432** (in 96,385 / out 31,047)  ·  cache 5.6M read / 1.4M write  ·  **cache hit rate 79.2%**  ·  see batch-tokenomics for the full breakdown
- Activity: 12 turns  ·  64 tool calls (3 err, 95% ok)
- Overhead (lead + triage + gate + report, shown once): $2.06 (46%)
  - by stage: lead $0.96 · triage $0.33 (0m) · gate $0.41 (2m) · report $0.37 (0m)
- **Per delivered case (incl. overhead): $4.49**
- Avg direct per case (excl. overhead): $2.42
- Direct cost spread: avg $2.42 · median $2.42 · min $2.42 · max $2.42
- Loaded cost spread (direct + even overhead share): avg $4.48 · median $4.48 · min $4.48 · max $4.48
- Active-time spread: avg 8m · median 8m · min 8m · max 8m  ·  loaded: avg 25m · median 25m · min 25m · max 25m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2141 | automated | $2.42 | $4.48 | 73,025 (in 53k / out 20k) | 8m | 25m | 7 | 38 (0) | 0 | 8 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $1.99 | 7 | 57,281 (in 44k / out 14k) | 79.9% | 4m | 28 (1) |
| qa-engineer | $1.54 | 5 | 48,557 (in 36k / out 13k) | 80.3% | 6m | 24 (0) |
| test-automation-lead | $0.96 | 0 | 21,594 (in 17k / out 4k) | 75.7% | 15m | 12 (2) |
