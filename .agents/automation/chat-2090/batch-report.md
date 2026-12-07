# Batch cost — chat-2090

Generated: 2026-12-03T20:34:00.243Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-02 → 2026-12-04 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at 2026-12-03T20:33:58Z (3 run record(s))
- Findings reported: 0  ·  fix rounds: 0

## What it cost

- Total: $2.41  ·  0.3h active (cases 5m · lead 11m · stages 0m)  ·  6 dispatches
- Tokens: total 5,694,513  ·  **real work 64,898** (in 41,309 / out 23,589)  ·  cache 5.0M read / 628k write  ·  **cache hit rate 88.2%**  ·  see batch-tokenomics for the full breakdown
- Activity: 20 turns  ·  47 tool calls (0 err, 100% ok)  ·  skills: test-automation-workflow
- Overhead (lead + triage + gate + report, shown once): $0.87 (36%)
  - by stage: lead $0.87 · triage n/a (0m) · report n/a (0m)
- **Per delivered case (incl. overhead): $2.41**
- Avg direct per case (excl. overhead): $1.54
- Direct cost spread: avg $1.54 · median $1.54 · min $1.54 · max $1.54
- Loaded cost spread (direct + even overhead share): avg $2.41 · median $2.41 · min $2.41 · max $2.41
- Active-time spread: avg 5m · median 5m · min 5m · max 5m  ·  loaded: avg 16m · median 16m · min 16m · max 16m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2090 | automated | $1.54 | $2.41 | 43,646 (in 27k / out 17k) | 5m | 16m | 4 | 26 (0) | 0 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $1.05 | 3 | 29,968 (in 18k / out 12k) | 87.3% | 3m | 19 (0) |
| test-automation-lead | $0.87 | 0 | 21,252 (in 15k / out 6k) | 90.7% | 11m | 21 (0) |
| test-automation-engineer | $0.48 | 3 | 13,678 (in 9k / out 5k) | 83.9% | 2m | 7 (0) |
