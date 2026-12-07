# Batch cost — chat-folder-rename-2121

Generated: 2026-12-04T02:04:04.535Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): undefined at ? (3 run record(s))
- ⚠️ **GATE DRIFT**: receipt says `green` but the recorded verdict is `undefined` — write the verdict back into report.json
- Findings reported: 8  ·  fix rounds: 0

## What it cost

- Total: $4.57  ·  0.4h active (cases 4m · lead 15m · stages 3m)  ·  12 dispatches
- Tokens: total 7,197,678  ·  **real work 126,988** (in 96,357 / out 30,631)  ·  cache 5.7M read / 1.4M write  ·  **cache hit rate 79.1%**  ·  see batch-tokenomics for the full breakdown
- Activity: 13 turns  ·  64 tool calls (4 err, 94% ok)
- Overhead (lead + triage + gate + report, shown once): $2.09 (46%)
  - by stage: lead $0.97 · triage $0.32 (0m) · gate $0.42 (3m) · report $0.38 (0m)
- **Per delivered case (incl. overhead): $4.57**
- Avg direct per case (excl. overhead): $2.48
- Direct cost spread: avg $2.48 · median $2.48 · min $2.48 · max $2.48
- Loaded cost spread (direct + even overhead share): avg $4.57 · median $4.57 · min $4.57 · max $4.57
- Active-time spread: avg 4m · median 4m · min 4m · max 4m  ·  loaded: avg 22m · median 22m · min 22m · max 22m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2121 | automated | $2.48 | $4.57 | 71,971 (in 53k / out 19k) | 4m | 22m | 7 | 36 (2) | 0 | 8 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $2.00 | 7 | 57,276 (in 44k / out 14k) | 80.6% | 6m | 28 (2) |
| qa-engineer | $1.60 | 5 | 47,356 (in 36k / out 12k) | 77.8% | 1m | 23 (1) |
| test-automation-lead | $0.97 | 0 | 22,356 (in 17k / out 5k) | 77.6% | 15m | 13 (1) |
