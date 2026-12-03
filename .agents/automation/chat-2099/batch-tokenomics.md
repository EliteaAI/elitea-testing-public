# Batch tokenomics — chat-2099

Generated: 2026-12-03T20:20:50.341Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 123,885 | 0.9% | fresh prompt tokens, full price |
| real work: output | 62,139 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,901,266 | 13.1% | context stored for reuse (~1.25× input price) |
| cache read | 12,464,732 | 85.7% | context replayed from cache (~0.1× input price) |
| **total** | **14,552,022** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 86.0%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~74.1% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~30.7% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 123,885 | 62,139 | 1.9M | 12.5M | 14,552,022 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 14,552,022 tokens · $6.90 · 0.9h active · 15 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $2.83 | 83,737 | 740k | 5.7M | 87.7% |
| test-automation-engineer | $2.68 | 78,493 | 721k | 5.1M | 86.8% |
| test-automation-lead | $1.39 | 23,794 | 440k | 1.7M | 78.9% |

## Orchestrator (lead thread) composition

Lead: $1.39 — overhead incl. stages is 37% of the batch · real work 23,794 · cache 1.7M read / 440k write · hit rate 78.9%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.33 | 9,690 | 112k | 212k | 63.7% |
| gate | $0.43 | 11,042 | 119k | 930k | 87.9% |
| report | $0.38 | 13,097 | 119k | 221k | 63.4% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2099 | $4.37 | 79,453 | 48,948 | 1.1M | 9.4M | 10,625,165 | 88.7% | 73.0% |
