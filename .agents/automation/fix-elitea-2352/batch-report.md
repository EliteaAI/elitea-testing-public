# Batch cost — fix-elitea-2352

Generated: 2026-12-23T13:04:14.181Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5

_window 2026-12-22 → 2026-12-24 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 0**  ·  completed 1
- Gate: sanctioned-red
- Gate record (script-authored): sanctioned-red at 2026-12-23T13:03:00Z (3 run record(s))
- Findings reported: 0  ·  fix rounds: 1

## What it cost

- Total: $1.53  ·  0.1h active (cases 2m · lead 5m · stages 0m)  ·  2 dispatches
- Tokens: total 3,506,935  ·  **real work 51,057** (in 32,445 / out 18,612)  ·  cache 3.1M read / 381k write  ·  **cache hit rate 88.2%**  ·  see batch-tokenomics for the full breakdown
- Activity: 17 turns  ·  28 tool calls (0 err, 100% ok)
- Overhead (lead + triage + gate + report, shown once): $0.69 (45%)
- Rework (fix rounds — already inside per-case direct): $0.51  ·  1 dispatch(es)  ·  1m
- Avg direct per case (excl. overhead): $0.84
- Direct cost spread: avg $0.84 · median $0.84 · min $0.84 · max $0.84
- Loaded cost spread (direct + even overhead share): avg $1.53 · median $1.53 · min $1.53 · max $1.53
- Active-time spread: avg 2m · median 2m · min 2m · max 2m  ·  loaded: avg 7m · median 7m · min 7m · max 7m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2352 | completed | $0.84 | $1.53 | 31,870 (in 21k / out 10k) | 2m | 7m | 2 | 11 (0) | 1 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-lead | $0.69 | 0 | 19,187 (in 11k / out 8k) | 92.5% | 5m | 17 (0) |
| test-automation-engineer | $0.51 | 1 | 17,421 (in 11k / out 7k) | 83.6% | 1m | 6 (0) |
| qa-engineer | $0.33 | 1 | 14,449 (in 11k / out 4k) | 77.2% | 1m | 5 (0) |
