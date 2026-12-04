# Batch cost — chat-move-back-3124

Generated: 2026-12-04T04:15:10.667Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Findings reported: 7  ·  fix rounds: 0

## What it cost

- Total: $4.55  ·  0.4h active (cases 6m · lead 15m · stages 3m)  ·  12 dispatches
- Tokens: total 6,960,571  ·  **real work 127,248** (in 96,665 / out 30,583)  ·  cache 5.4M read / 1.4M write  ·  **cache hit rate 78.4%**  ·  see batch-tokenomics for the full breakdown
- Activity: 12 turns  ·  62 tool calls (0 err, 100% ok)
- Overhead (lead + triage + gate + report, shown once): $2.06 (45%)
  - by stage: lead $0.95 · triage $0.33 (0m) · gate $0.41 (2m) · report $0.38 (1m)
- **Per delivered case (incl. overhead): $4.55**
- Avg direct per case (excl. overhead): $2.49
- Direct cost spread: avg $2.49 · median $2.49 · min $2.49 · max $2.49
- Loaded cost spread (direct + even overhead share): avg $4.55 · median $4.55 · min $4.55 · max $4.55
- Active-time spread: avg 6m · median 6m · min 6m · max 6m  ·  loaded: avg 24m · median 24m · min 24m · max 24m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2139 | automated | $2.49 | $4.55 | 73,880 (in 53k / out 21k) | 6m | 24m | 7 | 36 (0) | 0 | 7 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $2.03 | 7 | 58,181 (in 44k / out 14k) | 81.3% | 6m | 30 (0) |
| qa-engineer | $1.57 | 5 | 47,687 (in 36k / out 12k) | 75.3% | 3m | 20 (0) |
| test-automation-lead | $0.95 | 0 | 21,380 (in 17k / out 4k) | 75.6% | 15m | 12 (0) |
