# Batch tokenomics — chat-2120

Generated: 2026-12-03T23:54:38.920Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 40,619 | 1.0% | fresh prompt tokens, full price |
| real work: output | 18,258 | 0.5% | generated tokens — the most expensive kind |
| cache write | 590,601 | 14.8% | context stored for reuse (~1.25× input price) |
| cache read | 3,341,321 | 83.7% | context replayed from cache (~0.1× input price) |
| **total** | **3,990,799** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 84.1%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~72.0% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~27.7% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 40,619 | 18,258 | 591k | 3.3M | 3,990,799 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 3,990,799 tokens · $2.07 · 0.3h active · 6 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $0.91 | 26,245 | 259k | 1.4M | 83.8% |
| test-automation-lead | $0.69 | 18,927 | 203k | 1.1M | 83.0% |
| test-automation-engineer | $0.48 | 13,705 | 129k | 857k | 86.2% |

## Orchestrator (lead thread) composition

Lead: $0.69 — overhead incl. stages is 33% of the batch · real work 18,927 · cache 1.1M read / 203k write · hit rate 83.0%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2120 | $1.38 | 26,530 | 13,420 | 388k | 2.3M | 2,712,031 | 84.7% | 68.0% |
