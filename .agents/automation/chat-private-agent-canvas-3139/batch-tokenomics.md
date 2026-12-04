# Batch tokenomics — chat-private-agent-canvas-3139

Generated: 2026-12-04T05:04:06.411Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 59,740 | 0.6% | fresh prompt tokens, full price |
| real work: output | 46,576 | 0.4% | generated tokens — the most expensive kind |
| cache write | 947,365 | 8.9% | context stored for reuse (~1.25× input price) |
| cache read | 9,643,415 | 90.1% | context replayed from cache (~0.1× input price) |
| **total** | **10,697,096** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 90.5%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~79.3% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~39.5% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 59,740 | 46,576 | 947k | 9.6M | 10,697,096 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 10,697,096 tokens · $3.94 · 0.6h active · 8 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $1.64 | 49,603 | 376k | 4.2M | 91.3% |
| test-automation-engineer | $1.27 | 35,378 | 265k | 3.9M | 93.3% |
| test-automation-lead | $1.03 | 21,335 | 307k | 1.5M | 82.5% |

## Orchestrator (lead thread) composition

Lead: $1.03 — overhead incl. stages is 26% of the batch · real work 21,335 · cache 1.5M read / 307k write · hit rate 82.5%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2166 | $2.91 | 44,210 | 40,771 | 641k | 8.1M | 8,854,233 | 92.2% | 82.8% |
