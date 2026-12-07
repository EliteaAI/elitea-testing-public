# Batch cost — chat-search-3136

Generated: 2026-12-04T03:57:36.528Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green
- Gate record (script-authored): green at 2026-12-04T03:57:00Z (1 run record(s))
- Findings reported: 0  ·  fix rounds: 0

## What it cost

- Total: $2.48  ·  0.3h active (cases 7m · lead 13m · stages 0m)  ·  6 dispatches
- Tokens: total 5,761,836  ·  **real work 70,391** (in 41,534 / out 28,857)  ·  cache 5.1M read / 633k write  ·  **cache hit rate 88.2%**  ·  see batch-tokenomics for the full breakdown
- Activity: 16 turns  ·  49 tool calls (0 err, 100% ok)  ·  skills: test-automation-workflow
- Overhead (lead + triage + gate + report, shown once): $0.81 (33%)
  - by stage: lead $0.81 · triage n/a (0m) · report n/a (0m)
- **Per delivered case (incl. overhead): $2.48**
- Avg direct per case (excl. overhead): $1.67
- Direct cost spread: avg $1.67 · median $1.67 · min $1.67 · max $1.67
- Loaded cost spread (direct + even overhead share): avg $2.48 · median $2.48 · min $2.48 · max $2.48
- Active-time spread: avg 7m · median 7m · min 7m · max 7m  ·  loaded: avg 20m · median 20m · min 20m · max 20m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2162 | automated | $1.67 | $2.48 | 49,531 (in 27k / out 23k) | 7m | 20m | 4 | 32 (0) | 0 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $1.08 | 3 | 32,842 (in 18k / out 15k) | 87.2% | 3m | 20 (0) |
| test-automation-lead | $0.81 | 0 | 20,860 (in 15k / out 6k) | 88.3% | 13m | 17 (0) |
| test-automation-engineer | $0.59 | 3 | 16,689 (in 9k / out 8k) | 89.8% | 4m | 12 (0) |
