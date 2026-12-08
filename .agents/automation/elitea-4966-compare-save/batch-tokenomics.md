# Batch tokenomics — elitea-4966-compare-save

Generated: 2026-12-08T16:09:13.632Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 94,973 | 0.7% | fresh prompt tokens, full price |
| real work: output | 69,402 | 0.5% | generated tokens — the most expensive kind |
| cache write | 1,491,687 | 11.0% | context stored for reuse (~1.25× input price) |
| cache read | 11,966,300 | 87.8% | context replayed from cache (~0.1× input price) |
| **total** | **13,622,362** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 88.3%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~76.7% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~34.2% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 94,973 | 69,402 | 1.5M | 12.0M | 13,622,362 |
**Total: 13,622,362 tokens · $5.81 · 0.8h active · 9 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $2.41 | 75,796 | 597k | 5.1M | 88.9% |
| qa-engineer | $2.12 | 64,963 | 535k | 4.2M | 88.0% |
| test-automation-lead | $1.28 | 23,616 | 360k | 2.7M | 87.7% |

## Orchestrator (lead thread) composition

Lead: $1.28 — overhead incl. stages is 42% of the batch · real work 23,616 · cache 2.7M read / 360k write · hit rate 87.7%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.33 | 9,379 | 113k | 213k | 63.7% |
| gate | $0.40 | 10,607 | 120k | 697k | 84.4% |
| report | $0.41 | 14,213 | 120k | 343k | 72.6% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-4966 | $3.40 | 52,977 | 53,583 | 779k | 8.0M | 8,933,702 | 90.6% | 65.6% |
