# Batch tokenomics — chat-mention-click-3143

Generated: 2026-12-04T12:44:22.193Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 136,752 | 1.2% | fresh prompt tokens, full price |
| real work: output | 53,662 | 0.5% | generated tokens — the most expensive kind |
| cache write | 2,294,752 | 19.7% | context stored for reuse (~1.25× input price) |
| cache read | 9,192,330 | 78.7% | context replayed from cache (~0.1× input price) |
| **total** | **11,677,496** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 79.1%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~66.2% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~21.9% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 136,752 | 53,662 | 2.3M | 9.2M | 11,677,496 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 11,677,496 tokens · $7.48 · 1.0h active · 16 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $3.53 | 95,266 | 1.1M | 4.3M | 78.9% |
| qa-engineer | $2.10 | 65,351 | 628k | 2.5M | 78.6% |
| test-automation-lead | $1.86 | 29,797 | 585k | 2.4M | 79.9% |

## Orchestrator (lead thread) composition

Lead: $1.86 — overhead incl. stages is 55% of the batch · real work 29,797 · cache 2.4M read / 585k write · hit rate 79.9%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.33 | 9,661 | 111k | 212k | 63.9% |
| gate | $0.42 | 11,026 | 120k | 815k | 86.3% |
| report | $0.38 | 13,228 | 119k | 221k | 63.4% |
| other | $1.15 | 25,940 | 358k | 1.4M | 78.8% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2173 | $3.35 | 72,457 | 28,305 | 1.0M | 4.1M | 5,238,623 | 79.4% | 44.9% |
