# Test Case: Chat – Move Conversation Between Two Folders via Move To Menu

## Metadata
- **TMS ID**: ELITEA-2141
- **Priority**: l3 (case `medium` -> `@pytest.mark.p2`)
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`), 2026-12-04, private project 100
- **User set**: `${TEST_USER}` (auth_state fixture)
- **Status**: ready-for-automation
- **surface_key**: `chat-conversation-context-menu`
- **Analyst**: qa-engineer. Live-executed via a scratch pytest run on the existing `ChatPage` methods (seed 2 folders + 1 conversation via API, move into folder A via UI, move A -> B via UI).

## Neighbours checked (not coverage)
- `automation/tests/ui/chat/test_chat_move_conversation_back_to_list.py` (ELITEA-2139) already drives conversation -> folder as SETUP only and asserts back-to-list; no spec on main asserts folder-to-folder move. ELITEA-2135/2137 AFS (to-existing / to-new folder from the ungrouped list) differ in steps (start in a date group). Not already-covered; not extend (no merged spec for folder-A -> folder-B). Sibling 2135/2137 are same-batch/other-batch units, so no extend target.
- The case's 2135-style setup move (list -> folder A) is the same click path as ELITEA-2139's setup; reuse its helper sequence.

## Preconditions
- Logged in. Test creates its own data (do NOT use the case's "New folder_edited"/"New folder5" shared names): two folders `src_<ts>` and `tgt_<ts>` via `chat.create_folder_via_api(name)` (returns id), one conversation via `conversation_api.create_conversation(name)["id"]`.
- Conversation must be unpinned (Move to is disabled when pinned).

## Test Data
| Field | Value |
|---|---|
| Source folder | `src_<ts>` (API-created; case text: "New folder_edited") |
| Target folder | `tgt_<ts>` (API-created; case text: "New folder5") |
| Conversation | `conv_<ts>` (API-created) |

## Handles Reference (all existing ChatPage members, verified live on STAGE2)
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| testid | `chat-folder-item-{id}` (`data-expanded`) via `chat.get_folder_item(id)` | - | testid on STAGE2 ✓ |
| testid | `chat-conversation-item-{id}` | - | testid on STAGE2 ✓ |
| testid | `chat-move-to-create-folder-menuitem`, `chat-move-to-back-to-list-menuitem` | - | testid on STAGE2 ✓ |
| testid | `chat-move-to-folder-{id}-menuitem` via `chat.get_move_to_folder_item(id)`; current folder's item has `aria-disabled="true"` | - | testid on STAGE2 ✓ |
| testid | `toast-message` via `chat.toast_message` | - | testid on STAGE2 ✓ |
Methods reused: `open_conversation_context_menu`, `click_move_to_and_wait_for_submenu` (retries activation click, #1117), `select_move_to_folder`, `is_folder_expanded`, `expand_folder`, `is_conversation_in_folder`, `is_conversation_removed_from_folder`, `delete_folder_via_api`, `delete_conversation_via_api`. No new locators needed.

## Test Steps
Setup. Seed 2 folders + conversation; reload; move conversation into `src` via UI (open menu -> Move to -> `select_move_to_folder(src)`). Wait for the toast to become VISIBLE first, then to detach (count 0) - checking count 0 right after the click passes vacuously before the toast mounts and later reads the setup toast (observed live: the "second" toast read returned the first move's text).
1. Folder `src` shows the conversation (it is already `data-expanded="true"` after the move; click only if not expanded). Verify `is_conversation_in_folder(src, conv)`.
2. Hover/click the conversation's 3-dot menu, click Move to (use the retrying helper, #1117: hover never opens the submenu; single click flaky). Verify submenu lists Create folder, Back to the list, `tgt` (enabled) and `src` (`aria-disabled="true"`, live-observed).
3. Click `tgt` item. Verify toast text `Chat moved to "<tgt name>" folder successfully` (quotes included; case text omits the quotes - clarification, live is contract).
4. Verify conversation no longer in `src` (`is_conversation_removed_from_folder(src, conv)` True).
5. Verify `tgt` is expanded (`data-expanded="true"` already after move; expand only if not) and `is_conversation_in_folder(tgt, conv)` True.
Observed: console clean on the flow; REMOVED=True; target expanded=True with conversation inside.

## Expected Results
Conversation leaves source folder and appears in the target folder; success toast with the target name.

## Coverage Map
### Axis 1
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Pre: two folders, one with a conversation | - | Setup | API seed + UI move | asserted (self-seeded, not shared names) |
| 1 Expand folder with conversation | Conversation visible | Step 1 | `is_conversation_in_folder` | asserted |
| 2 Hover, 3-dot, Move to | Submenu shows all folders | Step 2 | submenu items incl. disabled current folder | asserted; "hover" is click per #1117 (clarification) |
| 3 Select other folder | Toast `Chat moved to New folder5 folder successfully` | Step 3 | toast text with quotes | asserted (quote drift = clarification) |
| 4 Not in source | Removed | Step 4 | removed-from-folder | asserted |
| 5 In target | Inside | Step 5 | in-folder | asserted |
### Axis 2
- Current folder's submenu item `aria-disabled="true"` - added: live-observed, proves submenu offers only other folders.
- Setup-toast detach ordering - added: avoids stale-toast false read (observed).

## Cleanup
`finally`: delete both folders (`delete_folder_via_api`) and the conversation (`delete_conversation_via_api`), each in its own try/except-log.

## Markers
`@pytest.mark.tms("ELITEA-2141")` + `@allure.issue(<case file blob/main URL>, "onetest-ai Test Case link")`, p2, chat, regression.
