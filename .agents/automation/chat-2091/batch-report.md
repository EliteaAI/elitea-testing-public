# Batch cost — chat-2091

Generated: 2026-12-03T18:53:30.216Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-02 → 2026-12-04 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3/3 pass on trunk @13b21abd (lead); implementer 3/3; one earlier flake on blank-chat URL assert (?create=1) fixed in 13b21abd runs)
- Gate record (script-authored): green at ? (4 run record(s))
- Findings reported: 0  ·  fix rounds: 2

## What it cost

- Total: $5.64  ·  1.4h active (cases 33m · lead 48m · stages 0m)  ·  9 dispatches
- Tokens: total 15,489,151  ·  **real work 135,860** (in 70,283 / out 65,577)  ·  cache 14.0M read / 1.4M write  ·  **cache hit rate 90.6%**  ·  see batch-tokenomics for the full breakdown
- Activity: 20 turns  ·  120 tool calls (2 err, 98% ok)
- Overhead (lead + triage + gate + report, shown once): $1.69 (30%)
  - by stage: lead $1.69 · triage n/a (0m) · report n/a (0m)
- Rework (fix rounds — already inside per-case direct): $0.98  ·  2 dispatch(es)  ·  11m
- **Per delivered case (incl. overhead): $5.64**
- Avg direct per case (excl. overhead): $3.94
- Direct cost spread: avg $3.94 · median $3.94 · min $3.94 · max $3.94
- Loaded cost spread (direct + even overhead share): avg $5.63 · median $5.63 · min $5.63 · max $5.63
- Active-time spread: avg 33m · median 33m · min 33m · max 33m  ·  loaded: avg 81m · median 81m · min 81m · max 81m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2091 | automated | $3.94 | $5.63 | 112,182 (in 55k / out 57k) | 33m | 81m | 7 | 100 (1) | 2 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $2.07 | 5 | 57,612 (in 28k / out 29k) | 94.6% | 22m | 57 (0) |
| qa-engineer | $1.87 | 4 | 54,570 (in 27k / out 28k) | 91.7% | 11m | 43 (1) |
| test-automation-lead | $1.69 | 0 | 23,678 (in 15k / out 8k) | 74.4% | 48m | 20 (1) |
