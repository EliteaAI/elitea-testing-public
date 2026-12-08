# Batch tokenomics — chat-2091

Generated: 2026-12-03T18:53:30.216Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 70,283 | 0.5% | fresh prompt tokens, full price |
| real work: output | 65,577 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,377,292 | 8.9% | context stored for reuse (~1.25× input price) |
| cache read | 13,975,999 | 90.2% | context replayed from cache (~0.1× input price) |
| **total** | **15,489,151** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 90.6%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~79.3% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~39.7% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 70,283 | 65,577 | 1.4M | 14.0M | 15,489,151 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 15,489,151 tokens · $5.64 · 1.4h active · 9 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $2.07 | 57,612 | 394k | 7.4M | 94.6% |
| qa-engineer | $1.87 | 54,570 | 419k | 4.9M | 91.7% |
| test-automation-lead | $1.69 | 23,678 | 564k | 1.7M | 74.4% |

## Orchestrator (lead thread) composition

Lead: $1.69 — overhead incl. stages is 30% of the batch · real work 23,678 · cache 1.7M read / 564k write · hit rate 74.4%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2091 | $3.94 | 54,933 | 57,249 | 813k | 12.3M | 13,214,186 | 93.4% | 85.3% |
