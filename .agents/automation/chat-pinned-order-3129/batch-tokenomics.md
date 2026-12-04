# Batch tokenomics — chat-pinned-order-3129

Generated: 2026-12-04T09:01:27.964Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 96,204 | 1.3% | fresh prompt tokens, full price |
| real work: output | 32,198 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,421,352 | 19.0% | context stored for reuse (~1.25× input price) |
| cache read | 5,949,181 | 79.3% | context replayed from cache (~0.1× input price) |
| **total** | **7,498,935** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 79.7%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~66.9% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~22.6% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 96,204 | 32,198 | 1.4M | 5.9M | 7,498,935 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 7,498,935 tokens · $4.66 · 0.5h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $1.96 | 56,506 | 604k | 2.3M | 78.3% |
| qa-engineer | $1.65 | 49,259 | 502k | 1.9M | 78.0% |
| test-automation-lead | $1.05 | 22,637 | 315k | 1.7M | 83.8% |

## Orchestrator (lead thread) composition

Lead: $1.05 — overhead incl. stages is 46% of the batch · real work 22,637 · cache 1.7M read / 315k write · hit rate 83.8%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.31 | 9,402 | 111k | 101k | 45.7% |
| gate | $0.39 | 10,234 | 119k | 576k | 81.9% |
| report | $0.38 | 12,489 | 117k | 337k | 72.7% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2151 | $2.53 | 52,915 | 20,725 | 759k | 3.2M | 4,054,663 | 79.9% | 54.1% |
