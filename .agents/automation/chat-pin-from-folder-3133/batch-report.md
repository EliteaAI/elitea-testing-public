# Batch cost — chat-pin-from-folder-3133

Generated: 2026-12-04T10:33:25.004Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (1 run record(s))
- Findings reported: 6  ·  fix rounds: 0

## What it cost

- Total: $4.74  ·  0.5h active (cases 6m · lead 17m · stages 4m)  ·  12 dispatches
- Tokens: total 8,221,733  ·  **real work 129,457** (in 95,755 / out 33,702)  ·  cache 6.7M read / 1.4M write  ·  **cache hit rate 81.5%**  ·  see batch-tokenomics for the full breakdown
- Activity: 13 turns  ·  73 tool calls (3 err, 96% ok)
- Overhead (lead + triage + gate + report, shown once): $2.13 (45%)
  - by stage: lead $0.96 · triage $0.33 (0m) · gate $0.45 (3m) · report $0.39 (1m)
- **Per delivered case (incl. overhead): $4.74**
- Avg direct per case (excl. overhead): $2.61
- Direct cost spread: avg $2.61 · median $2.61 · min $2.61 · max $2.61
- Loaded cost spread (direct + even overhead share): avg $4.74 · median $4.74 · min $4.74 · max $4.74
- Active-time spread: avg 6m · median 6m · min 6m · max 6m  ·  loaded: avg 27m · median 27m · min 27m · max 27m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2158 | automated | $2.61 | $4.74 | 75,260 (in 53k / out 22k) | 6m | 27m | 7 | 41 (1) | 0 | 6 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $2.09 | 7 | 59,001 (in 44k / out 15k) | 83.5% | 8m | 35 (2) |
| qa-engineer | $1.69 | 5 | 49,551 (in 36k / out 14k) | 80.8% | 2m | 25 (0) |
| test-automation-lead | $0.96 | 0 | 20,905 (in 16k / out 4k) | 77.7% | 17m | 13 (1) |
