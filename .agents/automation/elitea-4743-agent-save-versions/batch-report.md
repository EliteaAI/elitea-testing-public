# Batch cost — elitea-4743-agent-save-versions

Generated: 2026-12-07T18:35:40.242Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-06 → 2026-12-08 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): undefined at ? (3 run record(s))
- ⚠️ **GATE DRIFT**: receipt says `green` but the recorded verdict is `undefined` — write the verdict back into report.json
- Findings reported: 7  ·  fix rounds: 0

## What it cost

- Total: $10.76  ·  1.5h active (cases 27m · lead 54m · stages 8m)  ·  22 dispatches
- Tokens: total 21,442,093  ·  **real work 284,150** (in 192,326 / out 91,824)  ·  cache 18.1M read / 3.1M write  ·  **cache hit rate 84.8%**  ·  see batch-tokenomics for the full breakdown
- Activity: 36 turns  ·  182 tool calls (10 err, 95% ok)
- Overhead (lead + triage + gate + report, shown once): $5.42 (50%)
  - by stage: lead $2.44 · triage $0.33 (0m) · gate $0.43 (2m) · report $0.40 (1m) · other $1.83 (5m)
- **Per delivered case (incl. overhead): $10.76**
- Avg direct per case (excl. overhead): $5.33
- Direct cost spread: avg $5.33 · median $5.33 · min $5.33 · max $5.33
- Loaded cost spread (direct + even overhead share): avg $10.75 · median $10.75 · min $10.75 · max $10.75
- Active-time spread: avg 27m · median 27m · min 27m · max 27m  ·  loaded: avg 89m · median 89m · min 89m · max 89m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-4743 | automated | $5.33 | $10.75 | 153,404 (in 105k / out 48k) | 27m | 89m | 13 | 91 (4) | 0 | 7 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $6.61 | 17 | 190,108 (in 131k / out 59k) | 85.7% | 28m | 118 (9) |
| test-automation-lead | $2.44 | 0 | 40,048 (in 25k / out 15k) | 83.4% | 54m | 38 (1) |
| qa-engineer | $1.71 | 5 | 53,994 (in 36k / out 18k) | 82.8% | 7m | 26 (0) |
