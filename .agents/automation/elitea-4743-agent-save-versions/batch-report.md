# Batch cost — elitea-4743-agent-save-versions

Generated: 2026-12-07T18:35:58.561Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-06 → 2026-12-08 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at 2026-12-07 (3 run record(s))
- Findings reported: 7  ·  fix rounds: 0

## What it cost

- Total: $10.83  ·  1.5h active (cases 27m · lead 54m · stages 8m)  ·  22 dispatches
- Tokens: total 22,062,564  ·  **real work 285,205** (in 192,391 / out 92,814)  ·  cache 18.7M read / 3.1M write  ·  **cache hit rate 85.2%**  ·  see batch-tokenomics for the full breakdown
- Activity: 40 turns  ·  186 tool calls (10 err, 95% ok)
- Overhead (lead + triage + gate + report, shown once): $5.50 (51%)
  - by stage: lead $2.52 · triage $0.33 (0m) · gate $0.43 (2m) · report $0.40 (1m) · other $1.83 (5m)
- **Per delivered case (incl. overhead): $10.83**
- Avg direct per case (excl. overhead): $5.33
- Direct cost spread: avg $5.33 · median $5.33 · min $5.33 · max $5.33
- Loaded cost spread (direct + even overhead share): avg $10.83 · median $10.83 · min $10.83 · max $10.83
- Active-time spread: avg 27m · median 27m · min 27m · max 27m  ·  loaded: avg 89m · median 89m · min 89m · max 89m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-4743 | automated | $5.33 | $10.83 | 153,404 (in 105k / out 48k) | 27m | 89m | 13 | 91 (4) | 0 | 7 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $6.61 | 17 | 190,108 (in 131k / out 59k) | 85.7% | 28m | 118 (9) |
| test-automation-lead | $2.52 | 0 | 41,103 (in 26k / out 16k) | 85.3% | 54m | 42 (1) |
| qa-engineer | $1.71 | 5 | 53,994 (in 36k / out 18k) | 82.8% | 7m | 26 (0) |
