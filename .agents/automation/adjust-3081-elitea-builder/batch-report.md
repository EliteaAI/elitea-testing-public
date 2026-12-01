# Batch cost — adjust-3081-elitea-builder

Generated: 2026-12-01T15:52:37.561Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5

_window 2026-11-30 → 2026-12-02 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (3 run record(s))
- Findings reported: 0  ·  fix rounds: 0

## What it cost

- Total: $0.91  ·  0.1h active (cases 0m · lead 7m · stages 0m)  ·  1 dispatches
- Tokens: total 2,138,511  ·  **real work 31,247** (in 21,795 / out 9,452)  ·  cache 1.9M read / 207k write  ·  **cache hit rate 89.3%**  ·  see batch-tokenomics for the full breakdown
- Activity: 14 turns  ·  20 tool calls (1 err, 95% ok)  ·  skills: adjust-automated-test
- Overhead (lead + triage + gate + report, shown once): $0.53 (58%)
- **Per delivered case (incl. overhead): $0.91**
- Avg direct per case (excl. overhead): $0.38
- Direct cost spread: avg $0.38 · median $0.38 · min $0.38 · max $0.38
- Loaded cost spread (direct + even overhead share): avg $0.91 · median $0.91 · min $0.91 · max $0.91
- Active-time spread: avg 0m · median 0m · min 0m · max 0m  ·  loaded: avg 7m · median 7m · min 7m · max 7m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-3254 | automated | $0.38 | $0.91 | 13,334 (in 11k / out 3k) | 0m | 7m | 1 | 4 (0) | 0 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-lead | $0.53 | 0 | 17,913 (in 11k / out 7k) | 94.1% | 7m | 16 (1) |
| qa-engineer | $0.38 | 1 | 13,334 (in 11k / out 3k) | 71.9% | 0m | 4 (0) |
