# Batch tokenomics — chat-deletion-2114

Generated: 2026-12-04T01:04:50.250Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 106,259 | 1.0% | fresh prompt tokens, full price |
| real work: output | 38,505 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,393,704 | 13.2% | context stored for reuse (~1.25× input price) |
| cache read | 9,038,216 | 85.5% | context replayed from cache (~0.1× input price) |
| **total** | **10,576,684** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 85.8%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~73.9% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~30.7% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 106,259 | 38,505 | 1.4M | 9.0M | 10,576,684 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 10,576,684 tokens · $5.01 · 0.5h active · 13 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $2.08 | 63,808 | 547k | 4.2M | 87.8% |
| test-automation-engineer | $1.87 | 57,349 | 529k | 3.2M | 84.8% |
| test-automation-lead | $1.07 | 23,607 | 318k | 1.6M | 82.6% |

## Orchestrator (lead thread) composition

Lead: $1.07 — overhead incl. stages is 43% of the batch · real work 23,607 · cache 1.6M read / 318k write · hit rate 82.6%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.33 | 9,569 | 113k | 213k | 63.6% |
| gate | $0.39 | 10,136 | 118k | 576k | 81.9% |
| report | $0.39 | 13,540 | 120k | 221k | 63.3% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2114 | $2.84 | 61,831 | 26,081 | 725k | 6.4M | 7,243,146 | 89.1% | 68.5% |
