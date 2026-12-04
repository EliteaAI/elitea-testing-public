# Batch tokenomics — chat-pin-from-folder-3133

Generated: 2026-12-04T10:33:25.004Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 95,755 | 1.2% | fresh prompt tokens, full price |
| real work: output | 33,702 | 0.4% | generated tokens — the most expensive kind |
| cache write | 1,416,411 | 17.2% | context stored for reuse (~1.25× input price) |
| cache read | 6,675,865 | 81.2% | context replayed from cache (~0.1× input price) |
| **total** | **8,221,733** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 81.5%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~69.1% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~24.7% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 95,755 | 33,702 | 1.4M | 6.7M | 8,221,733 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 8,221,733 tokens · $4.74 · 0.5h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $2.09 | 59,001 | 608k | 3.3M | 83.5% |
| qa-engineer | $1.69 | 49,551 | 501k | 2.3M | 80.8% |
| test-automation-lead | $0.96 | 20,905 | 308k | 1.1M | 77.7% |

## Orchestrator (lead thread) composition

Lead: $0.96 — overhead incl. stages is 45% of the batch · real work 20,905 · cache 1.1M read / 308k write · hit rate 77.7%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.33 | 9,484 | 112k | 213k | 63.7% |
| gate | $0.45 | 11,561 | 122k | 1.1M | 89.0% |
| report | $0.39 | 12,247 | 117k | 453k | 78.2% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2158 | $2.61 | 52,925 | 22,335 | 757k | 3.8M | 4,662,896 | 82.5% | 56.7% |
