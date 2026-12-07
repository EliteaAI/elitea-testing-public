# Batch tokenomics — chat-move-back-3124

Generated: 2026-12-04T04:15:10.667Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 96,665 | 1.4% | fresh prompt tokens, full price |
| real work: output | 30,583 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,403,566 | 20.2% | context stored for reuse (~1.25× input price) |
| cache read | 5,429,757 | 78.0% | context replayed from cache (~0.1× input price) |
| **total** | **6,960,571** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 78.4%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~65.5% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~21.3% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 96,665 | 30,583 | 1.4M | 5.4M | 6,960,571 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 6,960,571 tokens · $4.55 · 0.4h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $2.03 | 58,181 | 607k | 2.8M | 81.3% |
| qa-engineer | $1.57 | 47,687 | 487k | 1.6M | 75.3% |
| test-automation-lead | $0.95 | 21,380 | 310k | 1.0M | 75.6% |

## Orchestrator (lead thread) composition

Lead: $0.95 — overhead incl. stages is 45% of the batch · real work 21,380 · cache 1.0M read / 310k write · hit rate 75.6%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.33 | 9,452 | 113k | 212k | 63.6% |
| gate | $0.41 | 10,540 | 120k | 696k | 84.3% |
| report | $0.38 | 11,996 | 117k | 337k | 72.8% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2139 | $2.49 | 52,903 | 20,977 | 743k | 3.2M | 3,987,749 | 79.9% | 57.3% |
