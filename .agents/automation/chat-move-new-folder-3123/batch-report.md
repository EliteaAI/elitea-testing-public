# Batch cost — chat-move-new-folder-3123

Generated: 2026-12-04T04:41:53.852Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Findings reported: 7  ·  fix rounds: 0

## What it cost

- Total: $4.68  ·  0.4h active (cases 7m · lead 17m · stages 2m)  ·  12 dispatches
- Tokens: total 7,815,628  ·  **real work 126,671** (in 96,115 / out 30,556)  ·  cache 6.3M read / 1.4M write  ·  **cache hit rate 80.5%**  ·  see batch-tokenomics for the full breakdown
- Activity: 12 turns  ·  72 tool calls (2 err, 97% ok)
- Overhead (lead + triage + gate + report, shown once): $2.05 (44%)
  - by stage: lead $0.94 · triage $0.32 (0m) · gate $0.42 (2m) · report $0.37 (0m)
- **Per delivered case (incl. overhead): $4.68**
- Avg direct per case (excl. overhead): $2.64
- Direct cost spread: avg $2.64 · median $2.64 · min $2.64 · max $2.64
- Loaded cost spread (direct + even overhead share): avg $4.69 · median $4.69 · min $4.69 · max $4.69
- Active-time spread: avg 7m · median 7m · min 7m · max 7m  ·  loaded: avg 26m · median 26m · min 26m · max 26m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2137 | automated | $2.64 | $4.69 | 73,534 (in 53k / out 21k) | 7m | 26m | 7 | 44 (1) | 0 | 7 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $2.09 | 7 | 58,870 (in 44k / out 15k) | 82.6% | 6m | 32 (2) |
| qa-engineer | $1.65 | 5 | 47,175 (in 36k / out 12k) | 80.0% | 3m | 27 (0) |
| test-automation-lead | $0.94 | 0 | 20,626 (in 17k / out 4k) | 75.6% | 17m | 13 (0) |
