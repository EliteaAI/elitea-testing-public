# Batch tokenomics — chat-share-2168

Generated: 2026-12-04T11:43:59.660Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 143,538 | 1.1% | fresh prompt tokens, full price |
| real work: output | 82,823 | 0.6% | generated tokens — the most expensive kind |
| cache write | 2,222,238 | 16.7% | context stored for reuse (~1.25× input price) |
| cache read | 10,843,845 | 81.6% | context replayed from cache (~0.1× input price) |
| **total** | **13,292,444** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 82.1%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~69.7% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~24.5% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 143,538 | 82,823 | 2.2M | 10.8M | 13,292,444 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 13,292,444 tokens · $7.76 · 1.1h active · 17 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $3.23 | 108,215 | 849k | 5.2M | 85.1% |
| test-automation-engineer | $2.91 | 92,536 | 818k | 4.3M | 82.9% |
| test-automation-lead | $1.62 | 25,610 | 555k | 1.4M | 70.7% |

## Orchestrator (lead thread) composition

Lead: $1.62 — overhead incl. stages is 36% of the batch · real work 25,610 · cache 1.4M read / 555k write · hit rate 70.7%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.31 | 9,253 | 112k | 101k | 45.7% |
| gate | $0.42 | 10,898 | 121k | 818k | 86.3% |
| report | $0.40 | 14,699 | 121k | 224k | 63.2% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2168 | $5.00 | 97,120 | 68,781 | 1.3M | 8.3M | 9,788,835 | 85.5% | 73.6% |
