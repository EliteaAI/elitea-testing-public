# Batch cost — fix-agent-create-button-3167

Generated: 2026-12-04T13:30:19.879Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green
- Gate record (script-authored): green at ? (3 run record(s))
- Findings reported: 0  ·  fix rounds: 1

## What it cost

- Total: $1.23  ·  0.1h active (cases 1m · lead 4m · stages 0m)  ·  2 dispatches
- Tokens: total 2,747,911  ·  **real work 45,129** (in 32,472 / out 12,657)  ·  cache 2.4M read / 301k write  ·  **cache hit rate 87.8%**  ·  see batch-tokenomics for the full breakdown
- Activity: 14 turns  ·  25 tool calls (0 err, 100% ok)  ·  skills: adjust-automated-test
- Overhead (lead + triage + gate + report, shown once): $0.51 (42%)
- Rework (fix rounds — already inside per-case direct): $0.35  ·  1 dispatch(es)  ·  1m
- **Per delivered case (incl. overhead): $1.23**
- Avg direct per case (excl. overhead): $0.72
- Direct cost spread: avg $0.72 · median $0.72 · min $0.72 · max $0.72
- Loaded cost spread (direct + even overhead share): avg $1.23 · median $1.23 · min $1.23 · max $1.23
- Active-time spread: avg 1m · median 1m · min 1m · max 1m  ·  loaded: avg 5m · median 5m · min 5m · max 5m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-1903 | automated | $0.72 | $1.23 | 26,565 (in 21k / out 5k) | 1m | 5m | 2 | 9 (0) | 1 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-lead | $0.51 | 0 | 18,564 (in 11k / out 8k) | 94.2% | 4m | 16 (0) |
| qa-engineer | $0.37 | 1 | 13,158 (in 11k / out 2k) | 62.3% | 0m | 3 (0) |
| test-automation-engineer | $0.35 | 1 | 13,407 (in 11k / out 3k) | 85.7% | 1m | 6 (0) |
