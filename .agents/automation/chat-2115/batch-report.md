# Batch cost — chat-2115

Generated: 2026-12-03T23:15:44.657Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-02 → 2026-12-04 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (3 run record(s))
- Findings reported: 7  ·  fix rounds: 0

## What it cost

- Total: $4.82  ·  0.4h active (cases 7m · lead 15m · stages 3m)  ·  12 dispatches
- Tokens: total 7,774,889  ·  **real work 130,953** (in 96,231 / out 34,722)  ·  cache 6.2M read / 1.5M write  ·  **cache hit rate 79.9%**  ·  see batch-tokenomics for the full breakdown
- Activity: 15 turns  ·  72 tool calls (3 err, 96% ok)  ·  skills: test-automation-workflow
- Overhead (lead + triage + gate + report, shown once): $2.14 (45%)
  - by stage: lead $1.06 · triage $0.31 (0m) · gate $0.40 (3m) · report $0.37 (0m)
- **Per delivered case (incl. overhead): $4.82**
- Avg direct per case (excl. overhead): $2.67
- Direct cost spread: avg $2.67 · median $2.67 · min $2.67 · max $2.67
- Loaded cost spread (direct + even overhead share): avg $4.81 · median $4.81 · min $4.81 · max $4.81
- Active-time spread: avg 7m · median 7m · min 7m · max 7m  ·  loaded: avg 25m · median 25m · min 25m · max 25m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2115 | automated | $2.67 | $4.81 | 77,091 (in 53k / out 24k) | 7m | 25m | 7 | 43 (0) | 0 | 7 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $2.02 | 7 | 57,729 (in 44k / out 14k) | 79.8% | 6m | 29 (1) |
| qa-engineer | $1.73 | 5 | 51,382 (in 36k / out 16k) | 79.7% | 4m | 27 (0) |
| test-automation-lead | $1.06 | 0 | 21,842 (in 17k / out 5k) | 80.2% | 15m | 16 (2) |
