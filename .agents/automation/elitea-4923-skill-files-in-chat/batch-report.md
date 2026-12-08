# Batch cost — elitea-4923-skill-files-in-chat

Generated: 2026-12-08T09:36:53.935Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-07 → 2026-12-09 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (3 run record(s))
- Findings reported: 0  ·  fix rounds: 2

## What it cost

- Total: $10.21  ·  3.3h active (cases 60m · lead 110m · stages 25m)  ·  18 dispatches
- Tokens: total 24,485,312  ·  **real work 248,514** (in 132,960 / out 115,554)  ·  cache 21.6M read / 2.7M write  ·  **cache hit rate 88.6%**  ·  see batch-tokenomics for the full breakdown
- Activity: 31 turns  ·  185 tool calls (4 err, 98% ok)
- Overhead (lead + triage + gate + report, shown once): $3.63 (36%)
  - by stage: lead $3.00 · triage n/a (0m) · report n/a (0m) · other $0.63 (25m)
- Rework (fix rounds — already inside per-case direct): $0.68  ·  2 dispatch(es)  ·  4m
- **Per delivered case (incl. overhead): $10.21**
- Avg direct per case (excl. overhead): $6.58
- Direct cost spread: avg $6.58 · median $6.58 · min $6.58 · max $6.58
- Loaded cost spread (direct + even overhead share): avg $10.21 · median $10.21 · min $10.21 · max $10.21
- Active-time spread: avg 60m · median 60m · min 60m · max 60m  ·  loaded: avg 195m · median 195m · min 195m · max 195m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-4923 | automated | $6.58 | $10.21 | 195,260 (in 100k / out 95k) | 60m | 195m | 13 | 138 (3) | 2 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $3.63 | 9 | 93,905 (in 46k / out 48k) | 92.5% | 61m | 79 (1) |
| qa-engineer | $3.59 | 9 | 119,446 (in 65k / out 55k) | 90.4% | 24m | 74 (2) |
| test-automation-lead | $3.00 | 0 | 35,163 (in 22k / out 13k) | 72.4% | 110m | 32 (1) |
