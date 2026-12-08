# Batch tokenomics — adjust-1901-import-button

Generated: 2026-12-04T13:58:52.811Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 32,462 | 1.2% | fresh prompt tokens, full price |
| real work: output | 11,291 | 0.4% | generated tokens — the most expensive kind |
| cache write | 299,519 | 10.8% | context stored for reuse (~1.25× input price) |
| cache read | 2,430,961 | 87.6% | context replayed from cache (~0.1× input price) |
| **total** | **2,774,233** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 88.0%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~76.5% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~34.4% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 32,462 | 11,291 | 300k | 2.4M | 2,774,233 |
**Total: 2,774,233 tokens · $1.18 · 0.1h active · 2 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-lead | $0.48 | 17,303 | 93k | 1.5M | 93.5% |
| test-automation-engineer | $0.40 | 13,722 | 122k | 463k | 77.7% |
| qa-engineer | $0.30 | 12,728 | 84k | 477k | 83.4% |

## Orchestrator (lead thread) composition

Lead: $0.48 — overhead incl. stages is 41% of the batch · real work 17,303 · cache 1.5M read / 93k write · hit rate 93.5%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-1901 | $0.70 | 21,442 | 5,008 | 206k | 940k | 1,172,956 | 80.5% | 42.3% |
