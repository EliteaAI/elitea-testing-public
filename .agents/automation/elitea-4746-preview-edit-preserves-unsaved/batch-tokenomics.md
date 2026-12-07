# Batch tokenomics — elitea-4746-preview-edit-preserves-unsaved

Generated: 2026-12-07T20:15:09.636Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 40,893 | 0.8% | fresh prompt tokens, full price |
| real work: output | 29,441 | 0.6% | generated tokens — the most expensive kind |
| cache write | 640,739 | 13.0% | context stored for reuse (~1.25× input price) |
| cache read | 4,228,886 | 85.6% | context replayed from cache (~0.1× input price) |
| **total** | **4,939,959** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 86.1%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~74.2% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~30% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 40,893 | 29,441 | 641k | 4.2M | 4,939,959 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 4,939,959 tokens · $2.40 · 0.3h active · 6 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $1.07 | 32,785 | 287k | 1.7M | 84.5% |
| test-automation-engineer | $0.68 | 19,245 | 164k | 1.4M | 89.3% |
| test-automation-lead | $0.65 | 18,304 | 189k | 1.1M | 84.6% |

## Orchestrator (lead thread) composition

Lead: $0.65 — overhead incl. stages is 27% of the batch · real work 18,304 · cache 1.1M read / 189k write · hit rate 84.6%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-4746 | $1.75 | 26,535 | 25,495 | 451k | 3.1M | 3,615,160 | 86.7% | 73.2% |
