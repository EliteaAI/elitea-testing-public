# Batch cost — elitea-5210-builder-create-all

Generated: 2026-12-08T12:43:09.597Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-07 → 2026-12-09 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at 2026-12-08T12:43:07Z (1 run record(s))
- Findings reported: 3  ·  fix rounds: 0

## What it cost

- Total: $5.39  ·  1.7h active (cases 45m · lead 56m · stages 0m)  ·  5 dispatches
- Tokens: total 11,756,355  ·  **real work 101,979** (in 42,403 / out 59,576)  ·  cache 10.2M read / 1.5M write  ·  **cache hit rate 87.1%**  ·  see batch-tokenomics for the full breakdown
- Activity: 25 turns  ·  89 tool calls (4 err, 96% ok)  ·  skills: test-automation-workflow
- Overhead (lead + triage + gate + report, shown once): $2.47 (46%)
  - by stage: lead $2.47 · triage n/a (0m) · report n/a (0m)
- **Per delivered case (incl. overhead): $5.39**
- Avg direct per case (excl. overhead): $2.92
- Direct cost spread: avg $2.92 · median $2.92 · min $2.92 · max $2.92
- Loaded cost spread (direct + even overhead share): avg $5.39 · median $5.39 · min $5.39 · max $5.39
- Active-time spread: avg 45m · median 45m · min 45m · max 45m  ·  loaded: avg 101m · median 101m · min 101m · max 101m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-5210 | automated | $2.92 | $5.39 | 79,336 (in 29k / out 51k) | 45m | 101m | 3 | 63 (2) | 0 | 3 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-lead | $2.47 | 0 | 22,643 (in 14k / out 9k) | 72.3% | 56m | 26 (2) |
| qa-engineer | $1.48 | 3 | 49,609 (in 20k / out 30k) | 92.5% | 17m | 33 (2) |
| test-automation-engineer | $1.44 | 2 | 29,727 (in 9k / out 21k) | 92.4% | 28m | 30 (0) |
