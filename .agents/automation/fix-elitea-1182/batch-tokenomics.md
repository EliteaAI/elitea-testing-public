# Batch tokenomics — fix-elitea-1182

Generated: 2026-12-28T14:25:46.473Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 63,142 | 0.7% | fresh prompt tokens, full price |
| real work: output | 46,368 | 0.5% | generated tokens — the most expensive kind |
| cache write | 1,128,876 | 11.7% | context stored for reuse (~1.25× input price) |
| cache read | 8,430,997 | 87.2% | context replayed from cache (~0.1× input price) |
| **total** | **9,669,383** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 87.6%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~75.9% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~33.1% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 63,142 | 46,368 | 1.1M | 8.4M | 9,669,383 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 9,669,383 tokens · $4.27 · 0.8h active · 8 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $1.86 | 57,437 | 419k | 4.7M | 91.3% |
| test-automation-lead | $1.45 | 22,272 | 480k | 1.3M | 73.0% |
| test-automation-engineer | $0.97 | 29,801 | 230k | 2.4M | 90.5% |

## Orchestrator (lead thread) composition

Lead: $1.45 — overhead incl. stages is 34% of the batch · real work 22,272 · cache 1.3M read / 480k write · hit rate 73.0%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-1182 | $2.83 | 47,073 | 40,165 | 648k | 7.1M | 7,823,804 | 91.1% | 80.9% |
