# Batch cost — chat-unpin-3128

Generated: 2026-12-04T09:26:08.964Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Findings reported: 6  ·  fix rounds: 0

## What it cost

- Total: $4.61  ·  0.4h active (cases 7m · lead 15m · stages 3m)  ·  12 dispatches
- Tokens: total 7,370,259  ·  **real work 127,008** (in 96,337 / out 30,671)  ·  cache 5.8M read / 1.4M write  ·  **cache hit rate 79.5%**  ·  see batch-tokenomics for the full breakdown
- Activity: 14 turns  ·  68 tool calls (3 err, 96% ok)
- Overhead (lead + triage + gate + report, shown once): $2.06 (45%)
  - by stage: lead $0.97 · triage $0.31 (0m) · gate $0.41 (3m) · report $0.36 (0m)
- **Per delivered case (incl. overhead): $4.61**
- Avg direct per case (excl. overhead): $2.55
- Direct cost spread: avg $2.55 · median $2.55 · min $2.55 · max $2.55
- Loaded cost spread (direct + even overhead share): avg $4.61 · median $4.61 · min $4.61 · max $4.61
- Active-time spread: avg 7m · median 7m · min 7m · max 7m  ·  loaded: avg 25m · median 25m · min 25m · max 25m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2150 | automated | $2.55 | $4.61 | 73,692 (in 53k / out 21k) | 7m | 25m | 7 | 41 (2) | 0 | 6 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $1.99 | 7 | 56,923 (in 44k / out 13k) | 79.9% | 7m | 28 (1) |
| qa-engineer | $1.65 | 5 | 49,058 (in 36k / out 13k) | 79.1% | 3m | 26 (1) |
| test-automation-lead | $0.97 | 0 | 21,027 (in 17k / out 4k) | 79.2% | 15m | 14 (1) |
