---
name: haiku 403 on this team — override merge/reporter/triage models
description: batch-build default haiku slots fail 403 here; pass mergeModel/reporterModel/triageModel "sonnet"
type: feedback
---
Seen 2026-12-03 (chat-2131): team may only access its allowed models; haiku slots (triage, merge, report) failed 403 and parked the unit as "merge agent failed". Fix: pass `mergeModel`,`reporterModel`,`triageModel`: "sonnet" in batch-build args. Resume with changed args re-ran from scratch (cache miss) — cheap for a batch of one.
Also: Playwright MCP chrome missing at /opt/google/chrome/chrome on this host.
