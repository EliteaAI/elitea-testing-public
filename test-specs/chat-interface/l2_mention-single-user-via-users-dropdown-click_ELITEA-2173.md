# Test Case: Chat - Team Project - Mention Single User by Clicking Name in Participants Dropdown

## Metadata
- **TMS ID**: ELITEA-2173
- **Priority**: l2 (case `priority: medium`)
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`, Team project via `settings.elitea_team_project_id`), headless python-playwright probe through `ChatPage` (Playwright MCP chrome binary missing on host)
- **User set**: `${TEST_USER}` (owner `autotest_user_admin`)
- **Status**: **ready-for-automation**
- **surface_key**: `chat-team-users-mention`
- **Neighbours checked**: `automation/tests/ui/chat/test_chat_mention_two_users_via_dropdown.py` (ELITEA-2174, on main, commit 570491c1) drives the same dropdown with TWO users; it clicks user_1 and asserts composer `@name ` mid-flow but its send is always the two-mention message. 2173 asserts a different observable (the single-mention message `@user_1 hi` is sent, +1 message, no LLM reply). Not already-covered. Not extend-existing: the sibling is a different case with its own flow; reuse the page-object methods and seed pattern, write a separate small spec (or, at implementer's discretion, parameterize 2174's body by mention count - do not weaken 2174). Also `test_team_chat_share_multi_users_mention_remove.py` (2168) clicks Everyone, not a named user.

## Preconditions / Test Data
- Team project, owner of a PERSISTED conversation with one invited user. Seed: `navigate_to_chat`, `dismiss_platform_banner_dialog`, `switch_project(team)`, `click_new_chat`, `invite_users_via_share_modal(["Hrach"])`, `send_message("Reply with the single word OK and do not ask any questions.", use_enter=True)`, wait url `/chat/\d+`, `wait_for_generation_complete`. Observed badge `chat-users-access-collapsed-badge` text "2" (owner + 1).
- user_1 = "Hrach Sargsyan" (first-name query "Hrach"; exists on STAGE2; env-specific). "hi" suffix per case.
- Cleanup: `ConversationAPI(browser_cookies=_browser_cookies, project_id=str(settings.elitea_team_project_id)).delete_conversation(conv_id)` in `finally` (verified: deleted OK).

## Steps (all executed live on STAGE2)
1. Panel is collapsed by default on the persisted chat; `open_users_mention_dropdown()` (click `chat-users-access-collapsed-button`) -> `chat-users-mention-dropdown` visible. Observed text: "2 users | AA | autotest_user_admin | (You) | Owner | Hrach Sargsyan | Share" (rows: `chat-users-mention-me` + `-owner`, one `chat-users-mention-user` with `chat-users-mention-name`, `chat-users-mention-share`; `chat-users-mention-everyone` also present). Assert exactly one `users_mention_user` row has_text "Hrach Sargsyan".
2. `click_users_mention_user("Hrach")` -> dropdown hidden; composer (`chat-message-input`, contenteditable) `get_composer_text()` == `"@Hrach Sargsyan "` (trailing space) - observed.
3. "Highlighted/formatted": composer innerHTML is plain text `@Hrach Sargsyan ` - NO chip/tag element, no testid, in the composer. Highlight is not assertable; assert the text only (Axis 1 disposition: clarification). Do not spec a style assertion.
4. `message_input.click()`, `press("End")`, `press_sequentially("hi", delay=40)` -> text `@Hrach Sargsyan hi` (observed; NOTE composer text then has a single space between name and "hi"), `press("Enter")`. Observed: `chat-message-item` count 2 -> 3 and stayed 3 after a 10s wait; last item text contains "@Hrach Sargsyan hi" (rendered as plain `span` in the message body); no assistant reply. Composer clears (as in 2174). Notification to user_1 is not observable from a single session.

## Handles Reference
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `chat-users-access-collapsed-button`, `chat-users-access-collapsed-badge`, `chat-users-mention-dropdown`, `chat-users-mention-user`, `chat-users-mention-name` | - | testid on STAGE2 ✓ (all declared in ChatPage: `users_access_collapsed_button`, `users_access_collapsed_badge`, `users_mention_dropdown`, `users_mention_user`) |
| 1 | `chat-message-input`, `chat-message-item` | - | testid on STAGE2 ✓ (`message_input`, `messages_container`) |
| 1 | Seed: `plus-menu-button`, `invite-users-menuitem`, `share-search`, `share-dropdown-row`, `share-add`, `share-done` | - | testid on STAGE2 ✓ (via `invite_users_via_share_modal`) |
Methods reused as-is: `open_users_mention_dropdown`, `click_users_mention_user`, `get_composer_text`, `invite_users_via_share_modal`, `get_current_conversation_id`, `wait_for_generation_complete`. No new page-object declarations required.

## Coverage Map
### Axis 1
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Precond: logged in; conversation with >=1 added participant | exists | setup (UI invite + seed message) | badge == "2" | asserted (setup) |
| 1 Open conversation, click Users card count -> dropdown shows people with access | dropdown shows user_1 | step 1 | `users_mention_dropdown` visible; one row has_text user_1 | asserted (card reads "N users"; "Whole Team (N)" variant N/A on privately shared chat - clarification) |
| 2 Click user_1's name -> @user_1 inserted | text inserted | step 2 | composer text == "@Hrach Sargsyan "; dropdown hidden | asserted |
| 3 Mention highlighted/formatted | highlighted | step 3 | n/a | clarification: composer holds plain text, no chip/element to assert; text assertion in step 2 is the stable handle |
| 4 Type 'hi', send '@user_1 hi' -> sent; user notified; no LLM response | sent, no LLM | step 4 | composer text before send; message count 3 and last item contains "@Hrach Sargsyan hi"; count stays 3 (negative via `pytest.raises(AssertionError)` on to_have_count(4, 10s) as in 2174) | asserted; notification half not observable (single account) |
### Axis 2
- Dropdown closes after row click - observed single-click contract (same as 2174).
- Composer clears after send - observed.

## Findings
- Case-text drift (clarification, not defect): "Whole Team (N)" label and "highlighted" mention do not exist as such live; the card is "N users" and the composer is plain text.
- Possible question (carried from 2174 Finding 1, not re-tested): a brand-new chat's first message with mentions got an LLM reply; this case uses an existing conversation per its precondition.
- Side channels: no errors surfaced in the probe.

## Automation Hints
- Send with `message_input.press("Enter")` (NPS widget can intercept the send button on STAGE2); `press_sequentially` not `fill`.
- Same seed/teardown as 2174; keep the case's own tms/issue pair: `@pytest.mark.tms("ELITEA-2173")` + `@allure.issue(<ELITEA-2173 case file blob URL>)`. Case file path under `onetest-ai-tm-Elitea/tests/automated-full-regression-ui/chat/` (file name must carry ELITEA-2173).
