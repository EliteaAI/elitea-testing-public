# Batch tokenomics — chat-2102

Generated: 2026-12-04T00:11:24.047Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 105,268 | 1.5% | fresh prompt tokens, full price |
| real work: output | 31,932 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,413,918 | 19.6% | context stored for reuse (~1.25× input price) |
| cache read | 5,669,948 | 78.5% | context replayed from cache (~0.1× input price) |
| **total** | **7,221,066** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 78.9%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~66.1% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~21.8% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 105,268 | 31,932 | 1.4M | 5.7M | 7,221,066 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 7,221,066 tokens · $4.63 · 0.4h active · 13 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $1.96 | 57,518 | 614k | 2.1M | 76.0% |
| test-automation-engineer | $1.96 | 57,145 | 608k | 2.2M | 77.3% |
| test-automation-lead | $0.70 | 22,537 | 191k | 1.4M | 86.7% |

## Orchestrator (lead thread) composition

Lead: $0.70 — overhead incl. stages is 39% of the batch · real work 22,537 · cache 1.4M read / 191k write · hit rate 86.7%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.32 | 9,373 | 111k | 212k | 63.8% |
| gate | $0.40 | 10,605 | 119k | 694k | 84.5% |
| report | $0.38 | 12,861 | 118k | 220k | 63.5% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2102 | $2.83 | 61,806 | 20,018 | 874k | 3.2M | 4,140,084 | 77.3% | 57.3% |
