# Test Case: Chat — Open Existing Conversation from Today Section (history, scroll, input, model, Context Budget, participant)

## Metadata
- **TMS ID**: ELITEA-2095
- **Priority**: l3 (case `priority: medium`)
- **Target**: STAGE2 (`https://stage2.elitea.ai/app`), re-analysed 2026-12-03 (supersedes the 2026-07 localhost AFS; the old spec `test_open_conversation_today_section.py` was deleted in 3fcc1478 — nothing on main covers this case)
- **Analyst**: qa-engineer, analyst slot
- **Status**: **ready-for-automation** — 8 steps executed live; no defect. TWO case-text drifts (clarifications, not defects, see "Live drift" below).
- **Neighbour check**: `test_open_existing_conversation_from_folder.py` (ELITEA-2098) is the pattern to copy (Team project, UI-seeded conversations, finally-cleanup). `test_open_existing_conversation_from_this_week_section.py` is a different observable (collapsed section, weak asserts) — NOT coverage. No spec asserts Today-scoped open + scroll + Context Budget + participants.

## Preconditions
- Logged in (auth_state). Target the **Team project** `settings.users_team_project_id` (STAGE2 = 48; DEV = 400) — never hardcode. Case allows "Private or Team"; the Private project's Today group renders (default project) but the Team project is where the PARTICIPANTS panel shows the USERS card (Private renders no `chat-participants-badge-users`, per ELITEA-2094/_surface). Use Team.
- Seed own data (do not depend on ambient chats): create 2 conversations via UI (`click_new_chat` -> `send_message` -> `wait_for_url(/chat/\d+)` -> `wait_for_ai_response`), the first with two exchanges (enough history to overflow for step 4; confirmed `scrollHeight 1725 > clientHeight 704` with 10 message items). **Do not seed via `ConversationAPI.create_conversation` + first UI send** (product defect #691: send into zero-message API conversation creates a new one). Second conversation needed so the click is a real "open existing" from a different open conversation. Delete both in `finally` via API.

## Steps (live-observed)
1. `chat.navigate_to_chat()`, `wait_for_page_load()`, `dismiss_platform_banner_dialog()`, `chat.switch_project(pid)`.  Verify: `get_selected_project_text()` contains team project name; Chats list rendered.
2. Verify Today group: `CONVERSATION_GROUP_HEADER.format("today")` visible; header's inner `div[role=button]` has `aria-expanded="true"` (observed true by default); seeded conv item `chat-conversation-item-{id}` visible inside it (`is_conversation_in_group(id,"today")`).
3. Navigate away (click the other seeded conversation), then `click_conversation_in_group(first_id,"today")`. Verify URL `/chat/{id}`; all seeded `chat-message-item` rows rendered, user prompts present in order.
4. Scroll: `chat_messages_scroll_container` (`chat-messages-scroll-container`, aria-label "scrollable content"): `scrollHeight > clientHeight`; set `scrollTop` / mouse wheel and assert `scrollTop` changes.
5. `chat-message-input` visible, enabled (`is_disabled()` False), editable.
6. `model-selector-button` visible with non-empty text (observed `Bedrock-GPT-5.6-Luna` on STAGE2). Do not hardcode the model; if comparing, read conversation's model via API.
7. Context Budget — see Live drift #1: click `context-budget-ring` (visible in composer bottom-right showing a number, aria-label "Context N% used"); popover testids then present: `context-budget-popover`, `context-budget-tokens` ("5 447 of 269 280 tokens"), `context-budget-percentage`, `context-budget-messages-count`, `context-budget-summaries-count`. Assert popover visible, tokens text matches `\d[\d\s ]*of [\d\s ]+tokens`, Messages count is a positive integer, Summaries count == "0". Observed Messages=12 for a 10-item conversation (counter != visible `chat-message-item` count, thought/tool entries likely counted) — do NOT assert equality with DOM item count; assert `>= 4` for a 2-exchange seed (implementer: confirm on fresh seed). Close popover (Escape) after.
8. PARTICIPANTS: `chat-participants-panel-toggle-button` (`data-expanded` false by default on STAGE2 — collapsed; click to expand, `expand_participants_panel_via_toggle()`). Verify heading text "PARTICIPANTS", `users_access_card` visible and `users_access_label` text "Only You" (the label element itself carries "Only You", not "Users") (observed; the owner-only conversation). Collapsed state shows `chat-participants-badge-users`. Correct-participant assertion: the conversation is private to its owner ("Only You"), which matches the seeded conversation being created by the test user; no avatar initials exist any more.

## Live drift vs case text (clarifications, not defects)
1. **Context Budget is no longer an always-visible "bottom right panel with Messages/Summaries counters"**: it is a `context-budget-ring` button that opens a "Context management" popover holding the counters. `context-budget-panel` (current `ChatPage.context_budget_panel`) is absent from the DOM on STAGE2 chat (count 0 both collapsed and with PARTICIPANTS expanded; pipeline test panel uses `context-budget-popover`). Existing `ChatPage.get_context_budget_*` helpers and `wait_for_context_management_widget` may be stale — the implementer must verify them live and add class-level `context_budget_ring` (testid) + `context_budget_popover` fields. Do not use the legacy `fallback=` lambdas.
2. **PARTICIPANTS panel no longer shows a user avatar with initials** (`chat-participants-users-avatar` count 0); the USERS section shows a card "Only You" (`chat-users-access-card/-label/-summary/-share`). Assert on that.
Also: panel is collapsed by default (case text implies visible).

## Coverage Map
| Case element | Expected | AFS step | Asserted where | Disposition |
|---|---|---|---|---|
| 1 Navigate to project, Chats | Chats page shown | 1 | project text + page load | asserted (Team project only) |
| 2 Today expanded with conversations | visible | 2 | header, aria-expanded, item | asserted |
| 3 Click conversation, full history | history displayed | 3 | URL + message items in order | asserted |
| 4 Scroll available | scrollable | 4 | scrollHeight/scrollTop | asserted |
| 5 Input active | active | 5 | visible/enabled/editable | asserted |
| 6 Model/agent name in input bar | visible | 6 | model-selector-button text | asserted |
| 7 Context Budget with Messages/Summaries | widget visible | 7 | ring -> popover counters | asserted (clarification: ring+popover) |
| 8 PARTICIPANTS shows correct participant | correct participant | 8 | USERS card "Only You" | asserted (clarification: no avatar) |

Axis 2 additions: scrollTop actually changes (CSS-overflow alone insufficient); Today scoping via group container so the click is provably in Today; console errors check (0 errors observed).

## Handles
| Element | Rung | Handle | Provenance |
|---|---|---|---|
| Today group | 1 | `chat-conversation-group-header-today` (existing `CONVERSATION_GROUP_HEADER`) | testid on STAGE2 ✓ |
| Group expanded state | 4 | `[role=button][aria-expanded]` inside the group | ladder, ARIA state filter; hint `chat-conversation-group-toggle-button` |
| Conversation item | 1 | `chat-conversation-item-{id}` | testid ✓ |
| Messages | 1 | `chat-message-list`, `chat-message-item` | testid ✓ |
| Scroll container | 1 | `chat-messages-scroll-container` | testid ✓ |
| Input / model | 1 | `chat-message-input`, `model-selector-button` | testid ✓ |
| Ring / popover / counters | 1 | `context-budget-ring`, `context-budget-popover`, `context-budget-tokens`, `context-budget-messages-count`, `context-budget-summaries-count` | testid ✓ (ring/popover not yet fields in chat_page.py) |
| Participants toggle | 1 | `chat-participants-panel-toggle-button` (`data-expanded`) | testid ✓ |
| Users card | 1 | `chat-users-access-card` / `-label` / `-summary` | testid ✓ |

## Cleanup
Delete both seeded conversations via `ConversationAPI.delete_conversation` in `finally`.
