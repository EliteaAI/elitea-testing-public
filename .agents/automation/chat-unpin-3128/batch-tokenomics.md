# Batch tokenomics — chat-unpin-3128

Generated: 2026-12-04T09:26:08.964Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 96,337 | 1.3% | fresh prompt tokens, full price |
| real work: output | 30,671 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,410,779 | 19.1% | context stored for reuse (~1.25× input price) |
| cache read | 5,832,472 | 79.1% | context replayed from cache (~0.1× input price) |
| **total** | **7,370,259** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 79.5%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~66.7% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~22.5% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 96,337 | 30,671 | 1.4M | 5.8M | 7,370,259 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 7,370,259 tokens · $4.61 · 0.4h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $1.99 | 56,923 | 605k | 2.6M | 79.9% |
| qa-engineer | $1.65 | 49,058 | 496k | 2.0M | 79.1% |
| test-automation-lead | $0.97 | 21,027 | 310k | 1.2M | 79.2% |

## Orchestrator (lead thread) composition

Lead: $0.97 — overhead incl. stages is 45% of the batch · real work 21,027 · cache 1.2M read / 310k write · hit rate 79.2%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.31 | 9,378 | 111k | 101k | 45.8% |
| gate | $0.41 | 11,017 | 120k | 698k | 84.4% |
| report | $0.36 | 11,894 | 117k | 220k | 63.6% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2150 | $2.55 | 52,999 | 20,693 | 753k | 3.6M | 4,394,018 | 81.6% | 59.6% |
