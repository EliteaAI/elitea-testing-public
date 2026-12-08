# Batch tokenomics — chat-pin-order-3134

Generated: 2026-12-04T09:43:21.593Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 96,076 | 1.3% | fresh prompt tokens, full price |
| real work: output | 31,138 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,416,055 | 19.7% | context stored for reuse (~1.25× input price) |
| cache read | 5,651,901 | 78.6% | context replayed from cache (~0.1× input price) |
| **total** | **7,195,170** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 78.9%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~66.1% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~21.8% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 96,076 | 31,138 | 1.4M | 5.7M | 7,195,170 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 7,195,170 tokens · $4.61 · 0.4h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $1.99 | 57,764 | 603k | 2.6M | 79.8% |
| qa-engineer | $1.63 | 48,647 | 488k | 2.1M | 79.8% |
| test-automation-lead | $0.99 | 20,803 | 325k | 1.0M | 74.9% |

## Orchestrator (lead thread) composition

Lead: $0.99 — overhead incl. stages is 46% of the batch · real work 20,803 · cache 1.0M read / 325k write · hit rate 74.9%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.33 | 9,514 | 112k | 213k | 63.7% |
| gate | $0.42 | 11,211 | 120k | 813k | 86.4% |
| report | $0.38 | 11,957 | 117k | 336k | 72.8% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2159 | $2.50 | 52,894 | 20,835 | 743k | 3.3M | 4,087,252 | 80.4% | 56.8% |
