# Batch cost — elitea-4893-skill-layout

Generated: 2026-12-08T14:12:21.467Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-07 → 2026-12-09 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (3 run record(s))
- Findings reported: 0  ·  fix rounds: 1

## What it cost

- Total: $3.71  ·  0.6h active (cases 13m · lead 23m · stages 0m)  ·  6 dispatches
- Tokens: total 10,207,918  ·  **real work 100,070** (in 52,848 / out 47,222)  ·  cache 9.2M read / 885k write  ·  **cache hit rate 90.8%**  ·  see batch-tokenomics for the full breakdown
- Activity: 15 turns  ·  73 tool calls (2 err, 97% ok)
- Overhead (lead + triage + gate + report, shown once): $1.00 (27%)
  - by stage: lead $1.00 · triage n/a (0m) · report n/a (0m)
- Rework (fix rounds — already inside per-case direct): $0.30  ·  1 dispatch(es)  ·  1m
- **Per delivered case (incl. overhead): $3.71**
- Avg direct per case (excl. overhead): $2.71
- Direct cost spread: avg $2.71 · median $2.71 · min $2.71 · max $2.71
- Loaded cost spread (direct + even overhead share): avg $3.71 · median $3.71 · min $3.71 · max $3.71
- Active-time spread: avg 13m · median 13m · min 13m · max 13m  ·  loaded: avg 36m · median 36m · min 36m · max 36m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-4893 | automated | $2.71 | $3.71 | 79,590 (in 39k / out 40k) | 13m | 36m | 4 | 57 (1) | 1 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $1.40 | 3 | 43,279 (in 20k / out 24k) | 91.2% | 5m | 27 (1) |
| test-automation-engineer | $1.32 | 3 | 36,311 (in 19k / out 17k) | 93.9% | 8m | 30 (0) |
| test-automation-lead | $1.00 | 0 | 20,480 (in 14k / out 7k) | 81.4% | 23m | 16 (1) |
