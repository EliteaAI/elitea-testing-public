# Batch tokenomics — elitea-5210-builder-create-all

Generated: 2026-12-08T12:43:09.597Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 42,403 | 0.4% | fresh prompt tokens, full price |
| real work: output | 59,576 | 0.5% | generated tokens — the most expensive kind |
| cache write | 1,461,603 | 12.4% | context stored for reuse (~1.25× input price) |
| cache read | 10,192,773 | 86.7% | context replayed from cache (~0.1× input price) |
| **total** | **11,756,355** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 87.1%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~75.3% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~32% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 42,403 | 59,576 | 1.5M | 10.2M | 11,756,355 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 11,756,355 tokens · $5.39 · 1.7h active · 5 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-lead | $2.47 | 22,643 | 840k | 2.2M | 72.3% |
| qa-engineer | $1.48 | 49,609 | 299k | 3.9M | 92.5% |
| test-automation-engineer | $1.44 | 29,727 | 323k | 4.0M | 92.4% |

## Orchestrator (lead thread) composition

Lead: $2.47 — overhead incl. stages is 46% of the batch · real work 22,643 · cache 2.2M read / 840k write · hit rate 72.3%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-5210 | $2.92 | 28,507 | 50,829 | 622k | 8.0M | 8,666,387 | 92.4% | 73.7% |
