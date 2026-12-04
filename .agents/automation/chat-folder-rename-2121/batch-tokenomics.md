# Batch tokenomics — chat-folder-rename-2121

Generated: 2026-12-04T02:04:04.535Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 96,357 | 1.3% | fresh prompt tokens, full price |
| real work: output | 30,631 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,403,291 | 19.5% | context stored for reuse (~1.25× input price) |
| cache read | 5,667,399 | 78.7% | context replayed from cache (~0.1× input price) |
| **total** | **7,197,678** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 79.1%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~66.3% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~22% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 96,357 | 30,631 | 1.4M | 5.7M | 7,197,678 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 7,197,678 tokens · $4.57 · 0.4h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $2.00 | 57,276 | 604k | 2.7M | 80.6% |
| qa-engineer | $1.60 | 47,356 | 492k | 1.8M | 77.8% |
| test-automation-lead | $0.97 | 22,356 | 308k | 1.1M | 77.6% |

## Orchestrator (lead thread) composition

Lead: $0.97 — overhead incl. stages is 46% of the batch · real work 22,356 · cache 1.1M read / 308k write · hit rate 77.6%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.32 | 9,459 | 111k | 212k | 63.9% |
| gate | $0.42 | 11,038 | 119k | 811k | 86.4% |
| report | $0.38 | 12,164 | 118k | 337k | 72.7% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2121 | $2.48 | 52,968 | 19,003 | 748k | 3.2M | 4,002,471 | 79.9% | 55.6% |
