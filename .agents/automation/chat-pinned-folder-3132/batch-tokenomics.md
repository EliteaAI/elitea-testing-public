# Batch tokenomics — chat-pinned-folder-3132

Generated: 2026-12-04T10:06:40.012Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 96,419 | 1.1% | fresh prompt tokens, full price |
| real work: output | 34,805 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,419,876 | 16.3% | context stored for reuse (~1.25× input price) |
| cache read | 7,151,893 | 82.2% | context replayed from cache (~0.1× input price) |
| **total** | **8,702,993** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 82.5%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~70.2% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~25.9% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 96,419 | 34,805 | 1.4M | 7.2M | 8,702,993 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 8,702,993 tokens · $4.81 · 0.6h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $2.10 | 59,782 | 609k | 3.3M | 83.5% |
| qa-engineer | $1.59 | 47,789 | 485k | 1.8M | 77.8% |
| test-automation-lead | $1.12 | 23,653 | 326k | 2.0M | 85.5% |

## Orchestrator (lead thread) composition

Lead: $1.12 — overhead incl. stages is 48% of the batch · real work 23,653 · cache 2.0M read / 326k write · hit rate 85.5%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.31 | 9,280 | 111k | 101k | 45.8% |
| gate | $0.51 | 12,749 | 123k | 1.4M | 91.5% |
| report | $0.38 | 13,040 | 119k | 221k | 63.4% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2154 | $2.49 | 52,935 | 19,567 | 741k | 3.4M | 4,195,822 | 81.0% | 48.2% |
