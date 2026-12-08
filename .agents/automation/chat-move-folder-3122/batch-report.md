# Batch cost — chat-move-folder-3122

Generated: 2026-12-04T03:42:24.277Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Findings reported: 8  ·  fix rounds: 1

## What it cost

- Total: $5.40  ·  0.4h active (cases 8m · lead 15m · stages 3m)  ·  14 dispatches
- Tokens: total 9,584,742  ·  **real work 154,760** (in 114,856 / out 39,904)  ·  cache 7.8M read / 1.6M write  ·  **cache hit rate 82.1%**  ·  see batch-tokenomics for the full breakdown
- Activity: 15 turns  ·  86 tool calls (3 err, 97% ok)
- Overhead (lead + triage + gate + report, shown once): $2.11 (39%)
  - by stage: lead $1.01 · triage $0.31 (0m) · gate $0.41 (2m) · report $0.38 (1m)
- Rework (fix rounds — already inside per-case direct): $0.30  ·  1 dispatch(es)  ·  1m
- **Per delivered case (incl. overhead): $5.40**
- Avg direct per case (excl. overhead): $3.29
- Direct cost spread: avg $3.29 · median $3.29 · min $3.29 · max $3.29
- Loaded cost spread (direct + even overhead share): avg $5.40 · median $5.40 · min $5.40 · max $5.40
- Active-time spread: avg 8m · median 8m · min 8m · max 8m  ·  loaded: avg 26m · median 26m · min 26m · max 26m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2135 | automated | $3.29 | $5.40 | 98,726 (in 71k / out 28k) | 8m | 26m | 9 | 58 (2) | 1 | 8 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $2.38 | 8 | 70,285 (in 52k / out 18k) | 81.7% | 7m | 37 (2) |
| qa-engineer | $2.00 | 6 | 61,465 (in 44k / out 17k) | 83.5% | 4m | 34 (1) |
| test-automation-lead | $1.01 | 0 | 23,010 (in 18k / out 5k) | 80.2% | 15m | 15 (0) |
