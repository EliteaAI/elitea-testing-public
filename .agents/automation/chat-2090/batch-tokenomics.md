# Batch tokenomics — chat-2090

Generated: 2026-12-03T20:34:00.243Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 41,309 | 0.7% | fresh prompt tokens, full price |
| real work: output | 23,589 | 0.4% | generated tokens — the most expensive kind |
| cache write | 628,307 | 11.0% | context stored for reuse (~1.25× input price) |
| cache read | 5,001,308 | 87.8% | context replayed from cache (~0.1× input price) |
| **total** | **5,694,513** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 88.2%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~76.6% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~34.6% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 41,309 | 23,589 | 628k | 5.0M | 5,694,513 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 5,694,513 tokens · $2.41 · 0.3h active · 6 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $1.05 | 29,968 | 278k | 2.0M | 87.3% |
| test-automation-lead | $0.87 | 21,252 | 214k | 2.2M | 90.7% |
| test-automation-engineer | $0.48 | 13,678 | 137k | 758k | 83.9% |

## Orchestrator (lead thread) composition

Lead: $0.87 — overhead incl. stages is 36% of the batch · real work 21,252 · cache 2.2M read / 214k write · hit rate 90.7%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2090 | $1.54 | 26,555 | 17,091 | 414k | 2.8M | 3,241,496 | 86.3% | 56.9% |
