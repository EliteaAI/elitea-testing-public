# Batch tokenomics — chat-2115

Generated: 2026-12-03T23:15:44.657Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 96,231 | 1.2% | fresh prompt tokens, full price |
| real work: output | 34,722 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,462,976 | 18.8% | context stored for reuse (~1.25× input price) |
| cache read | 6,180,960 | 79.5% | context replayed from cache (~0.1× input price) |
| **total** | **7,774,889** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 79.9%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~67.1% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~22.8% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 96,231 | 34,722 | 1.5M | 6.2M | 7,774,889 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 7,774,889 tokens · $4.82 · 0.4h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $2.02 | 57,729 | 614k | 2.6M | 79.8% |
| qa-engineer | $1.73 | 51,382 | 513k | 2.2M | 79.7% |
| test-automation-lead | $1.06 | 21,842 | 336k | 1.4M | 80.2% |

## Orchestrator (lead thread) composition

Lead: $1.06 — overhead incl. stages is 45% of the batch · real work 21,842 · cache 1.4M read / 336k write · hit rate 80.2%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.31 | 9,294 | 111k | 101k | 45.7% |
| gate | $0.40 | 10,486 | 119k | 694k | 84.5% |
| report | $0.37 | 12,240 | 117k | 219k | 63.5% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2115 | $2.67 | 52,908 | 24,183 | 780k | 3.7M | 4,598,652 | 81.8% | 59.1% |
