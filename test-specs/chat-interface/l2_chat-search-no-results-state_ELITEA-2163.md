# Test Case: Chat – Search No Results State

## Metadata
- **TMS ID**: ELITEA-2163
- **Priority**: l2 (medium) -> `@pytest.mark.p2`
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`, UI ref `origin/release/2.0.9`), python-playwright headless probes with target storage state; batch `chat-search-no-results-3137`
- **Analyst**: qa-engineer (analyst slot)
- **Status**: ready-for-automation
- **Why not already-covered/extend-existing**: no spec on main asserts a no-match query (`grep xyznotexists|No chats found` over `automation/tests` = 0 hits). Sibling `test_chat_search_clear_x_restores_default_view.py` (ELITEA-2164) and `test_chat_search_open_result_modules_panel.py` (ELITEA-2162) use the same search handles but assert different observables (matching results / X restore). Reuse their handles + seeding pattern only.

## Preconditions
- Authenticated (`auth_state`). Seed ONE conversation via `conversation_api.create_conversation(f"AutomationSeed{uuid8}")` so the "no conversation items displayed" check (step 3) proves the filter removed an existing row rather than the account being empty. Delete in `finally` (`delete_conversation(int(id))`).
- Navigate `/chat`, `dismiss_platform_release_banner_if_present`; wait for seeded `chat-conversation-item-{id}` visible (list settled).
- Query: `xyznotexists` (case text; cannot match the seeded name).

## Test Steps (executed live on STAGE2)
1. Click `conversation-search-button` -> `conversation-search-input` appears, focused. OBSERVED.
2. Type `xyznotexists` (`type_conversation_search_query`, press_sequentially; debounced `GET .../folder/prompt_lib/100?...&query=xyznotexists&grouped=true` -> 200). Left panel shows an empty-state block: "No chats found" + sub-line "Try adjusting your search terms" (inside `sidebar-chats-list`). Case text says "No conversations found" -> case-text drift, live wording is "No chats found" (clarification, not a defect; source `ChatHistory.jsx:618` on release/2.0.9: rendered when `isSearchActive && isSearchMode && !hasPinnedItems && conversations.length===0 && no folder conversations`).
3. `chat-conversation-item-{seeded id}` count 0 (was 1 before search); `chat-folder-item-*` count 0.
4. No error/crash: no console errors (level error) observed; URL unchanged apart from the active chat; page, search input and X button stay mounted. Assert `conversation-search-input` + `conversation-search-clear-button` still visible and the empty-state visible.

## Observed quirk (do NOT assert, do NOT file)
`GroupedConversations.jsx:87` renders "Still no chats created." whenever `totalConversationsAmount===0` – in search mode it appears ABOVE "No chats found" at the same time (both visible). It is not shown in the default view when the account has >=1 chat. Do not assert its absence or presence. (Cosmetic duplicate message; mention only.)

## Coverage Map
| Case element | Expected | Covered by | Disposition |
|---|---|---|---|
| 1 magnifier -> search input opens | input visible | step 1 | asserted |
| 2 type query -> empty state / "No conversations found" | empty-state text | step 2 | asserted with live wording "No chats found" (case-text drift, clarification) |
| 3 no conversation items | results area empty | step 3 | asserted (seeded row count 1 -> 0, folder rows 0) |
| 4 no error/crash | page stable | step 4 | asserted (search input/X still visible, empty state visible, no console error check optional) |
Axis 2 additions: seeded conversation proves filtering (not an empty account); sub-line "Try adjusting your search terms" asserted as part of the empty-state block (observed, from source).

## Concrete Handles (verified on STAGE2)
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| testid | `conversation-search-button` | - | testid on STAGE2 ✓ (`ChatPage.search_conversations_button`) |
| testid | `conversation-search-input` | - | testid on STAGE2 ✓ (`search_conversations_input`; `type_conversation_search_query` reuses) |
| testid | `conversation-search-clear-button` | - | testid on STAGE2 ✓ (`search_conversations_clear_button`) |
| testid | `chat-conversation-item-{id}` | - | testid on STAGE2 ✓ (`get_conversation_item`) |
| testid | `chat-folder-item-*` | - | testid on STAGE2 ✓ (`get_folder_items`) |
| testid | `sidebar-chats-list` | - | testid on STAGE2 ✓ (container of both empty-state texts) |
| xpath (declared) | within `sidebar-chats-list`: `.//span[normalize-space()='No chats found']` (a plain `<span>`, no role, no testid; text is the stable user-facing string) | `chat-search-no-results-text` | ladder - no testid on STAGE2; role/label rungs n/a (non-interactive span), css has no stable attr. Unique in page (count 1 when typed, 0 otherwise - verified). Add `description=` explaining. Sub-line: `.//span[normalize-space()='Try adjusting your search terms']`, hint `chat-search-no-results-hint`. Check `get_by_text` is not used inline; declare as class-level ScopedLocator/LocatorDescriptor. |

## Implementer notes
- Wait on the debounced filter response (existing `type_conversation_search_query`), never sleeps; then `expect(empty_state).to_be_visible()`.
- Step 3 order: assert empty state first, then `expect(seeded_row).to_have_count(0)`.
- Seed via `conversation_api` fixture (same as ELITEA-2164). Login probe: this analyst session's `scripts/storage_state.py` first attempt failed (flaky OIDC), second succeeded.
- Evidence: test-results/screenshots/ELITEA-2163-step-2-no-results.png
