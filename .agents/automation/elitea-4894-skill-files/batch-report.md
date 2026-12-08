# Batch cost — elitea-4894-skill-files

Generated: 2026-12-08T15:07:35.165Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-07 → 2026-12-09 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (3 run record(s))
- Findings reported: 21  ·  fix rounds: 1

## What it cost

- Total: $9.33  ·  1.4h active (cases 29m · lead 45m · stages 7m)  ·  18 dispatches
- Tokens: total 18,755,251  ·  **real work 251,646** (in 153,635 / out 98,011)  ·  cache 15.9M read / 2.6M write  ·  **cache hit rate 85.4%**  ·  see batch-tokenomics for the full breakdown
- Activity: 19 turns  ·  163 tool calls (6 err, 96% ok)
- Overhead (lead + triage + gate + report, shown once): $3.71 (40%)
  - by stage: lead $2.07 · triage $0.31 (0m) · gate $0.46 (4m) · report $0.42 (1m) · other $0.45 (2m)
- Rework (fix rounds — already inside per-case direct): $0.31  ·  1 dispatch(es)  ·  1m
- **Per delivered case (incl. overhead): $9.33**
- Avg direct per case (excl. overhead): $5.62
- Direct cost spread: avg $5.62 · median $5.62 · min $5.62 · max $5.62
- Loaded cost spread (direct + even overhead share): avg $9.33 · median $9.33 · min $9.33 · max $9.33
- Active-time spread: avg 29m · median 29m · min 29m · max 29m  ·  loaded: avg 81m · median 81m · min 81m · max 81m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-4894 | automated | $5.62 | $9.33 | 172,691 (in 97k / out 76k) | 29m | 81m | 12 | 118 (3) | 1 | 21 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $4.39 | 11 | 132,631 (in 79k / out 54k) | 88.1% | 26m | 83 (4) |
| qa-engineer | $2.87 | 7 | 90,265 (in 53k / out 37k) | 87.3% | 10m | 60 (1) |
| test-automation-lead | $2.07 | 0 | 28,750 (in 21k / out 7k) | 67.7% | 45m | 20 (1) |
