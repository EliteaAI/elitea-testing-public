# Batch tokenomics — agent-preview-edit-unsaved

Generated: 2026-12-07T17:31:34.141Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 116,429 | 0.8% | fresh prompt tokens, full price |
| real work: output | 91,365 | 0.6% | generated tokens — the most expensive kind |
| cache write | 1,694,726 | 11.3% | context stored for reuse (~1.25× input price) |
| cache read | 13,105,342 | 87.3% | context replayed from cache (~0.1× input price) |
| **total** | **15,007,862** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 87.9%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~76.2% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~32.7% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 116,429 | 91,365 | 1.7M | 13.1M | 15,007,862 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 15,007,862 tokens · $6.74 · 0.9h active · 14 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $2.64 | 82,002 | 719k | 4.4M | 85.1% |
| qa-engineer | $2.60 | 93,606 | 616k | 4.8M | 87.9% |
| test-automation-lead | $1.50 | 32,186 | 361k | 3.9M | 91.1% |

## Orchestrator (lead thread) composition

Lead: $1.50 — overhead incl. stages is 39% of the batch · real work 32,186 · cache 3.9M read / 361k write · hit rate 91.1%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.31 | 9,333 | 112k | 101k | 45.7% |
| gate | $0.43 | 11,918 | 120k | 817k | 86.4% |
| report | $0.40 | 14,311 | 121k | 222k | 63.2% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-4742 | $4.10 | 70,611 | 69,435 | 982k | 8.1M | 9,186,640 | 88.5% | 61.2% |
