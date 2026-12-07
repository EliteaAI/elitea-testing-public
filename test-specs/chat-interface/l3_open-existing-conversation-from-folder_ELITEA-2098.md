# Test Case: Chat - Open Existing Conversation from a Folder (expand, open, active highlight, switch)

## Metadata
- **TMS ID**: ELITEA-2098
- **Priority**: l3 (case `priority: medium` -> `@pytest.mark.p2`)
- **Environment Explored**: STAGE2 `https://stage2.elitea.ai/app/chat` (frontend ref `origin/release/2.0.9`); Private project 100, Team project 48 "Elitea Automation"; `${TEST_USER}`
- **Status**: ready-for-automation
- **surface_key**: `chat-folder-open-conversation`
- **Tooling note**: Playwright MCP chrome missing on this host; explored with scripted sync_playwright + `.playwright-mcp/target-storage-state.json`. The platform banner (`platform-banner-close`) intercepts pointer events on the top-right toggle - close it first.

## Overlap check
`test_chat_create_conversation_from_folder_context_menu.py` (ELITEA-2757) covers folder expand-on-first-send and conversation-in-folder, NOT opening an existing folder conversation, active highlight or switching. `test_open_existing_conversation_from_this_week_section.py` / ELITEA-2095 AFS cover date-group sections, not folders. No `already-covered`; fresh spec reusing `ChatPage` folder helpers.

## Preconditions
- Folder with >= 2 conversations, each with real message history. Test seeds its own (no ambient data).
- **Project choice is load-bearing for step 6 (PARTICIPANTS)**: in the Private project (100) NO participant badge renders (`showUsersSection = !isPrivateProject`; only the toggle exists). In the Team project (`settings.users_team_project_id` = 48 on STAGE2, 400 on DEV) `chat-participants-badge-users` renders. Run in the Team project. Read the id from settings, never hardcode.

## Test Data (generate-per-test, cleaned in `finally`)
1. Switch sidebar project to the Team project: `project-selector-trigger` -> `select-option-{id}`.
2. Folder: `POST {ELITEA_API_BASE}/elitea_core/folder/prompt_lib/{pid}` `{"name": "autotest_2098_<epoch>"}` -> `id` (existing `ChatPage.create_folder_via_api(name, project_id=pid)`).
3. Two conversations WITH history, created via UI (`sidebar-new-chat-button`, send "Reply with the word one." / "...two."; wait for AI response; read id from URL `/chat/{id}`). Do NOT seed via API create + send (#691: first UI send to a zero-message conversation creates a different conversation).
4. Move each into the folder via API: `PUT {ELITEA_API_BASE}/elitea_core/conversation/prompt_lib/{pid}/{conv_id}` body `{"folder_id": <fid>}` -> 200 (confirmed live). **Do NOT use `PUT /social/move_to_folder/prompt_lib/{pid}`: returned 500 on STAGE2 with the UI's own payload shape** (the UI itself moves via conversation edit, `useMoveToFolderConversation.hooks.js`). Not filed (not a case observable; noted in findings).
5. `page.reload()` / navigate to `/chat` so the sidebar reflects the move.
6. Cleanup: `DELETE .../elitea_core/conversation/prompt_lib/{pid}/{id}` (204) x2, `DELETE .../elitea_core/folder/prompt_lib/{pid}/{fid}` (204). (`delete_folder_via_api` exists.)

## Test Steps (all executed live; observed results)
Setup state quirk: after reload the folder holding the ACTIVE conversation renders already expanded (`data-expanded="true"`). To make step 2 a real expand, click `sidebar-new-chat-button` first (URL -> `/chat?create=1`, no active conversation), THEN assert `data-expanded="false"` before the click. (In the observed run the folder stayed expanded after New chat on a fresh load; assert-and-skip-click is NOT acceptable - collapse it first via `toggle_folder` if `data-expanded=="true"`, then verify false.)

1. Open `/chat`; locate folder `chat-folder-item-{fid}`.
   - Verify: visible, contains `chat-folder-icon` (observed: count 1).
2. Click `chat-folder-icon` inside the folder row (existing `expand_folder`/`toggle_folder`).
   - Verify: row `data-expanded="true"`; both `chat-conversation-item-{id1}` and `{id2}` visible inside the folder (`get_folder_conversation_items` count 2; before expand with empty folder: `chat-folder-empty-state` "No chats added").
3. Click `chat-conversation-item-{id1}` (scoped inside the folder row).
   - Verify: `chat-message-list` shows the seeded user message + AI reply text. **Do not assert URL immediately**: observed URL stayed `/app/chat` right after the first click and later became `/chat/{id}?name=...`; poll `expect(page).to_have_url(re /chat/{id1})` with timeout if URL is asserted at all, prefer message content + `data-active`.
4. Message input active: `chat-message-input` is_editable / enabled (observed True).
5. Model name: `model-selector-name` visible, non-empty (observed "Anthropic Claude Haiku 5.5" in Team project, "GPT-6-Luna" in Private - assert non-empty / equals the model the conversation was created with, never a literal).
6. PARTICIPANTS: with the panel collapsed `chat-participants-badge-users` is visible (Team project). Expand via `chat-participants-panel-toggle-button` (`data-expanded` false->true; use existing `expand_participants_panel_via_toggle`) -> USERS section renders (`chat-users-access-card`; label `chat-users-access-label` reads "Only You" for a conversation with no invitees on STAGE2 - "Users" is only the accordion title; `chat-participants-users-avatar` does not render there). Seeded conversation owner is the only participant; assert the badge/section visible, and the owner's name is shown (name text: read from the message header, observed `autotest_user_admin`). Collapse again before step 7.
7. Highlight: `chat-conversation-item-{id1}` has `data-active="true"`, `{id2}` has `data-active="false"` (this attribute EXISTS on release/2.0.9 - `ConversationItem.jsx:370`; the older memory claiming no `data-active` is superseded).
8. Click `chat-conversation-item-{id2}` in the same folder.
   - Verify: message list now shows the second conversation's text (not the first's), `{id2}` `data-active="true"`, `{id1}` `data-active="false"`; URL eventually contains `/chat/{id2}`.

