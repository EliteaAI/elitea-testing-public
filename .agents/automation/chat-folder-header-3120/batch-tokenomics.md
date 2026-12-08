# Batch tokenomics — chat-folder-header-3120

Generated: 2026-12-04T03:17:28.893Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 96,744 | 1.0% | fresh prompt tokens, full price |
| real work: output | 38,921 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,366,811 | 14.4% | context stored for reuse (~1.25× input price) |
| cache read | 7,987,689 | 84.2% | context replayed from cache (~0.1× input price) |
| **total** | **9,490,165** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 84.5%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~72.4% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~28.5% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 96,744 | 38,921 | 1.4M | 8.0M | 9,490,165 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 9,490,165 tokens · $4.80 · 0.4h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $2.12 | 59,175 | 633k | 2.9M | 81.3% |
| qa-engineer | $1.87 | 54,598 | 502k | 3.5M | 86.8% |
| test-automation-lead | $0.81 | 21,892 | 232k | 1.5M | 85.9% |

## Orchestrator (lead thread) composition

Lead: $0.81 — overhead incl. stages is 40% of the batch · real work 21,892 · cache 1.5M read / 232k write · hit rate 85.9%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.32 | 9,498 | 111k | 212k | 63.9% |
| gate | $0.40 | 10,546 | 120k | 696k | 84.4% |
| report | $0.37 | 12,033 | 118k | 220k | 63.5% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2132 | $2.89 | 52,955 | 28,741 | 786k | 5.3M | 6,212,047 | 86.4% | 65.5% |
