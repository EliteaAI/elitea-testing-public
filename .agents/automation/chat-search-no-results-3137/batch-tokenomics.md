# Batch tokenomics — chat-search-no-results-3137

Generated: 2026-12-04T12:02:47.890Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 96,895 | 1.0% | fresh prompt tokens, full price |
| real work: output | 37,418 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,383,582 | 14.7% | context stored for reuse (~1.25× input price) |
| cache read | 7,904,277 | 83.9% | context replayed from cache (~0.1× input price) |
| **total** | **9,422,172** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 84.2%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~72.1% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~28.2% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 96,895 | 37,418 | 1.4M | 7.9M | 9,422,172 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 9,422,172 tokens · $4.83 · 0.5h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $2.04 | 57,624 | 610k | 2.9M | 81.4% |
| qa-engineer | $1.76 | 53,644 | 463k | 3.6M | 87.7% |
| test-automation-lead | $1.03 | 23,045 | 310k | 1.5M | 81.9% |

## Orchestrator (lead thread) composition

Lead: $1.03 — overhead incl. stages is 44% of the batch · real work 23,045 · cache 1.5M read / 310k write · hit rate 81.9%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.31 | 9,212 | 111k | 101k | 45.8% |
| gate | $0.41 | 10,608 | 121k | 701k | 84.4% |
| report | $0.37 | 12,435 | 118k | 220k | 63.5% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2163 | $2.71 | 52,921 | 26,092 | 723k | 5.4M | 6,196,214 | 87.4% | 65.8% |
