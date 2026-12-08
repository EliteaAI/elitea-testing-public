# Batch cost — chat-pin-folder-3130

Generated: 2026-12-04T02:53:13.772Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (1 run record(s))
- Findings reported: 8  ·  fix rounds: 0

## What it cost

- Total: $4.69  ·  0.4h active (cases 8m · lead 15m · stages 2m)  ·  12 dispatches
- Tokens: total 8,074,402  ·  **real work 132,656** (in 96,027 / out 36,629)  ·  cache 6.6M read / 1.4M write  ·  **cache hit rate 81.5%**  ·  see batch-tokenomics for the full breakdown
- Activity: 17 turns  ·  73 tool calls (0 err, 100% ok)
- Overhead (lead + triage + gate + report, shown once): $2.14 (46%)
  - by stage: lead $1.04 · triage $0.32 (0m) · gate $0.41 (2m) · report $0.37 (0m)
- **Per delivered case (incl. overhead): $4.69**
- Avg direct per case (excl. overhead): $2.55
- Direct cost spread: avg $2.55 · median $2.55 · min $2.55 · max $2.55
- Loaded cost spread (direct + even overhead share): avg $4.69 · median $4.69 · min $4.69 · max $4.69
- Active-time spread: avg 8m · median 8m · min 8m · max 8m  ·  loaded: avg 25m · median 25m · min 25m · max 25m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2152 | automated | $2.55 | $4.69 | 77,877 (in 53k / out 25k) | 8m | 25m | 7 | 41 (0) | 0 | 8 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $2.07 | 7 | 59,753 (in 44k / out 16k) | 81.4% | 5m | 30 (0) |
| qa-engineer | $1.58 | 5 | 50,922 (in 36k / out 15k) | 80.4% | 5m | 25 (0) |
| test-automation-lead | $1.04 | 0 | 21,981 (in 17k / out 5k) | 83.1% | 15m | 18 (0) |
