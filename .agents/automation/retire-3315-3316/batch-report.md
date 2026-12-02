# Batch cost — retire-3315-3316

Generated: 2026-12-02T16:49:40.459Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5

_window 2026-12-01 → 2026-12-03 (scopes)_

## What happened

- Cases: 2  ·  **delivered: 0**  ·  retired 2
- Gate: undefined
- Findings reported: 0  ·  fix rounds: 0

## What it cost

- Total: $1.37  ·  0.1h active (cases 2m · lead 3m · stages 0m)  ·  2 dispatches
- Tokens: total 3,470,881  ·  **real work 46,534** (in 32,394 / out 14,140)  ·  cache 3.1M read / 340k write  ·  **cache hit rate 89.2%**  ·  see batch-tokenomics for the full breakdown
- Activity: 10 turns  ·  28 tool calls (0 err, 100% ok)
- Overhead (lead + triage + gate + report, shown once): $0.45 (33%)
- Avg direct per case (excl. overhead): $0.92
- Direct cost spread: avg $0.92 · median $0.92 · min $0.92 · max $0.92
- Loaded cost spread (direct + even overhead share): avg $0.68 · median $0.68 · min $0.22 · max $1.14
- Active-time spread: avg 2m · median 2m · min 2m · max 2m  ·  loaded: avg 3m · median 3m · min 2m · max 4m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-3315 | retired | $0.92 | $1.14 | 30,763 (in 21k / out 9k) | 2m | 4m | 2 | 18 (0) | 0 | 0 |
| ELITEA-3316 | retired | n/a | $0.22 | 0 (incl. cache) | 0m | 2m | 0 | 0 (0) | 0 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $0.60 | 1 | 16,867 (in 11k / out 6k) | 92.4% | 1m | 14 (0) |
| test-automation-lead | $0.45 | 0 | 15,771 (in 11k / out 5k) | 88.5% | 3m | 10 (0) |
| qa-engineer | $0.32 | 1 | 13,896 (in 11k / out 3k) | 78.1% | 1m | 4 (0) |

Unattributed (no dispatch named them in any captured session): ELITEA-3316
