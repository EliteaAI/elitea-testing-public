# Batch cost — fix-elitea-2360

Generated: 2026-12-23T16:59:20.576Z  ·  sessions: 3 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5

_window 2026-10-22 → 2026-12-24 (scopes)_

_1 session(s) also served other batches — their session-level figures are split evenly; 1 other-batch dispatch(es) excluded._

## What happened

- Cases: 1  ·  **delivered: 1**  ·  merged-sanctioned-red 1
- Gate: sanctioned-red
- Gate record (script-authored): sanctioned-red at 2026-12-23T17:00:00Z (3 run record(s))
- Findings reported: 0  ·  fix rounds: 1

## What it cost

- Total: $2.98  ·  0.5h active (cases 7m · lead 20m · stages 0m)  ·  3 dispatches
- Tokens: total 7,666,296  ·  **real work 93,661** (in 59,223 / out 34,438)  ·  cache 6.9M read / 674k write  ·  **cache hit rate 90.4%**  ·  see batch-tokenomics for the full breakdown
- Activity: 43 turns  ·  67 tool calls (2 err, 97% ok)  ·  skills: adjust-automated-test, test-automation-workflow
- Overhead (lead + triage + gate + report, shown once): $1.54 (52%)
- Rework (fix rounds — already inside per-case direct): $0.60  ·  1 dispatch(es)  ·  4m
- **Per delivered case (incl. overhead): $2.98**
- Avg direct per case (excl. overhead): $1.44
- Direct cost spread: avg $1.44 · median $1.44 · min $1.44 · max $1.44
- Loaded cost spread (direct + even overhead share): avg $2.98 · median $2.98 · min $2.98 · max $2.98
- Active-time spread: avg 7m · median 7m · min 7m · max 7m  ·  loaded: avg 27m · median 27m · min 27m · max 27m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2360 | merged-sanctioned-red | $1.44 | $2.98 | 46,688 (in 32k / out 15k) | 7m | 27m | 3 | 23 (0) | 1 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-lead | $1.54 | 0 | 46,973 (in 27k / out 20k) | 93.7% | 20m | 44 (2) |
| test-automation-engineer | $1.11 | 2 | 32,294 (in 21k / out 11k) | 85.6% | 6m | 18 (0) |
| qa-engineer | $0.33 | 1 | 14,394 (in 11k / out 4k) | 77.4% | 1m | 5 (0) |
