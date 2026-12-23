# Batch tokenomics — adjust-elitea-2092

Generated: 2026-12-23T16:44:13.817Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 62,748 | 1.0% | fresh prompt tokens, full price |
| real work: output | 30,681 | 0.5% | generated tokens — the most expensive kind |
| cache write | 810,718 | 13.2% | context stored for reuse (~1.25× input price) |
| cache read | 5,254,379 | 85.3% | context replayed from cache (~0.1× input price) |
| **total** | **6,158,526** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 85.7%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~73.9% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~29.9% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 62,748 | 30,681 | 811k | 5.3M | 6,158,526 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 6,158,526 tokens · $2.98 · 0.4h active · 7 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $1.24 | 42,355 | 349k | 1.7M | 82.1% |
| test-automation-engineer | $0.88 | 27,532 | 250k | 1.3M | 82.8% |
| test-automation-lead | $0.87 | 23,542 | 211k | 2.2M | 90.8% |

## Orchestrator (lead thread) composition

Lead: $0.87 — overhead incl. stages is 29% of the batch · real work 23,542 · cache 2.2M read / 211k write · hit rate 90.8%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| report | n/a | 0 | 0 | 0 | n/a |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2092 | $2.12 | 47,970 | 21,917 | 599k | 3.0M | 3,702,395 | 82.4% | 60.1% |
