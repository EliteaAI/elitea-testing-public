# Batch tokenomics — adjust-3081-elitea-builder

Generated: 2026-12-01T15:52:37.561Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 21,795 | 1.0% | fresh prompt tokens, full price |
| real work: output | 9,452 | 0.4% | generated tokens — the most expensive kind |
| cache write | 206,538 | 9.7% | context stored for reuse (~1.25× input price) |
| cache read | 1,900,726 | 88.9% | context replayed from cache (~0.1× input price) |
| **total** | **2,138,511** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 89.3%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~77.9% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~36.7% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 21,795 | 9,452 | 207k | 1.9M | 2,138,511 |
**Total: 2,138,511 tokens · $0.91 · 0.1h active · 1 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-lead | $0.53 | 17,913 | 87k | 1.6M | 94.1% |
| qa-engineer | $0.38 | 13,334 | 119k | 333k | 71.9% |

## Orchestrator (lead thread) composition

Lead: $0.53 — overhead incl. stages is 58% of the batch · real work 17,913 · cache 1.6M read / 87k write · hit rate 94.1%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-3254 | $0.38 | 10,780 | 2,554 | 119k | 333k | 465,858 | 71.9% | 21.8% |
