# Batch tokenomics — adjust-3368-elitea-builder

Generated: 2026-12-01T15:42:58.757Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 32,436 | 0.9% | fresh prompt tokens, full price |
| real work: output | 15,475 | 0.4% | generated tokens — the most expensive kind |
| cache write | 357,481 | 10.2% | context stored for reuse (~1.25× input price) |
| cache read | 3,097,234 | 88.4% | context replayed from cache (~0.1× input price) |
| **total** | **3,502,626** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 88.8%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~77.4% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~35.7% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 32,436 | 15,475 | 357k | 3.1M | 3,502,626 |
**Total: 3,502,626 tokens · $1.49 · 0.2h active · 2 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $0.62 | 16,972 | 158k | 1.4M | 89.4% |
| test-automation-lead | $0.56 | 17,154 | 111k | 1.3M | 91.5% |
| qa-engineer | $0.31 | 13,785 | 89k | 364k | 78.6% |

## Orchestrator (lead thread) composition

Lead: $0.56 — overhead incl. stages is 37% of the batch · real work 17,154 · cache 1.3M read / 111k write · hit rate 91.5%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-3368 | $0.93 | 21,434 | 9,323 | 247k | 1.8M | 2,063,677 | 86.9% | 58.9% |
