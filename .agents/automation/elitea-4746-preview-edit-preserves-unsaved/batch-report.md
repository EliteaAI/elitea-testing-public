# Batch cost — elitea-4746-preview-edit-preserves-unsaved

Generated: 2026-12-07T20:15:09.636Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-06 → 2026-12-08 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: undefined
- Gate record (script-authored): undefined at ? (3 run record(s))
- ⚠️ **GATE DRIFT**: receipt says `not-run` but the recorded verdict is `undefined` — write the verdict back into report.json
- Findings reported: 0  ·  fix rounds: 0

## What it cost

- Total: $2.40  ·  0.3h active (cases 5m · lead 11m · stages 0m)  ·  6 dispatches
- Tokens: total 4,939,959  ·  **real work 70,334** (in 40,893 / out 29,441)  ·  cache 4.2M read / 641k write  ·  **cache hit rate 86.1%**  ·  see batch-tokenomics for the full breakdown
- Activity: 12 turns  ·  40 tool calls (0 err, 100% ok)
- Overhead (lead + triage + gate + report, shown once): $0.65 (27%)
  - by stage: lead $0.65 · triage n/a (0m) · report n/a (0m)
- **Per delivered case (incl. overhead): $2.40**
- Avg direct per case (excl. overhead): $1.75
- Direct cost spread: avg $1.75 · median $1.75 · min $1.75 · max $1.75
- Loaded cost spread (direct + even overhead share): avg $2.40 · median $2.40 · min $2.40 · max $2.40
- Active-time spread: avg 5m · median 5m · min 5m · max 5m  ·  loaded: avg 16m · median 16m · min 16m · max 16m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-4746 | automated | $1.75 | $2.40 | 52,030 (in 27k / out 25k) | 5m | 16m | 4 | 28 (0) | 0 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $1.07 | 3 | 32,785 (in 18k / out 15k) | 84.5% | 3m | 17 (0) |
| test-automation-engineer | $0.68 | 3 | 19,245 (in 9k / out 10k) | 89.3% | 2m | 11 (0) |
| test-automation-lead | $0.65 | 0 | 18,304 (in 14k / out 4k) | 84.6% | 11m | 12 (0) |
