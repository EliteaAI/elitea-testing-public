# Test Case: Chat – Folder Rename via Edit Option in Context Menu

## Metadata
- **TMS ID**: ELITEA-2121 (priority `medium` -> l2; module chat-interface)
- **Snapshot**: `.agents/automation/chat-folder-rename-2121/cases/ELITEA-2121.md`
- **Environment Explored**: STAGE2 `https://stage2.elitea.ai/app`, `${TEST_USER}`, private project (`settings.elitea_project_id`, 100 on STAGE2)
- **Analyst**: qa-engineer
- **Status**: ready-for-automation
- **Tool**: scripted Python Playwright probe (headless, target storage state), reusing `ChatPage` methods. All observations live.

## Neighbours checked (reuse, not coverage)
- `test_chat_folder_rename_no_change_checkmark_inactive.py` (ELITEA-2131, main): same editor, but never types a new name or confirms. Not coverage.
- `test_chat_pinned_folder_can_be_renamed.py` (ELITEA-2130, main): renames a PINNED folder to "Pinned Renamed Folder"; asserts pin retention. Different precondition and expected result; the plain unpinned rename with `New folder_edited` + exact menu check is not proven there. Not coverage -> fresh spec. Its structure (API seed, `open_folder_menu`, `set_folder_name`, confirm, teardown) is the template.
- ELITEA-2458 / 2459 (validation, tooltip) cover invalid names only.

## Preconditions / Data
- Seed a dedicated folder: `ChatPage.create_folder_via_api(f"autotest_2121_{ts}")`, reload page (sidebar reflects API changes only after reload), dismiss platform banner. Teardown `delete_folder_via_api(folder_id)` in `finally`.
- New name: `New folder_edited` (valid: 3-64 chars, `_` allowed).

## Steps (executed live)
| # | Action | Observed |
|---|--------|----------|
| 1 | Open /chat, hover folder icon (`chat-folder-icon`) in row `chat-folder-item-{id}` | 3-dot button (`conversation-menu-menu-button`, scoped in row) becomes visible |
| 2 | Click 3-dot | Menu items: **New chat, Rename, Pin on top, Delete** (unpinned folder). No "Export"; "Edit" is labelled "Rename"; "Pin or Unpin" = "Pin on top" for unpinned |
| 3 | Click "Rename" | Inline `chat-folder-name-input` visible with current name; `chat-folder-name-confirm-button` and `chat-folder-name-cancel-button` both visible |
| 4 | `set_folder_name("New folder_edited")` | Input value == `New folder_edited`; confirm `data-disabled="false"` |
| 5 | Click confirm | Editor closes; one `PUT /api/v2/elitea_core/folder/prompt_lib/{project}/{id}`; row text == `New folder_edited`; persists after reload |
| 6 | Error check | 0 `toast-alert[data-severity=error]`, 0 `[role=alert]` |

## Concrete Handles (all existing page-object members in `ChatPage`)
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `get_folder_item(id)` -> `chat-folder-item-{id}` | - | testid on STAGE2 ✓ |
| 1 | `chat-folder-icon` hover + `folder_own_menu_button.within(item)` (`open_folder_menu`) | - | testid ✓ |
| 2 | `folder_menu_rename_item` (role menuitem + name "Rename") | `chat-folder-menu-rename-menuitem` | ladder, already declared; ok |
| 1 | `folder_name_input`, `folder_name_confirm_button` (`data-disabled`), `folder_name_cancel_button` | - | testid ✓ |
| 1 | `get_toast_alert("error")` | - | testid `toast-alert` + `data-severity` ✓ |
No new locators needed.

## Gotchas for the implementer
- Use `open_folder_menu` for steps 1-2 and `get_folder_menu_labels()`; assert `["New chat", "Rename", "Pin on top", "Delete"]` (exact for an unpinned folder; `Pin on top` is the live label).
- `set_folder_name` clears then fills (see _surface.md ELITEA-2458 note on append races); assert `to_have_value` before confirming.
- Wait on editor input count 0, then assert row text by folder id; never sleep. Reload to confirm persistence (optional Axis 2).
- Assert by folder id, since leaked "New folder" folders may exist.

## Coverage Map
| Case element | Expected | Covered by | Disposition |
|---|---|---|---|
| Precond: logged in, folder exists | folder present | API seed | covered |
| Step 1 | 3-dot appears on hover | `open_folder_menu` hover + visible wait | covered |
| Step 2 | Menu Delete, Edit, Export, Pin/Unpin | label list assertion | covered with clarification (Edit->Rename, Export absent, "Pin on top") |
| Step 3 | Name editable with check and X | input, confirm, cancel visible | covered |
| Step 4 | New name in input | `to_have_value` | covered |
| Step 5 | Renamed, shown in list | row text by id, editor closed | covered |
| Step 6 | No error | error toast count 0 | covered |
Axis 2: PUT write issued and name persists after reload (grounded in live observation).

## Known Defects
None. Clarification (case-text drift, not a bug): "Edit" is "Rename", "Export" is not offered in the folder menu, pin label is "Pin on top" (same drift already recorded in ELITEA-2130 AFS).
