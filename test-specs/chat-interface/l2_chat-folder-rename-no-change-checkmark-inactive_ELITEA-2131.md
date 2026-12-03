# Test Case: Chat – Folder Rename – No Changes Made Checkmark Inactive

## Metadata
- **TMS ID**: ELITEA-2131 (priority `medium` -> l2; module chat-interface)
- **Snapshot**: `.agents/automation/chat-2131/cases/ELITEA-2131.md`
- **Environment Explored**: STAGE2 `https://stage2.elitea.ai/app` (EliteaUI ref `release/2.0.9`), `${TEST_USER}`, private project (`settings.elitea_project_id`)
- **Analyst**: qa-engineer
- **Status**: ready-for-automation
- **Tool**: Python Playwright script (headless, storage state) — Playwright MCP chrome binary absent on this host; observations are live and equivalent.

## Neighbours checked (reuse, not coverage)
- `lextend/l2` AFS ELITEA-2458 / 2459 describe the same editor (empty / 2-char / unchanged / changed). Their covering test `test_chat_folder_rename_checkmark_validation.py` is NOT on main (removed by `3fcc1478`), so this case is NOT already-covered and NOT extend-existing; build as a fresh small spec.
- Page object already has: `get_folder_item`, `create_folder_via_api`, `delete_folder_via_api`, `folder_name_input`, `folder_name_confirm_button`, `folder_name_cancel_button`, `is_folder_name_confirm_enabled()` (reads `data-disabled`), `open_folder_rename_editor()`.

## Preconditions / Data
- Create a dedicated folder via `ChatPage.create_folder_via_api("<unique name>")` (>=3 chars, valid charset); delete in teardown via `delete_folder_via_api`. Do not rely on a pre-existing folder.

## Steps (executed live; all matched the case)
| # | Action | Observed |
|---|--------|----------|
| 1 | Open /chat, hover folder icon in `chat-folder-item-{id}`, click folder dot-menu, click "Rename" | Inline editor opens; `chat-folder-name-input` value == current name |
| 2 | No changes | value unchanged |
| 3 | Read `chat-folder-name-confirm-button` | `data-disabled="true"` (cursor `default`) |
| 4 | Click confirm (force) | No-op: editor stays open, input value unchanged, **zero PUT/POST/PATCH requests**, no tooltip (name is valid, `title=''`) |
| 5 | Click `chat-folder-name-cancel-button` | Editor closes (input count 0) |
| 6 | Read folder row text | Name unchanged |
Console/side channels: no new write requests; nothing else observed.

## Concrete Handles
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `[data-testid="chat-folder-item-{id}"]` (FOLDER_ITEM) | - | testid on STAGE2 ✓ |
| 1 | `chat-folder-icon` (hover inside the row) | - | testid on STAGE2 ✓ |
| 1 | `conversation-menu-menu-button` scoped via existing `folder_own_menu_button` / `.first` in row | - | testid on STAGE2 ✓ (shared) |
| 2 | menuitem role=menuitem name="Rename" | `chat-folder-menu-rename-menuitem` | ladder — NO testid on STAGE2: menuitems printed `data-testid=None` (source: FolderItem.jsx menuItems has no `key`) |
| 1 | `chat-folder-name-input` | - | testid on STAGE2 ✓ |
| 1 | `chat-folder-name-confirm-button` + `data-disabled` ("true" inactive / "false" active) | - | testid + data-disabled on STAGE2 ✓ (FolderItem.jsx:333-335) |
| 1 | `chat-folder-name-cancel-button` | - | testid on STAGE2 ✓ |

## Gotchas for the implementer
- **Page-object drift**: `ChatPage.FOLDER_MENU_RENAME_ITEM` (`chat-folder-menu-rename-menuitem`) is dead on STAGE2, so `open_folder_rename_editor()` times out. Fix by declaring a class-level `LocatorDescriptor(role="menuitem", name="Rename", suggested_testid="chat-folder-menu-rename-menuitem")` and using it in that method (retire the dead constant). Note `FOLDER_MENU_DELETE_ITEM` is likewise suspect (#1309).
- Confirm button is pruned from the a11y snapshot when valid+unchanged — locate by testid only, click with `force=True`.
- Assert "no change" both ways: `data-disabled=="true"` AND no write request after the click (use `page.expect_request`-style listener collecting PUT/POST/PATCH) AND input value / folder row name unchanged.

## Coverage Map
| Case element | Expected | Covered by | Disposition |
|---|---|---|---|
| Step 1 | Editor pre-filled with current name | Step 1 | covered |
| Step 2 | Name unchanged | Step 2 | covered |
| Step 3 | Checkmark inactive | `data-disabled=="true"` | covered |
| Step 4 | Click no effect | no write request, editor open, value same | covered |
| Step 5 | Edit mode closed | cancel click, input hidden | covered |
| Step 6 | Folder name unchanged in list | folder row text | covered |
Axis 2 (beyond case): no tooltip shown (valid name) — grounded in `title=''` source; optional soft observation.

## Known Defects
None. Case text says "Edit"; live label is "Rename" (clarification only, same as ELITEA-2099).
