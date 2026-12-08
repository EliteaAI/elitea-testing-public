# Batch cost — elitea-4965-compare-files

Generated: 2026-12-08T15:33:03.880Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-07 → 2026-12-09 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at 2026-12-08T15:33:01Z (3 run record(s))
- Findings reported: 0  ·  fix rounds: 1

## What it cost

- Total: $4.20  ·  0.6h active (cases 15m · lead 23m · stages 0m)  ·  8 dispatches
- Tokens: total 11,636,531  ·  **real work 118,608** (in 59,931 / out 58,677)  ·  cache 10.5M read / 977k write  ·  **cache hit rate 91.0%**  ·  see batch-tokenomics for the full breakdown
- Activity: 18 turns  ·  92 tool calls (5 err, 95% ok)  ·  skills: test-automation-workflow
- Overhead (lead + triage + gate + report, shown once): $1.11 (26%)
  - by stage: lead $1.11 · triage n/a (0m) · report n/a (0m)
- Rework (fix rounds — already inside per-case direct): $0.30  ·  1 dispatch(es)  ·  1m
- **Per delivered case (incl. overhead): $4.20**
- Avg direct per case (excl. overhead): $3.09
- Direct cost spread: avg $3.09 · median $3.09 · min $3.09 · max $3.09
- Loaded cost spread (direct + even overhead share): avg $4.20 · median $4.20 · min $4.20 · max $4.20
- Active-time spread: avg 15m · median 15m · min 15m · max 15m  ·  loaded: avg 38m · median 38m · min 38m · max 38m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-4965 | automated | $3.09 | $4.20 | 97,227 (in 44k / out 53k) | 15m | 38m | 6 | 73 (3) | 1 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $1.90 | 4 | 59,044 (in 27k / out 32k) | 92.8% | 9m | 47 (2) |
| test-automation-engineer | $1.19 | 4 | 38,183 (in 18k / out 21k) | 92.5% | 6m | 26 (1) |
| test-automation-lead | $1.11 | 0 | 21,381 (in 16k / out 6k) | 84.1% | 23m | 19 (2) |
