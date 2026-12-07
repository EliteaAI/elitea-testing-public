# Batch cost — elitea-4745-skill-instructions-default-mode

Generated: 2026-12-07T19:16:48.329Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-06 → 2026-12-08 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: undefined (1 passed 34.6s,1 passed 35.4s,1 passed 34.7s runs)
- Gate record (script-authored): undefined at ? (3 run record(s))
- ⚠️ **GATE DRIFT**: receipt says `not-run` but the recorded verdict is `undefined` — write the verdict back into report.json
- Findings reported: 0  ·  fix rounds: 0

## What it cost

- Total: $3.07  ·  0.6h active (cases 13m · lead 21m · stages 0m)  ·  6 dispatches
- Tokens: total 7,971,555  ·  **real work 81,677** (in 41,657 / out 40,020)  ·  cache 7.1M read / 748k write  ·  **cache hit rate 90.0%**  ·  see batch-tokenomics for the full breakdown
- Activity: 13 turns  ·  64 tool calls (1 err, 98% ok)
- Overhead (lead + triage + gate + report, shown once): $0.95 (31%)
  - by stage: lead $0.95 · triage n/a (0m) · report n/a (0m)
- **Per delivered case (incl. overhead): $3.07**
- Avg direct per case (excl. overhead): $2.12
- Direct cost spread: avg $2.12 · median $2.12 · min $2.12 · max $2.12
- Loaded cost spread (direct + even overhead share): avg $3.07 · median $3.07 · min $3.07 · max $3.07
- Active-time spread: avg 13m · median 13m · min 13m · max 13m  ·  loaded: avg 34m · median 34m · min 34m · max 34m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-4745 | automated | $2.12 | $3.07 | 61,500 (in 27k / out 35k) | 13m | 34m | 4 | 51 (1) | 0 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $1.28 | 3 | 39,526 (in 18k / out 22k) | 91.1% | 9m | 29 (1) |
| test-automation-lead | $0.95 | 0 | 20,177 (in 15k / out 5k) | 78.2% | 21m | 13 (0) |
| test-automation-engineer | $0.84 | 3 | 21,974 (in 9k / out 13k) | 94.5% | 4m | 22 (0) |
