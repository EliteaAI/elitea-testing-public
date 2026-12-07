# Test Case: Chat – Unpin a Pinned Folder

## Metadata
- **TMS ID**: ELITEA-2153 (priority `medium` -> l3; module chat-interface)
- **Snapshot**: `.agents/automation/chat-unpin-folder-3131/cases/ELITEA-2153.md`
- **Environment Explored**: STAGE2 `https://stage2.elitea.ai/app`, `${TEST_USER}`, private project (`settings.elitea_project_id`)
- **Analyst**: qa-engineer
- **Status**: ready-for-automation
- **Tool**: scripted Python Playwright probe via existing `ChatPage` (headless; probe deleted, not committed). Transit (API seeding, reload) worked, no regression seen.

## Neighbours checked (reuse, not coverage)
- `test_chat_pin_folder_via_pin_on_top.py` (ELITEA-2152, on main) drives "Pin on top" and only asserts the menu flips to "Unpin"; it never clicks "Unpin". Not coverage.
- `test_chat_pinned_folder_can_be_renamed.py` (ELITEA-2130) seeds a pinned folder via `pin_folder_via_api`; reuse that seed.
- No spec clicks the folder "Unpin" menu action. Fresh spec (one unit, may share a page object declaration with 2152's `folder_menu_pin_item`).

## Preconditions / Data
- Seed via API: TWO folders, target `autotest_2153_<ts>` created FIRST, filler `autotest_2153b_<ts>` created second (new folders list newest-first). One conversation via `conversation_api.create_conversation(name)["id"]` moved into the target with `chat.move_conversation_to_folder_via_api`. Then `chat.pin_folder_via_api(target)`. Reload + `dismiss_platform_banner_dialog()`.
- Why two folders: while pinned, target is idx 0 (above filler); after unpin it drops to idx 1 (below the newer filler). That is the only observable of "moved back to the unpinned section" because the sidebar has no labelled section.
- Teardown in `finally`: `delete_conversation` and `delete_folder_via_api` for both folders.

## Steps (executed live)
| # | Action | Observed |
|---|--------|----------|
| 0 | Before: order of `[data-testid^="chat-folder-item-"]` | `[target, filler]`; `chat-folder-pin-button` in target row count 1, `aria-label="Unpin folder"` |
| 1 | Hover `chat-folder-icon`, click row's menu button (`chat.open_folder_menu(id)`); labels | `["New chat","Rename","Unpin","Delete"]`; all menuitems `data-testid=None` |
| 1b | Click menuitem role=menuitem name="Unpin" | One `PATCH .../prompt_lib/{project}/{id}` -> 200; no error toast |
| 2 | `chat-folder-pin-button` in target row | count 0 (immediately and after reload) |
| 3 | Order after | `[filler, target]` (target idx 0 -> 1); same after reload |
| 4 | Conversation in target | `chat-conversation-item-{conv}` count 1 inside the folder row, also after reload (folder stays expanded; toggle only if not visible). Menu now offers "Pin on top" again |

## Concrete Handles
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `chat-folder-item-{id}` (`get_folder_item`), prefix `FOLDER_ITEMS` (order) | - | testid on STAGE2 ✓ |
| 1 | `chat-folder-icon` + row menu button via `open_folder_menu` | - | testid on STAGE2 ✓ |
| 2 | menuitem role=menuitem name="Unpin" | `chat-folder-menu-unpin-menuitem` | ladder — no testid on STAGE2 (printed None); unique in the open menu. NEW declaration needed beside `folder_menu_pin_item` (ChatPage ~line 1573): `LocatorDescriptor(role="menuitem", name="Unpin", suggested_testid=...)` |
| 1 | `chat-folder-pin-button` scoped in row (`get_folder_pin_button`), count 1 == pinned | - | testid on STAGE2 ✓ |
| 1 | `chat-conversation-item-{id}` via `get_folder_conversation_items(folder, conv)` | - | testid on STAGE2 ✓ |

## Gotchas for the implementer
- Order: assert by id, never absolute index. Before: `index(target) < index(filler)`; after: `index(target) > index(filler)`, via `page.wait_for_function` condition wait (as 2152 does) — no sleeps. If the account holds other pinned folders they precede both; relative order still holds.
- `data-expanded` read returned `[object Object]` in the probe; do not rely on it. Check conversation row visibility and `toggle_folder` only if hidden.
- No success toast on unpin; the observables are the pin button count and DOM order. Assert no error toast.
- Seed the pin via API (`pin_folder_via_api`) — the pin action itself is 2152's case.

## Coverage Map
| Case element | Expected | Covered by | Disposition |
|---|---|---|---|
| Precond: pinned folder exists | pinned | API pin; pin button count 1, order idx 0 | covered |
| Step 1 | removed from pinned section | menu "Unpin", PATCH 200, target drops below filler | covered |
| Step 2 | pin icon removed | `chat-folder-pin-button` count 0 (+ after reload) | covered |
| Step 3 | in unpinned section | order target after filler; menu flips to "Pin on top" | covered (no labelled section; ordering is the observable) |
| Step 4 | conversations intact | conversation row visible in folder, also after reload | covered (one seeded conversation) |
Axis 2: persistence after reload (PATCH 200, observed); menu flip to "Pin on top".

## Known Defects
None.

## Clarifications
- Case speaks of "pinned/unpinned folders section"; live UI has no labelled sections or testids for them. Unpinned folders just render below pinned ones — assert ordering.
