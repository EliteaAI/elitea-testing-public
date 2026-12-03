# Batch cost — chat-2117

Generated: 2026-12-03T22:51:14.982Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-02 → 2026-12-04 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (3 run record(s))
- Findings reported: 6  ·  fix rounds: 0

## What it cost

- Total: $4.52  ·  0.4h active (cases 8m · lead 14m · stages 2m)  ·  12 dispatches
- Tokens: total 8,329,653  ·  **real work 138,844** (in 96,695 / out 42,149)  ·  cache 6.9M read / 1.3M write  ·  **cache hit rate 83.3%**  ·  see batch-tokenomics for the full breakdown
- Activity: 12 turns  ·  77 tool calls (4 err, 95% ok)
- Overhead (lead + triage + gate + report, shown once): $1.77 (39%)
  - by stage: lead $0.67 · triage $0.31 (0m) · gate $0.42 (2m) · report $0.37 (0m)
- **Per delivered case (incl. overhead): $4.52**
- Avg direct per case (excl. overhead): $2.75
- Direct cost spread: avg $2.75 · median $2.75 · min $2.75 · max $2.75
- Loaded cost spread (direct + even overhead share): avg $4.52 · median $4.52 · min $4.52 · max $4.52
- Active-time spread: avg 8m · median 8m · min 8m · max 8m  ·  loaded: avg 24m · median 24m · min 24m · max 24m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2117 | automated | $2.75 | $4.52 | 84,792 (in 53k / out 32k) | 8m | 24m | 7 | 50 (1) | 0 | 6 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $2.09 | 7 | 59,871 (in 44k / out 16k) | 82.1% | 5m | 31 (1) |
| qa-engineer | $1.76 | 5 | 57,160 (in 36k / out 22k) | 84.3% | 5m | 33 (1) |
| test-automation-lead | $0.67 | 0 | 21,813 (in 17k / out 4k) | 84.4% | 14m | 13 (2) |
