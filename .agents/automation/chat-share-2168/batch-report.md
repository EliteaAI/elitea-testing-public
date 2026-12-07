# Batch cost — chat-share-2168

Generated: 2026-12-04T11:43:59.660Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Findings reported: 19  ·  fix rounds: 2

## What it cost

- Total: $7.76  ·  1.1h active (cases 24m · lead 37m · stages 4m)  ·  17 dispatches
- Tokens: total 13,292,444  ·  **real work 226,361** (in 143,538 / out 82,823)  ·  cache 10.8M read / 2.2M write  ·  **cache hit rate 82.1%**  ·  see batch-tokenomics for the full breakdown
- Activity: 17 turns  ·  122 tool calls (3 err, 98% ok)
- Overhead (lead + triage + gate + report, shown once): $2.76 (36%)
  - by stage: lead $1.62 · triage $0.31 (0m) · gate $0.42 (3m) · report $0.40 (1m)
- Rework (fix rounds — already inside per-case direct): $0.57  ·  2 dispatch(es)  ·  2m
- **Per delivered case (incl. overhead): $7.76**
- Avg direct per case (excl. overhead): $5.00
- Direct cost spread: avg $5.00 · median $5.00 · min $5.00 · max $5.00
- Loaded cost spread (direct + even overhead share): avg $7.76 · median $7.76 · min $7.76 · max $7.76
- Active-time spread: avg 24m · median 24m · min 24m · max 24m  ·  loaded: avg 65m · median 65m · min 65m · max 65m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2168 | automated | $5.00 | $7.76 | 165,901 (in 97k / out 69k) | 24m | 65m | 12 | 90 (1) | 2 | 19 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $3.23 | 8 | 108,215 (in 62k / out 46k) | 85.1% | 17m | 58 (1) |
| test-automation-engineer | $2.91 | 9 | 92,536 (in 61k / out 31k) | 82.9% | 11m | 46 (1) |
| test-automation-lead | $1.62 | 0 | 25,610 (in 20k / out 6k) | 70.7% | 37m | 18 (1) |
