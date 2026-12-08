# Batch tokenomics — elitea-5209-builder-module

Generated: 2026-12-08T11:37:01.143Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 125,925 | 0.9% | fresh prompt tokens, full price |
| real work: output | 75,916 | 0.5% | generated tokens — the most expensive kind |
| cache write | 1,914,667 | 13.1% | context stored for reuse (~1.25× input price) |
| cache read | 12,528,490 | 85.5% | context replayed from cache (~0.1× input price) |
| **total** | **14,644,998** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 86.0%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~74.1% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~30.2% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 125,925 | 75,916 | 1.9M | 12.5M | 14,644,998 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 14,644,998 tokens · $7.05 · 0.8h active · 15 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $2.87 | 91,321 | 729k | 5.6M | 87.7% |
| test-automation-engineer | $2.87 | 84,911 | 748k | 5.7M | 87.6% |
| test-automation-lead | $1.32 | 25,609 | 438k | 1.3M | 73.8% |

## Orchestrator (lead thread) composition

Lead: $1.32 — overhead incl. stages is 35% of the batch · real work 25,609 · cache 1.3M read / 438k write · hit rate 73.8%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.31 | 9,293 | 112k | 101k | 45.7% |
| gate | $0.44 | 11,635 | 120k | 932k | 87.9% |
| report | $0.39 | 13,662 | 121k | 224k | 63.3% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-5209 | $4.59 | 79,472 | 62,170 | 1.1M | 10.0M | 11,247,007 | 89.2% | 76.8% |
