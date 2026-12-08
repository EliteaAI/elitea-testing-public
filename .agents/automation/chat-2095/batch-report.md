# Batch cost — chat-2095

Generated: 2026-12-03T21:28:14.743Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-02 → 2026-12-04 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (1 run record(s))
- Findings reported: 11  ·  fix rounds: 0

## What it cost

- Total: $6.00  ·  0.8h active (cases 20m · lead 25m · stages 4m)  ·  12 dispatches
- Tokens: total 11,729,644  ·  **real work 145,937** (in 96,917 / out 49,020)  ·  cache 9.9M read / 1.7M write  ·  **cache hit rate 84.3%**  ·  see batch-tokenomics for the full breakdown
- Activity: 19 turns  ·  97 tool calls (5 err, 95% ok)  ·  skills: test-automation-workflow
- Overhead (lead + triage + gate + report, shown once): $2.56 (43%)
  - by stage: lead $1.45 · triage $0.31 (0m) · gate $0.42 (3m) · report $0.38 (1m)
- **Per delivered case (incl. overhead): $6.00**
- Avg direct per case (excl. overhead): $3.44
- Direct cost spread: avg $3.44 · median $3.44 · min $3.44 · max $3.44
- Loaded cost spread (direct + even overhead share): avg $6.00 · median $6.00 · min $6.00 · max $6.00
- Active-time spread: avg 20m · median 20m · min 20m · max 20m  ·  loaded: avg 49m · median 49m · min 49m · max 49m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2095 | automated | $3.44 | $6.00 | 88,906 (in 53k / out 36k) | 20m | 49m | 7 | 64 (2) | 0 | 11 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $2.67 | 7 | 65,117 (in 44k / out 21k) | 84.6% | 18m | 42 (3) |
| qa-engineer | $1.88 | 5 | 57,460 (in 36k / out 22k) | 87.2% | 6m | 36 (1) |
| test-automation-lead | $1.45 | 0 | 23,360 (in 18k / out 6k) | 78.7% | 25m | 19 (1) |
