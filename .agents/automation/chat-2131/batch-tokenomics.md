# Batch tokenomics — chat-2131

Generated: 2026-12-03T23:40:40.354Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 96,389 | 1.0% | fresh prompt tokens, full price |
| real work: output | 37,405 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,312,181 | 14.3% | context stored for reuse (~1.25× input price) |
| cache read | 7,759,351 | 84.3% | context replayed from cache (~0.1× input price) |
| **total** | **9,205,326** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 84.6%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~72.6% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~28.7% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 96,389 | 37,405 | 1.3M | 7.8M | 9,205,326 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 9,205,326 tokens · $4.62 · 0.4h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $2.10 | 58,711 | 614k | 3.2M | 83.1% |
| qa-engineer | $1.79 | 52,971 | 502k | 2.9M | 84.4% |
| test-automation-lead | $0.74 | 22,112 | 196k | 1.6M | 88.3% |

## Orchestrator (lead thread) composition

Lead: $0.74 — overhead incl. stages is 40% of the batch · real work 22,112 · cache 1.6M read / 196k write · hit rate 88.3%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.31 | 9,293 | 111k | 101k | 45.7% |
| gate | $0.45 | 11,358 | 123k | 949k | 87.8% |
| report | $0.36 | 11,818 | 117k | 220k | 63.6% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2131 | $2.77 | 52,945 | 26,268 | 765k | 4.9M | 5,727,468 | 85.7% | 62.2% |
