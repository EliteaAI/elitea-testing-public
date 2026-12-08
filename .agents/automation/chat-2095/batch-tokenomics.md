# Batch tokenomics — chat-2095

Generated: 2026-12-03T21:28:14.743Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 96,917 | 0.8% | fresh prompt tokens, full price |
| real work: output | 49,020 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,731,190 | 14.8% | context stored for reuse (~1.25× input price) |
| cache read | 9,852,517 | 84.0% | context replayed from cache (~0.1× input price) |
| **total** | **11,729,644** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 84.3%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~72.2% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~28.2% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 96,917 | 49,020 | 1.7M | 9.9M | 11,729,644 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 11,729,644 tokens · $6.00 · 0.8h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $2.67 | 65,117 | 769k | 4.5M | 84.6% |
| qa-engineer | $1.88 | 57,460 | 493k | 3.6M | 87.2% |
| test-automation-lead | $1.45 | 23,360 | 470k | 1.8M | 78.7% |

## Orchestrator (lead thread) composition

Lead: $1.45 — overhead incl. stages is 43% of the batch · real work 23,360 · cache 1.8M read / 470k write · hit rate 78.7%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.31 | 9,374 | 111k | 101k | 45.7% |
| gate | $0.42 | 11,146 | 120k | 816k | 86.4% |
| report | $0.38 | 13,151 | 119k | 221k | 63.4% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2095 | $3.44 | 52,939 | 35,967 | 912k | 6.9M | 7,919,907 | 87.8% | 67.5% |
