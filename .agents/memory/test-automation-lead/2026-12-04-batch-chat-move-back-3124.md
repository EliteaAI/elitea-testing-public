# 2026-12-04 batch chat-move-back-3124 (ELITEA-2139, card #3124)
- 1 case automated, gate 3/3 green on STAGE2. Landed as one squash commit on main.
- Workflow haiku slots (triage/merge/reporter) 403 on this team's model allowlist: pass `mergeModel/reporterModel/triageModel: "sonnet"` in batch-build args. Resume did not hit cache after arg change.
- Findings: case text outdated (Today group / hover); live toast "Chat moved to ungrouped area successfully"; Move-to submenu needs click (#1117).
