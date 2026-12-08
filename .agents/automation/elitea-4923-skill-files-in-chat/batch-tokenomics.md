# Batch tokenomics — elitea-4923-skill-files-in-chat

Generated: 2026-12-08T09:36:53.935Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 132,960 | 0.5% | fresh prompt tokens, full price |
| real work: output | 115,554 | 0.5% | generated tokens — the most expensive kind |
| cache write | 2,653,017 | 10.8% | context stored for reuse (~1.25× input price) |
| cache read | 21,583,781 | 88.1% | context replayed from cache (~0.1× input price) |
| **total** | **24,485,312** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 88.6%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~77.0% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~34.9% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 132,960 | 115,554 | 2.7M | 21.6M | 24,485,312 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 24,485,312 tokens · $10.21 · 3.3h active · 18 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $3.63 | 93,905 | 805k | 10.4M | 92.5% |
| qa-engineer | $3.59 | 119,446 | 827k | 8.4M | 90.4% |
| test-automation-lead | $3.00 | 35,163 | 1.0M | 2.7M | 72.4% |

## Orchestrator (lead thread) composition

Lead: $3.00 — overhead incl. stages is 36% of the batch · real work 35,163 · cache 2.7M read / 1.0M write · hit rate 72.4%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |
| other | $0.63 | 18,091 | 130k | 2.1M | 93.7% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-4923 | $6.58 | 99,972 | 95,288 | 1.5M | 16.8M | 18,452,868 | 91.3% | 75.4% |
