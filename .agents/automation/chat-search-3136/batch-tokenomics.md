# Batch tokenomics — chat-search-3136

Generated: 2026-12-04T03:57:36.528Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 41,534 | 0.7% | fresh prompt tokens, full price |
| real work: output | 28,857 | 0.5% | generated tokens — the most expensive kind |
| cache write | 632,619 | 11.0% | context stored for reuse (~1.25× input price) |
| cache read | 5,058,826 | 87.8% | context replayed from cache (~0.1× input price) |
| **total** | **5,761,836** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 88.2%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~76.7% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~34.1% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 41,534 | 28,857 | 633k | 5.1M | 5,761,836 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 5,761,836 tokens · $2.48 · 0.3h active · 6 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $1.08 | 32,842 | 278k | 2.0M | 87.2% |
| test-automation-lead | $0.81 | 20,860 | 212k | 1.7M | 88.3% |
| test-automation-engineer | $0.59 | 16,689 | 142k | 1.3M | 89.8% |

## Orchestrator (lead thread) composition

Lead: $0.81 — overhead incl. stages is 33% of the batch · real work 20,860 · cache 1.7M read / 212k write · hit rate 88.3%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2162 | $1.67 | 26,558 | 22,973 | 421k | 3.3M | 3,819,969 | 88.2% | 66.3% |
