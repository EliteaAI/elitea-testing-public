# Test Case: Chat – Move Conversation Back to the List via Move To Menu

## Metadata
- **TMS ID**: ELITEA-2139
- **Priority**: l3 (case `priority: medium` -> `@pytest.mark.p2`)
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`, project 100) via scratch pytest probe (deleted)
- **User set**: `${TEST_USER}`
- **Status**: ready-for-automation
- **surface_key**: `chat-conversation-context-menu`
- **Neighbours**: `automation/tests/ui/chat/test_chat_move_conversation_to_existing_folder.py` (ELITEA-2135) covers the
  move INTO a folder only; never clicks Back to the list -> NOT covered. Reuse its flow for setup/transit.
  New spec file recommended (different observable); no existing spec to extend for this outcome.

## Preconditions
Test seeds its own state: folder via `chat.create_folder_via_api(name)`, conversation via
`conversation_api.create_conversation(name)["id"]`, then MOVE the conversation into the folder through the UI
(open menu -> `click_move_to_and_wait_for_submenu` -> `select_move_to_folder(fid)`), mirroring 2135 steps 1-3.
That move is setup (its toast is not this case's assertion). Wait for toast to detach before the next menu
interaction (`page.wait_for_selector('[data-testid="toast-message"]', state="detached")`), else the first toast
text is read in step 5.

## Test Steps (all executed live on STAGE2)
1. Navigate to Chats; the folder is already expanded after the move (`chat-folder-item-{fid}` `data-expanded="true"`);
   verify `is_conversation_in_folder(fid, cid)` True. Click the folder only if `is_folder_expanded` is False.
2. `open_conversation_context_menu(cid)`; `click_move_to_and_wait_for_submenu()` (hover does not open it; click
   with retry helper, #1117). Verify submenu: `chat-move-to-create-folder-menuitem` "Create folder",
   `chat-move-to-back-to-list-menuitem` "Back to the list", and `chat-move-to-folder-{fid}-menuitem`
   (renders `aria-disabled="true"` = current folder; optional assertion).
3. Click `chat.move_to_back_to_list_menuitem`. Verify the conversation is gone from the folder:
   `is_conversation_in_folder(fid, cid, timeout=2000)` False (scoped, not page-wide).
4. Verify `is_conversation_in_group(cid, "today")` True (observed True).
5. Verify toast (`chat.toast_message.first`) text exactly `Chat moved to ungrouped area successfully`.
   CLARIFICATION: case says "success toast confirming the move" without text; live text is this.
6. Verify folder still exists: `get_folder_item(fid)` visible (observed visible, `data-expanded="true"`, now empty).

Side channels: console errors none across the whole flow.

## Handles Reference
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `chat-conversation-menu-move-to-menuitem` | - | testid on STAGE2 ✓ |
| 1 | `chat-move-to-back-to-list-menuitem` | - | testid on STAGE2 ✓ (already `ChatPage.move_to_back_to_list_menuitem`) |
| 1 | `chat-move-to-folder-{id}-menuitem` | - | testid on STAGE2 ✓ |
| 1 | `toast-message` | - | testid on STAGE2 ✓ |
| 1 | `chat-folder-item-{id}`, `chat-conversation-item-{id}` | - | testid on STAGE2 ✓ |

Context menu live keys: rename, move-to, playback, export, share, pin, delete.

## Coverage Map
### Axis 1
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Precond: logged in, conversation in folder | - | Setup | API seed + UI move | asserted |
| 1 Expand folder with conversation | Folder expanded; conversation visible | step 1 | in-folder check | asserted |
| 2 Hover/click 3-dot, Move to | Submenu appears | step 2 | submenu items visible | asserted (click, not hover; #1117 retry) |
| 3 Click Back to the list | Removed from folder | step 3 | scoped in-folder False | asserted |
| 4 Appears in Today | In Today | step 4 | is_conversation_in_group | asserted |
| 5 Success toast | Toast shown | step 5 | exact text | asserted (text is clarification) |
| 6 Folder remains | Folder remains | step 6 | folder visible | asserted |
### Axis 2
- Step 1 asserts conversation initially in folder: guards against a vacuous pass of step 3.
- Step 2 asserts the current folder item is aria-disabled: optional, live observed.

## Cleanup
`finally`: `chat.delete_folder_via_api(fid)`, `chat.delete_conversation_via_api(cid)` (as in 2135).
Markers: `@pytest.mark.tms("ELITEA-2139")` + `@allure.issue(<case file blob/main URL>, "onetest-ai Test Case link")`, p2.
No new page-object work required.
