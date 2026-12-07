# Test Case: Chat – Conversation Deletion – Conversation Inside a Folder

## Metadata
- **TMS ID**: ELITEA-2115
- **Priority**: l2 (case priority: medium)
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`, project 100), headless python-playwright probe with target storage state (Playwright MCP chrome missing on host)
- **User set**: `${TEST_USER}`
- **Analyst**: qa-engineer (agent)
- **Status**: ready-for-automation

Neighbours checked (reuse, not coverage): ELITEA-2116 AFS (modal UI; not delete-in-folder), ELITEA-2117 AFS (last conversation overall -> empty chat state), `test_open_existing_conversation_from_folder.py` (ELITEA-2098; seeding pattern and folder handles). No merged spec deletes a conversation through the UI inside a folder. `delete_conversation_via_menu` in ChatPage is page-wide text based (not folder-scoped) - do not use; use the testid flow below.

## Preconditions / Seeding (API, no AI needed)
Private project (`settings.elitea_project_id`). In `try/finally`:
- `chat.create_folder_via_api(f"autotest_2115_{ts}")` -> folder_id
- Two conversations via `POST {api}/elitea_core/conversations/prompt_lib/{pid}` `{"name": ...}` (existing `conversation_api.create_conversation(name)` in `api/client.py:431`, or page.request), then `chat.move_conversation_to_folder_via_api(cid, folder_id)` for each. Two are needed so Step 6 can observe both the "updated" state (1 left) and the "empty" state (0 left). Reload the page after seeding (sidebar needs reload to reflect API moves).
- Cleanup: `delete_conversation_via_api` for each id (ignore 404), `delete_folder_via_api(folder_id)`.

## Steps (live-executed on STAGE2)
1. `chat.get_folder_item(fid)`; folder was auto-expanded on load (`data-expanded="true"`). If not, `toggle_folder(fid)` and expect `data-expanded="true"`. `get_folder_conversation_items(fid)` count 2, each `chat-conversation-item-{id}` visible.
2. Hover item `chat-conversation-item-{id}` (scoped in folder), click `[data-testid="conversation-menu-menu-button"]` scoped in the item. Menu items observed: Rename, Move to, Playback, Export, Share, Pin on top, Delete. `chat-conversation-menu-delete-menuitem` visible.
3. Click Delete -> `delete-confirm-dialog` visible; title LIVE = "Delete confirmation" (case says "Delete conversation?" - case-text drift, see #695 / ELITEA-2116 AFS); message `Are you sure to delete the {name} chat? It can't be restored.` Assert dialog visible and message contains the conversation name; do not hard-assert the stale title.
4. Click `delete-confirm-button` -> dialog hidden; item `chat-conversation-item-{id}` count 0 inside folder; DELETE `/elitea_core/conversation/prompt_lib/{pid}/{id}` fired; success toast "The {name} chat has been successfully deleted." (see memory: success toast always appears). After the first deletion the UI navigated to the remaining conversation (`/chat/{other_id}?name=...`) - the deleted one had been the active one; after deleting the last, URL = `/app/chat`.
5. Folder row `chat-folder-item-{fid}` count 1 / visible after each delete, still `data-expanded="true"`; still present after `page.reload()` (folder persisted server-side).
6. After first delete (1 left): folder shows 1 conversation item (`get_folder_conversation_items` count 1), `chat-folder-empty-state` count 0. After deleting the last: items count 0, `chat-folder-empty-state` visible with text "No chats added" (use `get_folder_empty_state_text`). The folder header shows NO numeric count in either state, so "updated count" in the case is satisfied by the item count / empty state ("or" clause).
Console: no errors during run.

## Coverage Map (Axis 1)
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| 1 expand folder | conversations visible | step 1 | item count 2 + visible | asserted |
| 2 hover + 3-dot | menu has Delete | step 2 | delete menuitem visible | asserted |
| 3 click Delete | confirmation modal | step 3 | dialog visible + message names conv | asserted (title drift -> clarification) |
| 4 confirm | removed from folder | step 4 | item count 0 in folder, DELETE 2xx | asserted |
| 5 folder exists | not deleted | step 5 | folder visible, also after reload | asserted |
| 6 empty/updated count | empty state or count | step 6 | 1 item left; then empty-state "No chats added" | asserted (no numeric count exists) |
| Expected Final State | folder remains | step 5/6 | | asserted |
Axis 2: success toast text (grounded: observed live); no console errors; API GET/reload persistence of folder (guards client-only removal).

## Concrete Handles
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `chat-folder-item-{fid}` (`data-expanded`) | - | testid on STAGE2 (verified); `ChatPage.FOLDER_ITEM`/`get_folder_item` |
| 1 | `chat-folder-icon`, `chat-folder-empty-state` (scoped in folder) | - | testid on STAGE2 (verified); `FOLDER_ICON`, `FOLDER_EMPTY_STATE` |
| 1 | `chat-conversation-item-{id}` scoped in folder | - | verified; `get_folder_conversation_items` |
| 1 | `conversation-menu-menu-button` scoped in item | - | verified; `get_conversation_menu_button` (check it scopes to the in-folder item) |
| 1 | `chat-conversation-menu-delete-menuitem` | - | verified |
| 1 | `delete-confirm-dialog`, `delete-confirm-message`, `delete-confirm-button` | - | verified; `ChatPage.delete_confirm_*` |
No new locators needed. Ladder: all rung 1.

## Clarifications
- Modal title live "Delete confirmation" vs case "Delete conversation?" (same drift as ELITEA-2116, #695).
- Step 6 "updated count": folder UI has no count badge; assert items count/empty state.

## Automation Hints
- Conversation seeding is API-only (fast, no AI wait); reload once after seeding.
- Wait via `expect(...).to_have_count(...)` / `to_be_hidden()`, no sleeps. Deleting the active conversation triggers auto-navigation; do not assert the URL beyond optional `/chat` after the last.
- Do not assert "no toasts"; success toast exists. Assert no `toast-alert[data-severity=error]` if needed.
- Use a short unique name (`autotest_2115_c{n}_{ts}`) to avoid name truncation.
- Markers: p2, chat, regression; `@pytest.mark.tms("ELITEA-2115")` + `@allure.issue` pair (case file chat/ELITEA-2115_*.md).
