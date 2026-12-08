# Batch tokenomics — elitea-4965-compare-files

Generated: 2026-12-08T15:33:03.880Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 59,931 | 0.5% | fresh prompt tokens, full price |
| real work: output | 58,677 | 0.5% | generated tokens — the most expensive kind |
| cache write | 976,864 | 8.4% | context stored for reuse (~1.25× input price) |
| cache read | 10,541,059 | 90.6% | context replayed from cache (~0.1× input price) |
| **total** | **11,636,531** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 91.0%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~79.8% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~40.1% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 59,931 | 58,677 | 977k | 10.5M | 11,636,531 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 11,636,531 tokens · $4.20 · 0.6h active · 8 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $1.90 | 59,044 | 394k | 5.4M | 92.8% |
| test-automation-engineer | $1.19 | 38,183 | 249k | 3.3M | 92.5% |
| test-automation-lead | $1.11 | 21,381 | 334k | 1.9M | 84.1% |

## Orchestrator (lead thread) composition

Lead: $1.11 — overhead incl. stages is 26% of the batch · real work 21,381 · cache 1.9M read / 334k write · hit rate 84.1%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-4965 | $3.09 | 44,260 | 52,967 | 643k | 8.7M | 9,428,041 | 92.7% | 81.0% |
