---
name: haiku model 403 in batch workflows — pass sonnet overrides
description: On this host the team cannot access haiku; batch-build's triage/merge/report slots fail with 403 unless overridden
type: feedback
---
batch-build defaults triage/merge/reporter to haiku → 403 "team not allowed to access model". Resume the run with `triageModel/mergeModel/reporterModel: "sonnet"` (resumeFromRunId works). Seen on ELITEA-4894 (2026-12-08).
Also: a gate red of 1/4 on a decoration-timing assertion → batch-stabilize (wait helper), re-gate 3/3 green.
