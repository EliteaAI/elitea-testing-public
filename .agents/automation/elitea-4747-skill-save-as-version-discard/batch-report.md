# Batch cost — elitea-4747-skill-save-as-version-discard

Generated: 2026-12-07T20:45:25.384Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-06 → 2026-12-08 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: undefined
- Gate record (script-authored): undefined at ? (3 run record(s))
- ⚠️ **GATE DRIFT**: receipt says `not-run` but the recorded verdict is `undefined` — write the verdict back into report.json
- Findings reported: 0  ·  fix rounds: 0

## What it cost

- Total: $3.21  ·  0.5h active (cases 10m · lead 21m · stages 0m)  ·  7 dispatches
- Tokens: total 6,565,450  ·  **real work 86,272** (in 51,979 / out 34,293)  ·  cache 5.6M read / 882k write  ·  **cache hit rate 85.7%**  ·  see batch-tokenomics for the full breakdown
- Activity: 14 turns  ·  54 tool calls (0 err, 100% ok)
- Overhead (lead + triage + gate + report, shown once): $1.03 (32%)
  - by stage: lead $1.03 · triage n/a (0m) · report n/a (0m)
- **Per delivered case (incl. overhead): $3.21**
- Avg direct per case (excl. overhead): $2.18
- Direct cost spread: avg $2.18 · median $2.18 · min $2.18 · max $2.18
- Loaded cost spread (direct + even overhead share): avg $3.21 · median $3.21 · min $3.21 · max $3.21
- Active-time spread: avg 10m · median 10m · min 10m · max 10m  ·  loaded: avg 31m · median 31m · min 31m · max 31m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-4747 | automated | $2.18 | $3.21 | 65,470 (in 37k / out 28k) | 10m | 31m | 5 | 38 (0) | 0 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $1.10 | 4 | 31,662 (in 19k / out 12k) | 88.2% | 5m | 19 (0) |
| qa-engineer | $1.08 | 3 | 33,808 (in 18k / out 16k) | 87.3% | 5m | 19 (0) |
| test-automation-lead | $1.03 | 0 | 20,802 (in 15k / out 6k) | 79.6% | 21m | 16 (0) |
