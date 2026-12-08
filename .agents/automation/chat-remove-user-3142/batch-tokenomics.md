# Batch tokenomics — chat-remove-user-3142

Generated: 2026-12-04T13:24:05.376Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 59,751 | 0.6% | fresh prompt tokens, full price |
| real work: output | 41,428 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,052,977 | 10.8% | context stored for reuse (~1.25× input price) |
| cache read | 8,580,998 | 88.1% | context replayed from cache (~0.1× input price) |
| **total** | **9,735,154** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 88.5%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~77.0% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~35.2% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 59,751 | 41,428 | 1.1M | 8.6M | 9,735,154 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 9,735,154 tokens · $4.02 · 0.8h active · 8 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $1.59 | 49,141 | 374k | 3.8M | 90.5% |
| test-automation-lead | $1.39 | 22,362 | 448k | 1.7M | 78.8% |
| test-automation-engineer | $1.04 | 29,676 | 231k | 3.1M | 92.5% |

## Orchestrator (lead thread) composition

Lead: $1.39 — overhead incl. stages is 35% of the batch · real work 22,362 · cache 1.7M read / 448k write · hit rate 78.8%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2170 | $2.63 | 44,191 | 34,626 | 605k | 6.9M | 7,544,535 | 91.4% | 77.5% |
