# Batch cost — elitea-5209-builder-module

Generated: 2026-12-08T11:37:01.143Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-07 → 2026-12-09 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Findings reported: 20  ·  fix rounds: 1

## What it cost

- Total: $7.05  ·  0.8h active (cases 14m · lead 30m · stages 4m)  ·  15 dispatches
- Tokens: total 14,644,998  ·  **real work 201,841** (in 125,925 / out 75,916)  ·  cache 12.5M read / 1.9M write  ·  **cache hit rate 86.0%**  ·  see batch-tokenomics for the full breakdown
- Activity: 15 turns  ·  121 tool calls (6 err, 95% ok)
- Overhead (lead + triage + gate + report, shown once): $2.46 (35%)
  - by stage: lead $1.32 · triage $0.31 (0m) · gate $0.44 (3m) · report $0.39 (1m)
- Rework (fix rounds — already inside per-case direct): $0.28  ·  1 dispatch(es)  ·  1m
- **Per delivered case (incl. overhead): $7.05**
- Avg direct per case (excl. overhead): $4.59
- Direct cost spread: avg $4.59 · median $4.59 · min $4.59 · max $4.59
- Loaded cost spread (direct + even overhead share): avg $7.05 · median $7.05 · min $7.05 · max $7.05
- Active-time spread: avg 14m · median 14m · min 14m · max 14m  ·  loaded: avg 48m · median 48m · min 48m · max 48m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-5209 | automated | $4.59 | $7.05 | 141,642 (in 79k / out 62k) | 14m | 48m | 10 | 90 (3) | 1 | 20 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $2.87 | 7 | 91,321 (in 53k / out 38k) | 87.7% | 7m | 54 (2) |
| test-automation-engineer | $2.87 | 8 | 84,911 (in 52k / out 32k) | 87.6% | 11m | 51 (3) |
| test-automation-lead | $1.32 | 0 | 25,609 (in 20k / out 6k) | 73.8% | 30m | 16 (1) |
