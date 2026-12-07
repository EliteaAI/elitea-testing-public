# Batch cost — chat-folder-inline-name-2119

Generated: 2026-12-04T02:27:58.985Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (1 run record(s))
- Findings reported: 7  ·  fix rounds: 0

## What it cost

- Total: $4.40  ·  0.3h active (cases 5m · lead 14m · stages 2m)  ·  12 dispatches
- Tokens: total 7,634,335  ·  **real work 125,470** (in 95,471 / out 29,999)  ·  cache 6.2M read / 1.3M write  ·  **cache hit rate 81.4%**  ·  see batch-tokenomics for the full breakdown
- Activity: 15 turns  ·  71 tool calls (1 err, 99% ok)  ·  skills: test-automation-workflow
- Overhead (lead + triage + gate + report, shown once): $1.86 (42%)
  - by stage: lead $0.77 · triage $0.31 (0m) · gate $0.41 (2m) · report $0.37 (0m)
- **Per delivered case (incl. overhead): $4.40**
- Avg direct per case (excl. overhead): $2.55
- Direct cost spread: avg $2.55 · median $2.55 · min $2.55 · max $2.55
- Loaded cost spread (direct + even overhead share): avg $4.41 · median $4.41 · min $4.41 · max $4.41
- Active-time spread: avg 5m · median 5m · min 5m · max 5m  ·  loaded: avg 21m · median 21m · min 21m · max 21m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2119 | automated | $2.55 | $4.41 | 71,810 (in 53k / out 19k) | 5m | 21m | 7 | 41 (0) | 0 | 7 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $1.98 | 7 | 56,330 (in 44k / out 13k) | 79.2% | 4m | 29 (1) |
| qa-engineer | $1.65 | 5 | 48,141 (in 36k / out 13k) | 80.2% | 3m | 26 (0) |
| test-automation-lead | $0.77 | 0 | 20,999 (in 16k / out 5k) | 87.2% | 14m | 16 (0) |
