# Batch cost — chat-dnd-folder-3126

Generated: 2026-12-04T08:35:39.673Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (3 run record(s))
- Findings reported: 9  ·  fix rounds: 0

## What it cost

- Total: $4.73  ·  0.5h active (cases 11m · lead 16m · stages 4m)  ·  12 dispatches
- Tokens: total 7,865,616  ·  **real work 136,330** (in 96,901 / out 39,429)  ·  cache 6.3M read / 1.4M write  ·  **cache hit rate 80.8%**  ·  see batch-tokenomics for the full breakdown
- Activity: 16 turns  ·  71 tool calls (4 err, 94% ok)
- Overhead (lead + triage + gate + report, shown once): $2.14 (45%)
  - by stage: lead $1.02 · triage $0.33 (0m) · gate $0.41 (3m) · report $0.39 (1m)
- **Per delivered case (incl. overhead): $4.73**
- Avg direct per case (excl. overhead): $2.59
- Direct cost spread: avg $2.59 · median $2.59 · min $2.59 · max $2.59
- Loaded cost spread (direct + even overhead share): avg $4.73 · median $4.73 · min $4.73 · max $4.73
- Active-time spread: avg 11m · median 11m · min 11m · max 11m  ·  loaded: avg 31m · median 31m · min 31m · max 31m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2142 | automated | $2.59 | $4.73 | 79,550 (in 53k / out 27k) | 11m | 31m | 7 | 41 (1) | 0 | 9 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $2.00 | 7 | 58,751 (in 44k / out 15k) | 79.0% | 7m | 28 (1) |
| qa-engineer | $1.70 | 5 | 54,466 (in 36k / out 19k) | 82.2% | 8m | 27 (1) |
| test-automation-lead | $1.02 | 0 | 23,113 (in 18k / out 5k) | 81.8% | 16m | 16 (2) |
