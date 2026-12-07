# Batch tokenomics — elitea-4743-agent-save-versions

Generated: 2026-12-07T18:35:58.561Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 192,391 | 0.9% | fresh prompt tokens, full price |
| real work: output | 92,814 | 0.4% | generated tokens — the most expensive kind |
| cache write | 3,059,837 | 13.9% | context stored for reuse (~1.25× input price) |
| cache read | 18,717,522 | 84.8% | context replayed from cache (~0.1× input price) |
| **total** | **22,062,564** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 85.2%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~73.2% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~29.5% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 192,391 | 92,814 | 3.1M | 18.7M | 22,062,564 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 22,062,564 tokens · $10.83 · 1.5h active · 22 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $6.61 | 190,108 | 1.8M | 11.8M | 85.7% |
| test-automation-lead | $2.52 | 41,103 | 745k | 4.5M | 85.3% |
| qa-engineer | $1.71 | 53,994 | 481k | 2.5M | 82.8% |

## Orchestrator (lead thread) composition

Lead: $2.52 — overhead incl. stages is 51% of the batch · real work 41,103 · cache 4.5M read / 745k write · hit rate 85.3%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.33 | 9,563 | 112k | 213k | 63.8% |
| gate | $0.43 | 11,550 | 121k | 819k | 86.3% |
| report | $0.40 | 13,455 | 120k | 340k | 72.6% |
| other | $1.83 | 56,130 | 472k | 3.7M | 88.0% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-4743 | $5.33 | 105,451 | 47,953 | 1.5M | 9.2M | 10,804,899 | 85.2% | 49.0% |
