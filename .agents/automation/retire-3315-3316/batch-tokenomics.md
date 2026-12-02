# Batch tokenomics — retire-3315-3316

Generated: 2026-12-02T16:49:40.459Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 32,394 | 0.9% | fresh prompt tokens, full price |
| real work: output | 14,140 | 0.4% | generated tokens — the most expensive kind |
| cache write | 340,429 | 9.8% | context stored for reuse (~1.25× input price) |
| cache read | 3,083,918 | 88.9% | context replayed from cache (~0.1× input price) |
| **total** | **3,470,881** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 89.2%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~77.8% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~36.8% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 32,394 | 14,140 | 340k | 3.1M | 3,470,881 |
**Total: 3,470,881 tokens · $1.37 · 0.1h active · 2 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $0.60 | 16,867 | 135k | 1.8M | 92.4% |
| test-automation-lead | $0.45 | 15,771 | 113k | 958k | 88.5% |
| qa-engineer | $0.32 | 13,896 | 92k | 368k | 78.1% |

## Orchestrator (lead thread) composition

Lead: $0.45 — overhead incl. stages is 33% of the batch · real work 15,771 · cache 958k read / 113k write · hit rate 88.5%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-3315 | $0.92 | 21,436 | 9,327 | 227k | 2.1M | 2,384,157 | 89.5% | 68.7% |
