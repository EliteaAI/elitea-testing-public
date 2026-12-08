# Batch tokenomics — adjust-3366-elitea-builder

Generated: 2026-12-01T15:24:52.594Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 22,302 | 0.4% | fresh prompt tokens, full price |
| real work: output | 20,457 | 0.4% | generated tokens — the most expensive kind |
| cache write | 391,364 | 7.1% | context stored for reuse (~1.25× input price) |
| cache read | 5,108,931 | 92.2% | context replayed from cache (~0.1× input price) |
| **total** | **5,543,054** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 92.5%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~81.5% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~45.4% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 22,302 | 20,457 | 391k | 5.1M | 5,543,054 |
**Total: 5,543,054 tokens · $1.78 · 0.3h active · 1 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-lead | $1.38 | 28,467 | 267k | 4.8M | 94.5% |
| qa-engineer | $0.40 | 14,292 | 124k | 339k | 71.5% |

## Orchestrator (lead thread) composition

Lead: $1.38 — overhead incl. stages is 77% of the batch · real work 28,467 · cache 4.8M read / 267k write · hit rate 94.5%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-3366 | $0.40 | 10,779 | 3,513 | 124k | 339k | 477,062 | 71.5% | 8.6% |
