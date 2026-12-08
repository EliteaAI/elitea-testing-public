# Batch cost — elitea-4922-skill-zip-package

Generated: 2026-12-08T07:36:50.170Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-07 → 2026-12-09 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (3 run record(s))
- Findings reported: 10  ·  fix rounds: 1

## What it cost

- Total: $7.66  ·  0.9h active (cases 20m · lead 32m · stages 3m)  ·  15 dispatches
- Tokens: total 17,961,415  ·  **real work 197,631** (in 124,760 / out 72,871)  ·  cache 15.7M read / 2.0M write  ·  **cache hit rate 87.9%**  ·  see batch-tokenomics for the full breakdown
- Activity: 19 turns  ·  144 tool calls (7 err, 95% ok)  ·  skills: test-automation-workflow
- Overhead (lead + triage + gate + report, shown once): $2.96 (39%)
  - by stage: lead $1.85 · triage $0.31 (0m) · gate $0.42 (3m) · report $0.38 (0m)
- Rework (fix rounds — already inside per-case direct): $0.54  ·  1 dispatch(es)  ·  3m
- **Per delivered case (incl. overhead): $7.66**
- Avg direct per case (excl. overhead): $4.70
- Direct cost spread: avg $4.70 · median $4.70 · min $4.70 · max $4.70
- Loaded cost spread (direct + even overhead share): avg $7.66 · median $7.66 · min $7.66 · max $7.66
- Active-time spread: avg 20m · median 20m · min 20m · max 20m  ·  loaded: avg 55m · median 55m · min 55m · max 55m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-4922 | automated | $4.70 | $7.66 | 139,458 (in 79k / out 60k) | 20m | 55m | 10 | 110 (3) | 1 | 10 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $3.03 | 8 | 84,956 (in 53k / out 32k) | 91.5% | 12m | 68 (3) |
| qa-engineer | $2.78 | 7 | 87,713 (in 53k / out 34k) | 88.6% | 11m | 56 (1) |
| test-automation-lead | $1.85 | 0 | 24,962 (in 19k / out 6k) | 71.8% | 32m | 20 (3) |
