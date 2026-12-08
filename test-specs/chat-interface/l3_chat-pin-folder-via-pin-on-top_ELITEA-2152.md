# Test Case: Chat – Pin a Folder via Pin on Top Option

## Metadata
- **TMS ID**: ELITEA-2152 (priority `medium` -> l3 per folder; module chat-interface)
- **Snapshot**: `.agents/automation/chat-pin-folder-3130/cases/ELITEA-2152.md`
- **Environment Explored**: STAGE2 `https://stage2.elitea.ai/app`, `${TEST_USER}`, private project (`settings.elitea_project_id`)
- **Analyst**: qa-engineer
- **Status**: ready-for-automation
- **Tool**: scripted Python Playwright probe via existing `ChatPage` (headless, 2 runs; probe deleted, not committed). Transit via page-object API helpers worked, no regression seen.

## Neighbours checked (reuse, not coverage)
- `test_chat_pinned_folder_can_be_renamed.py` (ELITEA-2130, main) seeds an already-pinned folder through the API and never clicks "Pin on top", never checks ordering or conversations. Not coverage; reuse `pin_folder_via_api`-adjacent helpers, `get_folder_pin_button`, `open_folder_menu`, `get_folder_menu_labels`.
- `test_pin_conversation.py` (ELITEA-2149) pins a conversation, not a folder.
- No spec drives the folder "Pin on top" menu action. Fresh spec.

## Preconditions / Data
- Seed via API (no UI): TWO dedicated folders `autotest_2152_<ts>` (target) and `autotest_2152b_<ts>` (filler, created second so it sorts first), via `ChatPage.create_folder_via_api`; one conversation via `conversation_api.create_conversation(name)["id"]` moved into the target folder with `chat.move_conversation_to_folder_via_api(conv, folder)`. Reload and `dismiss_platform_banner_dialog()` so the sidebar reflects the seed.
- Why two folders: with a single unpinned folder, "moves to the top / leaves original position" is unobservable (index 0 both before and after). Observed: new folders list newest-first, so the first-created is at index 1 beforehand. Pin THE FIRST-CREATED (the target at index 1 in the order list) so its index goes 1 -> 0. Do not pin by position in the test code; read the order list and assert on the target id.
- Teardown: `delete_conversation` (try) and `delete_folder_via_api` for both folders, in `finally`.

## Steps (executed live)
| # | Action | Observed |
|---|--------|----------|
| 1 | Hover `chat-folder-icon` in the row, click row's `conversation-menu-menu-button` (`chat.open_folder_menu(id)`) | Menu labels exactly `["New chat","Rename","Pin on top","Delete"]` (no testids on items) |
| 1b | Click menuitem "Pin on top" | One `PATCH .../elitea_core/folder/prompt_lib/{project}/{id}` -> 200 (same endpoint `pin_folder_via_api` uses); no error toast |
| 1c | Order of `[data-testid^="chat-folder-item-"]` | Before `[filler, target]` (target idx 1); after `[target, filler]` (idx 0). Pinned folder renders first. Same after reload |
| 2 | `chat-folder-pin-button` scoped in the target row | count 0 before, 1 after (and after reload); `aria-label="Unpin folder"` |
| 3 | Expand the target folder (toggle only if collapsed) and look for the conversation row | `chat-conversation-item-{conv}` count 1 inside the folder row |
| 4 | Position vs original | idx 1 -> 0 (see 1c); menu now offers "Unpin" instead of "Pin on top" (also after reload) |

## Concrete Handles
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `chat-folder-item-{id}` (`get_folder_item`) and prefix `FOLDER_ITEMS` for order | - | testid on STAGE2 ✓ |
| 1 | `chat-folder-icon` + `conversation-menu-menu-button` via `open_folder_menu` | - | testid on STAGE2 ✓ |
| 2 | menuitem role=menuitem name="Pin on top" | `chat-folder-menu-pin-menuitem` | ladder — no testid on STAGE2 (menuitem testids printed None). NEW declaration needed: `LocatorDescriptor(role="menuitem", name="Pin on top", suggested_testid=...)` beside `folder_menu_rename_item` |
| 1 | `chat-folder-pin-button` in row (`get_folder_pin_button`) — pin icon, presence == pinned | - | testid on STAGE2 ✓ (exists) |
| 1 | `chat-conversation-item-{id}` via `get_folder_conversation_items(folder, conv)` | - | testid on STAGE2 ✓ |

## Gotchas for the implementer
- Order assertion: collect `get_attribute("data-testid")` of `get_folder_items().all()`; assert `before.index(target) > 0`... then `after.index(target) == 0`. Wait with `expect.poll`/retry (or `expect(first folder item).to_have_attribute("data-testid", f"chat-folder-item-{target}")`) rather than a sleep; the list re-sorts after the PATCH (I waited 1.5s in the probe; use a condition wait).
- "Pinned folders section" has no section testid; the observable is ordering + pin icon. Do not invent a section handle.
- Case precondition "at least one unpinned folder" is satisfied by seeding; any leaked folders from other runs may sit in the list, which is why assert by id, never by absolute index other than "target is first among folders after pin" (a pre-existing pinned folder elsewhere on the account would also precede it; use a dedicated account state or assert target idx < filler idx and pin icon present instead of idx == 0 if the account holds other pinned folders).
- Folder expand state after pin is not reliable to read from `data-expanded` (attribute read returned a non-string in my probe); check the conversation row visibility and toggle only if the row is not visible.
- `Pin on top` item is present for folders (unlike conversations, no disabled state seen).

## Coverage Map
| Case element | Expected | Covered by | Disposition |
|---|---|---|---|
| Precond: unpinned folder exists | folder present | API seed, pin icon count 0 | covered |
| Step 1 | folder moves to top as pinned | menu click, PATCH 200, order idx 1 -> 0 | covered |
| Step 2 | pin icon visible | `chat-folder-pin-button` count 1 + visible | covered |
| Step 3 | conversations intact | conversation row in expanded folder | covered (seeded one conversation) |
| Step 4 | no longer in original position | idx changed from 1 to 0 | covered (needs 2 folders to be observable) |
Axis 2: menu flips to "Unpin"; persistence after reload (grounded in PATCH 200 and observed after reload).

## Known Defects
None.

## Clarifications
- Case says "pinned folders section at top"; live UI has no labelled section, pinned folders just render first. Assert ordering.
- Step 4 is only observable when another folder is positioned above the target; hence the filler folder.
