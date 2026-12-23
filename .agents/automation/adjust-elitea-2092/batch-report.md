# Batch cost — adjust-elitea-2092

Generated: 2026-12-23T16:44:13.817Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-22 → 2026-12-24 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green
- Gate record (script-authored): green at ? (3 run record(s))
- Findings reported: 0  ·  fix rounds: 1

## What it cost

- Total: $2.98  ·  0.4h active (cases 10m · lead 14m · stages 0m)  ·  7 dispatches
- Tokens: total 6,158,526  ·  **real work 93,429** (in 62,748 / out 30,681)  ·  cache 5.3M read / 811k write  ·  **cache hit rate 85.7%**  ·  see batch-tokenomics for the full breakdown
- Activity: 21 turns  ·  54 tool calls (1 err, 98% ok)
- Overhead (lead + triage + gate + report, shown once): $0.87 (29%)
  - by stage: lead $0.87 · report n/a (0m)
- Rework (fix rounds — already inside per-case direct): $0.45  ·  1 dispatch(es)  ·  2m
- **Per delivered case (incl. overhead): $2.98**
- Avg direct per case (excl. overhead): $2.12
- Direct cost spread: avg $2.12 · median $2.12 · min $2.12 · max $2.12
- Loaded cost spread (direct + even overhead share): avg $2.99 · median $2.99 · min $2.99 · max $2.99
- Active-time spread: avg 10m · median 10m · min 10m · max 10m  ·  loaded: avg 24m · median 24m · min 24m · max 24m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2092 | automated | $2.12 | $2.99 | 69,887 (in 48k / out 22k) | 10m | 24m | 6 | 33 (0) | 1 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $1.24 | 3 | 42,355 (in 29k / out 14k) | 82.1% | 7m | 21 (0) |
| test-automation-engineer | $0.88 | 4 | 27,532 (in 19k / out 8k) | 82.8% | 3m | 12 (0) |
| test-automation-lead | $0.87 | 0 | 23,542 (in 15k / out 9k) | 90.8% | 14m | 21 (1) |
