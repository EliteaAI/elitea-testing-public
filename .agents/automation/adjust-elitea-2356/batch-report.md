# Batch cost — adjust-elitea-2356

Generated: 2026-12-23T16:27:43.478Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5

_window 2026-12-22 → 2026-12-24 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: sanctioned-red
- Gate record (script-authored): sanctioned-red at ? (3 run record(s))
- Findings reported: 0  ·  fix rounds: 1

## What it cost

- Total: $1.49  ·  0.1h active (cases 3m · lead 5m · stages 0m)  ·  2 dispatches
- Tokens: total 3,183,890  ·  **real work 53,720** (in 32,568 / out 21,152)  ·  cache 2.8M read / 375k write  ·  **cache hit rate 87.1%**  ·  see batch-tokenomics for the full breakdown
- Activity: 14 turns  ·  25 tool calls (1 err, 96% ok)
- Overhead (lead + triage + gate + report, shown once): $0.58 (39%)
- Rework (fix rounds — already inside per-case direct): $0.57  ·  1 dispatch(es)  ·  2m
- **Per delivered case (incl. overhead): $1.49**
- Avg direct per case (excl. overhead): $0.91
- Direct cost spread: avg $0.91 · median $0.91 · min $0.91 · max $0.91
- Loaded cost spread (direct + even overhead share): avg $1.49 · median $1.49 · min $1.49 · max $1.49
- Active-time spread: avg 3m · median 3m · min 3m · max 3m  ·  loaded: avg 8m · median 8m · min 8m · max 8m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2356 | automated | $0.91 | $1.49 | 33,945 (in 21k / out 13k) | 3m | 8m | 2 | 11 (0) | 1 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-lead | $0.58 | 0 | 19,775 (in 11k / out 9k) | 91.2% | 5m | 14 (1) |
| test-automation-engineer | $0.57 | 1 | 19,638 (in 11k / out 9k) | 85.3% | 2m | 7 (0) |
| qa-engineer | $0.34 | 1 | 14,307 (in 11k / out 4k) | 77.1% | 1m | 4 (0) |
