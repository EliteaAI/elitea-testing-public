# Batch tokenomics — chat-folder-count-empty-3127

Generated: 2026-12-04T05:28:50.032Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 70,697 | 1.0% | fresh prompt tokens, full price |
| real work: output | 30,689 | 0.4% | generated tokens — the most expensive kind |
| cache write | 900,364 | 12.9% | context stored for reuse (~1.25× input price) |
| cache read | 5,983,466 | 85.7% | context replayed from cache (~0.1× input price) |
| **total** | **6,985,216** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 86.0%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~74.2% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~30.7% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 70,697 | 30,689 | 900k | 6.0M | 6,985,216 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 6,985,216 tokens · $3.30 · 0.5h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $1.52 | 51,640 | 414k | 2.5M | 84.8% |
| test-automation-lead | $1.01 | 23,188 | 313k | 1.4M | 80.8% |
| test-automation-engineer | $0.77 | 26,558 | 173k | 2.1M | 91.6% |

## Orchestrator (lead thread) composition

Lead: $1.01 — overhead incl. stages is 31% of the batch · real work 23,188 · cache 1.4M read / 313k write · hit rate 80.8%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2148 | $2.29 | 53,069 | 25,129 | 588k | 4.6M | 5,261,724 | 87.8% | 75.3% |
