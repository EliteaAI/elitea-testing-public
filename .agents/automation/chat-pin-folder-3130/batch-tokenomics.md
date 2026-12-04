# Batch tokenomics — chat-pin-folder-3130

Generated: 2026-12-04T02:53:13.772Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5, <synthetic>  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 96,027 | 1.2% | fresh prompt tokens, full price |
| real work: output | 36,629 | 0.5% | generated tokens — the most expensive kind |
| cache write | 1,391,603 | 17.2% | context stored for reuse (~1.25× input price) |
| cache read | 6,550,143 | 81.1% | context replayed from cache (~0.1× input price) |
| **total** | **8,074,402** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 81.5%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~69.0% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~24.5% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 96,027 | 36,629 | 1.4M | 6.6M | 8,074,402 |
| <synthetic> | 0 | 0 | 0 | 0 | 0 |
**Total: 8,074,402 tokens · $4.69 · 0.4h active · 12 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-engineer | $2.07 | 59,753 | 615k | 2.9M | 81.4% |
| qa-engineer | $1.58 | 50,922 | 462k | 2.0M | 80.4% |
| test-automation-lead | $1.04 | 21,981 | 315k | 1.6M | 83.1% |

## Orchestrator (lead thread) composition

Lead: $1.04 — overhead incl. stages is 46% of the batch · real work 21,981 · cache 1.6M read / 315k write · hit rate 83.1%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## By stage (overhead)

| stage | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| triage | $0.32 | 9,518 | 112k | 213k | 63.8% |
| gate | $0.41 | 11,110 | 121k | 701k | 84.4% |
| report | $0.37 | 12,170 | 117k | 220k | 63.6% |

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2152 | $2.55 | 52,910 | 24,967 | 727k | 3.8M | 4,594,913 | 82.9% | 56.9% |
