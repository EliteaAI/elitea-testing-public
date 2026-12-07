# Batch cost — chat-2120

Generated: 2026-12-03T23:54:38.920Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-02 → 2026-12-04 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): undefined at ? (3 run record(s))
- ⚠️ **GATE DRIFT**: receipt says `green` but the recorded verdict is `undefined` — write the verdict back into report.json
- Findings reported: 0  ·  fix rounds: 0

## What it cost

- Total: $2.07  ·  0.3h active (cases 4m · lead 12m · stages 0m)  ·  6 dispatches
- Tokens: total 3,990,799  ·  **real work 58,877** (in 40,619 / out 18,258)  ·  cache 3.3M read / 591k write  ·  **cache hit rate 84.1%**  ·  see batch-tokenomics for the full breakdown
- Activity: 11 turns  ·  36 tool calls (1 err, 97% ok)  ·  skills: test-automation-workflow
- Overhead (lead + triage + gate + report, shown once): $0.69 (33%)
  - by stage: lead $0.69 · triage n/a (0m) · report n/a (0m)
- **Per delivered case (incl. overhead): $2.07**
- Avg direct per case (excl. overhead): $1.38
- Direct cost spread: avg $1.38 · median $1.38 · min $1.38 · max $1.38
- Loaded cost spread (direct + even overhead share): avg $2.07 · median $2.07 · min $2.07 · max $2.07
- Active-time spread: avg 4m · median 4m · min 4m · max 4m  ·  loaded: avg 16m · median 16m · min 16m · max 16m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2120 | automated | $1.38 | $2.07 | 39,950 (in 27k / out 13k) | 4m | 16m | 4 | 24 (1) | 0 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $0.91 | 3 | 26,245 (in 18k / out 8k) | 83.8% | 2m | 16 (1) |
| test-automation-lead | $0.69 | 0 | 18,927 (in 14k / out 5k) | 83.0% | 12m | 12 (0) |
| test-automation-engineer | $0.48 | 3 | 13,705 (in 9k / out 5k) | 86.2% | 2m | 8 (0) |
