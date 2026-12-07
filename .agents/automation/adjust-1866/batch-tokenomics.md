# Batch tokenomics — adjust-1866

Generated: 2026-12-07T12:19:43.983Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 34,532 | 0.3% | fresh prompt tokens, full price |
| real work: output | 40,542 | 0.4% | generated tokens — the most expensive kind |
| cache write | 519,624 | 5.1% | context stored for reuse (~1.25× input price) |
| cache read | 9,651,421 | 94.2% | context replayed from cache (~0.1× input price) |
| **total** | **10,246,119** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 94.6%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~83.8% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~52.1% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 34,532 | 40,542 | 520k | 9.7M | 10,246,119 |
**Total: 10,246,119 tokens · $2.74 · 0.5h active · 2 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $1.44 | 37,713 | 173k | 7.2M | 97.5% |
| test-automation-lead | $0.90 | 20,592 | 249k | 1.7M | 86.9% |
| qa-engineer | $0.40 | 16,769 | 98k | 754k | 87.4% |

## Orchestrator (lead thread) composition

Lead: $0.90 — overhead incl. stages is 33% of the batch · real work 20,592 · cache 1.7M read / 249k write · hit rate 86.9%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-1866 | $1.84 | 21,535 | 32,947 | 271k | 7.9M | 8,240,379 | 96.4% | 80.4% |
