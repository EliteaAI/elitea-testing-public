# Batch tokenomics — chat-folder-count-empty-3127

Generated: 2026-12-04T05:29:04.762Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 70,760 | 1.0% | fresh prompt tokens, full price |
| real work: output | 31,215 | 0.4% | generated tokens — the most expensive kind |
| cache write | 902,778 | 12.3% | context stored for reuse (~1.25× input price) |
| cache read | 6,356,793 | 86.4% | context replayed from cache (~0.1× input price) |
| **total** | **7,361,546** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 86.7%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~75.0% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~31.9% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 70,760 | 31,215 | 903k | 6.4M | 7,361,546 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 7,361,546 tokens · $3.36 · 0.5h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $1.52 | 51,640 | 414k | 2.5M | 84.8% |
| test-automation-lead | $1.08 | 23,777 | 315k | 1.8M | 84.1% |
| test-automation-engineer | $0.77 | 26,558 | 173k | 2.1M | 91.6% |

## Orchestrator (lead thread) composition

Lead: $1.08 — overhead incl. stages is 32% of the batch · real work 23,777 · cache 1.8M read / 315k write · hit rate 84.1%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2148 | $2.29 | 53,069 | 25,129 | 588k | 4.6M | 5,261,724 | 87.8% | 71.5% |
