# Test Case: Chat – Search Icon Opens Search Input, Partial/Full Queries Filter, Result Opens, Modules Panel Toggles

## Metadata
- **TMS ID**: ELITEA-2162 (also covers the already-extended sibling ELITEA-2464 steps; see Automation Hints)
- **Priority**: l2 (high) -> `@pytest.mark.p1`
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`), headless python-playwright probes with target storage state; batch `chat-search-3136`
- **Analyst**: qa-engineer (analyst slot) — supersedes `l2_chat-search-and-modules-panel_ELITEA-2162.md` and `lextend_..._ELITEA-2464.md` (2026-08, local-UI era; kept as history)
- **Status**: ready-for-automation
- **Why not already-covered/extend-existing**: the spec `automation/tests/ui/chat/test_chat_search_and_modules_panel.py` was DELETED from main by `3fcc1478` ("remove unstable UI tests (new/blocked/flaky)"). No spec on origin/main asserts search-open/filter/open-result or the Modules toggles of this case. Its last body is recoverable: `git show 3fcc1478^:automation/tests/ui/chat/test_chat_search_and_modules_panel.py` (reuse, but see drifts below that made it stale).

## Preconditions
- Authenticated (`auth_state`). Create a conversation inline via `conversation_api.create_conversation(f"AutomationUnique{uuid4().hex[:8]}")` (POST `/api/v2/elitea_core/conversations/prompt_lib/{project}` -> 201, returns `id`); delete in `finally` via `delete_conversation(int(id))`. Do not use the generic `conversation_id` fixture (name lacks "un").

## Test Steps (all executed live on STAGE2)
1. Navigate to `/chat`; dismiss release/platform banner if present (`ChatPage.dismiss_platform_release_banner_if_present`). Verify `conversation-search-button` visible.
2. Click it. Verify `conversation-search-input` visible AND focused (observed focused=True), `conversation-search-clear-button` visible. Do NOT assert the conversation list disappears on click alone: before typing the list is still rendered (observed 1 item row) — case text "folder list replaced" is imprecise (clarification, already filed in the earlier AFS as #1114).
3. Type partial query `un` (`press_sequentially`, debounce ~500 ms; wait on `GET .../folder/prompt_lib/{pid}?...query=un&grouped=true`). Verify `chat-conversation-item-{id}` of the created conversation visible. Do not assert an exact count (shared env may hold other "un" matches; on STAGE2 it happened to be 1).
4. Replace with the full generated name (triple-click then type). Verify exactly 1 `chat-conversation-item-*` row and it is the created one (observed 1/1).
5. Click the row. Verify URL `/chat/{id}?name=...` (observed `https://stage2.elitea.ai/app/chat/490?name=AutomationUnique22c30f22`), search input still visible (True).
6. Click `plus-menu-button`. Verify the six items exist: `chat-attach-menuitem-button`, `internal-tools-menuitem`, `agents-menuitem`, `pipelines-menuitem`, `toolkits-menuitem`, `mcps-menuitem` (each count 1). Then **click** (not hover — product changed; existing `ChatPage.open_internal_tools_menu()` already clicks) `internal-tools-menuitem`. Verify `[data-testid^="modules-toggle-"]` switches visible.
7. Toggle `image_generation` on then off (`click_module_toggle`, force click). After each: checked state flips (False->True->False) and `toast-message` text `Modules configuration updated` (lowercase u; case text says "Updated" — clarification #1115 stands).
8. Repeat for the remaining toggles present on the target (see drift). For each: state flips, success toast, no error toast, then restore.
9. Close the panel via `ChatPage.close_modules_panel()` (outside click; Escape does not close — per prior live finding, not re-verified). Verify toggle count 0 and `message_input` visible/enabled. Observed: outside click -> 0 switches.

## Live drift the implementer must handle (important)
- **Toggle set differs per env.** STAGE2 renders **9** toggles in this order: `image_generation, data_analysis, elitea_builder, ask_user, planner, pyodide, swarm, lazy_tools_mode, web_search`. `ChatPage.MODULE_TOGGLE_ORDER` (10 keys: internal_mcp, skill_builder, project_context_builder, ...) matches DEV-ish ordering, NOT STAGE2 (`elitea_builder` and `web_search` present; `internal_mcp`, `skill_builder`, `project_context_builder` absent). Do NOT hardcode `len(MODULE_TOGGLE_ORDER)`/order for this case: enumerate the rendered `modules-toggle-*` switches at runtime, assert the always-present core (`image_generation`, `data_analysis`, `planner`, `pyodide`, `swarm`, `lazy_tools_mode`, `ask_user`) are among them, and iterate every rendered toggle for steps 7-8. Note: case text lists 7 names (incl. "Agents & Pipeline Builder"); live names have changed — case-text drift, not a defect. Flag to lead as a question: confirm the env-specific list is expected.
- Toast container `toast-message` can hold several toasts (all_inner_texts returned 2 after two toggles) — assert with `to_have_text` on a unique/first or use `ChatPage.get_toast_alert("success")` as the earlier spec did.
- Console errors: none observed.

## Coverage Map
| Case element | Expected | Covered by | Disposition |
|---|---|---|---|
| Precond: conversation with unique name | exists | Preconditions (API create) | asserted |
| 1 click magnifier | input shows, X appears, list replaced | step 2 | asserted input+X; "list replaced" = clarification (#1114) |
| 2 type 'un' | filtered, non-matching hidden | step 3 | asserted (created row visible; no exact count) |
| 3 type full name | only matching shown | step 4 | asserted (count 1) |
| 4 click result | opens; URL updates; input remains | step 5 | asserted |
| 5 + then Modules | panel with toggles | step 6 | asserted (click mechanism; toggle list env-specific) |
| 6 Image creation on/off + toast | state flips; toast | step 7 | asserted (toast lowercase "updated" — clarification) |
| 7 Data Analysis + others | all toggle, toast each | step 8 | asserted for every rendered toggle |
| 8 close panel | conversation view restored | step 9 | asserted |
Axis 2 additions: six-item plus-menu check (carried from the 2464 extension); no error toast per toggle.

## Concrete Handles (verified on STAGE2)
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| testid | `conversation-search-button` | - | testid on STAGE2 ✓ (`ChatPage.search_conversations_button`) |
| testid | `conversation-search-input` | - | testid on STAGE2 ✓ |
| testid | `conversation-search-clear-button` | - | testid on STAGE2 ✓ (count 1) |
| testid | `chat-conversation-item-{id}` | - | testid on STAGE2 ✓ (`CONVERSATION_ITEM`) |
| testid | `plus-menu-button`, `internal-tools-menuitem`, `agents-/pipelines-/toolkits-/mcps-menuitem`, `chat-attach-menuitem-button` | - | testid on STAGE2 ✓ |
| testid | `modules-toggle-{tool_key}` (prefix `modules-toggle-`) | - | testid on STAGE2 ✓ |
| testid | `toast-message` | - | testid on STAGE2 ✓ |
All page-object fields/methods already exist in `automation/pages/chat_page.py` (`open_search_conversations_button`, `type_conversation_search_query`, `get_conversation_item(_rows)`, `click_conversation_item`, `wait_for_conversation_url`, `open_internal_tools_menu`, `click_module_toggle`, `is_module_toggle_checked`, `close_modules_panel`, `get_module_toggle_switches`). No new locators needed; zero locator debt added.

## Network
- `GET /api/v2/elitea_core/folder/prompt_lib/{pid}?sort_by=updated_at&sort_order=desc&query=<q>&grouped=true` after debounce (observed query=un, query=unique).
- Toggle persists via conversation PUT; wait on toast, not sleep.

## Known Defects / Blocked
None.

## Automation Hints
- Markers: `@pytest.mark.p1`, `chat`, `regression`, `ui`. TMS pair: `@pytest.mark.tms("ELITEA-2162")` + `@allure.issue(<ELITEA-2162 case blob URL>)`. ELITEA-2464 (Modules panel sibling) overlaps steps 5-8: if it is analysed in this same unit/batch, tag both ids as the removed spec did; otherwise ELITEA-2162 only.
- The removed spec was flagged `pytest.mark.new` and stale on DEV drift (hover->click, toggle set); rewrite steps 6-8 per above.