## Coverage Map
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Pre: >=1 folder with conversations | exists | setup (API folder + 2 UI chats moved in) | setup | seeded |
| 1 locate folder, folder icon | folder shown with icon | `chat-folder-item-{fid}` + `chat-folder-icon` | step 1 | asserted |
| 2 expand | all conversations listed | `data-expanded`, item count 2 | step 2 | asserted |
| 3 open conversation | full history shown | `chat-message-list` text | step 3 | asserted |
| 4 input active | input active | `chat-message-input` editable | step 4 | asserted |
| 5 model/agent name | visible | `model-selector-name` | step 5 | asserted |
| 6 PARTICIPANTS correct | correct participant | users badge + expanded USERS section (Team project) | step 6 | asserted (Team project only; clarification below) |
| 7 highlighted | active highlighted | `data-active` | step 7 | asserted |
| 8 switch | window updates, previous unhighlighted | message text + `data-active` flip | step 8 | asserted |
Axis 2 extras: collapsed-before-expand state (grounded: verifies step 2 is a real transition); empty-state not shown after expand.

## Clarifications (case text vs live product - not defects)
- Step 6 "PARTICIPANTS shows correct participant": in the Private project no participants UI renders for a plain LLM chat (structural, same as ELITEA-2094/2095). Use the Team project.
- Step 7 "highlighted" is a CSS background; the stable handle is `data-active="true"`.

## Concrete Handles (verified on STAGE2, release/2.0.9)
| Element | rung | handle | suggested_testid | provenance |
|---|---|---|---|---|
| Folder row | 1 | `chat-folder-item-{id}` (+`data-expanded`) | - | testid on STAGE2 ✓ (existing `FOLDER_ITEM`) |
| Folder icon | 1 | `chat-folder-icon` scoped in row | - | testid on STAGE2 ✓ (`FOLDER_ICON`) |
| Folder empty state | 1 | `chat-folder-empty-state` | - | ✓ |
| Conversation item | 1 | `chat-conversation-item-{id}` (+`data-active`, `data-pinned`) | - | ✓ (`CONVERSATION_ITEM`) |
| New chat button | 1 | `sidebar-new-chat-button` | - | ✓ |
| Message list | 1 | `chat-message-list` | - | ✓ |
| Message input | 1 | `chat-message-input` | - | ✓ |
| Model name | 1 | `model-selector-name` | - | ✓ |
| Participants toggle | 1 | `chat-participants-panel-toggle-button` (`data-expanded`) | - | ✓ existing descriptor |
| Users badge (collapsed) | 1 | `chat-participants-badge-users` | - | ✓ (`PARTICIPANTS_BADGE.format("users")`) |
| Users section (expanded) | 1 | `chat-users-access-card` / `chat-users-access-label` | - | ✓ NOT yet declared in ChatPage - declare |
| Banner close | 1 | `platform-banner-close` | - | ✓ (BasePage) |

No positional handles needed. Expected new page-object work: `is_conversation_active(id)` (reads `data-active`), `chat-users-access-*` declarations, a folder-scoped `click_folder_conversation(folder_id, conv_id)`.

## Automation Hints
- Extend `ChatPage` only; reuse `create_folder_via_api`, `delete_folder_via_api`, `get_folder_item`, `expand_folder`/`toggle_folder`, `get_folder_conversation_items`, `expand_participants_panel_via_toggle`.
- No `FolderAPI`/move helper exists: add a small `move_conversation_to_folder_via_api` on `ChatPage` or `ConversationAPI` (PUT conversation `{"folder_id": id}`).
- Create-via-UI + AI reply waits use `wait_for_ai_response`; never sleeps.
- Close `platform-banner-top` before clicking the participants toggle (else click is intercepted).
- Markers: `@pytest.mark.tms("ELITEA-2098")` + `@allure.issue(<case blob/main URL>, "onetest-ai Test Case link")`, p2, chat, regression.
- Leaked artifacts from my probes were deleted via API (folders/conversations `at2098_*`).
