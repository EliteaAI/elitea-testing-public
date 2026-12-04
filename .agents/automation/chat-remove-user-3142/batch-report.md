# Batch cost — chat-remove-user-3142

Generated: 2026-12-04T13:24:05.376Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at 2026-12-04T13:24:00Z (1 run record(s))
- Findings reported: 0  ·  fix rounds: 1

## What it cost

- Total: $4.02  ·  0.8h active (cases 18m · lead 30m · stages 0m)  ·  8 dispatches
- Tokens: total 9,735,154  ·  **real work 101,179** (in 59,751 / out 41,428)  ·  cache 8.6M read / 1.1M write  ·  **cache hit rate 88.5%**  ·  see batch-tokenomics for the full breakdown
- Activity: 18 turns  ·  81 tool calls (5 err, 94% ok)  ·  skills: test-automation-workflow
- Overhead (lead + triage + gate + report, shown once): $1.39 (35%)
  - by stage: lead $1.39 · triage n/a (0m) · report n/a (0m)
- Rework (fix rounds — already inside per-case direct): $0.32  ·  1 dispatch(es)  ·  1m
- **Per delivered case (incl. overhead): $4.02**
- Avg direct per case (excl. overhead): $2.63
- Direct cost spread: avg $2.63 · median $2.63 · min $2.63 · max $2.63
- Loaded cost spread (direct + even overhead share): avg $4.02 · median $4.02 · min $4.02 · max $4.02
- Active-time spread: avg 18m · median 18m · min 18m · max 18m  ·  loaded: avg 48m · median 48m · min 48m · max 48m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2170 | automated | $2.63 | $4.02 | 78,817 (in 44k / out 35k) | 18m | 48m | 6 | 62 (3) | 1 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $1.59 | 4 | 49,141 (in 27k / out 22k) | 90.5% | 9m | 35 (1) |
| test-automation-lead | $1.39 | 0 | 22,362 (in 16k / out 7k) | 78.8% | 30m | 19 (2) |
| test-automation-engineer | $1.04 | 4 | 29,676 (in 18k / out 12k) | 92.5% | 9m | 27 (2) |
