# Batch tokenomics — fix-elitea-2366

Generated: 2026-12-28T09:30:15.639Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 117,347 | 0.9% | fresh prompt tokens, full price |
| real work: output | 52,889 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,807,869 | 14.4% | context stored for reuse (~1.25× input price) |
| cache read | 10,567,611 | 84.2% | context replayed from cache (~0.1× input price) |
| **total** | **12,545,716** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 84.6%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~72.5% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~28.6% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 117,347 | 52,889 | 1.8M | 10.6M | 12,545,716 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 12,545,716 tokens · $6.34 · 0.5h active · 14 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $2.70 | 78,158 | 725k | 5.4M | 87.5% |
| qa-engineer | $2.07 | 64,562 | 599k | 2.8M | 81.5% |
| test-automation-lead | $1.57 | 27,516 | 484k | 2.3M | 82.0% |

## Orchestrator (lead thread) composition

Lead: $1.57 — overhead incl. stages is 43% of the batch · real work 27,516 · cache 2.3M read / 484k write · hit rate 82.0%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.32 | 9,647 | 108k | 205k | 63.7% |
| gate | $0.48 | 12,411 | 119k | 1.3M | 90.8% |
| report | $0.39 | 13,313 | 116k | 329k | 72.6% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2366 | $3.59 | 72,479 | 34,870 | 981k | 6.5M | 7,571,935 | 86.0% | 60.4% |
