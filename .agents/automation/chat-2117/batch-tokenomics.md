# Batch tokenomics — chat-2117

Generated: 2026-12-03T22:51:14.982Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 96,695 | 1.2% | fresh prompt tokens, full price |
| real work: output | 42,149 | 0.5% | generated tokens — the most expensive kind |
| cache write | 1,286,941 | 15.5% | context stored for reuse (~1.25× input price) |
| cache read | 6,903,868 | 82.9% | context replayed from cache (~0.1× input price) |
| **total** | **8,329,653** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 83.3%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~71.1% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~26.5% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 96,695 | 42,149 | 1.3M | 6.9M | 8,329,653 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 8,329,653 tokens · $4.52 · 0.4h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $2.09 | 59,871 | 617k | 3.0M | 82.1% |
| qa-engineer | $1.76 | 57,160 | 477k | 2.7M | 84.3% |
| test-automation-lead | $0.67 | 21,813 | 192k | 1.1M | 84.4% |

## Orchestrator (lead thread) composition

Lead: $0.67 — overhead incl. stages is 39% of the batch · real work 21,813 · cache 1.1M read / 192k write · hit rate 84.4%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.31 | 9,277 | 111k | 101k | 45.7% |
| gate | $0.42 | 10,681 | 120k | 817k | 86.4% |
| report | $0.37 | 12,281 | 117k | 220k | 63.5% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2117 | $2.75 | 52,929 | 31,863 | 746k | 4.6M | 5,465,458 | 85.3% | 65.6% |
