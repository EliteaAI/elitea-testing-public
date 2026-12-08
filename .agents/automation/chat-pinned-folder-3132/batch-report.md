# Batch cost — chat-pinned-folder-3132

Generated: 2026-12-04T10:06:40.012Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (3 run record(s))
- Findings reported: 7  ·  fix rounds: 0

## What it cost

- Total: $4.81  ·  0.6h active (cases 6m · lead 21m · stages 6m)  ·  12 dispatches
- Tokens: total 8,702,993  ·  **real work 131,224** (in 96,419 / out 34,805)  ·  cache 7.2M read / 1.4M write  ·  **cache hit rate 82.5%**  ·  see batch-tokenomics for the full breakdown
- Activity: 20 turns  ·  78 tool calls (4 err, 95% ok)  ·  skills: workflow-authoring
- Overhead (lead + triage + gate + report, shown once): $2.31 (48%)
  - by stage: lead $1.12 · triage $0.31 (0m) · gate $0.51 (5m) · report $0.38 (1m)
- **Per delivered case (incl. overhead): $4.81**
- Avg direct per case (excl. overhead): $2.49
- Direct cost spread: avg $2.49 · median $2.49 · min $2.49 · max $2.49
- Loaded cost spread (direct + even overhead share): avg $4.80 · median $4.80 · min $4.80 · max $4.80
- Active-time spread: avg 6m · median 6m · min 6m · max 6m  ·  loaded: avg 33m · median 33m · min 33m · max 33m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2154 | automated | $2.49 | $4.80 | 72,502 (in 53k / out 20k) | 6m | 33m | 7 | 37 (1) | 0 | 7 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $2.10 | 7 | 59,782 (in 44k / out 16k) | 83.5% | 9m | 35 (3) |
| qa-engineer | $1.59 | 5 | 47,789 (in 36k / out 12k) | 77.8% | 3m | 22 (0) |
| test-automation-lead | $1.12 | 0 | 23,653 (in 17k / out 7k) | 85.5% | 21m | 21 (1) |
