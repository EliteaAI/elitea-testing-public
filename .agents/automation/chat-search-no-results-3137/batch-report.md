# Batch cost — chat-search-no-results-3137

Generated: 2026-12-04T12:02:31.881Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): undefined at ? (3 run record(s))
- ⚠️ **GATE DRIFT**: receipt says `green` but the recorded verdict is `undefined` — write the verdict back into report.json
- Findings reported: 8  ·  fix rounds: 0

## What it cost

- Total: $4.77  ·  0.5h active (cases 9m · lead 16m · stages 2m)  ·  12 dispatches
- Tokens: total 9,053,675  ·  **real work 133,709** (in 96,889 / out 36,820)  ·  cache 7.5M read / 1.4M write  ·  **cache hit rate 83.6%**  ·  see batch-tokenomics for the full breakdown
- Activity: 13 turns  ·  78 tool calls (3 err, 96% ok)
- Overhead (lead + triage + gate + report, shown once): $2.06 (43%)
  - by stage: lead $0.97 · triage $0.31 (0m) · gate $0.41 (2m) · report $0.37 (0m)
- **Per delivered case (incl. overhead): $4.77**
- Avg direct per case (excl. overhead): $2.71
- Direct cost spread: avg $2.71 · median $2.71 · min $2.71 · max $2.71
- Loaded cost spread (direct + even overhead share): avg $4.77 · median $4.77 · min $4.77 · max $4.77
- Active-time spread: avg 9m · median 9m · min 9m · max 9m  ·  loaded: avg 27m · median 27m · min 27m · max 27m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2163 | automated | $2.71 | $4.77 | 79,013 (in 53k / out 26k) | 9m | 27m | 7 | 53 (2) | 0 | 8 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $2.04 | 7 | 57,624 (in 44k / out 14k) | 81.4% | 5m | 29 (1) |
| qa-engineer | $1.76 | 5 | 53,644 (in 36k / out 18k) | 87.7% | 6m | 36 (1) |
| test-automation-lead | $0.97 | 0 | 22,441 (in 18k / out 5k) | 77.5% | 16m | 13 (1) |
