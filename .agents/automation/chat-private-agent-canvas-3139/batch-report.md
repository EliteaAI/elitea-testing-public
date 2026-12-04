# Batch cost — chat-private-agent-canvas-3139

Generated: 2026-12-04T05:04:06.411Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (3 run record(s))
- Findings reported: 0  ·  fix rounds: 1

## What it cost

- Total: $3.94  ·  0.6h active (cases 15m · lead 21m · stages 0m)  ·  8 dispatches
- Tokens: total 10,697,096  ·  **real work 106,316** (in 59,740 / out 46,576)  ·  cache 9.6M read / 947k write  ·  **cache hit rate 90.5%**  ·  see batch-tokenomics for the full breakdown
- Activity: 16 turns  ·  86 tool calls (3 err, 97% ok)
- Overhead (lead + triage + gate + report, shown once): $1.03 (26%)
  - by stage: lead $1.03 · triage n/a (0m) · report n/a (0m)
- Rework (fix rounds — already inside per-case direct): $0.38  ·  1 dispatch(es)  ·  1m
- **Per delivered case (incl. overhead): $3.94**
- Avg direct per case (excl. overhead): $2.91
- Direct cost spread: avg $2.91 · median $2.91 · min $2.91 · max $2.91
- Loaded cost spread (direct + even overhead share): avg $3.94 · median $3.94 · min $3.94 · max $3.94
- Active-time spread: avg 15m · median 15m · min 15m · max 15m  ·  loaded: avg 36m · median 36m · min 36m · max 36m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2166 | automated | $2.91 | $3.94 | 84,981 (in 44k / out 41k) | 15m | 36m | 6 | 69 (2) | 1 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $1.64 | 4 | 49,603 (in 27k / out 23k) | 91.3% | 9m | 37 (1) |
| test-automation-engineer | $1.27 | 4 | 35,378 (in 18k / out 18k) | 93.3% | 6m | 32 (1) |
| test-automation-lead | $1.03 | 0 | 21,335 (in 16k / out 6k) | 82.5% | 21m | 17 (1) |
