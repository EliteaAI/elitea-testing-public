# Test Case: Team project - new conversation with file attachments (picker + drop) and a non-default LLM, auto-named

## Metadata
- **TMS ID**: ELITEA-2091
- **Priority**: l2 (case priority: high)
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`, release/2.0.9), team project 48 "Elitea Automation" (`settings.elitea_team_project_id`), viewport 1700x1100, scripted python-playwright probes (Playwright MCP chrome binary missing on host; storage state from `scripts/storage_state.py`)
- **User set**: `${TEST_USER}`
- **Analyst**: qa-engineer (analyst slot)
- **Status**: **ready-for-automation** - all steps executed live; no product defect. Two case-text clarifications (below). No merged spec covers this flow (neighbours: ELITEA-2197/2200 attach AFS, ELITEA-2090 lextend AFS - none switches model + sends with attachments in a Team project).

## Preconditions
- Logged in (auth_state). Active project = Team project (`ChatPage.switch_project(settings.elitea_team_project_id)` via sidebar `project-selector-trigger` -> `select-option-{id}`).
- Files: 2-3 small `.txt` files from `tmp_path` (`.txt` allowed). Do NOT attach 10 (see clarification 1).

## Test Data
- First message: `Please review the attached documents`
- Non-default model: the model that is NOT currently selected (default on STAGE2 = "Anthropic Claude Haiku 5.5"); pick option `model-selector-option-global.anthropic.claude-sonnet-5-5` ("Anthropic Sonnet 5.5"). Model lists are env-specific: implementer should read the current name from `model-selector-name`, then click any option whose `aria-selected="false"` and assert its displayed name equals that option's name.

## Test Steps (live-confirmed)
1. Switch to Team project, click `sidebar-new-chat-button`. **Verify** blank conversation: `chat-new-conversation-greeting`, `chat-message-input` visible; URL `/app/chat`. (Dismiss `platform-banner-close` if present.)
2. Click `plus-menu-button`. **Verify** menu shows: Attach Files (`chat-attach-menuitem-button`), Modules (`internal-tools-menuitem`), Agents (`agents-menuitem`), Pipelines (`pipelines-menuitem`), Skills (`skills-menuitem`), Toolkits (`toolkits-menuitem`), MCPs (`mcps-menuitem`), Invite Users (`invite-users-menuitem`).
3. Click `chat-attach-menuitem-button` inside `page.expect_file_chooser()`. **Verify** chooser opens.
4. `set_files([f1, f2])` in one chooser action. **Verify** chips `chat-attachment-chip-0`, `-1` with names `doc_1.txt`, `doc_2.txt` (each chip's inner text = filename).
5. Drag-drop a further file onto `chat-input` (dispatch `dragenter`/`dragover`/`drop` with a DataTransfer holding a File; confirmed live). **Verify** chip `chat-attachment-chip-2` = dropped file name, rendered identically to picker chips. (Dropping is the case's "alternatively" step - keep it as an additional attach in the same test.)
6. Click `model-selector-button`. **Verify** listbox with options `[data-testid^="model-selector-option-"]` (role=option; the current one has `aria-selected="true"`).
7. Click a non-default option. **Verify** `model-selector-name` text changed to it; reopening the selector shows that option `aria-selected="true"` and the others false (the "checkmark" = selected state; every option contains an svg, so assert via `aria-selected`, never svg presence).
8. Click `chat-message-input`, type the message (send button `chat-send-button` appears only when input non-empty).
9. Click `chat-send-button`. **Verify** user message (`chat-message-item`) contains the text and the filenames; `chat-artifact-file-card` x N show the filenames; URL becomes `/app/chat/{id}?name=...`; AI answer arrives (wait via `wait_for_ai_response`) and its footer shows the chosen model name.
10. **Verify** sidebar `chat-conversation-group-header-today` and a `chat-conversation-item-{id}` whose title resolves to non-empty, non-"Naming", non-"New Chat" text (observed "Review attached documents" - a truncated/derived title; do NOT assert exact text). "Naming" placeholder was seen live (poll, `isNamingPending`) but is very short-lived - tolerant `wait_for_naming_label_to_resolve()` only; never hard-assert its appearance (memory: chat_naming_is_truncation...).

## Expected Results
As per the Verify lines. No console errors observed.

## Coverage Map
### Axis 1
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| 1 Team project > Chats > +Chat | blank conversation | step 1 | greeting + input visible | asserted |
| 2 Click + | dropdown w/ Attach Files ("10 left"), Modules, Agents, Pipelines, Toolkits, MCPs, Invite Users | step 2 | menu item testids visible | asserted; **"10 left" counter -> clarification 2**; **Skills item also present (case omits)** - not asserted as exclusion |
| 3 Click Attach Files | file picker opens | step 3 | expect_file_chooser | asserted |
| 4 Select up to 10 files; counter decrements | files listed; counter decrements | step 4 | chips + names | asserted (2 files) - **10-file / counter -> clarifications 1-2** (10-limit covered by ELITEA-2197 AFS) |
| 5 Drag/drop | appear identically | step 5 | chip-2 name | asserted |
| 6 Click LLM selector | list opens | step 6 | options visible | asserted |
| 7 Select different LLM; checkmark | shown selected | step 7 | name text + aria-selected | asserted |
| 8 Type message | entered | step 8 | input value | asserted |
| 9 Send | message + files in thread | step 9 | message item text, file cards | asserted |
| 10 "Today" entry, "Naming..." resolves | auto-named, response generating | step 10 | resolved title + today header + AI response | asserted; Naming appearance not hard-asserted (too brief) |
### Axis 2
- Chosen model shown in AI answer footer and persisted selector - grounded: verifies the LLM change actually applied to the request (observed "Anthropic Sonnet 5.5" in footer/selector after send).
- Cleanup: delete created conversation via API (`ConversationAPI.delete_conversation`) - my probe conversations 1296/1297 on STAGE2 team project remain (analyst leftovers; implementer may ignore).

## Clarifications (case text vs live product; not defects)
1. "Select up to 10 files" - works, but one chooser action selecting >10 triggers the limit toast and once 10 attached the Attach item disables (ELITEA-2197 AFS/#1122). Spec uses 2+1 files; 10-limit is another case's observable.
2. The "10 left" counter is NOT visible in the plus-menu Attach Files item on release/2.0.9: the labelled instance (`showLabel`) renders only "Attach Files"; `Attach Files (N left)` exists only as the tooltip title of the hidden composer-toolbar AttachmentButton instance (`AttachmentButton.jsx:192-197`, tooltip testid `chat-attach-button-tooltip`, pointer-events none, not hoverable). Counter-decrement therefore is not assertable via UI; not asserted. Also case lists no Skills item though present.

## Concrete Handles (all verified on STAGE2)
| Element | rung | handle | suggested_testid | provenance |
|---|---|---|---|---|
| Project selector | 1 | `project-selector-trigger`, option `select-option-{id}` | - | testid on STAGE2 ✓ (existing `switch_project`) |
| New chat | 1 | `sidebar-new-chat-button` (`ChatPage.click_new_chat`) | - | testid ✓ |
| Plus menu | 1 | `plus-menu-button` | - | testid ✓ |
| Attach item | 1 | `chat-attach-menuitem-button` (`ChatPage.attach_files_button`, `attach_files_via_menu`) | - | testid ✓ |
| Menu items | 1 | `internal-tools-menuitem`, `agents-menuitem`, `pipelines-menuitem`, `skills-menuitem`, `toolkits-menuitem`, `mcps-menuitem`, `invite-users-menuitem` | - | testid ✓ |
| Chips | 1 | `chat-attachment-chip-{i}` (`ChatPage.CHAT_ATTACHMENT_CHIP`) | - | testid ✓ |
| Drop zone | 1 | `chat-input` | - | testid ✓ (events dispatched; no existing page-object drop helper - add `drop_file_on_composer` using a class-level locator) |
| Model button/name | 1 | `model-selector-button`, `model-selector-name` | - | testid ✓ |
| Model option | 1 | `model-selector-option-{model-id}` role=option, `aria-selected` | - | testid ✓ (existing `select_model()` uses text/role menuitem - stale, does not match role=option; use testid template) |
| Input / send | 1 | `chat-message-input`, `chat-send-button` | - | testid ✓ |
| Messages | 1 | `chat-message-item`, `chat-artifact-file-card` | - | testid ✓ |
| Conversation row | 1 | `chat-conversation-item-{id}`, `chat-conversation-group-header-today` | - | testid ✓ |

## Network / side channels
Console errors: none. Conversation id from URL `/chat/{id}`.

## Automation Hints
- Extend `ChatPage` (`attach_files_via_menu` exists, `wait_for_ai_response`, `wait_for_naming_label_to_resolve`, `switch_project`); add model-option testid template + drop helper. Tests dir `tests/ui/chat/`.
- Wide viewport (>=1700) keeps chip visibility deterministic (only 3 chips here, so low risk).
- Markers: p2, chat, regression + TMS pair for ELITEA-2091.
- Cleanup via API delete of the created conversation (id parsed from URL).
