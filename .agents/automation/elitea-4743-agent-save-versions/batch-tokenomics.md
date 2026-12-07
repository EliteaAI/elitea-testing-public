# Batch tokenomics — elitea-4743-agent-save-versions

Generated: 2026-12-07T18:35:40.242Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 192,326 | 0.9% | fresh prompt tokens, full price |
| real work: output | 91,824 | 0.4% | generated tokens — the most expensive kind |
| cache write | 3,056,819 | 14.3% | context stored for reuse (~1.25× input price) |
| cache read | 18,101,124 | 84.4% | context replayed from cache (~0.1× input price) |
| **total** | **21,442,093** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 84.8%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~72.7% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~28.8% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 192,326 | 91,824 | 3.1M | 18.1M | 21,442,093 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 21,442,093 tokens · $10.76 · 1.5h active · 22 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $6.61 | 190,108 | 1.8M | 11.8M | 85.7% |
| test-automation-lead | $2.44 | 40,048 | 742k | 3.9M | 83.4% |
| qa-engineer | $1.71 | 53,994 | 481k | 2.5M | 82.8% |

## Orchestrator (lead thread) composition

Lead: $2.44 — overhead incl. stages is 50% of the batch · real work 40,048 · cache 3.9M read / 742k write · hit rate 83.4%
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
| ELITEA-4743 | $5.33 | 105,451 | 47,953 | 1.5M | 9.2M | 10,804,899 | 85.2% | 50.4% |
