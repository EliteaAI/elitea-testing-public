# Batch cost — adjust-elitea-2357

Generated: 2026-12-23T12:19:20.535Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5

_window 2026-12-22 → 2026-12-24 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: sanctioned-red
- Gate record (script-authored): sanctioned-red at ? (3 run record(s))
- Findings reported: 1  ·  fix rounds: 0

## What it cost

- Total: $2.04  ·  0.2h active (cases 4m · lead 8m · stages 0m)  ·  3 dispatches
- Tokens: total 5,514,967  ·  **real work 68,595** (in 43,374 / out 25,221)  ·  cache 5.0M read / 469k write  ·  **cache hit rate 90.7%**  ·  see batch-tokenomics for the full breakdown
- Activity: 23 turns  ·  46 tool calls (1 err, 98% ok)  ·  skills: adjust-automated-test
- Overhead (lead + triage + gate + report, shown once): $0.79 (39%)
- **Per delivered case (incl. overhead): $2.04**
- Avg direct per case (excl. overhead): $1.25
- Direct cost spread: avg $1.25 · median $1.25 · min $1.25 · max $1.25
- Loaded cost spread (direct + even overhead share): avg $2.04 · median $2.04 · min $2.04 · max $2.04
- Active-time spread: avg 4m · median 4m · min 4m · max 4m  ·  loaded: avg 12m · median 12m · min 12m · max 12m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2357 | automated | $1.25 | $2.04 | 44,218 (in 32k / out 12k) | 4m | 12m | 3 | 21 (0) | 0 | 1 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $0.88 | 2 | 29,640 (in 21k / out 8k) | 88.1% | 3m | 14 (0) |
| test-automation-lead | $0.79 | 0 | 24,377 (in 11k / out 13k) | 94.8% | 8m | 25 (1) |
| qa-engineer | $0.38 | 1 | 14,578 (in 11k / out 4k) | 80.9% | 1m | 7 (0) |
