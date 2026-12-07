# Traceability AFS (already-covered): Chat - New conversation with Agent, Pipeline, Toolkit, MCP participants

## Metadata
- **TMS ID**: ELITEA-2094
- **Status**: **already-covered**
- **Analyst**: qa-engineer, batch `chat-2094`; target STAGE2 (`https://stage2.elitea.ai/app`)
- **Covering spec (merged to main, 8b713c60)**: `automation/tests/ui/chat/test_new_conversation_add_participants.py` (`test_new_conversation_add_four_participant_types`, ELITEA-2455), AFS `test-specs/chat-interface/l1_new-conversation-add-agent-pipeline-toolkit-mcp-participants_ELITEA-2455.md`

## Dedup proof (case step -> covering assertion)
| 2094 step | Covered at |
|---|---|
| 1 new chat, panel empty | spec:79-93 (greeting, no `chat-participant-row-*`, no section headers) |
| 2 Agents -> select -> AGENTS | spec:104-115 |
| 3 Pipelines -> select -> PIPELINES | spec:117-126 |
| 4 Toolkits toggle -> TOOLKITS | spec:139-150 |
| 5 MCPs toggle -> MCPS | spec:139-155 |
| 6 four sections visible (+ order) | spec:157-159, 177 |
| 7 distinct icons per type | spec:165-168 (4 pre-send), 187 (5 post-send incl. MCP) |
| 8 no duplicates | spec:161-162, 179-183 |
| 9 send "Hi", conversation created | spec:170-175 |
| 10 participants persist under sections | spec:176-184 |
| 11 misconfigured -> warning | spec:189-196 (disconnected MCP, "Server is disconnected", exactly one) |

Behavioural equivalence: 2094's flow is a strict subset of 2455's (2455 additionally checks plus-menu contents and Skills). Same observables, same expected results, same page objects.

## Clarifications (case-text drift, not defects)
- Step 9 "owner icon added to PARTICIPANTS": the USERS/owner row is not rendered in a private project (`!isPrivateProject` gate); same disposition as 2455 case step 18. Not asserted anywhere.
- Warning colour is amber, not "yellow"; presence + text asserted.
- Icons are not robot/flowchart/wrench/plugin by name; asserted pairwise distinct via SVG path signature.

## Live execution (STAGE2, 2026-12-03)
Ran the covering spec: it FAILS at spec:97 (`attach_files_button` to_contain_text "10 left"): STAGE2 renders only "Attach Files" with no counter (2455 AFS recorded the counter on DEV). With that single line removed (scratch copy, deleted), the whole flow passes (1 passed), confirming all 2094 observables on STAGE2. Possible env drift (DEV vs STAGE2 release build) in the covering spec, not part of 2094; flagged to lead.
