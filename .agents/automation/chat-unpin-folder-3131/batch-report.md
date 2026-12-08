# Batch cost — chat-unpin-folder-3131

Generated: 2026-12-04T08:11:03.411Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Findings reported: 7  ·  fix rounds: 0

## What it cost

- Total: $4.71  ·  0.4h active (cases 6m · lead 15m · stages 3m)  ·  12 dispatches
- Tokens: total 7,670,542  ·  **real work 128,385** (in 96,353 / out 32,032)  ·  cache 6.1M read / 1.4M write  ·  **cache hit rate 80.0%**  ·  see batch-tokenomics for the full breakdown
- Activity: 12 turns  ·  72 tool calls (3 err, 96% ok)
- Overhead (lead + triage + gate + report, shown once): $2.06 (44%)
  - by stage: lead $0.95 · triage $0.31 (0m) · gate $0.44 (3m) · report $0.36 (0m)
- **Per delivered case (incl. overhead): $4.71**
- Avg direct per case (excl. overhead): $2.65
- Direct cost spread: avg $2.65 · median $2.65 · min $2.65 · max $2.65
- Loaded cost spread (direct + even overhead share): avg $4.71 · median $4.71 · min $4.71 · max $4.71
- Active-time spread: avg 6m · median 6m · min 6m · max 6m  ·  loaded: avg 24m · median 24m · min 24m · max 24m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2153 | automated | $2.65 | $4.71 | 74,656 (in 53k / out 22k) | 6m | 24m | 7 | 44 (1) | 0 | 7 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $2.14 | 7 | 58,679 (in 44k / out 15k) | 82.7% | 6m | 35 (2) |
| qa-engineer | $1.61 | 5 | 48,504 (in 36k / out 13k) | 77.9% | 3m | 24 (0) |
| test-automation-lead | $0.95 | 0 | 21,202 (in 17k / out 4k) | 75.8% | 15m | 13 (1) |
