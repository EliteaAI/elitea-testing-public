# Batch tokenomics — fix-agent-create-button-3167

Generated: 2026-12-04T13:30:19.879Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 32,472 | 1.2% | fresh prompt tokens, full price |
| real work: output | 12,657 | 0.5% | generated tokens — the most expensive kind |
| cache write | 300,516 | 10.9% | context stored for reuse (~1.25× input price) |
| cache read | 2,402,266 | 87.4% | context replayed from cache (~0.1× input price) |
| **total** | **2,747,911** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 87.8%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~76.3% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~33.8% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 32,472 | 12,657 | 301k | 2.4M | 2,747,911 |
**Total: 2,747,911 tokens · $1.23 · 0.1h active · 2 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-lead | $0.51 | 18,564 | 84k | 1.6M | 94.2% |
| qa-engineer | $0.37 | 13,158 | 122k | 220k | 62.3% |
| test-automation-engineer | $0.35 | 13,407 | 94k | 627k | 85.7% |

## Orchestrator (lead thread) composition

Lead: $0.51 — overhead incl. stages is 42% of the batch · real work 18,564 · cache 1.6M read / 84k write · hit rate 94.2%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-1903 | $0.72 | 21,440 | 5,125 | 216k | 847k | 1,089,851 | 78.1% | 39.7% |
