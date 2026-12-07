# Batch cost — chat-mention-click-3143

Generated: 2026-12-04T12:44:22.193Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-03 → 2026-12-05 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3 runs)
- Gate record (script-authored): green at 2026-12-04T12:44:19Z (1 run record(s))
- Findings reported: 8  ·  fix rounds: 0

## What it cost

- Total: $7.48  ·  1.0h active (cases 6m · lead 39m · stages 17m)  ·  16 dispatches
- Tokens: total 11,677,496  ·  **real work 190,414** (in 136,752 / out 53,662)  ·  cache 9.2M read / 2.3M write  ·  **cache hit rate 79.1%**  ·  see batch-tokenomics for the full breakdown
- Activity: 25 turns  ·  106 tool calls (4 err, 96% ok)
- Overhead (lead + triage + gate + report, shown once): $4.14 (55%)
  - by stage: lead $1.86 · triage $0.33 (0m) · gate $0.42 (3m) · report $0.38 (1m) · other $1.15 (13m)
- **Per delivered case (incl. overhead): $7.48**
- Avg direct per case (excl. overhead): $3.35
- Direct cost spread: avg $3.35 · median $3.35 · min $3.35 · max $3.35
- Loaded cost spread (direct + even overhead share): avg $7.49 · median $7.49 · min $7.49 · max $7.49
- Active-time spread: avg 6m · median 6m · min 6m · max 6m  ·  loaded: avg 62m · median 62m · min 62m · max 62m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2173 | automated | $3.35 | $7.49 | 100,762 (in 72k / out 28k) | 6m | 62m | 9 | 50 (2) | 0 | 8 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-engineer | $3.53 | 10 | 95,266 (in 70k / out 25k) | 78.9% | 20m | 48 (3) |
| qa-engineer | $2.10 | 6 | 65,351 (in 46k / out 19k) | 78.6% | 3m | 32 (1) |
| test-automation-lead | $1.86 | 0 | 29,797 (in 20k / out 9k) | 79.9% | 39m | 26 (0) |
