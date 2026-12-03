# Batch tokenomics — chat-2093

Generated: 2026-12-03T22:27:55.955Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 97,228 | 1.1% | fresh prompt tokens, full price |
| real work: output | 42,377 | 0.5% | generated tokens — the most expensive kind |
| cache write | 1,438,087 | 15.7% | context stored for reuse (~1.25× input price) |
| cache read | 7,554,624 | 82.7% | context replayed from cache (~0.1× input price) |
| **total** | **9,132,316** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 83.1%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~70.8% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~26.4% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 97,228 | 42,377 | 1.4M | 7.6M | 9,132,316 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 9,132,316 tokens · $4.97 · 0.6h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $2.06 | 59,228 | 610k | 3.0M | 81.9% |
| qa-engineer | $1.91 | 57,319 | 517k | 3.3M | 85.8% |
| test-automation-lead | $0.99 | 23,058 | 311k | 1.3M | 79.3% |

## Orchestrator (lead thread) composition

Lead: $0.99 — overhead incl. stages is 43% of the batch · real work 23,058 · cache 1.3M read / 311k write · hit rate 79.3%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.33 | 9,639 | 112k | 213k | 63.8% |
| gate | $0.43 | 10,796 | 120k | 934k | 87.9% |
| report | $0.37 | 12,369 | 118k | 220k | 63.5% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2093 | $2.85 | 52,958 | 30,785 | 778k | 4.9M | 5,791,401 | 85.6% | 63.4% |
