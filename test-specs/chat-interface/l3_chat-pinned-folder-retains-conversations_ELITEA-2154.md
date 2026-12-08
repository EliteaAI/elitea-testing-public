# Test Case: Chat – Pinned Folder Retains All Conversations After Pinning

## Metadata
- **TMS ID**: ELITEA-2154 (priority `medium` -> l3; module chat-interface)
- **Snapshot**: `.agents/automation/chat-pinned-folder-3132/cases/ELITEA-2154.md`
- **Environment Explored**: STAGE2 `https://stage2.elitea.ai/app`, `${TEST_USER}`, private project (`settings.elitea_project_id`)
- **Analyst**: qa-engineer
- **Status**: ready-for-automation
- **Tool**: scripted Python Playwright probe through `ChatPage` (headless, 1 run, probe deleted). Transit via API seed helpers worked; no regression seen.

## Neighbours checked (reuse, not coverage)
- `automation/tests/ui/chat/test_chat_pin_folder_via_pin_on_top.py` (ELITEA-2152, main) pins a folder via "Pin on top" with ONE conversation and only asserts that single row is visible. It does not seed several conversations nor assert the full set is intact. Not the same observable -> not already-covered. Fresh spec; reuse its seeding/menu flow and helpers (`create_folder_via_api`, `move_conversation_to_folder_via_api`, `open_folder_menu`, `folder_menu_pin_item`, `get_folder_pin_button`, `get_folder_conversation_items`, `toggle_folder`).
- A 2152 extension was rejected: the case needs its own multi-conversation seed and a before/after set comparison, a different observable and different data shape.

## Preconditions / Data
- Seed via API: one dedicated folder `autotest_2154_<ts>` plus THREE conversations `autotest_2154_c{0,1,2}_<ts>` (`conversation_api.create_conversation(name)["id"]`) each moved in with `chat.move_conversation_to_folder_via_api(conv, folder)`. A second filler folder is NOT required (nothing asserts position). Reload + `dismiss_platform_banner_dialog()` so the sidebar reflects the seed.
- Teardown in `finally`: `delete_conversation` per conv, `delete_folder_via_api`.

## Steps (executed live)
| # | Action | Observed |
|---|--------|----------|
| 1 | Expand the folder (`chat.toggle_folder(id)`), note conversation ids | 3 rows `chat-conversation-item-{id}` each count 1 inside `chat-folder-item-{id}`. Visible names (row inner text, readable once expanded): `autotest_2154_c2_*`, `c1`, `c0` (newest first) |
| 2 | `open_folder_menu(id)` -> menuitem "Pin on top" | Menu labels `['New chat','Rename','Pin on top','Delete']`; click -> `chat-folder-pin-button` count 1; folder first in folder order |
| 3 | Check folder after pin | Folder STAYS EXPANDED after pin; all 3 conversation rows still count 1, same names/order |
| 4 | Reload, re-expand if collapsed | After reload all 3 rows still present with same names |

## Concrete Handles
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `chat-folder-item-{id}` (`get_folder_item`) | - | testid on STAGE2 ✓ |
| 1 | `chat-folder-icon` + `conversation-menu-menu-button` (`open_folder_menu`) | - | testid on STAGE2 ✓ |
| existing | `folder_menu_pin_item` (role=menuitem "Pin on top") | `chat-folder-menu-pin-menuitem` | ladder — already declared on `ChatPage` (line ~1573), reuse |
| 1 | `chat-folder-pin-button` (`get_folder_pin_button`) | - | testid on STAGE2 ✓ |
| 1 | `chat-conversation-item-{id}` (`get_folder_conversation_items(folder, conv)`) | - | testid on STAGE2 ✓ |

## Gotchas for the implementer
- Assert by conversation id (count 1 each) AND that the set of `chat-conversation-item-*` inside the folder equals the seeded set (3), so an extra/missing row fails. Names: read `inner_text()` only after expansion + a condition wait (`expect(...).to_contain_text`); right after expand the text was empty in my first read.
- Expand only if collapsed (`is_visible()` on a conversation row), as in the 2152 spec; don't read `data-expanded`.
- Pin takes effect via PATCH; wait on `chat-folder-pin-button` count 1 (condition wait), never sleep.
- Case says "folder moves to pinned section": no section testid for folders; the observable is the pin icon (+ first in folder order). Do not invent a section handle.

## Coverage Map
| Case element | Expected | Covered by | Disposition |
|---|---|---|---|
| Precond: folder with several conversations | present | API seed, 3 convs | covered |
| Step 1 | conversations noted | expand, record ids + names | covered |
| Step 2 | folder moves to pinned section | menu "Pin on top", pin icon count 1 | covered |
| Step 3 | all previous conversations present | 3 rows per id, same names | covered |
| Step 4 | none lost | set equality of rows; same after reload | covered |
Axis 2: persistence after reload (observed).

## Known Defects
None.

## Clarifications
- "Pinned section" has no labelled folder-section handle; ordering + pin icon are the observables.
