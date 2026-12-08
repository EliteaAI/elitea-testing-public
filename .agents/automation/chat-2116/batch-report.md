# Batch cost — chat-2116

Generated: 2026-12-03T22:02:47.745Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-02 → 2026-12-04 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): undefined at ? (3 run record(s))
- ⚠️ **GATE DRIFT**: receipt says `green` but the recorded verdict is `undefined` — write the verdict back into report.json
- Findings reported: 2  ·  fix rounds: 0

## What it cost

- Total: $2.31  ·  0.3h active (cases 5m · lead 11m · stages 0m)  ·  6 dispatches
- Tokens: total 5,263,586  ·  **real work 65,377** (in 41,123 / out 24,254)  ·  cache 4.6M read / 609k write  ·  **cache hit rate 87.6%**  ·  see batch-tokenomics for the full breakdown
- Activity: 12 turns  ·  45 tool calls (1 err, 98% ok)  ·  skills: test-automation-workflow
- Overhead (lead + triage + gate + report, shown once): $0.71 (31%)
  - by stage: lead $0.71 · triage n/a (0m) · report n/a (0m)
- **Per delivered case (incl. overhead): $2.31**
- Avg direct per case (excl. overhead): $1.60
- Direct cost spread: avg $1.60 · median $1.60 · min $1.60 · max $1.60
- Loaded cost spread (direct + even overhead share): avg $2.31 · median $2.31 · min $2.31 · max $2.31
- Active-time spread: avg 5m · median 5m · min 5m · max 5m  ·  loaded: avg 16m · median 16m · min 16m · max 16m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2116 | automated | $1.60 | $2.31 | 46,043 (in 27k / out 19k) | 5m | 16m | 4 | 32 (1) | 0 | 2 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $1.03 | 3 | 29,845 (in 18k / out 12k) | 88.0% | 3m | 21 (1) |
| test-automation-lead | $0.71 | 0 | 19,334 (in 15k / out 5k) | 84.7% | 11m | 13 (0) |
| test-automation-engineer | $0.57 | 3 | 16,198 (in 9k / out 7k) | 89.8% | 2m | 11 (0) |
