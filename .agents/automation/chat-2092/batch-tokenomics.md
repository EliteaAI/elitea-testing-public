# Batch tokenomics — chat-2092

Generated: 2026-12-03T21:01:05.413Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 97,279 | 0.9% | fresh prompt tokens, full price |
| real work: output | 52,508 | 0.5% | generated tokens — the most expensive kind |
| cache write | 1,452,465 | 12.7% | context stored for reuse (~1.25× input price) |
| cache read | 9,832,893 | 86.0% | context replayed from cache (~0.1× input price) |
| **total** | **11,435,145** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 86.4%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~74.6% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~31.1% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 97,279 | 52,508 | 1.5M | 9.8M | 11,435,145 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 11,435,145 tokens · $5.33 · 0.7h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $2.18 | 64,372 | 520k | 5.2M | 90.3% |
| test-automation-engineer | $2.14 | 62,138 | 623k | 3.2M | 82.6% |
| test-automation-lead | $1.01 | 23,277 | 309k | 1.5M | 81.8% |

## Orchestrator (lead thread) composition

Lead: $1.01 — overhead incl. stages is 40% of the batch · real work 23,277 · cache 1.5M read / 309k write · hit rate 81.8%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.31 | 9,301 | 111k | 101k | 45.7% |
| gate | $0.42 | 11,301 | 120k | 815k | 86.4% |
| report | $0.38 | 13,163 | 118k | 220k | 63.4% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2092 | $3.21 | 52,956 | 39,789 | 793k | 7.2M | 8,106,777 | 89.5% | 70.9% |
