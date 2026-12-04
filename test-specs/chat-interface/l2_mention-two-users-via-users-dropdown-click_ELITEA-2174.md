# Test Case: Chat - Team Project - Mention Two Users by Clicking Their Names in Participants Dropdown

## Metadata
- **TMS ID**: ELITEA-2174
- **Priority**: l2 (case `priority: medium`)
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`, Team project 48 "Elitea Automation"; frontend ref `release/2.0.9`), headless python-playwright probes (Playwright MCP chrome binary missing on host)
- **User set**: `${TEST_USER}` (owner, `autotest_user_admin`)
- **Status**: **ready-for-automation**
- **surface_key**: `chat-team-users-mention`
- **Neighbours checked**: `test-specs/chat-interface/l2_team-users-mention-and-remove-participants_ELITEA-2168.md` covers composer typed-`@` mentions and the removal flow on a different (localhost, `automation/testids`) build, and its step 11 clicks "All users", not individual names; no merged spec on origin/main (`automation/tests/ui/chat/`) drives the USERS dropdown row click -> `@name` insertion (grep of `chat-users-mention`/`users_access` in tests/pages: only `users_access_card/label` "Only You" asserts). NOT `already-covered`/`extend-existing`. The old "Add users" modal flow (`ChatPage.open_add_users_modal`, ELITEA-2167) no longer matches STAGE2: Invite Users now opens a **"Share Chat"** modal (see handles).

## Preconditions / Test Data
- Team project (`settings.elitea_team_project_id`, 48 on STAGE2). At least two other org users; used **Hrach Sargsyan** (user_1) and **Levon Dadayan** (user_2) (found by first-name search; env-specific -> resolve any two non-owner users at runtime or keep these two, they exist on STAGE2).
- The case wants "a conversation with at least two added participants" that already exists. Seed through the UI: New chat -> Invite Users -> add the two users -> Add -> Done -> send a plain seed message (e.g. `seed`) and wait for the LLM answer (so the conversation is a persisted, existing chat with history). Delete the conversation at the end via API (`DELETE /api/v2/elitea_core/conversation/prompt_lib/{project}/{id}` -> 204).
- IMPORTANT precondition ordering (see Finding 1): do the mention-send step on an EXISTING conversation (one that already has a message), not on the brand-new first message.

## Steps (all executed live on STAGE2)
1. Click the Users card count: `chat-users-access-collapsed-button` (aria-label "Users in this chat", badge `chat-users-access-collapsed-badge` = "3": owner + 2). Dropdown `chat-users-mention-dropdown` opens: summary `chat-users-access-summary` text "3 users", rows `chat-users-mention-everyone` ("Everyone"), `chat-users-mention-me` (owner, "(You)"+`chat-users-mention-owner`), one `chat-users-mention-user` per participant (name in `chat-users-mention-name`), footer `chat-users-mention-share` ("Share"). Click the `chat-users-mention-user` row filtered by "Hrach".
   - Verify: dropdown closes (`chat-users-mention-dropdown` not visible); composer `chat-message-input` text_content == `@Hrach Sargsyan ` (trailing space).
2. Reopen the dropdown (click `chat-users-access-collapsed-button` again; it does reopen), click the "Levon" user row.
   - Verify: composer text == `@Hrach Sargsyan @Levon Dadayan ` (second appended, first preserved).
3. Click into composer, press `End`, `press_sequentially("hi")` -> text `@Hrach Sargsyan @Levon Dadayan hi`. Send with **Enter** (`MI.press("Enter")`).
   - Verify: composer clears; a new user message item `chat-message-item` containing `@Hrach Sargsyan @Levon Dadayan hi` appears; message-item count goes N -> N+1 and STAYS N+1 (observed 2 -> 3 after a 20s wait; no `EliteaStage2 ... Anthropic Claude Haiku` assistant item is created) = "no LLM response". Notification delivery to the two users is NOT observable from a single session (scope note, same as ELITEA-2168).
- Side channels: no console errors observed. Network: send goes over the socket (to-user path), no REST assertion available; use the structural message-count check.

## Handles Reference
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `chat-users-access-collapsed-button` (aria-label "Users in this chat") | - | testid on STAGE2 ✓ |
| 1 | `chat-users-access-collapsed-badge` (text = user count incl. owner) | - | testid on STAGE2 ✓ |
| 1 | `chat-users-mention-dropdown` | - | testid on STAGE2 ✓ (source: UsersMentionDropdown.jsx:125 @ release/2.0.9) |
| 1 | `chat-users-mention-user` (one per participant; `.filter(has_text=name)`) | - | testid on STAGE2 ✓ |
| 1 | `chat-users-mention-name`, `chat-users-mention-everyone`, `chat-users-mention-me`, `chat-users-mention-owner`, `chat-users-mention-share`, `chat-users-access-summary` | - | testid on STAGE2 ✓ |
| 1 | `chat-message-input` (read via `text_content()`, type via `press_sequentially`) | - | testid on STAGE2 ✓ (already `ChatPage.message_input`) |
| 1 | `chat-message-item` (count; user + assistant items) | - | testid on STAGE2 ✓ |
| 1 | Seed flow: `sidebar-new-chat-button`, `plus-menu-button`, `invite-users-menuitem`, `share-search` (the `<input>` itself), `share-dropdown-row` (filter has_text), `share-add`, `share-selected-count`, `share-done`, `share-access-row`, `share-cancel`, `share-close` | - | testid on STAGE2 ✓ (none declared in ChatPage yet except `invite_users_menuitem`) |

Page-object gap: ChatPage has none of the `chat-users-mention-*` / `chat-users-access-collapsed-*` / `share-*` handles; declare them as class-level testid descriptors (all rung 1, no hints needed).

## Coverage Map
### Axis 1
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Precond: logged in; conversation with >=2 participants | exists | Setup (UI invite + seed message) | badge == 3 | asserted (setup) |
| 1 Open users dropdown via count, click user_1 | @user_1 inserted | step 1 | composer text == `@Hrach Sargsyan ` | asserted (label on STAGE2: "N users" card; case's "Whole Team (N)" variant not applicable to this private-share chat) |
| 2 Reopen dropdown, click user_2 | @user_2 appended | step 2 | composer text == both mentions | asserted |
| 3 Type "hi", send | sent; no LLM response; users notified | step 3 | message count N+1 stable, user text present, no assistant item | asserted; notification half not observable (single account) |
### Axis 2
- Dropdown closes after each row click (observed; asserts the single-click contract) - grounded in live behaviour.
- Dropdown lists exactly the two non-owner participants (+ Everyone, owner, Share) - guards seed correctness.

## Automation Hints
- `chat-send-button` click is intercepted on STAGE2 by the NPS survey widget ("How likely are you to recommend Elitea", bottom-right) - send with `message_input.press("Enter")`, or dismiss the widget ("Not now"). Platform banner `platform-banner-close` also overlays.
- Typing: `click()` + `press("End")` + `press_sequentially(text, delay=40)`; `fill()` bypasses mention handlers. Composer is not a textarea here: read with `text_content()`.
- Waits: wait for dropdown `chat-users-mention-dropdown` visible/hidden, wait LLM answer for the seed message by `chat-message-item` count == 2, never sleeps. The "no LLM response" check is a negative: after send, `expect(chat-message-item).to_have_count(N+1)` then assert it is STILL N+1 after a bounded poll (~10s; LLM answers arrived in 3-4s in the control run).
- Invite flow gotchas: selecting a row in `share-dropdown-row` does NOT add to the access list until `share-add` ("2 selected" footer) is clicked; `share-done` is disabled until then. Search by first name only, type via `keyboard.type` after clicking `share-search`.
- After `switch_project(48)` a `page.goto()` to a saved conversation URL can lose the project/plus-menu `invite-users-menuitem` (observed absent on an API-created empty conversation opened by URL); do the invite on a fresh "New chat" through the UI.
- `ChatPage.open_add_users_modal`/`add_users_*` (ELITEA-2167) target the retired "Add users" modal; do not reuse for seeding.

## Known Defects / Findings
- **Finding 1 (question, not filed - single-flow evidence, ambiguous vs case scope):** On a BRAND-NEW chat, after inviting users and clicking the two names in the dropdown, sending the very first message `@Hrach Sargsyan @Levon Dadayan hi` DID get an LLM reply ("I can see you mentioned ... I can't notify or tag people") in 2/2 runs, whereas on an existing chat (one prior message) the same send produced NO LLM reply (1/1, plus 20s wait). ChatBox.jsx:1210 treats `initialConversationUuid` specially. The case precondition says an existing conversation, so spec uses that; lead may want a separate repro/ticket for the first-message path.
- Case text drift (clarification): step 1 says "'N users' / 'Whole Team (N)'" - live card is "N users" (count includes owner).
