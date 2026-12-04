# Test Case: Chat - Team Project - Remove User from Conversation via Confirm Dialog

## Metadata
- **TMS ID**: ELITEA-2170
- **Priority**: l1 (case `priority: high`)
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`, Team project via `settings.elitea_team_project_id`, UI ref `release/2.0.9`), headless pytest scratch probe through `ChatPage` (Playwright MCP chrome binary missing on host; scratch deleted)
- **User set**: `${TEST_USER}` (owner `autotest_user_admin`)
- **Status**: **ready-for-automation**
- **surface_key**: `chat-team-users-participants-remove`
- **Neighbours checked**: ELITEA-2168 `test_team_chat_share_multi_users_mention_remove.py` removes access through the Share modal on a PERSISTED chat - different dialog, different observable. The older `l2_team-users-mention-and-remove-participants_ELITEA-2168.md` documents this same "Remove user?" flow but is retired/superseded and has no spec on main. No merged spec asserts the "Remove user?" modal. Not already-covered, not extend-existing (new flow; reuse methods/seed).

## KEY FINDING - where the control exists (read before implementing)
The USERS avatar group + hover trash icon + "Remove user?" dialog render ONLY while the conversation is **not yet saved** (`ExpandedParticipantsList.jsx`: `!isSaved && users.length` -> `UsersParticipantDropdown` with `onDeleteUser`; once saved it renders `UsersAccessCard` instead, whose dropdown rows have no delete). So the case's "conversation with >=2 participants" must be a NEW, UNSENT chat with users added via plus-menu "Invite users" (URL stays `/chat`). After the first Send the avatar group disappears (see 2168 AFS). No conversation is persisted, so no API cleanup is needed (no conv id).

## Preconditions / Test Data
- Team project (`switch_project(team)`), `start_new_chat`, `invite_users_via_share_modal(["Hrach","Levon"])` (user_1 = "Hrach Sargsyan" the one removed, user_2 = "Levon Dadayan" the one that stays; env-specific names, resolve at runtime if env differs). Do NOT send a message.

## Steps (all executed live on STAGE2)
1. `expand_participants_panel_via_toggle()` -> `chat-participants-users-avatar` x2 visible (+ `chat-participants-users-overflow-count` empty text). Hover an avatar (`hover(force=True)`: an `id="cover"` "@" overlay intercepts a normal hover) -> trigger `chat-participants-badge-button` becomes visible (hidden before hover). Click it -> `chat-participants-popper` visible, text "USERS | Hrach Sargsyan | Levon Dadayan | All users" (3 `[role=menuitem]`: two people rows + "All users" footer). Matches case step 1.
2. Hover the Hrach row (`chat-participant-row-user_<id>_`, located by `PARTICIPANT_ROW_PREFIX` + `has_text("Hrach")`, id is dynamic) -> inside it `chat-participant-remove-button` (`aria-label="Remove user"`, id DeleteButton) becomes clickable; hovering the button shows `role=tooltip` text "Remove user" (observed). Note popper-wide count of the remove button was 2 (one per person row) - always scope within the row.
3. Click it -> `role=dialog` text exactly "Remove user? | Are you sure to remove the Hrach Sargsyan user from chat? | Cancel | Remove".
4. Body text assertion: "Are you sure to remove the Hrach Sargsyan user from chat?" (case wording says "from conversation" - drift, live says "from chat"; assert live).
5. Click Remove (`Dialog.click_button(dialog, "Remove")`) -> dialog count 0; popper STAYS open and now reads "USERS | Levon Dadayan" (Hrach gone from dropdown); `chat-participants-users-avatar` count 2 -> 1 (Hrach gone from PARTICIPANTS panel). Residual-hover: `page.mouse.move(0, 0)` after confirm (same as `remove_agent_participant`).

## Handles Reference
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `chat-participants-panel-toggle-button`, `chat-participants-users-avatar`, `chat-participants-badge-users`, `chat-participants-badge-button`, `chat-participants-popper`, `chat-participant-remove-button`, `chat-participant-row-user_<id>_` | - | testid on STAGE2 ✓ (declared: `participants_users_avatar`, `participants_popper`, `PARTICIPANTS_BADGE`/`PARTICIPANTS_BADGE_BUTTON`, `PARTICIPANT_ROW_PREFIX`, `PARTICIPANT_REMOVE_BUTTON`; `open_participants_popover(section="users")` already clicks badge button but needs the avatar hover first - the button is not visible until the users section is hovered) |
| 1 | confirm dialog | - | `components.mui.Dialog.wait_for` / `click_button(dialog,"Remove")` - reused as-is (same dialog as agent removal) |
| 2 | tooltip "Remove user" | - | `get_by_role("tooltip")` / `aria-label="Remove user"` on the button; assert via `to_have_attribute("aria-label","Remove user")` plus tooltip role text |
New page-object work: a `remove_user_participant(name)` method (hover users section with force, open popper, hover row filtered by name, click remove, return dialog) + a `users_section_hover` step; no new testids required.

## Coverage Map
### Axis 1
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Precond: >=2 added participants in Team project | exist | setup (invite, no send) | avatar count 2 | asserted (setup; must be an unsent chat - see KEY FINDING) |
| 1 click avatar group -> dropdown shows participants + 'All users' | list | step 1 | popper text contains both names + "All users" | asserted |
| 2 hover user_1 row; trash icon + 'Remove user' tooltip | trash visible | step 2 | remove button visible in row; aria-label/tooltip "Remove user" | asserted |
| 3 click trash -> 'Remove user?' modal | modal | step 3 | dialog title "Remove user?" | asserted |
| 4 modal body text | 'Are you sure to remove the user_1 user from conversation?' | step 4 | dialog contains "Are you sure to remove the Hrach Sargsyan user from chat?" | asserted (clarification: live says "from chat") |
| 5 Click Remove -> modal closes; removed from dropdown + PARTICIPANTS | removed | step 5 | dialog hidden; popper lacks Hrach, retains Levon; avatar count 1 | asserted |
### Axis 2
- Levon remains (other user untouched) - added: guards against removing the wrong row.
- Popper stays open after removal - observed, not asserted.

## Findings
- Case-text drift (clarification): body says "from chat" not "from conversation"; control exists only in an unsaved chat; trigger is hover-revealed (case says "click avatar group").
- No console/side-channel errors surfaced. No defect.

## Automation Hints
- `hover(force=True)` on the avatar (cover overlay intercepts), then click `chat-participants-badge-button`. Scope remove button within the row; use `PARTICIPANT_ROW_PREFIX` + has_text, never position.
- `@pytest.mark.tms("ELITEA-2170")` + `@allure.issue(<case file blob URL>)`; title may be placed in `tests/ui/chat/`. Unsent chat leaves nothing to delete.
