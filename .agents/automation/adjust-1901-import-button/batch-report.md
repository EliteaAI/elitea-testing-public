# Batch cost — adjust-1901-import-button

Generated: 2026-12-04T13:58:52.811Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: undefined
- Gate record (script-authored): undefined at ? (3 run record(s))
- ⚠️ **GATE DRIFT**: receipt says `not-run` but the recorded verdict is `undefined` — write the verdict back into report.json
- Findings reported: 0  ·  fix rounds: 1

## What it cost

- Total: $1.18  ·  0.1h active (cases 1m · lead 5m · stages 0m)  ·  2 dispatches
- Tokens: total 2,774,233  ·  **real work 43,753** (in 32,462 / out 11,291)  ·  cache 2.4M read / 300k write  ·  **cache hit rate 88.0%**  ·  see batch-tokenomics for the full breakdown
- Activity: 13 turns  ·  23 tool calls (0 err, 100% ok)  ·  skills: adjust-automated-test, test-automation-workflow
- Overhead (lead + triage + gate + report, shown once): $0.48 (41%)
- Rework (fix rounds — already inside per-case direct): $0.40  ·  1 dispatch(es)  ·  1m
- **Per delivered case (incl. overhead): $1.18**
- Avg direct per case (excl. overhead): $0.70
- Direct cost spread: avg $0.70 · median $0.70 · min $0.70 · max $0.70
- Loaded cost spread (direct + even overhead share): avg $1.18 · median $1.18 · min $1.18 · max $1.18
- Active-time spread: avg 1m · median 1m · min 1m · max 1m  ·  loaded: avg 6m · median 6m · min 6m · max 6m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-1901 | automated | $0.70 | $1.18 | 26,450 (in 21k / out 5k) | 1m | 6m | 2 | 9 (0) | 1 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-lead | $0.48 | 0 | 17,303 (in 11k / out 6k) | 93.5% | 5m | 14 (0) |
| test-automation-engineer | $0.40 | 1 | 13,722 (in 11k / out 3k) | 77.7% | 1m | 4 (0) |
| qa-engineer | $0.30 | 1 | 12,728 (in 11k / out 2k) | 83.4% | 0m | 5 (0) |
