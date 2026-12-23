# Batch tokenomics — adjust-elitea-2357

Generated: 2026-12-23T12:19:20.535Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 43,374 | 0.8% | fresh prompt tokens, full price |
| real work: output | 25,221 | 0.5% | generated tokens — the most expensive kind |
| cache write | 469,191 | 8.5% | context stored for reuse (~1.25× input price) |
| cache read | 4,977,181 | 90.2% | context replayed from cache (~0.1× input price) |
| **total** | **5,514,967** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 90.7%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~79.5% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~39.7% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 43,374 | 25,221 | 469k | 5.0M | 5,514,967 |
**Total: 5,514,967 tokens · $2.04 · 0.2h active · 3 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $0.88 | 29,640 | 228k | 1.8M | 88.1% |
| test-automation-lead | $0.79 | 24,377 | 135k | 2.6M | 94.8% |
| qa-engineer | $0.38 | 14,578 | 106k | 497k | 80.9% |

## Orchestrator (lead thread) composition

Lead: $0.79 — overhead incl. stages is 39% of the batch · real work 24,377 · cache 2.6M read / 135k write · hit rate 94.8%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2357 | $1.25 | 32,101 | 12,117 | 334k | 2.3M | 2,710,089 | 86.4% | 49.1% |
