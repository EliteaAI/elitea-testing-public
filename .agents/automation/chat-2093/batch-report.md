# Batch cost — chat-2093

Generated: 2026-12-03T22:27:55.955Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-02 → 2026-12-04 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at ? (3 run record(s))
- Findings reported: 7  ·  fix rounds: 0

## What it cost

- Total: $4.97  ·  0.6h active (cases 11m · lead 23m · stages 2m)  ·  12 dispatches
- Tokens: total 9,132,316  ·  **real work 139,605** (in 97,228 / out 42,377)  ·  cache 7.6M read / 1.4M write  ·  **cache hit rate 83.1%**  ·  see batch-tokenomics for the full breakdown
- Activity: 14 turns  ·  80 tool calls (2 err, 98% ok)
- Overhead (lead + triage + gate + report, shown once): $2.12 (43%)
  - by stage: lead $0.99 · triage $0.33 (0m) · gate $0.43 (2m) · report $0.37 (0m)
- **Per delivered case (incl. overhead): $4.97**
- Avg direct per case (excl. overhead): $2.85
- Direct cost spread: avg $2.85 · median $2.85 · min $2.85 · max $2.85
- Loaded cost spread (direct + even overhead share): avg $4.97 · median $4.97 · min $4.97 · max $4.97
- Active-time spread: avg 11m · median 11m · min 11m · max 11m  ·  loaded: avg 36m · median 36m · min 36m · max 36m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2093 | automated | $2.85 | $4.97 | 83,743 (in 53k / out 31k) | 11m | 36m | 7 | 49 (1) | 0 | 7 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $2.06 | 7 | 59,228 (in 44k / out 15k) | 81.9% | 5m | 31 (1) |
| qa-engineer | $1.91 | 5 | 57,319 (in 36k / out 22k) | 85.8% | 8m | 34 (1) |
| test-automation-lead | $0.99 | 0 | 23,058 (in 18k / out 5k) | 79.3% | 23m | 15 (0) |
