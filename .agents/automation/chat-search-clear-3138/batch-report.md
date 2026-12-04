# Batch cost — chat-search-clear-3138

Generated: 2026-12-04T10:50:34.138Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Findings reported: 5  ·  fix rounds: 0

## What it cost

- Total: $4.33  ·  0.3h active (cases 4m · lead 15m · stages 2m)  ·  12 dispatches
- Tokens: total 7,613,560  ·  **real work 125,948** (in 95,906 / out 30,042)  ·  cache 6.2M read / 1.3M write  ·  **cache hit rate 81.8%**  ·  see batch-tokenomics for the full breakdown
- Activity: 12 turns  ·  69 tool calls (2 err, 97% ok)
- Overhead (lead + triage + gate + report, shown once): $1.72 (40%)
  - by stage: lead $0.67 · triage $0.31 (0m) · gate $0.39 (2m) · report $0.36 (0m)
- **Per delivered case (incl. overhead): $4.33**
- Avg direct per case (excl. overhead): $2.60
- Direct cost spread: avg $2.60 · median $2.60 · min $2.60 · max $2.60
- Loaded cost spread (direct + even overhead share): avg $4.32 · median $4.32 · min $4.32 · max $4.32
- Active-time spread: avg 4m · median 4m · min 4m · max 4m  ·  loaded: avg 21m · median 21m · min 21m · max 21m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2164 | automated | $2.60 | $4.32 | 73,836 (in 53k / out 21k) | 4m | 21m | 7 | 45 (1) | 0 | 5 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $1.95 | 7 | 55,121 (in 44k / out 11k) | 79.2% | 4m | 27 (2) |
| qa-engineer | $1.71 | 5 | 49,739 (in 36k / out 14k) | 83.2% | 2m | 30 (0) |
| test-automation-lead | $0.67 | 0 | 21,088 (in 17k / out 5k) | 84.5% | 15m | 12 (0) |
