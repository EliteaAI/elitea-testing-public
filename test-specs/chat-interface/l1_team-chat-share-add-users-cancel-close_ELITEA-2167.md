# Test Case: Chat - Team Project - Create New Conversation and Add Users via Share Chat

## Metadata
- **TMS ID**: ELITEA-2167
- **Priority**: l1 (case `priority: high`)
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`, Team project 48 "Elitea Automation"; ref `release/2.0.9`), headless python-playwright probes (Playwright MCP chrome binary missing on host)
- **User set**: `${TEST_USER}` (owner `autotest_user_admin`)
- **Status**: **ready-for-automation**
- **surface_key**: `chat-team-share-chat-modal`
- **Neighbours checked**: ELITEA-2174 spec (`automation/tests/ui/chat/test_chat_mention_two_users_via_dropdown.py`, on main) uses `ChatPage.invite_users_via_share_modal` = plus menu "Invite Users" -> Add -> Done on a BRAND-NEW chat; it never uses the Users-card Share icon, the Save button, Cancel/x + "Leave" unsaved-changes dialog, the "Access updated" toast, or the sidebar multi-user icon. Not already-covered / extend-existing (different flow and observables). `ChatPage.open_add_users_modal`/`add_users_*` target a retired modal - do not reuse.

## Preconditions / Test Data
- Team project (`settings.elitea_team_project_id`). Users: case wants "sa" -> Hrach Sargsyan and "ad" -> Admin Bot; on STAGE2 neither "Admin Bot" exists nor is it needed. Live: query `sa` lists 19 users, query `ad` lists the same minus already-added. Pick by NAME via `.filter(has_text=...)`, never by position. Used: "Samvel Simonyan" (via `sa`), "Aliaksandr Valadzko" (via `ad`), third "Hrach Sargsyan", fourth "Levon Dadayan" (all non-owner, present on STAGE2; resolve at runtime if env differs). Note: a search with an already-typed value must be cleared first (Ctrl+A, Backspace) - typing appended to residual text ("saad" -> No matches).
- Cleanup: `ConversationAPI(browser_cookies, project_id=<team id>).delete_conversation(id)` (204). Created conversations also show in sidebar - delete in `finally`.

## IMPORTANT order deviation vs case (Finding 1)
On a **brand-new, unsent** chat there is NO Users card / Share icon in the PARTICIPANTS panel (expanded panel shows only the toggle; `chat-users-access-card` count 0) and the plus menu DOES contain `invite-users-menuitem`. The Users card with Share icon exists only once the conversation is persisted (after first send). So steps 3-7 must run AFTER a seed message is sent; the case's step 8 ("hi all") is then run last as written. Spec order: step 1 new chat -> send seed message ("Reply with the single word OK...") + wait for generation complete -> then case steps 2..7 -> step 8 "hi all" -> step 9.

## Steps (all executed live on STAGE2)
1. `click_new_chat()` in Team project. Verify greeting + `chat-participants-panel-toggle-button` visible (panel header text "Participants"; collapsed by default, `data-expanded`). Then send seed (Enter), wait `/chat/\d+` URL, `wait_for_generation_complete()`, conversation id from URL.
2. Open plus menu (`plus-menu-button`): items = attach, internal-tools, agents, pipelines, skills, toolkits, mcps - **no `invite-users-menuitem`** (verified after the conversation exists; on a blank chat it IS present - see Finding 1). Close with Escape.
3. Expand participants panel (toggle -> `data-expanded="true"`); `chat-users-access-card` text "Only You"; Share button `chat-users-access-share` (aria-label "Share"; visible without hover, hover not required) -> click. `share-modal` opens: title "Share Chat", `share-chat-name` = conversation name, tabs `share-tab-team` (selected) / `share-tab-externally`, text "People with access – 1", one `share-access-row` (owner, badge "Owner"), buttons `share-cancel`, `share-save` (disabled-looking until change), `share-close`.
4. Click `share-search`, type `sa` (delay 40) -> `share-dropdown` with `share-dropdown-row`s; click row has_text "Samvel" -> `share-selected-count` "1 selected" -> `share-add` -> count text "People with access – 2" and row appears after owner. Clear the field, type `ad`, pick "Aliaksandr" -> Add -> "People with access – 3"; rows: owner, Samvel Simonyan, Aliaksandr Valadzko (each non-owner row has `share-remove-row`; `share-remove-all` "Remove access for all" appears). `share-add` is DISABLED while 0 selected (clicking before selecting times out).
5. Click `share-save`: toast `toast-alert` text "Access updated" (data-severity success); the modal STAYS OPEN after Save (live contract asserted by the spec; nothing pending, so `share-close` closes it with no unsaved-changes dialog); card text "3 users"; `chat-users-access-collapsed-badge` "3" (visible when panel collapsed).
6. Reopen Share (modal shows "People with access – 1": saved users are NOT listed again in the Team-tab access list on reopen - observed 1 row; see Finding 2). Add a third user (Hrach), "People with access – 4"; click `share-cancel` -> warning dialog role=dialog "Warning / There are unsaved changes. Are you sure you want to leave?" with buttons "Cancel" and "Leave" (no testids) -> click "Leave" -> dialog + modal gone; card still "3 users".
7. Reopen, add a fourth user (Levon), click `share-close` -> same unsaved-changes dialog -> "Leave" -> modal gone; card still "3 users".
8. Type `hi all` in `chat-message-input` (press_sequentially) and send (Enter): user message appears, LLM answer arrives: `chat-message-item` count 2 -> 4 (generation completes; no restriction because users are shared).
9. Sidebar: group header `chat-conversation-group-header-today` contains the conversation item `chat-conversation-item-<id>` with child `conversation-multi-user-icon` (the multi-person icon). Assert by scoping to `chat-conversation-item-<conv_id>`.
- Side channels: no console errors observed. Delete via API -> 204.

## Handles Reference
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `chat-participants-panel-toggle-button` (`data-expanded`) | - | testid on STAGE2 ✓ |
| 1 | `plus-menu-button`, `invite-users-menuitem` | - | testid on STAGE2 ✓ (already declared in ChatPage) |
| 1 | `chat-users-access-card`, `chat-users-access-share`, `chat-users-access-summary`, `chat-users-access-label` | - | testid on STAGE2 ✓ (UsersAccessCard.jsx @ release/2.0.9; card/label declared; **share not declared**) |
| 1 | `chat-users-access-collapsed-badge` | - | testid on STAGE2 ✓ (declared) |
| 1 | `share-modal`, `share-chat-name`, `share-close`, `share-tab-team`, `share-search`, `share-dropdown-row`, `share-selected-count`, `share-add`, `share-save`, `share-cancel`, `share-access-row`, `share-access-list`, `share-remove-row`, `share-remove-all` | - | testid on STAGE2 ✓ (ShareChatModal/ShareTeamTab.jsx; declared in ChatPage: share_search_input, share_dropdown_row, share_add_button, share_selected_count, share_done_button, share_chat_name, share_close_button; **missing**: modal, tab-team, save, cancel, access-row, access-list) |
| 1 | `toast-alert` (+ `data-severity`) | - | testid on STAGE2 ✓ (`TOAST_ALERT_SEVERITY` exists) |
| 2 | unsaved-changes dialog: `role=dialog` name/text "unsaved changes", buttons `role=button name=Leave` / `Cancel` | `share-unsaved-leave-button` / `share-unsaved-cancel-button` | ladder - no testid on STAGE2 (verified: buttons have no data-testid; one dialog open at a time) |
| 1 | `chat-conversation-item-{id}`, `conversation-multi-user-icon` (child of item), `chat-conversation-group-header-today` | - | testid on STAGE2 ✓ |
| 1 | `chat-message-input`, `chat-message-item` | - | testid on STAGE2 ✓ (declared) |

Notes: `share-done` only exists on a blank-chat modal (Done); on an existing conversation the footer is Cancel + Save.

## Coverage Map
### Axis 1
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| 1 New chat; PARTICIPANTS panel visible | opens | step 1 | greeting + panel toggle visible | asserted |
| 2 plus menu has no Invite Users | absent | step 2 | `invite_users_menuitem` hidden/count 0 | asserted, **only after conversation exists** (clarification: blank chat shows it) |
| 3 Share icon -> modal, "People with access – 1" | opens on Team | step 3 | modal visible, tab-team selected, text | asserted (precedes with seed send; card/Share absent on blank chat) |
| 4 add 2 users via 'sa'/'ad' + Add | listed after owner; count 3 | step 4 | access-row count 3, owner first, text "– 3" | asserted |
| 5 Save | toast "Access updated"; card "3 users" | step 5 | toast text, card text; modal stays open, then x closes it with no warning dialog (badge "3" asserted in step 9) | asserted |
| 6 add third, Cancel, Leave | closed; not added | step 6 | third user row present pre-Cancel, unsaved-changes dialog, modal hidden, card "3 users" | asserted (adds the unsaved-changes dialog) |
| 7 add fourth, x, Leave | closed; not added | step 7 | same | asserted |
| 8 'hi all' send | sent; LLM responds | step 8 | `messages_container` count 4 + filter has_text "hi all" count 1 (no positional pick), generation complete | asserted |
| 9 Today + multi-person icon | listed with icon | step 9 | item in Today header w/ icon | asserted |
### Axis 2
- Dialog "unsaved changes" appears on both Cancel and x when changes pending - observed; asserts the Leave path is what discards.
- Server-side check that Cancel/x did not persist: card count stays "3 users" (also badge "3").

## Automation Hints
- Plus menu / Share clicks right after project switch can miss; reuse the retry pattern of `invite_users_via_share_modal`.
- Clear `share-search` between queries (Ctrl+A, Backspace) before typing the next one.
- Select rows by `has_text` name; the rows list changes (added users disappear from results).
- Write page-object methods for share modal (new class-level testid descriptors, rung 1, no hints needed) and for the Leave dialog (rung 2 role+name with `suggested_testid`).
- After Save the modal stays open: assert toast + card text, then click `share-close` and wait for `share-modal` hidden (no warning dialog); toast via `toast-alert` filter has_text "Access updated".
- NPS widget / platform banner may overlay - send with Enter.
- Seed message makes the LLM answer; wait with `wait_for_generation_complete` before opening Share.

## Known Defects / Findings
- **Finding 1 (clarification, case-text drift):** the case order (Share icon right after "+ Chat", step 2 "no Invite Users") does not match STAGE2: blank chat shows "Invite Users" and has no Users card; both flip once the conversation is persisted. Spec adapted (seed message first). Not a defect filed - lead may want a case-text clarification.
- **Finding 2 (not reproduced):** the analyst saw the reopened Team-tab list show only the owner after Save; the implementation run did not reproduce it, and the spec asserts no reopened count. Not a defect.
- "Admin Bot" user does not exist on STAGE2 - data drift; use any user matching "ad".
