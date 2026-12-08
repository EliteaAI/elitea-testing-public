# Batch tokenomics — elitea-4922-skill-zip-package

Generated: 2026-12-08T07:36:50.170Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 124,760 | 0.7% | fresh prompt tokens, full price |
| real work: output | 72,871 | 0.4% | generated tokens — the most expensive kind |
| cache write | 2,042,122 | 11.4% | context stored for reuse (~1.25× input price) |
| cache read | 15,721,662 | 87.5% | context replayed from cache (~0.1× input price) |
| **total** | **17,961,415** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 87.9%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~76.2% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~34.1% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 124,760 | 72,871 | 2.0M | 15.7M | 17,961,415 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 17,961,415 tokens · $7.66 · 0.9h active · 15 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $3.03 | 84,956 | 711k | 8.2M | 91.5% |
| qa-engineer | $2.78 | 87,713 | 697k | 5.9M | 88.6% |
| test-automation-lead | $1.85 | 24,962 | 634k | 1.7M | 71.8% |

## Orchestrator (lead thread) composition

Lead: $1.85 — overhead incl. stages is 39% of the batch · real work 24,962 · cache 1.7M read / 634k write · hit rate 71.8%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.31 | 9,256 | 112k | 101k | 45.7% |
| gate | $0.42 | 10,745 | 119k | 813k | 86.4% |
| report | $0.38 | 13,210 | 119k | 221k | 63.4% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-4922 | $4.70 | 79,489 | 59,969 | 1.1M | 12.9M | 14,121,758 | 91.9% | 78.6% |
