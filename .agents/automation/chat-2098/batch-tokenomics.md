# Batch tokenomics — chat-2098

Generated: 2026-12-03T19:39:00.611Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 52,772 | 0.4% | fresh prompt tokens, full price |
| real work: output | 69,635 | 0.5% | generated tokens — the most expensive kind |
| cache write | 1,190,294 | 8.6% | context stored for reuse (~1.25× input price) |
| cache read | 12,535,742 | 90.5% | context replayed from cache (~0.1× input price) |
| **total** | **13,848,443** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 91.0%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~79.7% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~39.9% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 52,772 | 69,635 | 1.2M | 12.5M | 13,848,443 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 13,848,443 tokens · $5.03 · 1.3h active · 6 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $1.92 | 61,972 | 318k | 6.6M | 95.1% |
| test-automation-lead | $1.78 | 21,904 | 598k | 1.8M | 74.5% |
| test-automation-engineer | $1.33 | 38,531 | 274k | 4.2M | 93.4% |

## Orchestrator (lead thread) composition

Lead: $1.78 — overhead incl. stages is 35% of the batch · real work 21,904 · cache 1.8M read / 598k write · hit rate 74.5%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2098 | $3.25 | 39,171 | 61,332 | 592k | 10.8M | 11,444,494 | 94.5% | 82.6% |
