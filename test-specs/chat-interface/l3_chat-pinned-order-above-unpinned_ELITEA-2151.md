# Test Case: Chat – Pinned Conversation Appears Above Unpinned Folders and Conversations

## Metadata
- **TMS ID**: ELITEA-2151
- **Priority**: l3 (case `priority: medium` -> `@pytest.mark.p3`, as ELITEA-2152/2153)
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`), project `${ELITEA_PROJECT_ID}` (100); scripted python-playwright probe with target storage state
- **User set**: `${TEST_USER}`
- **Analyst**: qa-engineer
- **Status**: ready-for-automation
- **surface_key**: `chat-sidebar-pin-ordering`

Neighbour check (not coverage): `test_pin_conversation.py` (ELITEA-2149) asserts only a 2-tier order (pinned conv above the "Today" heading) and explicitly states the 4-tier order is NOT live-verified. `test_chat_pin_folder_via_pin_on_top.py` (2152) / `test_chat_unpin_pinned_folder.py` (2153) assert folder-vs-folder order only. No merged spec asserts pinned folders > pinned conversations > unpinned folders > unpinned conversations together, so this is a fresh spec (not already-covered, not extend).

## Preconditions
- Logged in. Test seeds its own data (case says "at least one pinned and one unpinned item" - satisfy deterministically, and include BOTH folder tiers).
- A conversation can be pinned via menu only if it is NOT inside a folder (use ungrouped ones).

## Test Data (generate-per-test, API; teardown in `finally`)
- `folder_pinned` and `folder_unpinned`: `chat.create_folder_via_api(name)`; pin `folder_pinned` with `chat.pin_folder_via_api(id)` (same PATCH the UI issues).
- `conv_pinned` and `conv_unpinned`: `conversation_api.create_conversation(name)` (ungrouped, land in Today). Create `conv_unpinned` AFTER or before - order irrelevant.
- Reload the page after API seeding (sidebar only reflects API changes after reload).
- Teardown: `conversation_api.delete_conversation`, `chat.delete_folder_via_api`.

## Test Steps
1. Hover `conv_pinned`, open its 3-dot menu, click "Pin on top" (`chat.open_conversation_context_menu(id)`, `chat.click_conversation_menu_item("pin")`).
   - Verify: `chat.is_conversation_pinned(conv_pinned)` (`data-pinned="true"`) and `get_pin_icon(conv_pinned)` count 1 (observed live: pinned conv carries `data-pinned="true"`, unpinned `"false"`).
2. Read the sidebar DOM order of the four tiers and assert top-to-bottom (live-observed, identical before and after reload):
   `chat-conversation-group-header-pinned` -> `chat-folder-item-{folder_pinned}` -> `chat-conversation-item-{conv_pinned}` -> `chat-folder-item-{folder_unpinned}` -> `chat-conversation-group-header-today` -> `chat-conversation-item-{conv_unpinned}`.
   - Verify via bounding-box Y: y(folder_pinned) < y(conv_pinned) < y(folder_unpinned) < y(today heading) < y(conv_unpinned). Observed Y on STAGE2: 335 / 371 / 415 / 451 / 487 (pinned header 299).
3. Verify no pinned item below any unpinned item: max Y of pinned items {folder_pinned, conv_pinned} < min Y of unpinned items {folder_unpinned, today heading, conv_unpinned}. Reload and re-assert (order persists server-side).

## Expected Results
Pinned folders, pinned conversations, unpinned folders, unpinned date-grouped conversations, strictly in that order; pinned items persist above after reload. No console errors / error toasts.

## Concrete Handles Reference

| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| testid | `chat-folder-item-{id}` (`ChatPage.get_folder_item`) | - | testid on STAGE2 ✓ |
| testid | `chat-folder-pin-button` scoped in folder row (`get_folder_pin_button`) | - | testid on STAGE2 ✓ (1 in pinned folder, 0 in unpinned) |
| testid | `chat-conversation-item-{id}` + attr `data-pinned` (`get_conversation_item`, `is_conversation_pinned`) | - | testid on STAGE2 ✓ |
| testid | `chat-pin-icon` scoped in conv item (`get_pin_icon`) | - | testid on STAGE2 ✓ |
| testid | `chat-conversation-group-header-today` (`get_conversation_group_header("today")`) | - | testid on STAGE2 ✓ |
| testid | `chat-conversation-group-header-pinned` (same `CONVERSATION_GROUP_HEADER` template, `.format("pinned")`) - optional first-tier anchor | - | testid on STAGE2 ✓ (new use of template; no new declaration needed) |
| ladder | conversation menu "pin" item (`click_conversation_menu_item("pin")`) | existing | existing ChatPage API (ELITEA-2149) |

All page-object methods already exist; at most a small helper to return Y of a testid is needed (use bounding_box on existing Locators; DOM-order JS via `FOLDER_ITEMS`-style wait as in 2153 is acceptable).

## Coverage Map

### Axis 1
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Precond: ≥1 pinned + ≥1 unpinned item | - | Setup | seeded via API (both folder and conv tiers) | asserted |
| 1 Pin a conversation via Pin on top | Appears in pinned section | Step 1 | data-pinned + pin icon | asserted |
| 2 Order: pinned folders, pinned convs, unpinned folders, unpinned convs by Today/This Week/Older | Order matches | Step 2 | Y-order of 4 tiers; only "Today" group exists for fresh data (This Week/Older not seeded: cannot create backdated conversations) | asserted (Today only) - clarification: Week/Older sub-grouping not exercised |
| 3 No pinned item below any unpinned item | Ordering correct | Step 3 | max pinned Y < min unpinned Y, repeated after reload | asserted |

### Axis 2
- Reload re-assert in Step 3 - proves order is server-persisted, not optimistic UI state.
- Console/error-toast check - Pass/Fail criterion "without errors".

## Side channels
No console errors observed during the probe; conv pin issued no error toast. Cleanup deletes returned 204.

## Known Defects
None. Case text note: ELITEA-2149 AFS records a "Pinned" group header; on STAGE2 it is `chat-conversation-group-header-pinned` and contains the pinned folders AND pinned conversations (single section) - pinned folders precede pinned conversations inside it.

Evidence: `test-results/screenshots/ELITEA-2151-order.png`
