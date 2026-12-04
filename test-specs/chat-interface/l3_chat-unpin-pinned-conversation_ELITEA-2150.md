# Test Case: Chat – Unpin a Pinned Conversation

## Metadata
- **TMS ID**: ELITEA-2150 (priority `medium` -> l3; module chat-interface)
- **Snapshot**: `.agents/automation/chat-unpin-3128/cases/ELITEA-2150.md`
- **Environment Explored**: STAGE2 `https://stage2.elitea.ai/app`, `${TEST_USER}`, private project (`settings.elitea_project_id`)
- **Analyst**: qa-engineer
- **Status**: ready-for-automation
- **Tool**: scripted Python Playwright probe via existing `ChatPage` (headless; probe deleted). Transit (API seeding, nav) worked, no regression seen.

## Neighbours checked (reuse, not coverage)
- `test_pin_conversation.py` (ELITEA-2149) pins via "Pin on top" and asserts `data-pinned`, pin icon, group move; never clicks "Unpin". Not coverage.
- `test_chat_pinned_order_above_unpinned.py` (ELITEA-2151) pins a conversation via UI; same seeding recipe reusable.
- `test_chat_unpin_pinned_folder.py` (ELITEA-2153) is the folder analogue; different object (folder). Sibling, not coverage.
- All required ChatPage helpers already exist: `open_conversation_context_menu`, `click_conversation_menu_item("pin")`, `get_conversation_menu_item`, `is_conversation_pinned`, `get_pin_icon`, `is_conversation_in_group`, `get_conversation_group_header`. No page-object change needed.

## Preconditions / Data
- Seed via API: `conversation_api.create_conversation(f"autotest_2150_<ts>")["id"]` (target) plus a second unpinned sibling `autotest_2150_sib_<ts>` (keeps "Today" header deterministic; optional).
- Pin the target through the UI (Setup step): open menu, click `pin` item; wait `is_conversation_pinned`. (No API pin helper exists; the UI pin is 2149's proven flow. Do not rely on a guessed POST endpoint.) Conversation must NOT be in a folder.
- Teardown in `finally`: `delete_conversation` for both.

## Steps (executed live)
| # | Action | Observed |
|---|--------|----------|
| 0 | Setup: pin target via UI | `data-pinned="true"`, `chat-pin-icon` count 1 (pin icon before = 1) |
| 1a | Hover item, click 3-dot (`open_conversation_context_menu`) | Menu shows 7 items (rename, move-to, playback, export, share, pin, delete); the `chat-conversation-menu-pin-menuitem` label reads **"Unpin"** while pinned |
| 1b | Click `pin` menuitem | One `DELETE /api/v2/social/pin/prompt_lib/{project}/conversation/{id}` -> 204; no error toast; no success toast |
| 1c | Pinned state | `data-pinned="false"`; item renders in Today group (`is_conversation_in_group(id,"today")` True); pinned header (`chat-conversation-group-header-pinned`) count 0 |
| 2 | Pin icon | `chat-pin-icon` inside item count 0 |
| 3 | Date group | Back under "Today" (conversation created today; created-today is the appropriate group). Newer than sibling? Target created 2nd, sorted above sibling (y 335 vs 371) |
| 4 | Reload | still `data-pinned="false"`, still in Today, no pinned header: persisted |

## Concrete Handles
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `chat-conversation-item-{id}` (`get_conversation_item`), attr `data-pinned` | - | testid on STAGE2 ✓ |
| 1 | `conversation-menu-menu-button` via `open_conversation_context_menu` | - | testid on STAGE2 ✓ |
| 1 | `chat-conversation-menu-pin-menuitem` (`get_conversation_menu_item("pin")`), text "Unpin" when pinned / "Pin on top" when not | - | testid on STAGE2 ✓ |
| 1 | `chat-pin-icon` scoped in item (`get_pin_icon`) | - | testid on STAGE2 ✓ |
| 1 | `chat-conversation-group-header-today` / `-pinned` (`get_conversation_group_header`) | - | testid on STAGE2 ✓ |

## Gotchas for the implementer
- The same menu item testid (`pin`) toggles; assert its text is "Unpin" BEFORE clicking, and "Pin on top" when reopened afterwards.
- No toast on unpin; observables are `data-pinned`, icon count, group membership. Assert no error toast (`get_toast_alert("error")` count 0).
- Group assertion: use `is_conversation_in_group(id, "today")` with a wait; do not compare absolute Y.
- Use `expect(...).to_have_attribute("data-pinned","false")` / `to_have_count(0)` condition waits, no sleeps.

## Coverage Map
| Case element | Expected | Covered by | Disposition |
|---|---|---|---|
| Precond: pinned conversation exists | pinned | UI pin in setup; data-pinned=true | covered |
| Step 1 | removed from pinned section | menu "Unpin", DELETE 204; pinned header gone; data-pinned=false | covered |
| Step 2 | pin icon gone | `chat-pin-icon` count 0 | covered |
| Step 3 | reappears in date group | `is_conversation_in_group(id,"today")` | covered |
Axis 2: menu label "Unpin" pre-click; persistence after reload; no error toast.

## Known Defects
None.

## Clarifications
- "Appropriate date group" for a freshly created conversation = Today; older groups need aged data and are not asserted.
