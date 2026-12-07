# Test Case: Chat – Pinned Folder Can Be Renamed

## Metadata
- **TMS ID**: ELITEA-2130 (priority `medium` -> l2; module chat-interface)
- **Snapshot**: `.agents/automation/chat-2130/cases/ELITEA-2130.md`
- **Environment Explored**: STAGE2 `https://stage2.elitea.ai/app` (EliteaUI ref `release/2.0.9`), `${TEST_USER}`, private project (`settings.elitea_project_id`)
- **Analyst**: qa-engineer
- **Status**: ready-for-automation
- **Tool**: scripted Python Playwright probe (headless, storage state) — all observations live.

## Neighbours checked (reuse, not coverage)
- `test_chat_folder_rename_no_change_checkmark_inactive.py` (ELITEA-2131, on main) drives the same rename editor but for an UNPINNED, unchanged name; it never pins, never types a new name, never asserts the pin icon. Not coverage -> fresh spec. Reuse its page-object methods: `create_folder_via_api`, `delete_folder_via_api`, `get_folder_item`, `open_folder_rename_editor`, `folder_name_input`, `folder_name_confirm_button`, `is_folder_name_confirm_enabled`.
- No existing page-object helper for folder pin state or the folder pin icon (`grep chat-folder-pin-button` in `pages/` = 0).

## Preconditions / Data
- Seed a dedicated folder via `ChatPage.create_folder_via_api("autotest_2130_<ts>")`, then pin it via API: `PATCH {elitea_api_base}/elitea_core/folder/prompt_lib/{project}/{id}` body `{"is_pinned": true}` -> 200, response `meta.is_pinned: true` (same call the UI's pin action issues; `folderPinUpdate` in `conversationListApi.js`). Reload the page (sidebar only reflects API-side changes after reload). Delete in teardown via `delete_folder_via_api`.
- New name: `Pinned Renamed Folder` (valid: 3-64 chars, charset ok). Fixed name is fine since the folder is dedicated; if a leaked same-named folder could confuse, assert by folder id (`chat-folder-item-{id}`).

## Steps (executed live; all matched except noted drift)
| # | Action | Observed |
|---|--------|----------|
| 1 | Open /chat; pinned folder row `chat-folder-item-{id}` | Visible; contains `[data-testid="chat-folder-pin-button"]` (aria-label "Unpin folder", title "Unpin") = the pin icon. Only pinned folders render it. |
| 2 | Hover `chat-folder-icon` in the row, click `conversation-menu-menu-button` (first in row, force) | Menu items: **New chat, Rename, Unpin, Delete** (no "Export"; "Edit" is labelled "Rename") |
| 3 | Click menuitem "Rename"; clear + fill `chat-folder-name-input` with `Pinned Renamed Folder` | Input shows new name; `chat-folder-name-confirm-button` `data-disabled="false"` |
| 4 | Click `chat-folder-name-confirm-button` | Editor closes; one `PUT .../elitea_core/folder/prompt_lib/{project}/{id}`; row text == `Pinned Renamed Folder` (same folder id, row stays in place) |
| 5 | Pin icon check | `chat-folder-pin-button` still count 1 in the row after rename AND after page reload (aria-label "Unpin folder"); menu still offers "Unpin" |
| 6 | No error | No toast / alert shown (probe found no alert elements); no failed request |

## Concrete Handles
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `[data-testid="chat-folder-item-{id}"]` (existing `FOLDER_ITEM`/`get_folder_item`) | - | testid on STAGE2 ✓ |
| 1 | `chat-folder-icon` (hover) | - | testid on STAGE2 ✓ |
| 1 | `conversation-menu-menu-button` via existing `folder_own_menu_button` | - | testid on STAGE2 ✓ (shared) |
| 2 | menuitem role=menuitem name="Rename" (existing `folder_menu_rename_item`) | `chat-folder-menu-rename-menuitem` | ladder — printed `data-testid=None` on STAGE2 menuitems (re-verify: existing page object already declares it and ELITEA-2131 is on main using `open_folder_rename_editor`) |
| 1 | `chat-folder-name-input`, `chat-folder-name-confirm-button` (+`data-disabled`) | - | testid on STAGE2 ✓ |
| 1 | `chat-folder-pin-button` scoped inside the folder row (pin icon; `aria-label="Unpin folder"`) | - | testid on STAGE2 ✓ (FolderAccordion.jsx:143, rendered only when `isPinned`) — NEW: declare via `ScopedLocator`/`[data-testid=` constant; presence = pinned state |

## Gotchas for the implementer
- Pin via API (not UI) in setup: the case precondition says "at least one pinned folder exists"; seeding is deterministic. Optionally assert the pin precondition first (`chat-folder-pin-button` visible) as Step 1.
- Pinned folders render in a "Pinned" group; the row is still `chat-folder-item-{id}` — locate by id, never by position.
- Assert rename by folder id: row text equals the new name AND (optional) API list shows the name; assert pin retention by `chat-folder-pin-button` count==1 in that row, both before and after reload.
- Context-menu labels in the live product: New chat / Rename / Unpin / Delete. Assert these (case-text "Edit" and "Export" are drift, see clarification). Menuitems have no testid; use role+name.
- Click confirm only after the input value is set; wait on editor input hidden (not sleeps) before asserting.
- "No error": assert no `[role="alert"]`-style toast and that the editor closed; no weak sleep.

## Coverage Map
| Case element | Expected | Covered by | Disposition |
|---|---|---|---|
| Precond: pinned folder exists | pinned folder | API seed + pin icon visible | covered |
| Step 1 | Pinned folder found, pin icon visible | `chat-folder-pin-button` in row | covered |
| Step 2 | Menu: Delete, Edit, Export, Unpin | menu labels New chat/Rename/Unpin/Delete | covered with clarification (Edit->Rename; Export absent) |
| Step 3 | New name in input | `to_have_value` | covered |
| Step 4 | Renamed, new name displayed | row text + editor closed | covered |
| Step 5 | Pin icon retained | pin button count 1 (also post-reload) | covered |
| Step 6 | No error | no toast, editor closed | covered |
Axis 2 (beyond case): menu still shows "Unpin" after rename (confirms server pinned state); post-reload pin retained (persistence, grounded in the PUT preserving `meta`).

## Known Defects
None.

## Clarifications (case-text drift, not product bugs)
- Step 2: case lists "Delete, Edit, Export, Unpin"; STAGE2 shows "New chat, Rename, Unpin, Delete". "Edit" == "Rename"; "Export" not offered on folders.
