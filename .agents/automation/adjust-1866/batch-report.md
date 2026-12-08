# Batch cost — adjust-1866

Generated: 2026-12-07T12:19:43.983Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5

_window 2026-12-06 → 2026-12-08 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Findings reported: 0  ·  fix rounds: 0

## What it cost

- Total: $2.74  ·  0.5h active (cases 14m · lead 17m · stages 0m)  ·  2 dispatches
- Tokens: total 10,246,119  ·  **real work 75,074** (in 34,532 / out 40,542)  ·  cache 9.7M read / 520k write  ·  **cache hit rate 94.6%**  ·  see batch-tokenomics for the full breakdown
- Activity: 17 turns  ·  77 tool calls (3 err, 96% ok)  ·  skills: adjust-automated-test
- Overhead (lead + triage + gate + report, shown once): $0.90 (33%)
- **Per delivered case (incl. overhead): $2.74**
- Avg direct per case (excl. overhead): $1.84
- Direct cost spread: avg $1.84 · median $1.84 · min $1.84 · max $1.84
- Loaded cost spread (direct + even overhead share): avg $2.74 · median $2.74 · min $2.74 · max $2.74
- Active-time spread: avg 14m · median 14m · min 14m · max 14m  ·  loaded: avg 31m · median 31m · min 31m · max 31m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-1866 | automated | $1.84 | $2.74 | 54,482 (in 22k / out 33k) | 14m | 31m | 2 | 59 (1) | 0 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $1.44 | 1 | 37,713 (in 11k / out 27k) | 97.5% | 13m | 50 (1) |
| test-automation-lead | $0.90 | 0 | 20,592 (in 13k / out 8k) | 86.9% | 17m | 18 (2) |
| qa-engineer | $0.40 | 1 | 16,769 (in 11k / out 6k) | 87.4% | 1m | 9 (0) |
