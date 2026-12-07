# Batch tokenomics — elitea-4747-skill-save-as-version-discard

Generated: 2026-12-07T20:45:25.384Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 51,979 | 0.8% | fresh prompt tokens, full price |
| real work: output | 34,293 | 0.5% | generated tokens — the most expensive kind |
| cache write | 881,634 | 13.4% | context stored for reuse (~1.25× input price) |
| cache read | 5,597,544 | 85.3% | context replayed from cache (~0.1× input price) |
| **total** | **6,565,450** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 85.7%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~73.8% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~29.7% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 51,979 | 34,293 | 882k | 5.6M | 6,565,450 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 6,565,450 tokens · $3.21 · 0.5h active · 7 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $1.10 | 31,662 | 284k | 2.3M | 88.2% |
| qa-engineer | $1.08 | 33,808 | 273k | 2.0M | 87.3% |
| test-automation-lead | $1.03 | 20,802 | 324k | 1.3M | 79.6% |

## Orchestrator (lead thread) composition

Lead: $1.03 — overhead incl. stages is 32% of the batch · real work 20,802 · cache 1.3M read / 324k write · hit rate 79.6%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-4747 | $2.18 | 37,202 | 28,268 | 558k | 4.3M | 4,897,331 | 87.8% | 74.6% |
