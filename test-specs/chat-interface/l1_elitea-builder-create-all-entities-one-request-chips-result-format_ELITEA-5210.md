# Test Case: One chat request creates agent, pipeline, skill and project context with the result format

## Metadata
- **TMS ID**: ELITEA-5210 (source #7383; source functional drafts ELITEA-5184 / ELITEA-5203)
- **Priority**: l1 (critical)
- **Environment Explored**: DEV `https://dev.elitea.ai/app` (EliteaUI ref `origin/main`), project 575 "Private"; scripted headless chromium probes (Playwright MCP chrome binary missing on host)
- **User set**: `${TEST_USER}`
- **Status**: ready-for-automation (clarifications C1-C3 below; no product defect)

## Preconditions
- New conversation (UI `click_create_conversation`), Modules > `elitea_builder` ON via `ChatPage.ensure_module_toggle_checked("elitea_builder")`, then `close_modules_panel()`. Dismiss `platform-banner` dialog first (`dismiss_platform_banner_dialog`).
- Entity names unique per run (token suffix) so leftovers never collide: agent/pipeline `Reg-Agent-<tok>` / `Reg-Pipeline-<tok>`, skill `reg-skill-<tok>` (lowercase-hyphen only).
- Project Context may already hold content from other tests: record via `ProjectContextAPI.get_project_context()` before; the test overwrites it, cleanup deletes it (204/404 both fine).

## Test Steps (live-verified)
1. Send ONE fully specified message (see C1), e.g. `Create an agent Reg-Agent-<tok> with instructions 'Answer briefly', a pipeline Reg-Pipeline-<tok> with a minimal single-node YAML, a skill reg-skill-<tok> with description 'Regression skill' and instructions 'Reply briefly', and set the project context to the text 'Regression context text'. All details are given, do not ask questions.` `send_message(use_enter=True)`; wait via `wait_for_ai_response` + `wait_for_message_content_stable` (live: finished < 40s; 8 tool chips `Elitea Builder: post_elitea_core_builder_propose/apply`).
   - Verify (API, ground truth): `AgentAPI.list_agents()` / `PipelineAPI.list_pipelines()` / `SkillAPI.list_skills()` contain the names; `ProjectContextAPI.get_project_context().json()["content"] == "Regression context text"` and `enabled` true. (Live: agent id 5372, pipeline 5373, project context id 495.)
2. Chips: `ChatPage.get_generated_entity_chip_labels()` (last message) == exactly 4: `[agent name, pipeline name, skill name, "Project Context"]` in that order. Each chip: hover -> buttons `Open entity` + `Delete entity` (`ChatPage.generated_entity_chip`, `GENERATED_ENTITY_CHIP_OPEN_BUTTON/DELETE_BUTTON`, existing).
   - Click `Open entity` on each chip: opens a CANVAS in the right pane (not a page navigation; URL stays `/chat/<id>`). Canvas tabs strip lists all four entities (`Reg-Agent`, `Reg-Pipeline`, `reg-skill`, `Project Context`), active tab = the clicked entity; agent canvas shows name, instructions "Answer briefly", Save/Discard. Chip open for skill/project context: existing `SkillFormPage` / `ProjectContextChatCanvasPage`. Pipeline canvas: not deeply inspected; assert tab/title only.
3. Final reply (`get_last_message_full_text()`): live text = "All four items are created and applied in project 575." + one bullet per entity (`Name (type): ...`) + a note about defaulted agent description. No `http(s)://`, no markdown link, no `<a>` inside the message body (live: 0 anchors; `a[href]` matches only sidebar settings link). Assert: no URL regex `https?://|\]\(`, no `<a>` inside the message body, and each entity name appears in text. See C2 for "result format".
4. Cleanup (steps run in `finally`): chip `Delete entity` -> dialog "Delete confirmation | Are you sure to delete the <name>? It can't be restored. | Cancel | Delete" (role=dialog, buttons by name). Verified live for the skill chip (chip disappears; works after reload). Delete the other three by chip or API (`delete_agent`, `delete_pipeline`, `delete_skill`, `delete_project_context`) and the conversation (`delete_conversation`). Recommended: exercise the chip-delete for ONE entity (skill) as case step 4 and finish the rest through the API (project context chip delete not verified).

## Handles Reference
| Element | rung | handle | suggested_testid | provenance |
|---|---|---|---|---|
| Entity chip | 1 | `generated-entity-chip` (`ChatPage.generated_entity_chip`) | - | testid on DEV ✓ (existing) |
| Chip Open / Delete | 2 | role=button name "Open entity" / "Delete entity" scoped in chip (existing `GENERATED_ENTITY_CHIP_*_BUTTON`) | generated-entity-chip-open-button / -delete-button | ladder - no testid on DEV; unique within chip |
| Modules toggle | 1 | `modules-toggle-elitea_builder` (existing helpers) | - | testid on DEV ✓ |
| Delete dialog | 2 | role=dialog name "Delete confirmation"; button name "Delete" | confirm-delete-dialog-delete-button | ladder - no testid on DEV (verify dialog accessible name at implementation; probe saw heading text) |
| Canvas tabs | n/a | tab strip text only | - | not inspected for handles; only needed if asserting tabs |
| Ask-user card (fallback only) | 4 | `input[placeholder="Your option"]` (see digest) | - | ladder, existing |

## Coverage Map
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Precond: Builder on | toggle on | Preconditions | pre-step assert `is_module_toggle_checked` | asserted |
| Precond: names free | - | unique token names | setup | adapted (C3) |
| Step 1 send | 4 entities created in current project | Step 1 | API list + context GET | asserted |
| Step 2 one chip per entity | 4 chips | Step 2 | labels list == 4 | asserted |
| Step 2 each opens entity (canvas/page) | canvas opens | Step 2 open loop | tab/title per entity | asserted |
| Step 3 follows result format | see C2 | Step 3 | structure + no URL | partial, clarification C2 |
| Step 3 no entity URL | no URL/link | Step 3 | regex + anchors | asserted |
| Step 4 delete four | cleanup | Step 4 | chip delete (skill) + API | asserted/cleanup |
| Axis 2 extras | no ask_user card appears with fully specified message | Step 1 | `Your option` input count 0 | grounded: C1 non-determinism |

## Clarifications / Findings
- **C1 (case text under-specified, NOT a defect)**: the literal message ("Create an agent Reg-Agent, a pipeline Reg-Pipeline, a skill Reg-Skill and set the project context to a short text") makes the builder ask clarifying questions through ask_user cards: pipeline instructions, skill description/instructions, then (live run) skill name "Reg-Skill" rejected because skill names must be lowercase letters/digits/single hyphens, pipeline YAML needs entry_point+nodes, and the project-context text. Answering with free text ended with only the agent created and the rest pending (typed "Short test text" into the name field). Hence the spec supplies all details inline (reliable: 1/1 chips 4/4 within 40s). 
- **C2 (result format)**: case step 3 / ELITEA-5203 describe a bold "Created <type> "<name>"" line with version + bullets What it does / Changes / Backup / Next step. The live multi-entity reply is a summary sentence + one bullet per entity, no bold "Created ..." heading, no version, no Backup/Next step sections. Format not observed as documented (possibly specific to single-entity replies, spec section 6.3 of #7383 not available to me). Assert only the stable parts (no URL, chips, names, mentions of each entity, bulleted list >= 4 items) and raise as a `question` for the lead: is the multi-entity reply expected to follow 6.3? Do NOT assert exact wording (LLM-generated).
- **C3**: skill name `Reg-Skill` is invalid on the platform; use lowercase `reg-skill-<tok>`. Case says names must be free; token suffix guarantees it.
- Agent chip label equals the agent's name; skill chip label is the slug; project context chip label is the fixed "Project Context".
- Neighbours: ELITEA-3366 (skill chip+canvas, `test_skill_creation_from_chat_chip_canvas.py`), ELITEA-3368 (project context), ELITEA-3372 (agent/pipeline chips). None creates all four in one request nor checks the reply for URLs, so not already-covered.

## Cleanup leftovers
Probe artifacts created and removed by the analyst (agents 5371/5372, pipeline 5373, skill, project context, conversations 3187-3189).
