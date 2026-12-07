# Batch cost — chat-pin-order-3134

Generated: 2026-12-04T09:43:21.593Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (3 run record(s))
- Findings reported: 5  ·  fix rounds: 0

## What it cost

- Total: $4.61  ·  0.4h active (cases 5m · lead 15m · stages 3m)  ·  12 dispatches
- Tokens: total 7,195,170  ·  **real work 127,214** (in 96,076 / out 31,138)  ·  cache 5.7M read / 1.4M write  ·  **cache hit rate 78.9%**  ·  see batch-tokenomics for the full breakdown
- Activity: 12 turns  ·  66 tool calls (2 err, 97% ok)  ·  skills: workflow-authoring
- Overhead (lead + triage + gate + report, shown once): $2.11 (46%)
  - by stage: lead $0.99 · triage $0.33 (0m) · gate $0.42 (3m) · report $0.38 (0m)
- **Per delivered case (incl. overhead): $4.61**
- Avg direct per case (excl. overhead): $2.50
- Direct cost spread: avg $2.50 · median $2.50 · min $2.50 · max $2.50
- Loaded cost spread (direct + even overhead share): avg $4.61 · median $4.61 · min $4.61 · max $4.61
- Active-time spread: avg 5m · median 5m · min 5m · max 5m  ·  loaded: avg 23m · median 23m · min 23m · max 23m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2159 | automated | $2.50 | $4.61 | 73,729 (in 53k / out 21k) | 5m | 23m | 7 | 37 (0) | 0 | 5 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $1.99 | 7 | 57,764 (in 44k / out 14k) | 79.8% | 6m | 29 (2) |
| qa-engineer | $1.63 | 5 | 48,647 (in 36k / out 13k) | 79.8% | 2m | 24 (0) |
| test-automation-lead | $0.99 | 0 | 20,803 (in 17k / out 4k) | 74.9% | 15m | 13 (0) |
