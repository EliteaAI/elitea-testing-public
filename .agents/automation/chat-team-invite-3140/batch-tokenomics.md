# Batch tokenomics — chat-team-invite-3140

Generated: 2026-12-04T07:44:18.761Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 60,173 | 0.6% | fresh prompt tokens, full price |
| real work: output | 58,521 | 0.5% | generated tokens — the most expensive kind |
| cache write | 1,206,330 | 11.0% | context stored for reuse (~1.25× input price) |
| cache read | 9,612,949 | 87.9% | context replayed from cache (~0.1× input price) |
| **total** | **10,937,973** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 88.4%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~76.8% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~34.1% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 60,173 | 58,521 | 1.2M | 9.6M | 10,937,973 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 10,937,973 tokens · $4.68 · 1.1h active · 8 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $1.78 | 57,103 | 419k | 3.8M | 89.5% |
| test-automation-lead | $1.52 | 21,928 | 522k | 1.3M | 70.1% |
| test-automation-engineer | $1.37 | 39,663 | 265k | 4.6M | 94.2% |

## Orchestrator (lead thread) composition

Lead: $1.52 — overhead incl. stages is 33% of the batch · real work 21,928 · cache 1.3M read / 522k write · hit rate 70.1%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2167 | $3.16 | 44,318 | 52,448 | 684k | 8.4M | 9,131,063 | 92.0% | 83.5% |
