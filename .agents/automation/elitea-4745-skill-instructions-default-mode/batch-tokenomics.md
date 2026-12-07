# Batch tokenomics — elitea-4745-skill-instructions-default-mode

Generated: 2026-12-07T19:16:48.329Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 41,657 | 0.5% | fresh prompt tokens, full price |
| real work: output | 40,020 | 0.5% | generated tokens — the most expensive kind |
| cache write | 747,939 | 9.4% | context stored for reuse (~1.25× input price) |
| cache read | 7,141,939 | 89.6% | context replayed from cache (~0.1× input price) |
| **total** | **7,971,555** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 90.0%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~78.7% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~37.8% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 41,657 | 40,020 | 748k | 7.1M | 7,971,555 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 7,971,555 tokens · $3.07 · 0.6h active · 6 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| qa-engineer | $1.28 | 39,526 | 285k | 3.1M | 91.1% |
| test-automation-lead | $0.95 | 20,177 | 302k | 1.1M | 78.2% |
| test-automation-engineer | $0.84 | 21,974 | 161k | 2.9M | 94.5% |

## Orchestrator (lead thread) composition

Lead: $0.95 — overhead incl. stages is 31% of the batch · real work 20,177 · cache 1.1M read / 302k write · hit rate 78.2%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | n/a | 0 | 0 | 0 | n/a |
| report | n/a | 0 | 0 | 0 | n/a |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-4745 | $2.12 | 26,597 | 34,903 | 446k | 6.0M | 6,515,051 | 92.7% | 81.7% |
