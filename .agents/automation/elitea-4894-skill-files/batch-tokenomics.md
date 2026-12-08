# Batch tokenomics — elitea-4894-skill-files

Generated: 2026-12-08T15:07:35.165Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 153,635 | 0.8% | fresh prompt tokens, full price |
| real work: output | 98,011 | 0.5% | generated tokens — the most expensive kind |
| cache write | 2,578,098 | 13.7% | context stored for reuse (~1.25× input price) |
| cache read | 15,925,507 | 84.9% | context replayed from cache (~0.1× input price) |
| **total** | **18,755,251** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 85.4%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~73.4% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~29.2% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 153,635 | 98,011 | 2.6M | 15.9M | 18,755,251 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 18,755,251 tokens · $9.33 · 1.4h active · 18 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $4.39 | 132,631 | 1.1M | 8.9M | 88.1% |
| qa-engineer | $2.87 | 90,265 | 738k | 5.5M | 87.3% |
| test-automation-lead | $2.07 | 28,750 | 720k | 1.6M | 67.7% |

## Orchestrator (lead thread) composition

Lead: $2.07 — overhead incl. stages is 40% of the batch · real work 28,750 · cache 1.6M read / 720k write · hit rate 67.7%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.31 | 9,325 | 112k | 101k | 45.7% |
| gate | $0.46 | 11,892 | 121k | 1.1M | 89.1% |
| report | $0.42 | 15,981 | 123k | 224k | 62.9% |
| other | $0.45 | 13,007 | 122k | 823k | 86.3% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-4894 | $5.62 | 97,006 | 75,685 | 1.4M | 12.2M | 13,721,711 | 89.2% | 73.2% |
