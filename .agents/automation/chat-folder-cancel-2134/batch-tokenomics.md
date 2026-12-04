# Batch tokenomics — chat-folder-cancel-2134

Generated: 2026-12-04T01:46:47.822Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 43,370 | 1.0% | fresh prompt tokens, full price |
| real work: output | 19,587 | 0.5% | generated tokens — the most expensive kind |
| cache write | 539,100 | 13.0% | context stored for reuse (~1.25× input price) |
| cache read | 3,543,054 | 85.5% | context replayed from cache (~0.1× input price) |
| **total** | **4,145,111** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 85.9%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~74.0% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~30.3% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 43,370 | 19,587 | 539k | 3.5M | 4,145,111 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 4,145,111 tokens · $1.98 · 0.4h active · 5 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $0.75 | 26,026 | 217k | 1.1M | 81.9% |
| test-automation-lead | $0.74 | 20,677 | 194k | 1.5M | 87.9% |
| test-automation-engineer | $0.50 | 16,254 | 128k | 969k | 87.4% |

## Orchestrator (lead thread) composition

Lead: $0.74 — overhead incl. stages is 37% of the batch · real work 20,677 · cache 1.5M read / 194k write · hit rate 87.9%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2134 | $1.25 | 30,324 | 11,956 | 345k | 2.0M | 2,427,397 | 84.4% | 58.6% |
