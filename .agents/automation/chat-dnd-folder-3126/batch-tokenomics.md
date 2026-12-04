# Batch tokenomics — chat-dnd-folder-3126

Generated: 2026-12-04T08:35:39.673Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 96,901 | 1.2% | fresh prompt tokens, full price |
| real work: output | 39,429 | 0.5% | generated tokens — the most expensive kind |
| cache write | 1,402,086 | 17.8% | context stored for reuse (~1.25× input price) |
| cache read | 6,327,200 | 80.4% | context replayed from cache (~0.1× input price) |
| **total** | **7,865,616** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 80.8%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~68.3% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~23.6% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 96,901 | 39,429 | 1.4M | 6.3M | 7,865,616 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 7,865,616 tokens · $4.73 · 0.5h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $2.00 | 58,751 | 608k | 2.5M | 79.0% |
| qa-engineer | $1.70 | 54,466 | 482k | 2.4M | 82.2% |
| test-automation-lead | $1.02 | 23,113 | 312k | 1.5M | 81.8% |

## Orchestrator (lead thread) composition

Lead: $1.02 — overhead incl. stages is 45% of the batch · real work 23,113 · cache 1.5M read / 312k write · hit rate 81.8%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.33 | 9,431 | 112k | 212k | 63.7% |
| gate | $0.41 | 10,594 | 120k | 699k | 84.4% |
| report | $0.39 | 13,642 | 119k | 221k | 63.4% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2142 | $2.59 | 52,908 | 26,642 | 739k | 3.7M | 4,530,398 | 82.4% | 57.6% |
