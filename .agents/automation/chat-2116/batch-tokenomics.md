# Batch tokenomics — chat-2116

Generated: 2026-12-03T22:02:47.745Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 41,123 | 0.8% | fresh prompt tokens, full price |
| real work: output | 24,254 | 0.5% | generated tokens — the most expensive kind |
| cache write | 609,359 | 11.6% | context stored for reuse (~1.25× input price) |
| cache read | 4,588,850 | 87.2% | context replayed from cache (~0.1× input price) |
| **total** | **5,263,586** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 87.6%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~75.9% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~33.2% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 41,123 | 24,254 | 609k | 4.6M | 5,263,586 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 5,263,586 tokens · $2.31 · 0.3h active · 6 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $1.03 | 29,845 | 266k | 2.1M | 88.0% |
| test-automation-lead | $0.71 | 19,334 | 204k | 1.2M | 84.7% |
| test-automation-engineer | $0.57 | 16,198 | 139k | 1.3M | 89.8% |

## Orchestrator (lead thread) composition

Lead: $0.71 — overhead incl. stages is 31% of the batch · real work 19,334 · cache 1.2M read / 204k write · hit rate 84.7%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2116 | $1.60 | 26,558 | 19,485 | 405k | 3.4M | 3,829,885 | 88.7% | 72.8% |
