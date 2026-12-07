# Test Case: Chat – Pin Conversation Inside Folder by Moving It Out First

## Metadata
- **TMS ID**: ELITEA-2158
- **Priority**: l3 (case `priority: medium` -> `@pytest.mark.p3`)
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`), project 100; scripted pytest probe on existing `ChatPage` methods (probe deleted), headless
- **User set**: `${TEST_USER}`
- **Analyst**: qa-engineer
- **Status**: ready-for-automation
- **surface_key**: `chat-sidebar-pin-ordering`

Neighbour check (not coverage): ELITEA-2139 (`test_chat_move_conversation_back_to_list.py`) proves Move to > Back to the list but never touches "Pin on top"; ELITEA-2149 (`test_pin_conversation.py`) pins an ungrouped conversation and never checks the in-folder disabled state. Combination (disabled in folder -> move out -> enabled -> pin) is new. Not already-covered.

## Preconditions
- Logged in. The test seeds its own folder with one conversation (case: "a folder with at least one conversation exists").

## Test Data (generate-per-test; teardown in `finally`)
- `folder_id = chat.create_folder_via_api(f"autotest_2158_{ts}")`
- `conv_id = conversation_api.create_conversation(f"autotest_2158_c_{ts}")["id"]`; `chat.move_conversation_to_folder_via_api(conv_id, folder_id)`
- `page.reload()` + `wait_for_page_load()` + `dismiss_platform_banner_dialog()` after seeding (sidebar reflects API changes only after reload).
- Teardown: `chat.delete_folder_via_api(folder_id)`, `chat.delete_conversation_via_api(conv_id)`.

## Test Steps (all observed live on STAGE2)
1. Expand the folder if `not chat.is_folder_expanded(folder_id)` (`chat.toggle_folder`). Verify `chat.is_conversation_in_folder(folder_id, conv_id)`. Open `chat.open_conversation_context_menu(conv_id)`; `pin = chat.get_conversation_menu_item("pin")`.
   - **Verify disabled**: `expect(pin).to_have_attribute("aria-disabled", "true")`; text `Pin on top`; computed `pointer-events: none`, `opacity 0.5`; element is an `LI` with class `Mui-disabled` (NO `disabled` DOM attribute). Optional: force-click it -> conversation stays `data-pinned="false"`, menu stays open.
   - Also: `move-to` item has no aria-disabled (enabled) - needed for step 2.
2. `chat.click_move_to_and_wait_for_submenu()` (retry-click helper, #1117), then `chat.move_to_back_to_list_menuitem.click()`.
   - **Verify**: `chat.is_conversation_removed_from_folder(folder_id, conv_id)` True; `chat.is_conversation_in_group(conv_id, "today")` True (case "moves to Today"). Toast `Chat moved to ungrouped area successfully` (same as ELITEA-2139; optional; wait for it to detach before the next menu).
3. `chat.open_conversation_context_menu(conv_id)` (hover Today row, click 3-dot). **Verify** menu visible with 7 labels `Rename, Move to, Playback, Export, Share, Pin on top, Delete` (assert presence of `pin`, not the count).
4. `pin = chat.get_conversation_menu_item("pin")`. **Verify enabled**: `aria-disabled` attribute absent (`expect(pin).not_to_have_attribute("aria-disabled","true")`), `pointer-events: auto`, `opacity 1`.
5. `chat.click_conversation_menu_item("pin")`. **Verify**: `chat.is_conversation_pinned(conv_id)` (`data-pinned="true"`), `chat.get_pin_icon(conv_id)` count 1 (`chat-pin-icon`), `chat.is_conversation_in_group(conv_id, "pinned")` True and in `"today"` False. No toast appears for pin. Survives `page.reload()` (pinned True, in pinned group). Folder still exists (count 1).

## Handles Reference
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `chat-conversation-menu-pin-menuitem` (`get_conversation_menu_item("pin")`) | - | testid on STAGE2 ✓ |
| 1 | `chat-conversation-menu-move-to-menuitem`, `chat-move-to-back-to-list-menuitem` | - | testid on STAGE2 ✓ |
| 1 | `chat-conversation-item-{id}` (`data-pinned`), `chat-pin-icon` (scope inside item), `chat-folder-item-{id}` (`data-expanded`), `chat-conversation-group-header-{today,pinned}` | - | testid on STAGE2 ✓ |
State is read from the ARIA attribute `aria-disabled` on the pin item (the only state signal; no `disabled` attribute, no testid variant). All declared in `ChatPage` already - no new page-object work needed except optionally a tiny helper (`is_conversation_menu_item_disabled(key)` reading `aria-disabled`) which must be a method using the existing `get_conversation_menu_item`, no new locator.

## Coverage Map
| Case element | Expected | Covered by | Disposition |
|---|---|---|---|
| Step 1 | Pin on top disabled | Step 1 aria-disabled=true + force-click no-op | covered |
| Step 2 | Moves to Today | Step 2 removed-from-folder + in "today" group | covered |
| Step 3 | Context menu visible | Step 3 | covered |
| Step 4 | Pin on top enabled | Step 4 aria-disabled absent | covered |
| Step 5 | Moved to pinned section with pin icon | Step 5 data-pinned, chat-pin-icon, pinned group | covered |
| Axis 2 extra | persistence after reload, folder remains | reload check, folder count | grounded: guards a UI-only move |

## Known Defects / Clarifications
- None. Case wording "Move to, select 'Back to the list'" matches live; "Today" group verified. Disabled rule matches `ConversationItem.jsx` (`disabled: isPinned || ...` per prior digest; in-folder disable observed live).

## Automation Hints
- Console errors not captured in probe beyond the run passing; no failures observed. Sibling toast reads need `expect(chat.toast_message).to_have_count(0)` before the next toast assertion.
- Markers: `@pytest.mark.tms("ELITEA-2158")` + `@allure.issue(<case file blob/main URL>)`, p3, feature chat.
