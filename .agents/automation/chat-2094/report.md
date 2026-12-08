# Batch chat-2094

Base: main | PR unit: trunk | Integration branch: none

**Totals:** already-covered: 1

| Case | Outcome | Note |
|---|---|---|
| ELITEA-2094 | already-covered | Strict subset of ELITEA-2455, merged to main in `automation/tests/ui/chat/test_new_conversation_add_participants.py` (commit 8b713c60): same flow (new chat, add agent/pipeline/toolkit/MCP, distinct icons, no dupes, send Hi, persistence, misconfigured MCP warning), same page objects and expected results. Citations are in the lcovered AFS. I ran that spec live on STAGE2. It fails at line 97 because th... [clipped; full text in the unit's receipt under .agents/automation/_returns/] |

AFS: `test-specs/chat-interface/lcovered_new-conversation-add-agent-pipeline-toolkit-mcp-participants_ELITEA-2094.md`

## Findings

### defect
- `automation/tests/ui/chat/test_new_conversation_add_participants.py:97` — The covering spec asserts attach_files_button contains '10 left'. On STAGE2 the button reads only 'Attach Files', so the test fails there. It passes with that line removed. This looks like env drift between DEV and STAGE2 (the 2455 AFS recorded the counter on DEV), so the spec likely needs an adjust-automated-test pass for STAGE2. The counter is not par... [clipped; full text in the unit's receipt under .agents/automation/_returns/]

### note
- The artifact bucket fixture teardown logs a 404 on bucket delete on STAGE2. This is a known leak and is unrelated to the case.

## Gate

Gate: none (null) — no gate run, no timings recorded.

Quality flags: none | Quota halted: no | Expected red: none | Parked: none
