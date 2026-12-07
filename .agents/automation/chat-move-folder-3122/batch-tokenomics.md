# Batch tokenomics — chat-move-folder-3122

Generated: 2026-12-04T03:42:24.277Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 114,856 | 1.2% | fresh prompt tokens, full price |
| real work: output | 39,904 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,593,782 | 16.6% | context stored for reuse (~1.25× input price) |
| cache read | 7,836,200 | 81.8% | context replayed from cache (~0.1× input price) |
| **total** | **9,584,742** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 82.1%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~69.7% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~25.4% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 114,856 | 39,904 | 1.6M | 7.8M | 9,584,742 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 9,584,742 tokens · $5.40 · 0.4h active · 14 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $2.38 | 70,285 | 704k | 3.4M | 81.7% |
| qa-engineer | $2.00 | 61,465 | 573k | 3.1M | 83.5% |
| test-automation-lead | $1.01 | 23,010 | 317k | 1.4M | 80.2% |

## Orchestrator (lead thread) composition

Lead: $1.01 — overhead incl. stages is 39% of the batch · real work 23,010 · cache 1.4M read / 317k write · hit rate 80.2%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.31 | 9,359 | 111k | 101k | 45.8% |
| gate | $0.41 | 10,620 | 121k | 699k | 84.3% |
| report | $0.38 | 13,045 | 118k | 220k | 63.5% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2135 | $3.29 | 70,546 | 28,180 | 927k | 5.5M | 6,484,036 | 84.6% | 67.6% |
