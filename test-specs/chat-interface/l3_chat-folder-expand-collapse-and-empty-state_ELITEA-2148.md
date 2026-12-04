# Test Case: Chat - Folder Displays Conversations When Expanded, Empty State When Empty

## Metadata
- **TMS ID**: ELITEA-2148
- **Linked Story**: none (`requirements: []`)
- **Priority**: l3 (case `priority: medium` -> `@pytest.mark.p2`, same mapping as ELITEA-2135/2137)
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`), UI ref `release/2.0.9`, private project `${ELITEA_PROJECT_ID}`
- **User set**: `${TEST_USER}` (auth_state / storage state)
- **Analyst**: qa-engineer
- **Status**: ready-for-automation
- **surface_key**: `chat-folder-list`

## Preconditions
- Logged in. Test seeds its own data (API) and deletes it in teardown: one folder holding one conversation, one empty folder.

## Test Data (generate-per-test)
- `full_folder`: `ChatPage.create_folder_via_api("autotest_2148_full_<ts>")`
- `empty_folder`: `ChatPage.create_folder_via_api("autotest_2148_empty_<ts>")`
- `conv`: `conversation_api.create_conversation("autotest_2148_conv_<ts>")["id"]`, then `chat.move_conversation_to_folder_via_api(conv_id, full_folder)`
- Seed, then reload the page (`navigate_to_chat`, `wait_for_page_load`, `dismiss_platform_banner_dialog`) so the sidebar renders them.
- Teardown: `delete_folder_via_api` for both (try/finally), delete the conversation.

## Handles Reference (verified live on STAGE2, 2026-12-04; all existing ChatPage members)
| element | rung | handle | suggested_testid | provenance |
|---|---|---|---|---|
| folder row | 1 | `ChatPage.FOLDER_ITEM` / `get_folder_item(id)` -> `[data-testid="chat-folder-item-{id}"]`, attr `data-expanded` "true"/"false" | n/a | testid on STAGE2 |
| folder toggle | 1 | `ChatPage.toggle_folder(id)` (clicks `chat-folder-icon` inside the row) | n/a | testid on STAGE2 |
| conversation in folder | 1 | `row.locator(ChatPage.CONVERSATION_ITEM.format(conv_id))` | n/a | testid on STAGE2 |
| empty-state text | 1 | `row.locator(ChatPage.FOLDER_EMPTY_STATE)` -> `chat-folder-empty-state` | n/a | testid on STAGE2 |

No new locators needed; no new page-object code expected.

## Test Steps
1. Open Chats (setup above). Locate `full_folder`'s row.
   - Observed: a folder that holds conversations is ALREADY `data-expanded="true"` on load (empty one is `"false"`). So the "click to expand" step must first bring the folder to a known state: if expanded, assert conversation visible; otherwise `toggle_folder` then assert.
   - Verify: `data-expanded="true"` and `chat-conversation-item-{conv_id}` inside the row is visible.
2. `toggle_folder(full_folder)` to collapse.
   - Verify: `data-expanded="false"` and the conversation item is NOT VISIBLE (`expect(...).not_to_be_visible()` / `to_be_hidden`). Do NOT assert count 0: children stay DOM-mounted under MUI Collapse (live: count 1, visible False).
   - Optional round trip: toggle again -> `"true"`, conversation visible again (observed 3 toggles alternate cleanly).
3. `toggle_folder(empty_folder)` to expand it (initial `"false"`).
   - Verify: `data-expanded="true"`, `chat-folder-empty-state` inside the row visible, text matches `No (chats|conversations) added` (live text: **"No chats added"**).
   - Also: before expand the empty-state node is mounted but hidden (count 1, not visible) - assert visibility only.

## Expected Results
Folders with conversations list them when expanded and hide them when collapsed; an empty folder shows the empty-state text when expanded.

## Coverage Map
### Axis 1
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Precondition: one folder with conversations, one empty folder | exist | Setup (API seed) | setup | asserted |
| 1 Click folder with conversations to expand | conversations listed below folder name | step 1 | `data-expanded=true` + conv visible in row | asserted (folder already expanded on load; collapse-then-expand also acceptable) |
| 2 Click folder again to collapse | collapses, conversations hidden | step 2 | `data-expanded=false` + conv not visible | asserted |
| 3 Click folder with no conversations | 'No conversations added' when expanded | step 3 | empty-state visible + regex text | asserted, CLARIFICATION: live text "No chats added" |
| Title: "Displays Conversation Count" | count | - | - | clarification: no count is rendered anywhere in the folder row; title wording only, not asserted |
### Axis 2 (additions)
- Row `data-expanded` state assertion on every toggle - grounds the "expanded/collapsed" claim with a stable state attribute.
- Not-visible (not count 0) on collapse - MUI Collapse keeps children mounted.

## Known Defects / Clarifications (none blocking)
- Case text 'No conversations added' vs live 'No chats added' (same drift ELITEA-2132's spec already tolerates via regex).
- Case title says "Count"; no count is displayed (not a defect; case text imprecise).
- Gotcha: clicking the folder ROW center toggles nothing when the click lands on a nested conversation item - use `toggle_folder` (folder icon), not `get_folder_item(id).click()` (observed: row click did not collapse the expanded folder).

## Neighbour coverage checked (not coverage of this case)
`test_chat_folder_creation_via_header_icon.py` (ELITEA-2132, step 7) asserts the empty state of a freshly created folder after expand, but never a populated folder's expand/collapse; so this case is not already-covered. A family merge is not sensible; implementer may add a new small spec `test_chat_folder_expand_collapse_empty_state.py`.
