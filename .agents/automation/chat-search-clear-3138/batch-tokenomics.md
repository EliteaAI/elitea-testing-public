# Batch tokenomics — chat-search-clear-3138

Generated: 2026-12-04T10:50:34.138Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 95,906 | 1.3% | fresh prompt tokens, full price |
| real work: output | 30,042 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,285,236 | 16.9% | context stored for reuse (~1.25× input price) |
| cache read | 6,202,376 | 81.5% | context replayed from cache (~0.1× input price) |
| **total** | **7,613,560** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 81.8%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~69.4% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~25.1% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 95,906 | 30,042 | 1.3M | 6.2M | 7,613,560 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 7,613,560 tokens · $4.33 · 0.3h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $1.95 | 55,121 | 602k | 2.5M | 79.2% |
| qa-engineer | $1.71 | 49,739 | 492k | 2.6M | 83.2% |
| test-automation-lead | $0.67 | 21,088 | 191k | 1.1M | 84.5% |

## Orchestrator (lead thread) composition

Lead: $0.67 — overhead incl. stages is 40% of the batch · real work 21,088 · cache 1.1M read / 191k write · hit rate 84.5%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.31 | 9,376 | 111k | 101k | 45.8% |
| gate | $0.39 | 10,194 | 119k | 577k | 81.8% |
| report | $0.36 | 11,454 | 116k | 219k | 63.6% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2164 | $2.60 | 52,935 | 20,901 | 748k | 4.2M | 4,999,390 | 83.9% | 65.7% |
