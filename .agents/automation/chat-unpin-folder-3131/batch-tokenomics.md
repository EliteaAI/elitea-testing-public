# Batch tokenomics — chat-unpin-folder-3131

Generated: 2026-12-04T08:11:03.411Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 96,353 | 1.3% | fresh prompt tokens, full price |
| real work: output | 32,032 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,433,673 | 18.7% | context stored for reuse (~1.25× input price) |
| cache read | 6,108,484 | 79.6% | context replayed from cache (~0.1× input price) |
| **total** | **7,670,542** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 80.0%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~67.3% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~23% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 96,353 | 32,032 | 1.4M | 6.1M | 7,670,542 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 7,670,542 tokens · $4.71 · 0.4h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $2.14 | 58,679 | 634k | 3.2M | 82.7% |
| qa-engineer | $1.61 | 48,504 | 492k | 1.9M | 77.9% |
| test-automation-lead | $0.95 | 21,202 | 308k | 1.0M | 75.8% |

## Orchestrator (lead thread) composition

Lead: $0.95 — overhead incl. stages is 44% of the batch · real work 21,202 · cache 1.0M read / 308k write · hit rate 75.8%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.31 | 9,420 | 111k | 101k | 45.8% |
| gate | $0.44 | 11,270 | 120k | 936k | 87.9% |
| report | $0.36 | 11,837 | 117k | 220k | 63.6% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2153 | $2.65 | 53,074 | 21,582 | 777k | 3.8M | 4,687,745 | 82.2% | 61.1% |
