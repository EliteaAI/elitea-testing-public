# Batch cost — adjust-agent-hub-explore

Generated: 2026-12-07T15:24:19.155Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5

_window 2026-12-06 → 2026-12-08 (scopes)_

## What happened

- Cases: 5  ·  **delivered: 5**  ·  automated 5
- Gate: sanctioned-red (3 runs)
- Findings reported: 0  ·  fix rounds: 0

## What it cost

- Total: $4.00  ·  0.8h active (cases 2m · lead 48m · stages 0m)  ·  2 dispatches
- Tokens: total 10,366,851  ·  **real work 82,843** (in 33,656 / out 49,187)  ·  cache 9.3M read / 1.0M write  ·  **cache hit rate 90.0%**  ·  see batch-tokenomics for the full breakdown
- Activity: 55 turns  ·  70 tool calls (2 err, 97% ok)  ·  skills: adjust-automated-test
- Overhead (lead + triage + gate + report, shown once): $3.09 (77%)
- **Per delivered case (incl. overhead): $0.80**
- Avg direct per case (excl. overhead): $0.91
- Direct cost spread: avg $0.91 · median $0.91 · min $0.91 · max $0.91
- Loaded cost spread (direct + even overhead share): avg $0.80 · median $0.62 · min $0.62 · max $1.53
- Active-time spread: avg 2m · median 2m · min 2m · max 2m  ·  loaded: avg 10m · median 10m · min 10m · max 12m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2356 | automated | $0.91 | $1.53 | 32,382 (in 21k / out 11k) | 2m | 12m | 2 | 13 (0) | 0 | 0 |
| ELITEA-2357 | automated | n/a | $0.62 | 0 (incl. cache) | 0m | 10m | 0 | 0 (0) | 0 | 0 |
| ELITEA-2358 | automated | n/a | $0.62 | 0 (incl. cache) | 0m | 10m | 0 | 0 (0) | 0 | 0 |
| ELITEA-2359 | automated | n/a | $0.62 | 0 (incl. cache) | 0m | 10m | 0 | 0 (0) | 0 | 0 |
| ELITEA-2360 | automated | n/a | $0.62 | 0 (incl. cache) | 0m | 10m | 0 | 0 (0) | 0 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-lead | $3.09 | 0 | 50,461 (in 12k / out 38k) | 91.1% | 48m | 57 (2) |
| test-automation-engineer | $0.48 | 1 | 16,863 (in 11k / out 6k) | 76.6% | 1m | 4 (0) |
| qa-engineer | $0.43 | 1 | 15,519 (in 11k / out 5k) | 88.7% | 1m | 9 (0) |

Unattributed (no dispatch named them in any captured session): ELITEA-2357, ELITEA-2358, ELITEA-2359, ELITEA-2360
