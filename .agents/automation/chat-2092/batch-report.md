# Batch cost — chat-2092

Generated: 2026-12-03T21:01:05.413Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-02 → 2026-12-04 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (3 run record(s))
- Findings reported: 9  ·  fix rounds: 0

## What it cost

- Total: $5.33  ·  0.7h active (cases 16m · lead 25m · stages 3m)  ·  12 dispatches
- Tokens: total 11,435,145  ·  **real work 149,787** (in 97,279 / out 52,508)  ·  cache 9.8M read / 1.5M write  ·  **cache hit rate 86.4%**  ·  see batch-tokenomics for the full breakdown
- Activity: 16 turns  ·  97 tool calls (4 err, 96% ok)
- Overhead (lead + triage + gate + report, shown once): $2.13 (40%)
  - by stage: lead $1.01 · triage $0.31 (0m) · gate $0.42 (2m) · report $0.38 (1m)
- **Per delivered case (incl. overhead): $5.33**
- Avg direct per case (excl. overhead): $3.21
- Direct cost spread: avg $3.21 · median $3.21 · min $3.21 · max $3.21
- Loaded cost spread (direct + even overhead share): avg $5.34 · median $5.34 · min $5.34 · max $5.34
- Active-time spread: avg 16m · median 16m · min 16m · max 16m  ·  loaded: avg 44m · median 44m · min 44m · max 44m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2092 | automated | $3.21 | $5.34 | 92,745 (in 53k / out 40k) | 16m | 44m | 7 | 66 (2) | 0 | 9 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $2.18 | 5 | 64,372 (in 36k / out 29k) | 90.3% | 13m | 48 (1) |
| test-automation-engineer | $2.14 | 7 | 62,138 (in 44k / out 18k) | 82.6% | 6m | 32 (2) |
| test-automation-lead | $1.01 | 0 | 23,277 (in 18k / out 5k) | 81.8% | 25m | 17 (1) |
