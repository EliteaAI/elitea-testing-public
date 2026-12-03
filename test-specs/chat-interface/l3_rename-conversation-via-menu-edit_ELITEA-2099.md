# Test Case: Chat – Conversation Rename – Basic Rename via Edit Option

## Metadata
- **TMS ID**: ELITEA-2099
- **Priority**: l3 (case `priority: medium` -> `@pytest.mark.p2`, same mapping as ELITEA-2149/2135)
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`, EliteaUI `origin/release/2.0.9`), Private project (id 100)
- **User set**: `${TEST_USER}`
- **Status**: ready-for-automation
- **surface_key**: `chat-conversation-context-menu`
- **Analyst**: qa-engineer. Execution via scripted python-playwright probes (Playwright MCP has no Chrome in this container; storage state from `scripts/storage_state.py`).

## Preconditions
- Logged in. The case needs >=1 conversation; **the test seeds its own** (see Test Data) because a clean account has none (STAGE2 Private project showed "Still no chats created").

## Test Data
- `conv_target` - `ConversationAPI.create_conversation("ELITEA-2099 rename <uuid8>")` (fixture `conversation_api`); lands in "Today" group. Delete in `finally` via `delete_conversation(id)`.
- `NEW_NAME = "HI Chat_edited"` (case Test Data; 14 chars, below the name max/validation).

## Test Steps
1. Navigate to `/chat`. **Verify** `chat-conversation-item-{id}` visible (conversations list shown).
2. Hover the item. **Verify** `conversation-menu-menu-button` scoped inside the item is visible.
3. Click the 3-dot button. **Verify** menu items present: `chat-conversation-menu-{rename,move-to,playback,export,pin,delete}-menuitem`; labels live: Rename, Move to, Playback, Export, Share, Pin on top, Delete (7 items on STAGE2, `make-public` not rendered for this private chat). Case's six names all present; "Edit" is now labelled **"Rename"** (see Clarification).
4. Click `chat-conversation-menu-rename-menuitem`. **Verify** the item is replaced by an inline text input (`input[type="text"][autocomplete="off"]`), value pre-filled with the current name (live: `ELITEA2099 probe`).
5. **Verify** the check icon (svg viewBox 0 0 14 10) and the X icon (sibling, svg 16x16) are visible.
6. Clear the input and type `HI Chat_edited` (use `Home`+`Shift+End`+type or `fill`; `fill` worked live). **Verify** input value == `HI Chat_edited`.
7. Click the check icon. **Verify** the editor closes (input count 0) and `chat-conversation-item-{id}` text == `HI Chat_edited`. Network: `PUT /api/v2/elitea_core/conversation/prompt_lib/{project_id}/{id}` -> 200 (live-confirmed).
8. **Verify** no error toast / console errors (0 console errors observed; Enter key also saves, but case says click the check).
9. Navigate away (`/agents`) and back to `/chat`. **Verify** item still reads `HI Chat_edited`; API `get_conversation(id)["name"] == "HI Chat_edited"` (persisted server-side).

## Expected Results
Rename succeeds via the inline editor; the new name shows in the list, with no error, and persists across navigation and in the backend.

## Coverage Map
### Axis 1 - Case coverage
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Precondition: >=1 conversation | - | Setup (API seed) | fixture | asserted |
| 1 Navigate to Chats | list displayed | step 1 | item visible | asserted |
| 2 Hover, 3-dot appears | icon visible | step 2 | button visible after hover | asserted |
| 3 Menu options listed | all options visible | step 3 | each menuitem testid visible | asserted |
| 4 Click Edit | inline input pre-filled | step 4 | input visible, value == original name | asserted (label is "Rename" - clarification) |
| 5 Check + X icons appear | both visible | step 5 | both visible | asserted |
| 6 Clear and type name | name in field | step 6 | input value | asserted |
| 7 Click check | input closes, new name in list | step 7 | editor gone, item text | asserted |
| 8 No error shown | none | step 8 | no error toast, no console error | asserted |
| 9 Navigate away and back | name persists | step 9 | item text after nav | asserted |

### Axis 2 - Analyst additions
- Step 4 asserts pre-filled value == old name - *case says "current name pre-filled"; asserts it concretely.*
- Step 7/9 add API name check (`get_conversation`) - *proves persistence server-side, not only a client cache re-render.*
- PUT response 200 captured via `expect_response` - *independent ground truth for save.*

## Concrete Handles (verified live on STAGE2)
| Element | rung | handle | suggested_testid | provenance |
|---|---|---|---|---|
| Conversation row | 1 | `[data-testid="chat-conversation-item-{id}"]` (`ChatPage.CONVERSATION_ITEM`) | - | testid on STAGE2 ✓ |
| 3-dot button | 1 | `conversation-menu-menu-button` scoped in the row (`ChatPage.CONVERSATION_MENU_BUTTON`, `get_conversation_menu_button`) | - | testid on STAGE2 ✓ (non-unique, scope it) |
| Rename item | 1 | `chat-conversation-menu-rename-menuitem` (`CONVERSATION_MENU_ITEM.format("rename")`) | - | testid on STAGE2 ✓ |
| Other menu items | 1 | `CONVERSATION_MENU_ITEM.format(key)` | - | testid ✓ |
| Inline name input | 4 css | `input[type="text"][autocomplete="off"]` (visible one; unique on /chat while editing - composer textbox is a contenteditable/textarea, hidden file input is `type=file`). While editing, the input is NOT inside `chat-conversation-item-{id}` (the row is swapped out for the editor) so do not scope to the row. | `chat-conversation-name-input` | ladder - no testid on STAGE2 (ConversationItem.jsx `Input.StyledInputEnhancer` has none) |
| Check (save) icon | 4 css/5 xpath | `div:has(> svg[viewBox="0 0 14 10"])` (the `Box onClick={onSave}` wrapper; no aria-label/role/testid) | `chat-conversation-name-confirm-button` | ladder - no testid on STAGE2; unique while editing (live count 1) |
| X (cancel) icon | 4 css | `xpath=following-sibling::div[1]` of the check wrapper (live: count 1, click closes editor, name unchanged); declare as `ScopedLocator`/xpath with `description=` explaining no attrs exist | `chat-conversation-name-cancel-button` | ladder - no testid on STAGE2 |
Note: the folder rename editor already has testids (`chat-folder-name-input/confirm/cancel`, ELITEA-2458) - the conversation editor does not; do not reuse them. No positional picks beyond the declared adjacent-sibling relation; if the reviewer rejects that, raise as a `question` (nothing else distinguishes the icons).

Existing `ChatPage.rename_conversation_via_menu()` (legacy, raw locators in method body, Enter-to-save, matches `has-text("Rename")`) is NOT reusable as-is: it does not click the check icon (step 7) and builds inline locators. Implementer should add class-level declarations and a new method (e.g. `rename_conversation_via_checkmark`); open the menu via `open_conversation_context_menu` / `click_conversation_menu_item("rename")` (ELITEA-2114/2149 helpers).

## Network Behavior
- Save: `PUT /api/v2/elitea_core/conversation/prompt_lib/{project_id}/{conversation_id}` -> 200.
- Page load also posts `select_conversation` and socket.io polling (ignore).

## Known Defects Found During Exploration
None. Source (`ConversationItem.jsx`, release/2.0.9): save enabled only when name valid (`isSaveEnabled`); Enter and check both call `onSave`; click-away or X reverts via `onCloseEdit`.

## Clarification (case-text drift, not a defect)
Case step 3/4 calls the menu option "Edit"; live label (and testid key) is **"Rename"** (`key: chat-conversation-menu-rename`, `label: 'Rename'`). Assert the live label. Case also lists no "Share" item; it exists live - assert the listed ones are present rather than an exact count.

## Blocked Steps
None.

## Cleanup
Delete `conv_target` via API in `finally`.

## Automation Hints
- Markers: `@pytest.mark.tms("ELITEA-2099")` + `@allure.issue(...)` pair; p2 + chat + regression; test file e.g. `tests/ui/chat/test_chat_rename_conversation.py`.
- Sibling pattern: `tests/ui/chat/test_pin_conversation.py` (API-seeded row, menu helpers).
- Wait on element states, no sleeps; hover-reveal of the 3-dot button may need a retry (see memory note on hover flakiness).
