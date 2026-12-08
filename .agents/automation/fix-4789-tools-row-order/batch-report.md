# Batch cost — fix-4789-tools-row-order

Generated: 2026-12-04T13:44:28.882Z  ·  sessions: 2 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

_1 session(s) also served other batches — their session-level figures are split evenly; 1 other-batch dispatch(es) excluded._

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (3 run record(s))
- Findings reported: 0  ·  fix rounds: 3

## What it cost

- Total: $12.06  ·  1.2h active (cases 41m · lead 32m · stages 1m)  ·  30 dispatches
- Tokens: total 28,151,933  ·  **real work 353,471** (in 214,834 / out 138,637)  ·  cache 24.7M read / 3.1M write  ·  **cache hit rate 88.2%**  ·  see batch-tokenomics for the full breakdown
- Activity: 27 turns  ·  241 tool calls (9 err, 96% ok)  ·  skills: adjust-automated-test, test-automation-workflow
- Overhead (lead + triage + gate + report, shown once): $2.51 (21%)
  - by stage: lead $1.82 · triage $0.30 (0m) · report $0.39 (1m)
- Rework (fix rounds — already inside per-case direct): $1.21  ·  3 dispatch(es)  ·  11m
- **Per delivered case (incl. overhead): $12.06**
- Avg direct per case (excl. overhead): $9.54
- Direct cost spread: avg $9.54 · median $9.54 · min $9.54 · max $9.54
- Loaded cost spread (direct + even overhead share): avg $12.05 · median $12.05 · min $12.05 · max $12.05
- Active-time spread: avg 41m · median 41m · min 41m · max 41m  ·  loaded: avg 74m · median 74m · min 74m · max 74m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-4789 | automated | $9.54 | $12.05 | 298,644 (in 177k / out 122k) | 41m | 74m | 22 | 208 (5) | 3 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $5.37 | 14 | 169,365 (in 88k / out 82k) | 93.0% | 32m | 139 (2) |
| qa-engineer | $4.86 | 16 | 152,464 (in 106k / out 46k) | 80.0% | 10m | 75 (4) |
| test-automation-lead | $1.82 | 0 | 31,642 (in 21k / out 11k) | 82.4% | 32m | 27 (3) |
