# Batch cost — elitea-4924-agent-file-skill-zip

Generated: 2026-12-08T10:55:50.440Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-07 → 2026-12-09 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (3 run record(s))
- Findings reported: 12  ·  fix rounds: 1

## What it cost

- Total: $10.27  ·  1.8h active (cases 37m · lead 64m · stages 7m)  ·  20 dispatches
- Tokens: total 20,707,873  ·  **real work 269,744** (in 173,706 / out 96,038)  ·  cache 17.6M read / 2.9M write  ·  **cache hit rate 85.2%**  ·  see batch-tokenomics for the full breakdown
- Activity: 30 turns  ·  168 tool calls (7 err, 96% ok)  ·  skills: test-automation-workflow
- Overhead (lead + triage + gate + report, shown once): $4.21 (41%)
  - by stage: lead $2.37 · triage $0.31 (0m) · gate $0.46 (5m) · report $0.39 (1m) · other $0.68 (1m)
- Rework (fix rounds — already inside per-case direct): $0.50  ·  1 dispatch(es)  ·  4m
- **Per delivered case (incl. overhead): $10.27**
- Avg direct per case (excl. overhead): $6.06
- Direct cost spread: avg $6.06 · median $6.06 · min $6.06 · max $6.06
- Loaded cost spread (direct + even overhead share): avg $10.27 · median $10.27 · min $10.27 · max $10.27
- Active-time spread: avg 37m · median 37m · min 37m · max 37m  ·  loaded: avg 108m · median 108m · min 108m · max 108m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-4924 | automated | $6.06 | $10.27 | 180,062 (in 108k / out 73k) | 37m | 108m | 13 | 115 (3) | 1 | 12 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $5.26 | 14 | 154,781 (in 107k / out 48k) | 85.5% | 33m | 89 (5) |
| qa-engineer | $2.64 | 6 | 80,948 (in 44k / out 36k) | 87.9% | 11m | 48 (0) |
| test-automation-lead | $2.37 | 0 | 34,015 (in 22k / out 12k) | 80.3% | 64m | 31 (2) |
