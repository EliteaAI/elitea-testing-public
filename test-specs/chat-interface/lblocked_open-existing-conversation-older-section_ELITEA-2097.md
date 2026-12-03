# Test Case: Chat — Open Existing Conversation from Older Section

## Metadata
- **TMS ID**: ELITEA-2097
- **Priority**: l3 (case `priority: medium`)
- **Target**: STAGE2 (`https://stage2.elitea.ai/app`), analysed 2026-12-03
- **Analyst**: qa-engineer, analyst slot
- **Status**: **blocked** (test data — the precondition cannot be seeded). No product defect.
- **Neighbour check**: ELITEA-2095 AFS (`l3_open-existing-conversation-today-section_ELITEA-2095.md`) and `test_open_existing_conversation_from_this_week_section.py` cover other groups; NOT coverage for Older. Page-object helpers `is_conversation_group_visible/ is_conversation_in_group/ click_conversation_in_group/ get_conversation_group_toggle(group="older")` already take the group key.

## Blocker (live-observed)
Precondition "at least one conversation exists in the Older section" is false for the test user in EVERY project on STAGE2:
- `GET /api/v2/elitea_core/folder/prompt_lib/{pid}?sort_by=updated_at&sort_order=desc&grouped=true` -> `date_groups`: project 48 (Team) `today` 26 / `this_week` 0 / `older` 0; project 100 (Private) all 0; project 1 (Public) no groups. DOM agrees: `chat-conversation-group-header-older` count 0 everywhere.
- Groups are keyed on `updated_at` (`DATE_GROUP_ORDER = ['today','this_week','older']`, EliteaUI release/2.0.9 `conversationList.constants.js`). A new conversation is always `today`.
- Cannot be seeded: `POST /elitea_core/conversations/prompt_lib/{pid}` (ConversationCreate schema: name, is_private, participants, author_id, source, meta, instructions) ignores a passed `created_at`/`updated_at` (probe: returned server "now"; probe conversation 1365 deleted, 204). `ConversationUpdate` has no date field. Only an encrypted export import (`conversation_import`) could carry old dates; no such fixture exists in `test-data/` and its dates were not verified.
- Group is time-dependent: ambient data (a conversation not touched for > this week) is not guaranteed on a shared env, and conversations age out of Today only by calendar time.

## To unblock (pick one, lead/operator decision)
1. Provide a long-lived, never-touched conversation in a dedicated team project on the target env (read-only test: assert Older header present, `aria-expanded` default, expand, open, history, input, model chip, PARTICIPANTS), found at runtime via the `date_groups.older` API, `pytest.skip` is forbidden so the test must fail loudly if absent.
2. A backend/test hook or an encrypted export fixture with an old `updated_at` (needs verification the import preserves dates).

## Steps as they WILL run once data exists (from ELITEA-2095 handles, unverified for Older)
1. `navigate_to_chat`, `dismiss_platform_banner_dialog`, `switch_project(<project holding the old conversation>)`.
2. `chat-conversation-group-header-older` visible; its `[role=button][aria-expanded]` is `false` by default (code: only `today` is default-expanded; `initializeExpansion` also expands the group containing the SELECTED conversation, so start from bare `/chat` with no old conversation selected, and note bare `/chat` auto-resumes the last-viewed conversation — if that is the Older one the group will be expanded; pick a start state accordingly).
3. Click the header toggle -> `aria-expanded=true`, `chat-conversation-item-{id}` visible inside the group.
4-7. Click item; URL `/chat/{id}`; `chat-message-item` rows + `chat-messages-scroll-container` scrollable; `chat-message-input` enabled; `model-selector-button` text non-empty; PARTICIPANTS toggle `chat-participants-panel-toggle-button` expands, `chat-users-access-label` "Only You" (as ELITEA-2095 drift #2; no avatar).
Case text drift: step 6 "model or agent name" = `model-selector-button` on current UI; step 7 "participant" = USERS "Only You" card.

## Coverage Map
| Case element | Disposition |
|---|---|
| 1 Navigate to Chats | blocked (data) |
| 2 Older collapsed by default | blocked — group absent |
| 3 Expand lists older conversations | blocked |
| 4 Open conversation, history + scroll | blocked |
| 5 Input active | blocked |
| 6 Model/agent name | blocked |
| 7 PARTICIPANTS | blocked |
Steps 4-7 handles were verified live only for Today/Team (ELITEA-2095); not re-executed for Older because no Older conversation exists.
