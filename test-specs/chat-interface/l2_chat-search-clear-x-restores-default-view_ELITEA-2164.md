# Test Case: Chat – Search Cleared by Clicking X Icon Restores Default View

## Metadata
- **TMS ID**: ELITEA-2164
- **Priority**: l2 (medium) -> `@pytest.mark.p2`
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`), python-playwright headless probes with target storage state; batch `chat-search-clear-3138`
- **Analyst**: qa-engineer (analyst slot)
- **Status**: ready-for-automation
- **Why not already-covered/extend-existing**: `automation/tests/ui/chat/test_chat_search_open_result_modules_panel.py` (ELITEA-2162, on main) only asserts the X icon is *visible* (line ~55); no spec on main clicks it or asserts the restored list. Same screen and page-object fields, different observable -> new spec. Sibling in the same cluster (search family) may share a module but not assertions.

## Preconditions
- Authenticated (`auth_state`). Seed TWO conversations via `conversation_api.create_conversation(...)`: a match `AutomationUnique{uuid8}` (contains "un") and a non-match `Zq{hex8}` (no "un"; must not contain "un" anywhere, hex digits only). Delete both in `finally` via `delete_conversation(int(id))`. Seeding the non-match makes "filter applied" / "filter removed" observable independent of whatever else the shared account holds.
- Navigate `/chat`, `dismiss_platform_release_banner_if_present`.

## Test Steps (executed live on STAGE2)
1. Click `conversation-search-button`; type `un` (press_sequentially; wait on `GET .../folder/prompt_lib/{pid}?...query=un&grouped=true` -> 200). Verify `chat-conversation-item-{match}` visible and `chat-conversation-item-{nonmatch}` count 0. Observed: filtered view showed only the match; folders (`chat-folder-item-*`) count dropped 2 -> 0.
2. Click `conversation-search-clear-button`. Verify `conversation-search-input` count 0 (field closes and is removed from DOM) and `conversation-search-clear-button` count 0. Observed both 0.
3. Verify default view restored: `chat-conversation-item-{match}` AND `chat-conversation-item-{nonmatch}` both visible again; folder rows `chat-folder-item-*` count equals the count captured BEFORE opening search (observed 2 -> 0 while filtered -> 2 restored). Date group header ("Today") is plain text without testid: assert via role/text inside `sidebar-chats-list` only if needed (see Handles); the folder-count + both-rows check is sufficient.
4. No filter applied: the non-match row visible (step 3) proves it; additionally no `query=un` re-request is required. (Case steps 3 and 4 collapse into the same assertions.)
5. Verify `conversation-search-button` visible again in the CHATS header (observed True; it was also present while search was open, so assert after clear, not just before).

Console errors: none observed.

## Coverage Map
| Case element | Expected | Covered by | Disposition |
|---|---|---|---|
| 1 magnifier, type 'un', filtered | filtered results | step 1 | asserted (match visible, non-match hidden) |
| 2 click X | search field closes | step 2 | asserted (input + X removed) |
| 3 left panel default view: conversations, folders, date groups | full list restored | step 3 | asserted: both rows + folder count restored; date group text not asserted by testid (none exists) |
| 4 no filter applied | all conversations visible | step 3/4 | asserted via non-match row visible |
| 5 magnifier visible | visible | step 5 | asserted |
Axis 2 additions: pre-search folder count baseline equality (grounds "restored"); seeded non-match conversation.

## Concrete Handles (verified on STAGE2)
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| testid | `conversation-search-button` | - | testid on STAGE2 ✓ (`ChatPage.search_conversations_button`) |
| testid | `conversation-search-input` | - | testid on STAGE2 ✓ (`search_conversations_input`) |
| testid | `conversation-search-clear-button` | - | testid on STAGE2 ✓ (`search_conversations_clear_button`) |
| testid | `chat-conversation-item-{id}` | - | testid on STAGE2 ✓ (`get_conversation_item`) |
| testid | `chat-folder-item-{id}` (prefix `chat-folder-item-`) | - | testid on STAGE2 ✓ (count via `[data-testid^="chat-folder-item-"]`; check whether ChatPage already declares an UPPER_CASE constant/ScopedLocator before adding one) |
| testid | `sidebar-chats-list` | - | testid on STAGE2 ✓ (container; "Today" group header is text only, no testid) |
Existing methods: `open_search_conversations_button`, `type_conversation_search_query`, `get_conversation_item`. No new rung-2+ locators required; a folder-row count helper may need a class-level `[data-testid^="chat-folder-item-"]` constant.

## Network
- `GET /api/v2/elitea_core/folder/prompt_lib/{pid}?...&query=un&grouped=true` -> 200 on typing. Clearing restores the unfiltered list (no assertion on the request needed; wait on the row appearing).

## Known Defects / Blocked
None.

## Automation Hints
- Markers: `@pytest.mark.p2`, `chat`, `regression`, `ui`. TMS pair `@pytest.mark.tms("ELITEA-2164")` + `@allure.issue(<ELITEA-2164 case blob URL>)`.
- Capture the folder count before opening search; after clear use `expect(...).to_have_count(baseline)`.
- Use web-first waits; no sleeps. Shared env: do not assert absolute row counts, only the two seeded rows + folder baseline.
