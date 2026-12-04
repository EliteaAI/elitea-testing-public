# Batch tokenomics — chat-search-no-results-3137

Generated: 2026-12-04T12:02:31.881Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 96,889 | 1.1% | fresh prompt tokens, full price |
| real work: output | 36,820 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,381,750 | 15.3% | context stored for reuse (~1.25× input price) |
| cache read | 7,538,216 | 83.3% | context replayed from cache (~0.1× input price) |
| **total** | **9,053,675** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 83.6%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~71.4% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~27.3% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 96,889 | 36,820 | 1.4M | 7.5M | 9,053,675 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 9,053,675 tokens · $4.77 · 0.5h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $2.04 | 57,624 | 610k | 2.9M | 81.4% |
| qa-engineer | $1.76 | 53,644 | 463k | 3.6M | 87.7% |
| test-automation-lead | $0.97 | 22,441 | 309k | 1.1M | 77.5% |

## Orchestrator (lead thread) composition

Lead: $0.97 — overhead incl. stages is 43% of the batch · real work 22,441 · cache 1.1M read / 309k write · hit rate 77.5%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.31 | 9,212 | 111k | 101k | 45.8% |
| gate | $0.41 | 10,608 | 121k | 701k | 84.4% |
| report | $0.37 | 12,435 | 118k | 220k | 63.5% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2163 | $2.71 | 52,921 | 26,092 | 723k | 5.4M | 6,196,214 | 87.4% | 68.4% |
