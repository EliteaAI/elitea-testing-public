# Batch cost — agent-preview-edit-unsaved

Generated: 2026-12-07T17:31:34.141Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-06 → 2026-12-08 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  merged-sanctioned-red 1
- Gate: green (3 runs)
- Gate record (script-authored): green at 2026-12-07T18:00:00Z (3 run record(s))
- Findings reported: 10  ·  fix rounds: 1

## What it cost

- Total: $6.74  ·  0.9h active (cases 18m · lead 35m · stages 4m)  ·  14 dispatches
- Tokens: total 15,007,862  ·  **real work 207,794** (in 116,429 / out 91,365)  ·  cache 13.1M read / 1.7M write  ·  **cache hit rate 87.9%**  ·  see batch-tokenomics for the full breakdown
- Activity: 33 turns  ·  126 tool calls (3 err, 98% ok)  ·  skills: test-automation-workflow
- Overhead (lead + triage + gate + report, shown once): $2.64 (39%)
  - by stage: lead $1.50 · triage $0.31 (0m) · gate $0.43 (3m) · report $0.40 (1m)
- Rework (fix rounds — already inside per-case direct): $0.30  ·  1 dispatch(es)  ·  1m
- **Per delivered case (incl. overhead): $6.74**
- Avg direct per case (excl. overhead): $4.10
- Direct cost spread: avg $4.10 · median $4.10 · min $4.10 · max $4.10
- Loaded cost spread (direct + even overhead share): avg $6.74 · median $6.74 · min $6.74 · max $6.74
- Active-time spread: avg 18m · median 18m · min 18m · max 18m  ·  loaded: avg 57m · median 57m · min 57m · max 57m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-4742 | merged-sanctioned-red | $4.10 | $6.74 | 140,046 (in 71k / out 69k) | 18m | 57m | 9 | 77 (0) | 1 | 10 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $2.64 | 8 | 82,002 (in 53k / out 29k) | 85.1% | 10m | 43 (1) |
| qa-engineer | $2.60 | 6 | 93,606 (in 44k / out 49k) | 87.9% | 12m | 48 (0) |
| test-automation-lead | $1.50 | 0 | 32,186 (in 19k / out 13k) | 91.1% | 35m | 35 (2) |
