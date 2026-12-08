# Batch tokenomics — chat-mention-two-users-3144

Generated: 2026-12-04T07:01:46.366Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 65,450 | 0.3% | fresh prompt tokens, full price |
| real work: output | 84,044 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,609,683 | 8.1% | context stored for reuse (~1.25× input price) |
| cache read | 18,119,594 | 91.2% | context replayed from cache (~0.1× input price) |
| **total** | **19,878,771** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 91.5%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~80.4% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~42% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 65,450 | 84,044 | 1.6M | 18.1M | 19,878,771 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 19,878,771 tokens · $6.83 · 2.1h active · 7 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $2.77 | 77,916 | 517k | 9.5M | 94.5% |
| test-automation-lead | $2.55 | 27,854 | 831k | 2.9M | 77.7% |
| test-automation-engineer | $1.51 | 43,724 | 262k | 5.7M | 95.3% |

## Orchestrator (lead thread) composition

Lead: $2.55 — overhead incl. stages is 37% of the batch · real work 27,854 · cache 2.9M read / 831k write · hit rate 77.7%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2174 | $4.28 | 50,022 | 71,618 | 778k | 15.2M | 16,072,611 | 94.8% | 80.9% |
