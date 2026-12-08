# Batch cost — chat-2098

Generated: 2026-12-03T19:39:00.611Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-02 → 2026-12-04 (scopes)_

## What happened

- Cases: 1  ·  **delivered: 1**  ·  automated 1
- Gate: green (3/3 pass on trunk @69af61cc (lead), reruns.json {} each runs)
- Gate record (script-authored): green at ? (3 run record(s))
- Findings reported: 0  ·  fix rounds: 0

## What it cost

- Total: $5.03  ·  1.3h active (cases 34m · lead 43m · stages 0m)  ·  6 dispatches
- Tokens: total 13,848,443  ·  **real work 122,407** (in 52,772 / out 69,635)  ·  cache 12.5M read / 1.2M write  ·  **cache hit rate 91.0%**  ·  see batch-tokenomics for the full breakdown
- Activity: 19 turns  ·  104 tool calls (4 err, 96% ok)
- Overhead (lead + triage + gate + report, shown once): $1.78 (35%)
  - by stage: lead $1.78 · triage n/a (0m) · report n/a (0m)
- **Per delivered case (incl. overhead): $5.03**
- Avg direct per case (excl. overhead): $3.25
- Direct cost spread: avg $3.25 · median $3.25 · min $3.25 · max $3.25
- Loaded cost spread (direct + even overhead share): avg $5.03 · median $5.03 · min $5.03 · max $5.03
- Active-time spread: avg 34m · median 34m · min 34m · max 34m  ·  loaded: avg 77m · median 77m · min 77m · max 77m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2098 | automated | $3.25 | $5.03 | 100,503 (in 39k / out 61k) | 34m | 77m | 4 | 84 (2) | 0 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| qa-engineer | $1.92 | 3 | 61,972 (in 20k / out 42k) | 95.1% | 16m | 52 (2) |
| test-automation-lead | $1.78 | 0 | 21,904 (in 14k / out 8k) | 74.5% | 43m | 20 (2) |
| test-automation-engineer | $1.33 | 3 | 38,531 (in 19k / out 19k) | 93.4% | 18m | 32 (0) |
