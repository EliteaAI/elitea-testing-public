# Batch tokenomics — chat-pin-folders-3135

Generated: 2026-12-04T11:04:36.086Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 40,793 | 0.9% | fresh prompt tokens, full price |
| real work: output | 22,538 | 0.5% | generated tokens — the most expensive kind |
| cache write | 584,098 | 13.2% | context stored for reuse (~1.25× input price) |
| cache read | 3,789,318 | 85.4% | context replayed from cache (~0.1× input price) |
| **total** | **4,436,747** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 85.8%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~74.0% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~30% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 40,793 | 22,538 | 584k | 3.8M | 4,436,747 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 4,436,747 tokens · $2.15 · 0.3h active · 6 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $0.96 | 29,224 | 264k | 1.5M | 83.9% |
| test-automation-lead | $0.73 | 20,822 | 192k | 1.6M | 88.6% |
| test-automation-engineer | $0.46 | 13,285 | 128k | 732k | 84.2% |

## Orchestrator (lead thread) composition

Lead: $0.73 — overhead incl. stages is 34% of the batch · real work 20,822 · cache 1.6M read / 192k write · hit rate 88.6%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2161 | $1.41 | 26,545 | 15,964 | 392k | 2.2M | 2,628,097 | 84.0% | 59.2% |
