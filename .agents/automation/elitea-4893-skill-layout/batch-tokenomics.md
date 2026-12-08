# Batch tokenomics — elitea-4893-skill-layout

Generated: 2026-12-08T14:12:21.467Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 52,848 | 0.5% | fresh prompt tokens, full price |
| real work: output | 47,222 | 0.5% | generated tokens — the most expensive kind |
| cache write | 885,309 | 8.7% | context stored for reuse (~1.25× input price) |
| cache read | 9,222,539 | 90.3% | context replayed from cache (~0.1× input price) |
| **total** | **10,207,918** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 90.8%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~79.5% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~39.8% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 52,848 | 47,222 | 885k | 9.2M | 10,207,918 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 10,207,918 tokens · $3.71 · 0.6h active · 6 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $1.40 | 43,279 | 311k | 3.4M | 91.2% |
| test-automation-engineer | $1.32 | 36,311 | 268k | 4.4M | 93.9% |
| test-automation-lead | $1.00 | 20,480 | 306k | 1.4M | 81.4% |

## Orchestrator (lead thread) composition

Lead: $1.00 — overhead incl. stages is 27% of the batch · real work 20,480 · cache 1.4M read / 306k write · hit rate 81.4%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-4893 | $2.71 | 39,139 | 40,451 | 579k | 7.8M | 8,481,901 | 92.7% | 83.1% |
