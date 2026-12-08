# Test Case: Chat – Deletion of the Last Remaining Conversation in a Project

## Metadata
- **TMS ID**: ELITEA-2117
- **Priority**: l2 (case priority: high)
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`, EliteaUI ref `origin/release/2.0.9`), headless python-playwright probes with target storage state (Playwright MCP chrome binary missing on host). Private project id 100 (use `settings.elitea_project_id`, never hardcode).
- **User set**: `${TEST_USER}`
- **Analyst**: qa-engineer (agent)
- **Status**: ready-for-automation
- **Case file**: `onetest-ai-tm-Elitea/tests/automated-full-regression-ui/chat/ELITEA-2117_chat-deletion-of-the-last-remaining-conversation-in-a-project.md` (resolve exact filename with `ls`/glob for the `@allure.issue` link; verify with `scripts/tms_backwrite.py check`)

Neighbours read (NOT coverage): ELITEA-2114 AFS (delete w/ sibling -> next conversation auto-selected) and ELITEA-2116 spec `automation/tests/ui/chat/test_delete_confirmation_modal_ui.py` (modal UI + Escape/outside-click dismissal, never confirms the delete). Neither deletes the LAST conversation nor asserts the empty list / welcome state / URL reset / New-chat availability. 2114's spec is not on main. So `ready-for-automation`; reuse 2116's setup/modal-open helpers (`open_conversation_context_menu`, `click_conversation_menu_item("delete")`, `delete_confirm_*` fields).

## Preconditions
- Logged in. The private project's Chats list must contain EXACTLY ONE conversation and no folders. The test establishes that itself (see Test Data) — it cannot rely on ambient data.

## Test Data
- Setup (API, fast): `conversation_api.list_conversations()` -> delete every pre-existing conversation of the private project via `conversation_api.delete_conversation(id)` (this project is the test user's own scratch space; serial tests only), then `conversation_api.create_conversation(f"autotest_2117_{ts}")`. Assert list total == 1 before the UI steps.
- Pre-existing folders: observed 0 on STAGE2 (`chat-folder-*` count 0). If any exist, the precondition "no folders" is not met — delete them via API/UI or flag.
- Cleanup: `finally` best-effort `conversation_api.delete_conversation(conv_id)` (normally already deleted by the test; swallow 404). Pre-existing conversations removed in setup are not restored (disclose in Run Report).

## Test Steps (live-executed on STAGE2; observations verbatim)
1. Navigate to `/chat` (`chat.navigate_to_chat()`); wait for item.
   - Verify: `[data-testid^="chat-conversation-item-"]` count == 1 (== `chat-conversation-item-{id}`); exactly one date group header `chat-conversation-group-header-today` (observed).
2. Click `chat-conversation-item-{id}`.
   - Verify: URL becomes `/app/chat/{id}?name=<name>`; item `data-active="true"` (observed). NOTE: a conversation created via API has NO messages — case says "Messages are displayed". Either send one short message via UI (LLM round-trip, slower) or assert only the highlighted/active state; recommended: assert active + URL, record CLARIFICATION below.
3. Hover item, click `conversation-menu-menu-button` scoped inside the item, click `[data-testid="chat-conversation-menu-delete-menuitem"]`.
   - Verify: `[data-testid="delete-confirm-dialog"]` visible; title `delete-confirm-title` == "Delete confirmation" (case says "Delete conversation?" — stale).
4. Verify `[data-testid="delete-confirm-message"]` text == `Are you sure to delete the {name} chat? It can't be restored.` (live; case wording stale — same drift as #695, already tracked; do not refile).
5. Click `[data-testid="delete-confirm-button"]`.
   - Verify: dialog hidden; `DELETE /api/v2/elitea_core/conversation/prompt_lib/{pid}/{id}` -> 204 (followed by `DELETE .../select_conversation/prompt_lib/{pid}` -> 204, non-blocking).
6. Verify list empty: `[data-testid^="chat-conversation-item-"]` count 0 AND `[data-testid^="chat-conversation-group-header-"]` count 0 (both observed 0). `chat-conversations-heading`, `chat-create-folder-button` remain.
7. Verify welcome state: `[data-testid="chat-new-conversation-greeting"]` visible, text "Hello, {user}!\nWhat can I do for you today?"; it contains `img` (alt = env brand, "EliteaStage2" on STAGE2; src `chat-welcome-*.png`). Assert logo as `chat-new-conversation-greeting img` visible (no testid; alt is env-specific — do NOT match alt text).
8. Verify input active: `[data-testid="chat-message-input"]` (TEXTAREA, placeholder "Type your message… # for assistants") visible and enabled. (A second hidden textarea exists — use the testid.)
9. Verify no error: no `[data-testid="toast-alert"][data-severity="error"]`; console errors (excluding known `secrets/secrets/default` 403) == none (observed none). NOTE a SUCCESS toast IS shown: "The {name} chat has been successfully deleted." (`toast-message`), so a naive "no toast at all" assertion would fail — assert no error-severity toast, and optionally assert the success text.
10. Verify URL: `page.url` ends with `/app/chat` with no `/{id}` segment (observed `https://stage2.elitea.ai/app/chat`). Assert via regex `/chat/?$` plus `str(id) not in url`.
11. Verify `[data-testid="sidebar-new-chat-button"]` visible and enabled (button, `aria-label="New chat"`, text "New chat"; `ChatPage.new_chat_button` already declared).
Optional strengthen: API `list_conversations()` total == 0.

