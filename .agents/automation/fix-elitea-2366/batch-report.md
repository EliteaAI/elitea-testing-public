# Batch cost — fix-elitea-2366

Generated: 2026-12-28T09:30:15.639Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-27 → 2026-12-29 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at 2026-12-28T12:00:00Z (3 run record(s))
- Findings reported: 13  ·  fix rounds: 0

## What it cost

- Total: $6.34  ·  0.5h active (cases 7m · lead 21m · stages 3m)  ·  14 dispatches
- Tokens: total 12,545,716  ·  **real work 170,236** (in 117,347 / out 52,889)  ·  cache 10.6M read / 1.8M write  ·  **cache hit rate 84.6%**  ·  see batch-tokenomics for the full breakdown
- Activity: 22 turns  ·  110 tool calls (1 err, 99% ok)  ·  skills: adjust-automated-test, test-automation-workflow
- Overhead (lead + triage + gate + report, shown once): $2.75 (43%)
  - by stage: lead $1.57 · triage $0.32 (0m) · gate $0.48 (2m) · report $0.39 (1m)
- **Per delivered case (incl. overhead): $6.34**
- Avg direct per case (excl. overhead): $3.59
- Direct cost spread: avg $3.59 · median $3.59 · min $3.59 · max $3.59
- Loaded cost spread (direct + even overhead share): avg $6.34 · median $6.34 · min $6.34 · max $6.34
- Active-time spread: avg 7m · median 7m · min 7m · max 7m  ·  loaded: avg 31m · median 31m · min 31m · max 31m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2366 | automated | $3.59 | $6.34 | 107,349 (in 72k / out 35k) | 7m | 31m | 9 | 66 (1) | 0 | 13 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $2.70 | 8 | 78,158 (in 54k / out 24k) | 87.5% | 7m | 54 (1) |
| qa-engineer | $2.07 | 6 | 64,562 (in 44k / out 20k) | 81.5% | 3m | 33 (0) |
| test-automation-lead | $1.57 | 0 | 27,516 (in 18k / out 9k) | 82.0% | 21m | 23 (0) |
