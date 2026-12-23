# Batch tokenomics — fix-elitea-2360

Generated: 2026-12-23T16:59:20.576Z  ·  sessions: 3  ·  models: 1_eu.anthropic.claude-sonnet-5-5  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 59,223 | 0.8% | fresh prompt tokens, full price |
| real work: output | 34,438 | 0.4% | generated tokens — the most expensive kind |
| cache write | 674,429 | 8.8% | context stored for reuse (~1.25× input price) |
| cache read | 6,898,207 | 90.0% | context replayed from cache (~0.1× input price) |
| **total** | **7,666,297** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 90.4%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~79.1% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~39.1% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 59,223 | 34,438 | 674k | 6.9M | 7,666,297 |
**Total: 7,666,296 tokens · $2.98 · 0.5h active · 3 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-lead | $1.54 | 46,973 | 290k | 4.7M | 93.7% |
| test-automation-engineer | $1.11 | 32,294 | 290k | 1.9M | 85.6% |
| qa-engineer | $0.33 | 14,394 | 94k | 361k | 77.4% |

## Orchestrator (lead thread) composition

Lead: $1.54 — overhead incl. stages is 52% of the batch · real work 46,973 · cache 4.7M read / 290k write · hit rate 93.7%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2360 | $1.44 | 31,805 | 14,883 | 385k | 2.2M | 2,646,055 | 84.2% | 34.5% |