## Expected Results
After confirming delete of the only conversation: sidebar list + date groups gone, main panel shows the welcome greeting with logo, composer enabled, URL reset to `/chat`, New chat button enabled, success toast only, no console errors.

## Coverage Map
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Precondition: exactly one conversation | one conv, no folders | setup | Setup | asserted (API total==1) |
| 1 Navigate, one conv | one listed | step 1 | item count==1 | asserted |
| 2 Open conversation | messages shown, highlighted | step 2 | `data-active`, URL | asserted (messages part: clarification — API-created conv is empty) |
| 3 3-dot -> Delete | modal | step 3 | dialog visible | asserted |
| 4 Modal body | "Are you sure to delete conversation? ..." | step 4 | message text | asserted with LIVE text (clarification) |
| 5 Click Delete | modal closes, no error | step 5 | dialog hidden + DELETE 204 | asserted |
| 6 List empty | no conversations under any group | step 6 | counts 0 | asserted |
| 7 Welcome state, logo, greeting | welcome shown | step 7 | greeting + img | asserted |
| 8 Input visible & active | ready | step 8 | enabled textarea | asserted |
| 9 No error banners/toasts | none | step 9 | no error-severity toast, no console errors | asserted (success toast exists — clarification) |
| 10 URL no longer references conv | updated | step 10 | URL regex | asserted |
| 11 + Chat button available | active | step 11 | `sidebar-new-chat-button` enabled | asserted |

Axis 2 (beyond case): DELETE 204 network check (proves server-side deletion, not just DOM); API list total==0 (guards against UI-only removal).

## Concrete Handles
| Element | rung | handle | suggested_testid | provenance |
|---|---|---|---|---|
| Conversation item | 1 | `chat-conversation-item-{id}` (`ChatPage.get_conversation_item`) | — | testid on STAGE2 ✓ |
| Item active state | 1 | `data-active="true"` on item | — | attr on STAGE2 ✓ |
| Date group header | 1 | `chat-conversation-group-header-{today/this_week/older}` | — | testid on STAGE2 ✓ |
| 3-dot menu button | 1 | `conversation-menu-menu-button` scoped in item | — | testid ✓ (not globally unique) |
| Delete menu item | 1 | `chat-conversation-menu-delete-menuitem` | — | testid ✓ |
| Delete dialog / title / message / confirm / cancel | 1 | `delete-confirm-dialog` / `-title` / `-message` / `-button` / `-cancel-button` | — | testid ✓ (already on ChatPage) |
| Welcome greeting | 1 | `chat-new-conversation-greeting` (`ChatPage.new_conversation_greeting`) | — | testid ✓ |
| Welcome logo | 4 | `img` within greeting (ScopedLocator/within) | `chat-new-conversation-logo-image` | ladder — no testid on STAGE2; unique inside greeting |
| Composer textarea | 1 | `chat-message-input` (`ChatPage.message_input`) | — | testid ✓ |
| New chat button | 1 | `sidebar-new-chat-button` (`ChatPage.new_chat_button`) | — | testid ✓ |
| Toast | 1 | `toast-message`, `toast-alert[data-severity]` (`ChatPage.toast_message/toast_alert`) | — | testid ✓ |

## Network Behavior
- DELETE `/api/v2/elitea_core/conversation/prompt_lib/{pid}/{id}` -> 204; DELETE `.../select_conversation/prompt_lib/{pid}` -> 204.
- Create: POST `/api/v2/elitea_core/conversations/prompt_lib/{pid}` -> 201 (`ConversationAPI.create_conversation`).

## Clarifications (case-text drift — NOT defects; no new tickets, #695 already tracks modal wording)
- Modal title/body text differ from case (live: "Delete confirmation" / "Are you sure to delete the {name} chat? It can't be restored.").
- Step 2 "Messages are displayed": API-created conversation has none; assert active state instead (or send a message in setup if the implementer wants literal parity).
- Step 9 "no toast": a success toast appears by design; only error toasts/banners must be absent.

## Known Defects
None observed. Console errors: none during the flow.

## Automation Hints
- Place in `automation/tests/ui/chat/`; markers `ui`, `chat`, `regression`, `p2`; `@pytest.mark.tms("ELITEA-2117")` + `@allure.issue(...)` pair; steps wrapped in `allure.step`.
- Reuse 2116's `open_delete_modal()` pattern. The destructive precondition (purging all conversations in the private project) makes this test unsafe in parallel xdist runs with other chat tests — mark serial/note in Run Report.
- Wait on `expect(...)` conditions only (item count to_have_count(0), greeting to_be_visible); no sleeps. Toast disappears on timer — assert it right after delete or skip the success-text assertion.
- Flow reaches the screen directly: `/app/chat` loads welcome state for an empty project with no navigation helpers.
