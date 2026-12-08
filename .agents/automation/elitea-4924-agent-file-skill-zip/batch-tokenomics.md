# Batch tokenomics — elitea-4924-agent-file-skill-zip

Generated: 2026-12-08T10:55:50.440Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 173,706 | 0.8% | fresh prompt tokens, full price |
| real work: output | 96,038 | 0.5% | generated tokens — the most expensive kind |
| cache write | 2,874,853 | 13.9% | context stored for reuse (~1.25× input price) |
| cache read | 17,563,276 | 84.8% | context replayed from cache (~0.1× input price) |
| **total** | **20,707,873** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 85.2%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~73.2% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~29.3% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 173,706 | 96,038 | 2.9M | 17.6M | 20,707,873 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 20,707,873 tokens · $10.27 · 1.8h active · 20 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $5.26 | 154,781 | 1.5M | 9.2M | 85.5% |
| qa-engineer | $2.64 | 80,948 | 666k | 5.2M | 87.9% |
| test-automation-lead | $2.37 | 34,015 | 750k | 3.1M | 80.3% |

## Orchestrator (lead thread) composition

Lead: $2.37 — overhead incl. stages is 41% of the batch · real work 34,015 · cache 3.1M read / 750k write · hit rate 80.3%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.31 | 9,371 | 112k | 101k | 45.7% |
| gate | $0.46 | 12,691 | 123k | 944k | 87.7% |
| report | $0.39 | 13,644 | 120k | 222k | 63.3% |
| other | $0.68 | 19,961 | 232k | 443k | 64.0% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-4924 | $6.06 | 107,549 | 72,513 | 1.5M | 12.7M | 14,428,043 | 88.5% | 69.7% |
