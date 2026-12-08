# Test Case: Chat – Multiple Folders Can Be Pinned Independently

## Metadata
- **TMS ID**: ELITEA-2161 (priority `medium` -> l3; module chat-interface)
- **Snapshot**: `.agents/automation/chat-pin-folders-3135/cases/ELITEA-2161.md`
- **Environment Explored**: STAGE2 `https://stage2.elitea.ai/app`, `${TEST_USER}`, private project (`settings.elitea_project_id`)
- **Analyst**: qa-engineer
- **Status**: ready-for-automation
- **Tool**: scripted Python Playwright probe through `ChatPage` (headless, 1 clean run; first run hit a transient API timeout in setup and was repeated; probe deleted). Transit via API seed helpers worked; no regression seen.

## Neighbours checked (reuse, not coverage)
- `automation/tests/ui/chat/test_chat_pin_folder_via_pin_on_top.py` (ELITEA-2152) pins ONE folder; `test_chat_pinned_folder_retains_conversations.py` (2154) pins one folder and checks its rows; `test_chat_left_panel_order_after_multiple_pins.py` (2159) pins one folder + one conversation. None pins TWO folders and asserts both pinned/both above unpinned. Different observable -> not already-covered, not extend (own two-folder seed + relative order). Fresh spec; reuse `create_folder_via_api`, `move_conversation_to_folder_via_api`, `open_folder_menu`, `folder_menu_pin_item`, `get_folder_pin_button`, `get_folder_item`, `get_folder_conversation_items`, `get_conversation_group_header("pinned")`, `toggle_folder`.

## Preconditions / Data
- Seed via API: THREE folders `autotest_2161_f{0,1}_<ts>` (to pin) and `autotest_2161_u_<ts>` (stays unpinned, for the "above all unpinned content" check); put TWO conversations (`autotest_2161_f{i}c{j}_<ts>`) in each pinned-candidate folder via `conversation_api.create_conversation(name)["id"]` + `chat.move_conversation_to_folder_via_api`. Optionally one ungrouped conversation to anchor the Today header. Reload + `dismiss_platform_banner_dialog()` after seeding.
- Teardown in `finally`: delete conversations, `delete_folder_via_api` each folder. Setup API calls can time out transiently (10s) - not a product signal.

## Steps (executed live)
| # | Action | Observed |
|---|--------|----------|
| 1 | `open_folder_menu(f0)` -> "Pin on top" | Labels `['New chat','Rename','Pin on top','Delete']`; `chat-folder-pin-button` in f0 count 1; `chat-conversation-group-header-pinned` appears (count 1); total pin buttons 1 |
| 2 | Same for f1 (f0 stays pinned) | f1 pin button count 1; f0 still count 1; total pin buttons 2; still ONE pinned header |
| 3 | Order | `chat-folder-item-*` DOM order: most recently pinned first (f1, f0), then unpinned folders. Y (1440x900): pinned header 299, f1 335, f0 443 (f0 taller because expanded rows), unpinned after. Pinned header above both. Identical after reload (pins [1,1]) |
| 4 | Expand/inspect each folder | Both folders `data-expanded=true` right after pin (folders with children render expanded); each still has its 2 `chat-conversation-item-{id}` rows (before and after reload). One probe read of `data-expanded` returned `[object Object]` - do not read the attr; use row visibility |

## Concrete Handles
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `chat-folder-item-{id}` (`get_folder_item`) | - | testid on STAGE2 ✓ |
| 1 | `chat-folder-icon` + `conversation-menu-menu-button` (`open_folder_menu`) | - | testid on STAGE2 ✓ |
| existing | `folder_menu_pin_item` (menuitem "Pin on top") | `chat-folder-menu-pin-menuitem` | ladder - already declared on ChatPage, reuse |
| 1 | `chat-folder-pin-button` (`get_folder_pin_button`) | - | testid on STAGE2 ✓ |
| 1 | `chat-conversation-group-header-pinned` (`get_conversation_group_header("pinned")`) | - | testid on STAGE2 ✓ |
| 1 | `chat-conversation-item-{id}` (`get_folder_conversation_items`) | - | testid on STAGE2 ✓ |

## Gotchas for the implementer
- Assert "both pinned" by pin button count 1 in each pinned folder and 0 in the unpinned control folder; wait on count (condition wait), never sleep.
- Order: compare `bounding_box()["y"]` after each element is visible: pinned header < both pinned folders < unpinned folder. Do NOT assert f1-above-f0 as the pinned order as a contract unless wanted: observed newest-pinned-first; assert it only as a soft/observed secondary or leave out (case says only "at top"). Re-assert after reload.
- Step 4 "retain conversations": assert each folder's set of `chat-conversation-item-*` equals its seeded ids (count 1 each); expand only if the first row is not visible (as in the 2154 spec).
- Case text "pinned folders section" = the single `chat-conversation-group-header-pinned` group; there is no folders-only section handle.

## Coverage Map
| Case element | Expected | Covered by | Disposition |
|---|---|---|---|
| Precond: >=2 folders | present | API seed (3 folders) | covered |
| Step 1 | first folder pinned | menu Pin on top, pin button count 1 | covered |
| Step 2 | second folder pinned, first stays | pin button count 1 each, total 2 | covered |
| Step 3 | both at top above unpinned | header + y-order vs unpinned folder, also after reload | covered |
| Step 4 | conversations intact | per-folder row id sets | covered |
Axis 2: unpinned control folder has no pin button; persistence after reload (observed).

## Known Defects
None.

## Clarifications
- "Pinned folders section" is the shared pinned group (header testid), not a folder-only section.
