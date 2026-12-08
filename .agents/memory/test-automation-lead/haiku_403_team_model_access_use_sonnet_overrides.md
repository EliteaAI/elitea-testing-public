---
name: haiku 403 on triage/merge/report slots
description: batch-build's default haiku slots fail 403 "team not allowed" on this factory; pass triageModel/mergeModel/reporterModel "sonnet" and resume.
---
2026-12-08 (#3207): batch-build triage/merge/report agents defaulted to haiku -> 403. Fix: resume the run with `mergeModel`, `reporterModel`, `triageModel` = "sonnet" (resume cache missed, full rerun ~8 min). Also .venv lacks pytest-rerunfailures; gate worked anyway.
