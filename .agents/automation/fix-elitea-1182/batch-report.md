# Batch cost — fix-elitea-1182

Generated: 2026-12-28T14:25:46.473Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-27 → 2026-12-29 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): undefined at ? (3 run record(s))
- ⚠️ **GATE DRIFT**: receipt says `green` but the recorded verdict is `undefined` — write the verdict back into report.json
- Findings reported: 0  ·  fix rounds: 1

## What it cost

- Total: $4.27  ·  0.8h active (cases 19m · lead 26m · stages 0m)  ·  8 dispatches
- Tokens: total 9,669,383  ·  **real work 109,510** (in 63,142 / out 46,368)  ·  cache 8.4M read / 1.1M write  ·  **cache hit rate 87.6%**  ·  see batch-tokenomics for the full breakdown
- Activity: 16 turns  ·  85 tool calls (2 err, 98% ok)  ·  skills: test-automation-workflow
- Overhead (lead + triage + gate + report, shown once): $1.45 (34%)
  - by stage: lead $1.45 · triage n/a (0m) · report n/a (0m)
- Rework (fix rounds — already inside per-case direct): $0.39  ·  1 dispatch(es)  ·  3m
- **Per delivered case (incl. overhead): $4.27**
- Avg direct per case (excl. overhead): $2.83
- Direct cost spread: avg $2.83 · median $2.83 · min $2.83 · max $2.83
- Loaded cost spread (direct + even overhead share): avg $4.28 · median $4.28 · min $4.28 · max $4.28
- Active-time spread: avg 19m · median 19m · min 19m · max 19m  ·  loaded: avg 45m · median 45m · min 45m · max 45m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-1182 | automated | $2.83 | $4.28 | 87,238 (in 47k / out 40k) | 19m | 45m | 6 | 68 (2) | 1 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $1.86 | 4 | 57,437 (in 30k / out 28k) | 91.3% | 11m | 44 (1) |
| test-automation-lead | $1.45 | 0 | 22,272 (in 16k / out 6k) | 73.0% | 26m | 17 (0) |
| test-automation-engineer | $0.97 | 4 | 29,801 (in 18k / out 12k) | 90.5% | 8m | 24 (1) |
