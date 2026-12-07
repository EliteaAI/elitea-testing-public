# Batch tokenomics — adjust-agent-hub-explore

Generated: 2026-12-07T15:24:19.155Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 33,656 | 0.3% | fresh prompt tokens, full price |
| real work: output | 49,187 | 0.5% | generated tokens — the most expensive kind |
| cache write | 1,000,549 | 9.7% | context stored for reuse (~1.25× input price) |
| cache read | 9,283,459 | 89.5% | context replayed from cache (~0.1× input price) |
| **total** | **10,366,851** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 90.0%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~78.6% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~37.8% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 33,656 | 49,187 | 1.0M | 9.3M | 10,366,851 |
**Total: 10,366,851 tokens · $4.00 · 0.8h active · 2 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-lead | $3.09 | 50,461 | 754k | 7.9M | 91.1% |
| test-automation-engineer | $0.48 | 16,863 | 138k | 488k | 76.6% |
| qa-engineer | $0.43 | 15,519 | 108k | 930k | 88.7% |

## Orchestrator (lead thread) composition

Lead: $3.09 — overhead incl. stages is 77% of the batch · real work 50,461 · cache 7.9M read / 754k write · hit rate 91.1%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2356 | $0.91 | 21,440 | 10,942 | 246k | 1.4M | 1,697,331 | 84.1% | 16.4% |
