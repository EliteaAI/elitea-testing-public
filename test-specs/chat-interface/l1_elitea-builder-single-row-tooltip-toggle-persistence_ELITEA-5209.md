# Test Case: Elitea Builder module — single row, tooltip, toggle persistence in all module lists

## Metadata
- **TMS ID**: ELITEA-5209 (source #7383; supersedes the 5181/5182/5183 drafts)
- **Priority**: l1 (critical)
- **Environment Explored**: DEV `https://dev.elitea.ai/app` (EliteaUI ref `origin/main`), scripted headless chromium probes (Playwright MCP chrome binary missing in sandbox)
- **User set**: `${TEST_USER}` (MCP exposure visible)
- **Status**: ready-for-automation (steps 1-5; step 6 and the "Toolkits & Indexes" clause are out of reach, see Blocked Steps)

## Preconditions
- `${TEST_USER}` authenticated via `auth_state`; MCP exposure on (default on DEV: Elitea Builder row renders).
- Fresh conversation seeded via `ConversationAPI.create_conversation("autotest_5209_<uuid>")` (new conversations have NO `internal_tools` key; builder initially OFF, verified). Open it at `/chat/<id>`. Delete in `finally`.
- Fresh agent via the `agent_id` fixture (for the agent-editor list).
- Dismiss platform release banner (`platform-banner-close`) before clicking.

## Test Steps (live-verified)
1. `plus-menu-button` -> `internal-tools-menuitem` (label "Modules"). Chat panel rows = `modules-row-<key>` x9, order: image_generation, data_analysis, **elitea_builder**, ask_user, planner, pyodide, swarm, lazy_tools_mode, web_search. Exactly one `modules-row-elitea_builder` (title "Elitea Builder"); zero `modules-row-skill_builder|project_context_builder|internal_mcp`; no row titled Skill Builder / Project Context Builder / "Agent & Pipeline Builder".
2. Tooltip. In the CHAT panel there is NO (i) icon: the description is inline text in the row (`modules-row-elitea_builder` inner_text = "Elitea Builder\n<description>"). The (i) icon + hover tooltip exists in the AGENT editor dropdown (`agent-add-modules-button` -> `agent-modules-menu`; row `agent-module-menu-item-elitea_builder`, `[data-info-tooltip]` count 1; hover shows `[role=tooltip]` with the text). Live text: **"Create and edit agents, pipelines, skills, project context and other project settings from the chat."** (EliteaUI `internalTools.constants.js` ELITEA_BUILDER infoTooltip). Assert the live text (see clarification F1).
3. Lists: (a) chat panel (step 1); (b) agent editor Modules dropdown (`AgentDetailPage.open_modules_menu`, `module_menu_item_keys()` = elitea_builder first of 11, once; no skill_builder/project_context_builder/internal_mcp); (c) Settings -> General -> Default Modules `/settings/project-general` (`default-modules-section`; rows have no testids; row text "Elitea Builder\n<description>" appears once; bare `input[role=switch]`).
4. Chat panel: click `modules-toggle-elitea_builder` (use `ChatPage.click_module_toggle` / `ensure_module_toggle_checked`; panel stays open, close via `close_modules_panel`). Toast "Modules configuration updated". Then `ConversationAPI.get_conversation(id)["meta"]["internal_tools"] == ["elitea_builder"]` (exactly one occurrence; assert `"internal_mcp"`, `"skill_builder"`, `"project_context_builder"` not in it). Requests: `PUT /api/v2/elitea_core/conversation/prompt_lib/<pid>/<id>` 200 (after POST select_conversation).
5. Toggle off -> toast again -> GET: `meta.internal_tools == []` (key kept as empty list, not absent: assert no builder key in the list). To verify "other modules unchanged": switch one other module (e.g. `ask_user`) on first, then builder on/off, and assert `ask_user` still in the list and `internal_tools == ["ask_user"]` after off. Allow the previous toast to clear between toggles (existing `_toggle_round_trip` pattern in test_chat_search_open_result_modules_panel.py).
6. NOT automatable here (see Blocked Steps).

## Handles Reference
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| testid | `[data-testid="plus-menu-button"]` | - | testid on DEV ✓ (existing ChatPage) |
| testid | `[data-testid="internal-tools-menuitem"]` | - | testid on DEV ✓ |
| testid | `modules-row-<key>` (li, role=menuitemcheckbox, aria-checked) | - | testid on DEV ✓ (ModuleRow.jsx) — NOT yet in ChatPage; add UPPER_CASE template const |
| testid | `modules-toggle-<key>` (input role=switch) | - | testid on DEV ✓ (ChatPage.MODULES_TOGGLE_SWITCH exists) |
| testid | `agent-add-modules-button`, `agent-modules-menu`, `agent-module-menu-item-<key>`, `agent-canvas-tools-toggle-<key>` | - | testid on DEV ✓ (AgentDetailPage existing) |
| css | `[data-info-tooltip]` scoped in agent row | `agent-module-menu-item-info-icon-{}` | ladder — existing ScopedLocator `modules_menu_item_info_icon`, unique per row ✓ |
| testid | `[data-testid="default-modules-section"]` | - | testid on DEV ✓ (_surface settings-default-modules); rows: scope text via `get_by_text("Elitea Builder", exact=True)` within section — ladder, unique ✓, hint `settings-default-modules-elitea-builder-row` |
| role | `[role=tooltip]` | - | ladder, appears on hover only (2 tooltip nodes on agent page: tab list + the text one; assert text via `to_contain_text`/filter has_text) |
| API | `GET /api/v2/elitea_core/conversation/prompt_lib/<pid>/<id>` -> `meta.internal_tools` | - | `ConversationAPI.get_conversation` ✓ |

Existing: `ChatPage.INTERNAL_TOOLS` enums in `pages/internal_tools.py` are STALE ("Agent & Pipeline Builder" in ChatInternalTool; no Elitea Builder) — implementer should not rely on them; key off testids.

## Coverage Map
| Case element | Expected | Covered by | Where | Disposition |
|---|---|---|---|---|
| S1 Open chat -> + -> Modules | one Elitea Builder row, no Skill/Project Context Builder rows | Step 1 | chat panel | covered |
| S2 Hover info icon | tooltip text | Step 2 | agent editor (chat has no icon) | covered, text updated (F1), chat location clarification (F2) |
| S3 agent editor MODULES | one entry, no old | Step 3b | agent dropdown | covered |
| S3 Settings DEFAULT MODULES | one entry | Step 3c | settings page | covered |
| S3 Toolkits & Indexes internal tools | one entry | - | - | blocked/clarification (F3) |
| S4 on -> GET | internal_tools has internal_mcp once, no legacy key | Step 4 | API | covered, key is now `elitea_builder` (F4) |
| S5 off -> GET | no builder key; others unchanged | Step 5 | API | covered |
| S6 user w/o MCP exposure | not shown anywhere | - | - | blocked (F5) |
| Precondition #7278 fixed | - | implicit | - | n/a |
Axis 2 (beyond case): rows count/order not asserted exactly (web_search availability varies); legacy-key absence asserted for the 3 removed names (grounded in EliteaUI builder tests).

## Blocked Steps
- Step 6: needs a user without MCP exposure; there is no such user in `.env.test`, and the flag (`platform_settings.mcp_exposure_enabled` / `mcp_in_menu_enabled`, hook `useMcpVisibility`) is platform-wide admin config — must not be flipped on shared DEV. Implementer: omit, list as out-of-scope in Run Report. Possible future: seeded second user.
- Toolkits & Indexes clause: no internal-tools list found on the Toolkits & Indexes page (`/toolkits/all` redirects to `/toolkits/create` on an empty project; create picker lists "Elitea ..." toolkit types, no Elitea Builder/module entries; `useAvailableInternalTools` is consumed only by chat plus menu, agent ApplicationTools, pipeline tools section, Default Modules settings). Probably means the pipeline editor Tools section / agent Tools list; asked as question.

## Findings
- F1 clarification: tooltip text drifted. Case: "...skills and project context from the chat."; live adds "and other project settings". Assert live text.
- F2 clarification: chat Modules panel has inline description, no (i) hover icon; hover tooltip is on agent editor.
- F3 question: which surface is "Toolkits & Indexes internal tools"?
- F4 clarification: stored key is `elitea_builder` (case says `internal_mcp`); off state stores `[]`, not absent key.
- Defects: none. Console/network side channels: PUT conversation 200, no errors in probe output.
