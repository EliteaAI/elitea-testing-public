# Batch cost — chat-pin-folders-3135

Generated: 2026-12-04T11:04:36.086Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green
- Gate record (script-authored): green at 2026-12-04T11:03:54Z (3 run record(s))
- Findings reported: 0  ·  fix rounds: 0

## What it cost

- Total: $2.15  ·  0.3h active (cases 7m · lead 12m · stages 0m)  ·  6 dispatches
- Tokens: total 4,436,747  ·  **real work 63,331** (in 40,793 / out 22,538)  ·  cache 3.8M read / 584k write  ·  **cache hit rate 85.8%**  ·  see batch-tokenomics for the full breakdown
- Activity: 16 turns  ·  39 tool calls (1 err, 97% ok)
- Overhead (lead + triage + gate + report, shown once): $0.73 (34%)
  - by stage: lead $0.73 · triage n/a (0m) · report n/a (0m)
- **Per delivered case (incl. overhead): $2.15**
- Avg direct per case (excl. overhead): $1.41
- Direct cost spread: avg $1.41 · median $1.41 · min $1.41 · max $1.41
- Loaded cost spread (direct + even overhead share): avg $2.14 · median $2.14 · min $2.14 · max $2.14
- Active-time spread: avg 7m · median 7m · min 7m · max 7m  ·  loaded: avg 19m · median 19m · min 19m · max 19m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2161 | automated | $1.41 | $2.14 | 42,509 (in 27k / out 16k) | 7m | 19m | 4 | 23 (1) | 0 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $0.96 | 3 | 29,224 (in 18k / out 11k) | 83.9% | 5m | 16 (1) |
| test-automation-lead | $0.73 | 0 | 20,822 (in 14k / out 7k) | 88.6% | 12m | 16 (0) |
| test-automation-engineer | $0.46 | 3 | 13,285 (in 9k / out 5k) | 84.2% | 2m | 7 (0) |
