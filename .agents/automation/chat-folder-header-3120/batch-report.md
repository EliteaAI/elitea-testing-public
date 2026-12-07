# Batch cost — chat-folder-header-3120

Generated: 2026-12-04T03:17:28.893Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Findings reported: 7  ·  fix rounds: 0

## What it cost

- Total: $4.80  ·  0.4h active (cases 7m · lead 15m · stages 2m)  ·  12 dispatches
- Tokens: total 9,490,165  ·  **real work 135,665** (in 96,744 / out 38,921)  ·  cache 8.0M read / 1.4M write  ·  **cache hit rate 84.5%**  ·  see batch-tokenomics for the full breakdown
- Activity: 14 turns  ·  83 tool calls (3 err, 96% ok)  ·  skills: workflow-authoring
- Overhead (lead + triage + gate + report, shown once): $1.91 (40%)
  - by stage: lead $0.81 · triage $0.32 (0m) · gate $0.40 (2m) · report $0.37 (0m)
- **Per delivered case (incl. overhead): $4.80**
- Avg direct per case (excl. overhead): $2.89
- Direct cost spread: avg $2.89 · median $2.89 · min $2.89 · max $2.89
- Loaded cost spread (direct + even overhead share): avg $4.80 · median $4.80 · min $4.80 · max $4.80
- Active-time spread: avg 7m · median 7m · min 7m · max 7m  ·  loaded: avg 24m · median 24m · min 24m · max 24m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2132 | automated | $2.89 | $4.80 | 81,696 (in 53k / out 29k) | 7m | 24m | 7 | 55 (2) | 0 | 7 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $2.12 | 7 | 59,175 (in 44k / out 15k) | 81.3% | 5m | 30 (1) |
| qa-engineer | $1.87 | 5 | 54,598 (in 36k / out 19k) | 86.8% | 4m | 38 (1) |
| test-automation-lead | $0.81 | 0 | 21,892 (in 17k / out 4k) | 85.9% | 15m | 15 (1) |
