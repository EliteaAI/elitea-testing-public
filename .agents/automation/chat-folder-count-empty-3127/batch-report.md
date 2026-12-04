# Batch cost — chat-folder-count-empty-3127

Generated: 2026-12-04T05:28:50.032Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): undefined at ? (3 run record(s))
- ⚠️ **GATE DRIFT**: receipt says `green` but the recorded verdict is `undefined` — write the verdict back into report.json
- Findings reported: 1  ·  fix rounds: 0

## What it cost

- Total: $3.30  ·  0.5h active (cases 6m · lead 23m · stages 0m)  ·  12 dispatches
- Tokens: total 6,985,216  ·  **real work 101,386** (in 70,697 / out 30,689)  ·  cache 6.0M read / 900k write  ·  **cache hit rate 86.0%**  ·  see batch-tokenomics for the full breakdown
- Activity: 15 turns  ·  61 tool calls (1 err, 98% ok)
- Overhead (lead + triage + gate + report, shown once): $1.01 (31%)
  - by stage: lead $1.01 · triage n/a (0m) · report n/a (0m)
- **Per delivered case (incl. overhead): $3.30**
- Avg direct per case (excl. overhead): $2.29
- Direct cost spread: avg $2.29 · median $2.29 · min $2.29 · max $2.29
- Loaded cost spread (direct + even overhead share): avg $3.30 · median $3.30 · min $3.30 · max $3.30
- Active-time spread: avg 6m · median 6m · min 6m · max 6m  ·  loaded: avg 29m · median 29m · min 29m · max 29m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2148 | automated | $2.29 | $3.30 | 78,198 (in 53k / out 25k) | 6m | 29m | 8 | 45 (1) | 0 | 1 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $1.52 | 6 | 51,640 (in 36k / out 16k) | 84.8% | 2m | 27 (1) |
| test-automation-lead | $1.01 | 0 | 23,188 (in 18k / out 6k) | 80.8% | 23m | 16 (0) |
| test-automation-engineer | $0.77 | 6 | 26,558 (in 18k / out 9k) | 91.6% | 4m | 18 (0) |
