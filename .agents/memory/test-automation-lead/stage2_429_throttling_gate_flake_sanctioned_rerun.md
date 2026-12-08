---
name: STAGE2 429 throttling flakes gate runs — rerun policy sanctioned per spec
description: ELITEA-4741 (#3185/#3196): ~1/3 STAGE2 runs 429 on app bootstrap calls before any assertion; human sanctioned @pytest.mark.flaky(reruns=3) for the named cause
type: project
---
2026-12-07 ELITEA-4741: 429s hit the app's own load calls and the create POST on STAGE2 (not test-generated). Human answered #3196: sanction the named-cause rerun marker. Filter pure "status of 429" console noise in the spec; keep other console errors failing. Workflow default haiku slots (merge/triage/report) 403 on this team — pass mergeModel/reporterModel/triageModel "sonnet". Park as question first, add the marker only after the human sanctions it.
