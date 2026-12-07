# Batch cost — adjust-agent-hub-explore-cases

Generated: 2026-12-07T16:53:49.208Z  ·  sessions: 1 (claude)  ·  sources: ccusage-metered  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>

_window 2026-12-06 → 2026-12-08 (scopes)_

## What happened

- Cases: 4  ·  **delivered: 4**  ·  automated 4
- Gate: sanctioned-red (3 runs)
- Gate record (script-authored): undefined at ? (3 run record(s))
- ⚠️ **GATE DRIFT**: receipt says `sanctioned-red` but the recorded verdict is `undefined` — write the verdict back into report.json
- ⚠️ **OUTCOME DRIFT** (3): ELITEA-2350 receipt=automated declared=blocked; ELITEA-2363 receipt=automated declared=blocked; ELITEA-2367 receipt=automated declared=blocked — reconcile report.json
- Findings reported: 0  ·  fix rounds: 1

## What it cost

- Total: $8.81  ·  2.1h active (cases 35m · lead 78m · stages 16m)  ·  11 dispatches
- Tokens: total 18,407,954  ·  **real work 207,904** (in 96,340 / out 111,564)  ·  cache 15.8M read / 2.4M write  ·  **cache hit rate 86.5%**  ·  see batch-tokenomics for the full breakdown
- Activity: 31 turns  ·  142 tool calls (3 err, 98% ok)
- Overhead (lead + triage + gate + report, shown once): $4.26 (48%)
  - by stage: lead $3.40 · triage n/a (0m) · report n/a (0m) · other $0.86 (16m)
- Rework (fix rounds — already inside per-case direct): $0.49  ·  1 dispatch(es)  ·  7m
- **Per delivered case (incl. overhead): $2.20**
- Avg direct per case (excl. overhead): $1.14
- Direct cost spread: avg $1.14 · median $1.09 · min $0.64 · max $1.74
- Loaded cost spread (direct + even overhead share): avg $2.21 · median $2.15 · min $1.71 · max $2.81
- Active-time spread: avg 9m · median 8m · min 6m · max 13m  ·  loaded: avg 33m · median 32m · min 30m · max 37m

## Per case (direct = measured; loaded = direct + even overhead share, an allocation)

| case | outcome | direct cost | loaded | real-work tok | active | loaded act. | dispatches | tools (err) | fix rounds | findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ELITEA-2350 | automated | $1.74 | $2.81 | 65,709 (in 28k / out 37k) | 10m | 34m | 3 | 37 (1) | 0 | 0 |
| ELITEA-2354 | automated | $0.64 | $1.71 | 19,039 (in 7k / out 12k) | 6m | 30m | 1 | 15 (1) | 0 | 0 |
| ELITEA-2363 | automated | $1.33 | $2.40 | 44,703 (in 23k / out 22k) | 13m | 37m | 2.5 | 29 (1) | 1 | 0 |
| ELITEA-2367 | automated | $0.84 | $1.91 | 25,346 (in 12k / out 13k) | 6m | 30m | 1.5 | 17 (1) | 0 | 0 |

_Cases analysed/built as one cluster share its measured dispatches — their rows are an even split, not per-case measurement (fractional `dispatches` marks them)._

## By role

| role | cost | dispatches | real-work tok | cache hit | active | tools (err) |
|---|---|---|---|---|---|---|
| test-automation-lead | $3.40 | 0 | 35,630 (in 16k / out 19k) | 72.4% | 78m | 33 (1) |
| test-automation-engineer | $2.87 | 6 | 79,601 (in 41k / out 39k) | 91.2% | 40m | 57 (0) |
| qa-engineer | $2.54 | 5 | 92,673 (in 39k / out 53k) | 90.2% | 9m | 52 (2) |
