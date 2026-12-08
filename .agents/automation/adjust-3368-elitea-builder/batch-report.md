# Batch cost — adjust-3368-elitea-builder

Generated: 2026-12-01T15:42:58.757Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5

_window 2026-11-30 → 2026-12-02 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): undefined at ? (3 run record(s))
- ⚠️ **GATE DRIFT**: receipt says `green` but the recorded verdict is `undefined` — write the verdict back into report.json
- Findings reported: 0  ·  fix rounds: 0

## What it cost

- Total: $1.49  ·  0.2h active (cases 3m · lead 8m · stages 0m)  ·  2 dispatches
- Tokens: total 3,502,626  ·  **real work 47,911** (in 32,436 / out 15,475)  ·  cache 3.1M read / 357k write  ·  **cache hit rate 88.8%**  ·  see batch-tokenomics for the full breakdown
- Activity: 11 turns  ·  28 tool calls (0 err, 100% ok)  ·  skills: adjust-automated-test
- Overhead (lead + triage + gate + report, shown once): $0.56 (37%)
- **Per delivered case (incl. overhead): $1.49**
- Avg direct per case (excl. overhead): $0.93
- Direct cost spread: avg $0.93 · median $0.93 · min $0.93 · max $0.93
- Loaded cost spread (direct + even overhead share): avg $1.49 · median $1.49 · min $1.49 · max $1.49
- Active-time spread: avg 3m · median 3m · min 3m · max 3m  ·  loaded: avg 11m · median 11m · min 11m · max 11m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-3368 | automated | $0.93 | $1.49 | 30,757 (in 21k / out 9k) | 3m | 11m | 2 | 15 (0) | 0 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $0.62 | 1 | 16,972 (in 11k / out 6k) | 89.4% | 3m | 11 (0) |
| test-automation-lead | $0.56 | 0 | 17,154 (in 11k / out 6k) | 91.5% | 8m | 13 (0) |
| qa-engineer | $0.31 | 1 | 13,785 (in 11k / out 3k) | 78.6% | 0m | 4 (0) |
