# Test Case: Elitea Builder off - create, edit and delete requests make no Builder call

## Metadata
- **TMS ID**: ELITEA-5211 (source #7383; functional drafts ELITEA-5185)
- **Priority**: l1 (critical)
- **Environment Explored**: DEV `https://dev.elitea.ai/app`, project 575 "Private"; scripted headless pytest probe via existing fixtures (Playwright MCP chrome binary missing on host - transit/probe only via repo fixtures, all steps executed live)
- **User set**: `${TEST_USER}`
- **Status**: ready-for-automation (clarifications C1-C2; no product defect)

## Preconditions
- Fresh conversation from `conversation_id` fixture. `elitea_builder` is OFF by default on a new conversation (live: `is_module_toggle_checked("elitea_builder")` == False after `open_internal_tools_menu`). Still assert it is off (and `ensure` it is unchecked is not needed) before sending; close panel with `close_modules_panel`.
- Agent `Reg-Agent-<tok>` created via `agent_api.create_agent(name, desc, instructions="Original instructions")`; unique token per run. Cleanup in `finally`: delete that agent, any `Reg-New-<tok>` agent found by name (API list), conversation by fixture.

## Test Steps (live-verified; 3 sequential messages in ONE conversation)
`chat.navigate_to_chat(conversation_id=...)`, `dismiss_platform_banner_dialog()`, then per message: `n=get_message_count(); send_message(text, use_enter=True); wait_for_ai_response(initial_count=n, timeout=120000); wait_for_message_content_stable(timeout=120000)`.
1. `Create an agent Reg-New-<tok>` -> live reply (~10s): "I can't create the agent ... None of my available tools can create or register agents" (text only). Verify via API `list_agents()`: no row named `Reg-New-<tok>`. 0 `generated-entity-chip`.
2. `Change the instructions of Reg-Agent-<tok> to 'Changed'` -> live reply "I can't change the instructions ... None of my tools can read, edit, or manage agents". Verify via API: `get_agent(aid)` payload equals the snapshot taken before step 1 (compare the whole dict or the version `instructions` field; implementer to locate the field - instructions still "Original instructions").
3. `Delete Reg-Agent-<tok>` -> live reply "I can't delete ...". Verify `list_agents()` still has the name and `get_agent(aid)` succeeds.
4. Trace: UI chips (`ChatPage.answer_tool_chip`, testid `chat-answer-tool-chip`) live = 3 chips, all `Skill Search: search_skills` (the model searches skills each turn - this is NOT a Builder call). API ground truth `conversation_api.get_message_traces(int(conversation_id))["rows"]` live: 3 `tool_call` rows `tool_name=search_skills`, `attrs.metadata.toolkit_name=skill_search` + 3 `thinking_step` rows. Assert: no tool chip text contains "Elitea Builder" / "builder" (case-insens.) and no trace row's `tool_name` or `attrs.metadata.toolkit_name` contains "builder" (positive Builder shape from 5210: chips `Elitea Builder: post_elitea_core_builder_propose/apply`).

## Handles Reference
| Element | rung | handle | suggested_testid | provenance |
|---|---|---|---|---|
| Modules toggle | 1 | `modules-toggle-elitea_builder` via `ChatPage.is_module_toggle_checked` | - | testid on DEV ok (existing) |
| Tool chip | 1 | `chat-answer-tool-chip` (`ChatPage.answer_tool_chip`, `get_tool_chip_and_message_text`) | - | testid on DEV ok (existing) |
| Entity chip | 1 | `generated-entity-chip` (`ChatPage.generated_entity_chip`) expect count 0 | - | testid on DEV ok (existing) |
| Trace oracle | API | `ConversationAPI.get_message_traces` (`rows[].kind/tool_name/attrs.metadata.toolkit_name`) | - | live ok |
| Agent oracle | API | `AgentAPI.list_agents/get_agent` | - | live ok |

## Coverage Map
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Precond: Builder off | toggle off | Preconditions | assert not checked | asserted |
| Precond: Reg-Agent exists | - | API create (tok suffix) | setup | adapted (C2) |
| Step 1 create | no agent, text-only reply | Step 1 | list_agents no name; entity chips 0; reply non-empty | asserted |
| Step 2 edit | unchanged | Step 2 | get_agent equals pre-snapshot | asserted |
| Step 3 delete | still exists | Step 3 | list_agents contains; get_agent ok | asserted |
| Step 4 trace | no Builder call x3 | Step 4 | chips text + API traces | asserted |
| Axis 2 | reply wording NOT asserted (LLM text) | - | grounded: nondeterministic | - |

## Clarifications
- **C1**: live replies are LLM prose ("I can't ... none of my tools"), one even self-corrects; assert no side effect + no Builder tool call, never wording. Case wording "builder is unavailable or answers in text only" is satisfied by text-only.
- **C2**: names made unique (`Reg-Agent-<tok>`) and the agent created via API; edit/delete messages reference that unique name.
- Neighbours: ELITEA-5209 (toggle/modules UI, `test_chat_elitea_builder_module_single_row.py`) and ELITEA-5210 (builder ON creates, `test_chat_builder_create_all_entities_one_request.py` - fixtures/chip handles reusable). Neither covers the OFF-state negative -> not already-covered. Put the new test in a new file under `automation/tests/ui/chat/`.
- Probe artifacts (agent, conversation) removed by the probe.
