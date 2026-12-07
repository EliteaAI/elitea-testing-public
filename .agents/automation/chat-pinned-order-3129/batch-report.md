# Batch cost — chat-pinned-order-3129

Generated: 2026-12-04T09:01:27.964Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): undefined at ? (3 run record(s))
- ⚠️ **GATE DRIFT**: receipt says `green` but the recorded verdict is `undefined` — write the verdict back into report.json
- Findings reported: 7  ·  fix rounds: 0

## What it cost

- Total: $4.66  ·  0.5h active (cases 8m · lead 16m · stages 4m)  ·  12 dispatches
- Tokens: total 7,498,935  ·  **real work 128,402** (in 96,204 / out 32,198)  ·  cache 5.9M read / 1.4M write  ·  **cache hit rate 79.7%**  ·  see batch-tokenomics for the full breakdown
- Activity: 18 turns  ·  66 tool calls (0 err, 100% ok)
- Overhead (lead + triage + gate + report, shown once): $2.13 (46%)
  - by stage: lead $1.05 · triage $0.31 (0m) · gate $0.39 (3m) · report $0.38 (1m)
- **Per delivered case (incl. overhead): $4.66**
- Avg direct per case (excl. overhead): $2.53
- Direct cost spread: avg $2.53 · median $2.53 · min $2.53 · max $2.53
- Loaded cost spread (direct + even overhead share): avg $4.66 · median $4.66 · min $4.66 · max $4.66
- Active-time spread: avg 8m · median 8m · min 8m · max 8m  ·  loaded: avg 28m · median 28m · min 28m · max 28m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2151 | automated | $2.53 | $4.66 | 73,640 (in 53k / out 21k) | 8m | 28m | 7 | 36 (0) | 0 | 7 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $1.96 | 7 | 56,506 (in 44k / out 13k) | 78.3% | 8m | 25 (0) |
| qa-engineer | $1.65 | 5 | 49,259 (in 36k / out 14k) | 78.0% | 4m | 23 (0) |
| test-automation-lead | $1.05 | 0 | 22,637 (in 17k / out 6k) | 83.8% | 16m | 18 (0) |
