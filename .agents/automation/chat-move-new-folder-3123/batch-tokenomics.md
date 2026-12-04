# Batch tokenomics — chat-move-new-folder-3123

Generated: 2026-12-04T04:41:53.852Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 96,115 | 1.2% | fresh prompt tokens, full price |
| real work: output | 30,556 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,423,669 | 18.2% | context stored for reuse (~1.25× input price) |
| cache read | 6,265,288 | 80.2% | context replayed from cache (~0.1× input price) |
| **total** | **7,815,628** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 80.5%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~67.9% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~23.6% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 96,115 | 30,556 | 1.4M | 6.3M | 7,815,628 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 7,815,628 tokens · $4.68 · 0.4h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $2.09 | 58,870 | 617k | 3.1M | 82.6% |
| qa-engineer | $1.65 | 47,175 | 501k | 2.1M | 80.0% |
| test-automation-lead | $0.94 | 20,626 | 306k | 1000k | 75.6% |

## Orchestrator (lead thread) composition

Lead: $0.94 — overhead incl. stages is 44% of the batch · real work 20,626 · cache 1000k read / 306k write · hit rate 75.6%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.32 | 9,450 | 111k | 213k | 63.8% |
| gate | $0.42 | 10,688 | 120k | 815k | 86.4% |
| report | $0.37 | 12,373 | 117k | 220k | 63.5% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2137 | $2.64 | 52,889 | 20,645 | 769k | 4.0M | 4,861,118 | 83.0% | 62.2% |
