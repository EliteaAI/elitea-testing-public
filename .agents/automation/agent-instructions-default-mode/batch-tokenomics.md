# Batch tokenomics — agent-instructions-default-mode

Generated: 2026-12-07T15:33:59.239Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 158,182 | 0.9% | fresh prompt tokens, full price |
| real work: output | 85,781 | 0.5% | generated tokens — the most expensive kind |
| cache write | 2,581,241 | 14.5% | context stored for reuse (~1.25× input price) |
| cache read | 14,982,112 | 84.1% | context replayed from cache (~0.1× input price) |
| **total** | **17,807,316** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 84.5%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~72.4% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~28.2% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 158,182 | 85,781 | 2.6M | 15.0M | 17,807,316 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 17,807,316 tokens · $9.13 · 1.5h active · 18 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $3.96 | 119,083 | 1.1M | 5.9M | 82.9% |
| qa-engineer | $2.66 | 85,626 | 730k | 4.1M | 84.0% |
| test-automation-lead | $2.51 | 39,254 | 713k | 4.9M | 87.1% |

## Orchestrator (lead thread) composition

Lead: $2.51 — overhead incl. stages is 40% of the batch · real work 39,254 · cache 4.9M read / 713k write · hit rate 87.1%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.31 | 9,223 | 111k | 101k | 45.8% |
| gate | $0.43 | 11,709 | 119k | 814k | 86.4% |
| report | $0.40 | 14,649 | 121k | 223k | 63.2% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-4741 | $5.48 | 111,373 | 57,755 | 1.5M | 8.9M | 10,592,388 | 84.5% | 59.5% |
