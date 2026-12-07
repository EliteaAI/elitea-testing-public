# Test Case: Chat – Left Panel Order Verified After Multiple Pin Actions

## Metadata
- **TMS ID**: ELITEA-2159
- **Priority**: l3 (case `priority: medium` -> `@pytest.mark.p3`)
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`), project 100; scripted pytest probe (page objects + target storage state), headless
- **User set**: `${TEST_USER}`
- **Analyst**: qa-engineer
- **Status**: ready-for-automation
- **surface_key**: `chat-sidebar-pin-ordering`

Neighbour check (not coverage): `test_chat_pinned_order_above_unpinned.py` (ELITEA-2151, on main) asserts the same 4-tier Y-order, but pins the FOLDER via API and only the conversation via UI. 2159's own steps 1-2 are two UI "Pin on top" actions (folder dot-menu AND conversation 3-dot menu) followed by the order check, and add the explicit "no pinned conversation above a pinned folder" assertion. Different actions, so not already-covered; extension of 2151 not chosen (2151 is a different case's test; sharing assertions risks masking). Implementer may reuse the `_assert_four_tier_order` approach (copy or lift to a shared helper), but this is a fresh spec.

## Preconditions
- Logged in. Test seeds its own data (case: "at least one folder and one ungrouped conversation").

## Test Data (generate-per-test, API; teardown in `finally`)
- `folder_pin` and `folder_plain`: `chat.create_folder_via_api(name)`.
- `conv_pin` and `conv_plain`: `conversation_api.create_conversation(name)["id"]` (ungrouped, land in Today).
- `page.reload()` + `wait_for_page_load()` + `dismiss_platform_banner_dialog()` after seeding.
- Teardown: `conversation_api.delete_conversation`, `chat.delete_folder_via_api`.

## Test Steps
1. Folder: `chat.open_folder_menu(folder_pin)`; menu labels are `['New chat','Rename','Pin on top','Delete']`; click `chat.folder_menu_pin_item`.
   - Verify `expect(chat.get_folder_pin_button(folder_pin)).to_have_count(1)`; `folder_plain` has count 0.
2. Conversation: `chat.open_conversation_context_menu(conv_pin)`, `chat.click_conversation_menu_item("pin")`.
   - Verify `data-pinned="true"` on `get_conversation_item(conv_pin)` and `get_pin_icon(conv_pin)` count 1 (`conv_plain`: `data-pinned="false"`).
3. Panel order, top-to-bottom by bounding-box Y (observed live STAGE2, identical after reload):
   `chat-conversation-group-header-pinned` (299) -> `folder_pin` (335) -> `conv_pin` (371) -> `folder_plain` (415) -> `chat-conversation-group-header-today` (523) -> `conv_plain` (559).
   Assert strictly increasing Y over that sequence.
4. No unpinned item above a pinned item of the same type: Y(folder_pin) < Y(folder_plain); Y(conv_pin) < Y(today header) < Y(conv_plain). Also max Y of pinned items < min Y of unpinned items.
5. No pinned conversation above pinned folders: Y(folder_pin) < Y(conv_pin). Strengthen: pin a SECOND folder is optional; the single-pair check is sufficient. Reload and re-assert steps 3-5 (server-persisted). Assert no error toast (`get_toast_alert("error")` count 0).

## Expected Results
Pinned folders, then pinned conversations, then unpinned folders, then unpinned conversations under a Today header; unchanged after reload; no error toasts.

## Concrete Handles Reference

| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| testid | `chat-folder-item-{id}` (`get_folder_item`) | - | testid on STAGE2 ✓ |
| testid | `chat-folder-pin-button` scoped in folder row (`get_folder_pin_button`) | - | testid on STAGE2 ✓ (1 pinned / 0 unpinned) |
| existing | folder dot-menu `open_folder_menu` + `folder_menu_pin_item` ("Pin on top") | existing | existing ChatPage API (used by 2152) |
| testid | `chat-conversation-item-{id}` + `data-pinned` (`get_conversation_item`) | - | testid on STAGE2 ✓ |
| testid | `chat-pin-icon` in conv item (`get_pin_icon`) | - | testid on STAGE2 ✓ |
| testid | `chat-conversation-group-header-pinned` / `-today` (`get_conversation_group_header`) | - | testid on STAGE2 ✓ |
| existing | `open_conversation_context_menu`, `click_conversation_menu_item("pin")` | existing | existing ChatPage API (2149/2151) |

No new page-object declarations needed.

## Coverage Map

### Axis 1
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Precond: >=1 folder, >=1 ungrouped conv | - | Setup | API-seeded | asserted |
| 1 Pin folder via Pin on top | Folder in pinned section | Step 1 | pin button count + Y below pinned header | asserted |
| 2 Pin ungrouped conv via Pin on top | Conv in pinned conv section | Step 2 | data-pinned + pin icon | asserted |
| 3 Panel order pinned folders, pinned convs, unpinned folders, unpinned convs by Today/This Week/Older | Order correct | Step 3 | Y sequence | asserted (Today only; This Week/Older cannot be seeded - clarification) |
| 4 No unpinned above pinned of same type | Maintained | Step 4 | Y comparisons | asserted |
| 5 No pinned conv above pinned folders | Folders first | Step 5 | Y(folder_pin) < Y(conv_pin) | asserted |

### Axis 2
- Reload re-assert: proves server persistence.
- Error-toast check: Pass criterion "without errors".

## Side channels
No error toasts; no failures in probe. Cleanup deletes succeeded.

## Known Defects
None. Case text says "pinned folders (pin icon)" sections; live UI renders ONE "Pinned" group header containing pinned folders then pinned conversations (case-text nuance, not a defect).
