# Batch cost — agent-instructions-default-mode

Generated: 2026-12-07T15:33:59.239Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-06 → 2026-12-08 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (3 run record(s))
- Findings reported: 1  ·  fix rounds: 1

## What it cost

- Total: $9.13  ·  1.5h active (cases 23m · lead 60m · stages 5m)  ·  18 dispatches
- Tokens: total 17,807,316  ·  **real work 243,963** (in 158,182 / out 85,781)  ·  cache 15.0M read / 2.6M write  ·  **cache hit rate 84.5%**  ·  see batch-tokenomics for the full breakdown
- Activity: 44 turns  ·  147 tool calls (5 err, 97% ok)
- Overhead (lead + triage + gate + report, shown once): $3.64 (40%)
  - by stage: lead $2.51 · triage $0.31 (0m) · gate $0.43 (4m) · report $0.40 (1m)
- Rework (fix rounds — already inside per-case direct): $0.31  ·  1 dispatch(es)  ·  1m
- **Per delivered case (incl. overhead): $9.13**
- Avg direct per case (excl. overhead): $5.48
- Direct cost spread: avg $5.48 · median $5.48 · min $5.48 · max $5.48
- Loaded cost spread (direct + even overhead share): avg $9.12 · median $9.12 · min $9.12 · max $9.12
- Active-time spread: avg 23m · median 23m · min 23m · max 23m  ·  loaded: avg 88m · median 88m · min 88m · max 88m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-4741 | automated | $5.48 | $9.12 | 169,128 (in 111k / out 58k) | 23m | 88m | 13 | 91 (1) | 1 | 1 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $3.96 | 11 | 119,083 (in 84k / out 35k) | 82.9% | 21m | 58 (1) |
| qa-engineer | $2.66 | 7 | 85,626 (in 53k / out 32k) | 84.0% | 7m | 47 (1) |
| test-automation-lead | $2.51 | 0 | 39,254 (in 20k / out 19k) | 87.1% | 60m | 42 (3) |
