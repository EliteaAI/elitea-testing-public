# Batch cost — chat-folder-cancel-2134

Generated: 2026-12-04T01:46:47.822Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): undefined at ? (3 run record(s))
- ⚠️ **GATE DRIFT**: receipt says `green` but the recorded verdict is `undefined` — write the verdict back into report.json
- Findings reported: 0  ·  fix rounds: 0

## What it cost

- Total: $1.98  ·  0.4h active (cases 4m · lead 18m · stages 0m)  ·  5 dispatches
- Tokens: total 4,145,111  ·  **real work 62,957** (in 43,370 / out 19,587)  ·  cache 3.5M read / 539k write  ·  **cache hit rate 85.9%**  ·  see batch-tokenomics for the full breakdown
- Activity: 15 turns  ·  38 tool calls (1 err, 97% ok)
- Overhead (lead + triage + gate + report, shown once): $0.74 (37%)
  - by stage: lead $0.74 · triage n/a (0m) · report n/a (0m)
- **Per delivered case (incl. overhead): $1.98**
- Avg direct per case (excl. overhead): $1.25
- Direct cost spread: avg $1.25 · median $1.25 · min $1.25 · max $1.25
- Loaded cost spread (direct + even overhead share): avg $1.99 · median $1.99 · min $1.99 · max $1.99
- Active-time spread: avg 4m · median 4m · min 4m · max 4m  ·  loaded: avg 22m · median 22m · min 22m · max 22m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2134 | automated | $1.25 | $1.99 | 42,280 (in 30k / out 12k) | 4m | 22m | 3 | 22 (0) | 0 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $0.75 | 3 | 26,026 (in 20k / out 6k) | 81.9% | 1m | 14 (0) |
| test-automation-lead | $0.74 | 0 | 20,677 (in 13k / out 8k) | 87.9% | 18m | 16 (1) |
| test-automation-engineer | $0.50 | 2 | 16,254 (in 11k / out 6k) | 87.4% | 3m | 8 (0) |
