# Batch tokenomics — fix-elitea-2352

Generated: 2026-12-23T13:04:14.181Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 32,445 | 0.9% | fresh prompt tokens, full price |
| real work: output | 18,612 | 0.5% | generated tokens — the most expensive kind |
| cache write | 380,889 | 10.9% | context stored for reuse (~1.25× input price) |
| cache read | 3,074,989 | 87.7% | context replayed from cache (~0.1× input price) |
| **total** | **3,506,935** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 88.2%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~76.6% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~33.8% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 32,445 | 18,612 | 381k | 3.1M | 3,506,935 |
**Total: 3,506,935 tokens · $1.53 · 0.1h active · 2 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-lead | $0.69 | 19,187 | 147k | 2.0M | 92.5% |
| test-automation-engineer | $0.51 | 17,421 | 139k | 759k | 83.6% |
| qa-engineer | $0.33 | 14,449 | 95k | 357k | 77.2% |

## Orchestrator (lead thread) composition

Lead: $0.69 — overhead incl. stages is 45% of the batch · real work 19,187 · cache 2.0M read / 147k write · hit rate 92.5%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2352 | $0.84 | 21,426 | 10,444 | 233k | 1.1M | 1,381,138 | 81.4% | 39.4% |
