# Test Case: Chat - Team Project - Add Multiple Users, Mention Users, View Users Dropdown and Remove Access (Share Chat)

## Metadata
- **TMS ID**: ELITEA-2168
- **Priority**: l1 (case `priority: high`)
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`, Team project via `settings.elitea_team_project_id`), headless python-playwright probes through the project's `ChatPage` (Playwright MCP chrome binary missing on host)
- **User set**: `${TEST_USER}` (owner `autotest_user_admin`)
- **Status**: **ready-for-automation**
- **surface_key**: `chat-team-share-chat-modal`
- **Supersedes**: the older `l2_team-users-mention-and-remove-participants_ELITEA-2168.md` (retired "Add users" modal / "Remove user?" dialog flow; do NOT follow it). Handles in that file for the Invite Users modal and `chat-participant-remove-button` no longer apply.
- **Neighbours checked**: ELITEA-2167 spec `automation/tests/ui/chat/test_team_chat_share_add_users_cancel_close.py` (on main) - same Share Chat modal, shares page-object methods (`open_share_modal_from_users_card`, `share_modal_add_user`, unsaved-changes dialog). It never deselects a selected row, never opens the users dropdown, mentions or removes. Not already-covered / extend-existing (different observables; same-flow overlap is setup only). ELITEA-2174 (`test_chat_mention_two_users_via_dropdown.py`) clicks dropdown rows to mention - overlaps step 6 hover only partially; different case.

## Preconditions / Test Data
- Team project, owner of a PERSISTED conversation. Case says "existing conversation": on a blank chat there is no Users card / Share icon (see 2167 Finding 1), so create via UI and send a seed message ("Reply with the single word OK ...") and `wait_for_generation_complete`; cleanup `ConversationAPI(...).delete_conversation(id)` in `finally`.
- Users (non-owner, exist on STAGE2; resolve at runtime if env differs): user_1 "Samvel Simonyan" (query `sa`), user_2 "Aliaksandr Valadzko" (`ad`), user_3 "Hrach Sargsyan" (`Hrach`), user_4 "Levon Dadayan" (`Levon`). Select rows by `has_text`, never by position.
- Case's "@Test Bot hi" -> "Test Bot" does not exist; mention a real participant instead (user_1, "@Samvel Simonyan hi"). "@Everyone hi" as written.

## Steps (all executed live on STAGE2)
1. New chat, seed message, wait generation; `chat.open_share_modal_from_users_card()` (expands panel, hover card, click `chat-users-access-share`). Case step 1 ("PARTICIPANTS panel with Users card") -> card text "Only You" (`chat-users-access-card`).
2. In the modal: for each of user_1..user_4 do: click `share-search`, Ctrl+A/Backspace, type query (delay 40), click `share-dropdown-row` filter has_text name. `share-selected-count` reads "1 selected".. "4 selected" (observed). Click the `share-dropdown-row` for user_4 AGAIN -> `share-selected-count` "3 selected" (observed; row stays visible, toggles off). `share-add` stays enabled.
   - NOTE: the existing `ChatPage.share_modal_add_user` selects ONE user and clicks Add per call - it does NOT cover the multi-select-then-deselect flow; implementer needs a new method (select N rows, deselect one) without clicking Add in between.
3. Click `share-add` -> `share-access-row` count 4 (owner, user_1, user_2, user_3; user_4 absent), modal text "People with access – 4". Click `share-save` -> `toast-alert` "Access updated"; card `chat-users-access-card` text "4 users" (owner included). Modal stays open after Save -> `share-close` (no unsaved dialog).
4. Collapse panel (`collapse_participants_panel_via_toggle`), click `chat-users-access-collapsed-button` -> `chat-users-mention-dropdown` visible. Text order observed: "4 users | Everyone | AA autotest_user_admin | (You) | Owner | <people alphabetical> | Share". Testids: `chat-users-mention-everyone` (LI), `chat-users-mention-me` (own row, text "(You)", contains `chat-users-mention-owner` "Owner"), `chat-users-mention-user` x3 (people, each with `chat-users-mention-name`), `chat-users-mention-share`. Case wording "owner first with Owner badge, own row not clickable": owner row is the `-me` row; assert it is NOT a `chat-users-mention-user`.
5. Escape the dropdown. Click `chat-message-input`, type `@` -> `chat-user-mention-list` visible listing PARTICIPANTS: the three people + "Everyone" (owner excluded). Type "Samvel" to filter, click first `[data-testid^="chat-user-mention-item-"]` -> composer text "@Samvel Simonyan " (`get_composer_text()`); type "hi", Enter. `chat-message-item` count seed(2) -> 3 (+1 only, **no assistant reply** - assert the +1 delta, not a timed absence); user message text "@Samvel Simonyan hi" via `get_user_message_texts()`. "Notification badge" is visible only to the mentioned user's own session - NOT assertable (Axis 1 disposition clarification).
6. Open the dropdown, hover a `chat-users-mention-user` row: it contains ONLY the `mention-icon` (the "@" svg, class `mention-icon`, no testid) - descendant `[data-testid]` set is just `chat-users-mention-name`; no button, no delete icon. Assert `row.locator("button")` count 0 and the row's only testid descendant is the name.
7. Open Share again, hover `share-access-row` filter has_text user_3 ("Hrach"), click its `share-remove-row` -> row count 3 immediately, modal text "People with access – 3" (client-pending). Click `share-save` -> toast "Access updated"; card "3 users"; close modal (`share-close`); reopen dropdown: user_3 absent (people: user_1, user_2). Card count -1 (4->3).
8. Reopen Share, hover user_1 row (the case's "user_2" slot: one of the remaining people), click `share-remove-row`, click `share-cancel` -> role=dialog "Warning / There are unsaved changes. Are you sure you want to leave? / Cancel / Leave" (`unsaved_changes_dialog`). Click `unsaved_changes_leave_button` -> dialog + modal hidden; card still "3 users" (observed `CARD2 3 users`), i.e. access kept. (Case's "Cancel and Leave" = Cancel footer button, then Leave in the warning.)
9. Collapse panel, open dropdown, click `chat-users-mention-everyone` -> dropdown closes, composer text "@Everyone " (observed `'@Everyone '`). "Highlighted" = rendered as a mention chip/tag in the contenteditable; text assertion above is the stable handle (visual highlight not asserted).
10. Type "hi", Enter -> user message "@Everyone hi" (`get_user_message_texts()` last), `chat-message-item` count +1 again (3 -> 4), no assistant reply. Notification delivery to others not assertable (single account).

## Handles Reference
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `chat-users-access-card`, `chat-users-access-share`, `chat-users-access-collapsed-button`, `chat-users-access-collapsed-badge` | - | testid on STAGE2 ✓ (declared in ChatPage) |
| 1 | `share-modal`, `share-search`, `share-dropdown-row`, `share-selected-count`, `share-add`, `share-save`, `share-cancel`, `share-close`, `share-access-row` | - | testid on STAGE2 ✓ (declared) |
| 1 | `share-remove-row` (child of `share-access-row`, visible after row hover) | - | testid on STAGE2 ✓ - **NOT declared in ChatPage**: add as `ScopedLocator` within `share_access_row` or class-level `share_remove_row_button` filtered by row |
| 1 | `chat-users-mention-dropdown`, `chat-users-mention-user` (+ `chat-users-mention-name`) | - | testid on STAGE2 ✓ (`users_mention_dropdown`, `users_mention_user` declared) |
| 1 | `chat-users-mention-everyone`, `chat-users-mention-me`, `chat-users-mention-owner`, `chat-users-mention-share` | - | testid on STAGE2 ✓ - **not declared** (add) |
| 1 | `chat-user-mention-list`, `chat-user-mention-item-{id}` / prefix | - | testid on STAGE2 ✓ (declared: `user_mention_list`, `USER_MENTION_ITEM_PREFIX`) |
| 2 | unsaved-changes dialog `role=dialog` has_text "unsaved changes"; button Leave | `share-unsaved-leave-button` / `share-unsaved-dialog` | ladder - declared already (`unsaved_changes_dialog`, `unsaved_changes_leave_button`) |
| 3 | "@" mention-icon inside a users-dropdown row | `chat-users-mention-at-icon` | ladder - svg inside `.mention-icon` wrapper only; assert via ABSENCE of `button` in the row and name-only testid descendants instead of declaring it |
| 1 | `chat-message-input` (contenteditable; `get_composer_text`), `chat-message-item`, `toast-alert` | - | testid on STAGE2 ✓ (declared) |

## Coverage Map
### Axis 1
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Precond: owner of conversation in Team project | - | setup | seed send + persisted id | asserted |
| 1 Open conversation; PARTICIPANTS/Users card visible | card visible | step 1 | `users_access_card` visible "Only You" | asserted |
| 2 pick user_1..4, click user_4 again -> unchecked, "3 selected" | "3 selected" | step 2 | `share_selected_count` text | asserted |
| 3 Add, Save -> user_1/2/3 listed; card "N users" | 3 rows + owner; "4 users" | step 3 | access-row count/names; card text; toast | asserted |
| 4 click "N users" -> dropdown order, (You) not clickable, Owner badge | Everyone, (You)/Owner, people | step 4 | testids `-everyone`, `-me`, `-owner`, `-user` order + `-me` not a `-user` | asserted |
| 5 '@Test Bot hi' send -> sent, notification badge, no LLM | sent; +1 msg | step 5 | message delta +1 and text | asserted (name substituted; notification badge on the recipient's side not assertable) |
| 6 hover person -> only "@", no delete | no delete | step 6 | row has no button; only name testid | asserted |
| 7 hover user_1, x, Save -> removed; count -1; not in dropdown | removed | step 7 | row count, card "3 users", dropdown | asserted |
| 8 hover user_2, x, Cancel, Leave -> keeps access | kept | step 8 | dialog text, card "3 users", dropdown | asserted |
| 9 click Everyone -> @Everyone in composer, highlighted | text | step 9 | composer text "@Everyone " | asserted (highlight styling not asserted) |
| 10 'hi' send '@Everyone hi' -> notify all, no LLM | +1 msg | step 10 | message delta +1 | asserted (notification delivery not assertable) |
### Axis 2
- Composer `@` popper lists participants + Everyone and excludes the owner - added: grounds step 5's substitution of "Test Bot".
- Message-count delta (+1 not +2) used for "no LLM response" - added: structural, per #1119 digest note.

## Findings
- **#1119 ("All users"/dropdown Everyone item inserts nothing) is NOT reproduced on STAGE2 (release/2.0.9)**: the dropdown now has a dedicated `chat-users-mention-everyone` row and clicking it inserts "@Everyone " correctly. The older "All users" footer was replaced by "Share". Flag for the lead: #1119 may be stale on this release (verify on DEV before closing; not mine to close).
- Case-text drift (clarification, not defect): case says user_1 removed in step 7 and user_2 in step 8; live both flows work with any listed person; step 5 "Test Bot" does not exist; step 1 order (blank chat has no Users card). Share modal replaced the old Add users/Remove-user dialog.
- Share modal list on reopen: after Save the reopened modal listed saved users in this run (consistent with 2167 run); not asserted.
- Side channels: no console errors observed in the probe flow.

## Automation Hints
- New page-object work: multi-select-without-Add helper, `share_remove_row` scoped within row (hover first), declarations for `chat-users-mention-everyone/-me/-owner`. Reuse everything else from 2167.
- Clear `share-search` between queries. Collapse the panel (`collapse_participants_panel_via_toggle`) before using `chat-users-access-collapsed-button`; badge/button invisible while expanded.
- Escape dismisses the users dropdown.
- Setup creates a conversation that triggers an LLM reply: wait generation complete before opening Share.
