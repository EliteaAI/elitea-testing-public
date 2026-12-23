# Batch tokenomics — adjust-elitea-2356

Generated: 2026-12-23T16:27:43.478Z  ·  sessions: 1  ·  models: 1_eu.anthropic.claude-sonnet-5-5  ·  companion of batch-report (delivery view)

## Composition — where the tokens went

| kind | tokens | share | what it is |
|---|---|---|---|
| real work: input | 32,568 | 1.0% | fresh prompt tokens, full price |
| real work: output | 21,152 | 0.7% | generated tokens — the most expensive kind |
| cache write | 374,929 | 11.8% | context stored for reuse (~1.25× input price) |
| cache read | 2,755,241 | 86.5% | context replayed from cache (~0.1× input price) |
| **total** | **3,183,890** | 100% | raw sum — dominated by the cheapest kind |

**Cache hit rate: 87.1%** — share of all prompt tokens replayed from cache versus processed fresh (input + cache write are the fresh processing).
**Cache savings: ~75.4% of prompt cost** — what the same prompt volume would have cost uncached (all tokens at 1× input price) versus as billed (write 1.25×, read 0.1×).
**Cache-read cost share: ~31.2% of spend** (public-list ratios: in 1× / out 5× / write 1.25× / read 0.1×) — the dollar-weighted view the cross-factory dataset reports.

## By model

| model | input | output | cache write | cache read | total |
|---|---|---|---|---|---|
| 1_eu.anthropic.claude-sonnet-5-5 | 32,568 | 21,152 | 375k | 2.8M | 3,183,890 |
**Total: 3,183,890 tokens · $1.49 · 0.1h active · 2 dispatches** — judge by composition and hit rate, not by the big number.

## By role

| role | cost | real work | cache write | cache read | hit rate |
|---|---|---|---|---|---|
| test-automation-lead | $0.58 | 19,775 | 130k | 1.5M | 91.2% |
| test-automation-engineer | $0.57 | 19,638 | 147k | 917k | 85.3% |
| qa-engineer | $0.34 | 14,307 | 98k | 365k | 77.1% |

## Orchestrator (lead thread) composition

Lead: $0.58 — overhead incl. stages is 39% of the batch · real work 19,775 · cache 1.5M read / 130k write · hit rate 91.2%
A high lead share with a high hit rate is orchestration overhead working as designed (context replayed per turn), not runaway spend.

## Per case (direct; clustered cases are an even split)

| case | cost | input | output | cache write | cache read | total | hit rate | share |
|---|---|---|---|---|---|---|---|---|
| ELITEA-2356 | $0.91 | 21,443 | 12,502 | 245k | 1.3M | 1,560,401 | 82.8% | 49.0% |
