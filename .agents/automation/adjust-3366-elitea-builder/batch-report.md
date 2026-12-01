# Batch cost — adjust-3366-elitea-builder

Generated: 2026-12-01T15:24:52.594Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5

_window 2026-11-30 → 2026-12-02 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): undefined at ? (3 run record(s))
- ⚠️ **GATE DRIFT**: receipt says `green` but the recorded verdict is `undefined` — write the verdict back into report.json
- Findings reported: 0  ·  fix rounds: 0

## What it cost

- Total: $1.78  ·  0.3h active (cases 1m · lead 20m · stages 0m)  ·  1 dispatches
- Tokens: total 5,543,054  ·  **real work 42,759** (in 22,302 / out 20,457)  ·  cache 5.1M read / 391k write  ·  **cache hit rate 92.5%**  ·  see batch-tokenomics for the full breakdown
- Activity: 38 turns  ·  45 tool calls (2 err, 96% ok)  ·  skills: adjust-automated-test
- Overhead (lead + triage + gate + report, shown once): $1.38 (77%)
- **Per delivered case (incl. overhead): $1.78**
- Avg direct per case (excl. overhead): $0.40
- Direct cost spread: avg $0.40 · median $0.40 · min $0.40 · max $0.40
- Loaded cost spread (direct + even overhead share): avg $1.78 · median $1.78 · min $1.78 · max $1.78
- Active-time spread: avg 1m · median 1m · min 1m · max 1m  ·  loaded: avg 21m · median 21m · min 21m · max 21m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-3366 | automated | $0.40 | $1.78 | 14,292 (in 11k / out 4k) | 1m | 21m | 1 | 4 (0) | 0 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-lead | $1.38 | 0 | 28,467 (in 12k / out 17k) | 94.5% | 20m | 41 (2) |
| qa-engineer | $0.40 | 1 | 14,292 (in 11k / out 4k) | 71.5% | 1m | 4 (0) |
