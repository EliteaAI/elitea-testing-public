# Batch tokenomics — adjust-agent-hub-explore-cases

Generated: 2026-12-07T16:53:49.208Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 96,340 | 0.5% | fresh prompt tokens, full price |
| real work: output | 111,564 | 0.6% | generated tokens — the most expensive kind |
| cache write | 2,366,355 | 12.9% | context stored for reuse (~1.25× input price) |
| cache read | 15,833,695 | 86.0% | context replayed from cache (~0.1× input price) |
| **total** | **18,407,954** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 86.5%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~74.7% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~30.5% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 96,340 | 111,564 | 2.4M | 15.8M | 18,407,954 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 18,407,954 tokens · $8.81 · 2.1h active · 11 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-lead | $3.40 | 35,630 | 1.1M | 3.1M | 72.4% |
| test-automation-engineer | $2.87 | 79,601 | 668k | 7.3M | 91.2% |
| qa-engineer | $2.54 | 92,673 | 551k | 5.5M | 90.2% |

## Orchestrator (lead thread) composition

Lead: $3.40 — overhead incl. stages is 48% of the batch · real work 35,630 · cache 3.1M read / 1.1M write · hit rate 72.4%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |
| other | $0.86 | 17,480 | 270k | 984k | 77.8% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2350 | $1.74 | 28,240 | 37,469 | 357k | 4.1M | 4,526,196 | 91.4% | 24.6% |
| ELITEA-2354 | $0.64 | 6,651 | 12,388 | 125k | 1.9M | 2,081,660 | 93.7% | 11.3% |
| ELITEA-2363 | $1.33 | 22,628 | 22,075 | 282k | 3.6M | 3,913,587 | 92.2% | 21.3% |
| ELITEA-2367 | $0.84 | 11,971 | 13,375 | 185k | 2.2M | 2,378,099 | 91.7% | 12.9% |
