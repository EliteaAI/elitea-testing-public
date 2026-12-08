# Test Case: Create new conversation from Private project via +Chat with default LLM, auto-named

## Metadata
- **TMS ID**: ELITEA-2090
- **Priority**: l2 (case priority: high)
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`), Private project id 100 (`settings.elitea_project_id`, sidebar shows "Project: Private"), viewport 1700x1100, scripted python-playwright probe (storage state from `scripts/storage_state.py`)
- **User set**: `${TEST_USER}`
- **Analyst**: qa-engineer (analyst slot)
- **Status**: **ready-for-automation** - all 6 steps executed live, no product defect, console errors: none.
- **Supersedes** the earlier `lextend_..._ELITEA-2090.md` (2026-07, local-UI era): its extend target `tests/ui/chat/test_conversation_management.py` was removed from main (`3fcc1478` "remove unstable UI tests"), so no merged spec covers this flow. `extend-existing` and `already-covered` are impossible; fresh spec. Neighbours read: ELITEA-2091 spec (`test_chat_team_project_attach_files_change_llm_auto_name.py`, Team project, attachments + non-default LLM, different observable), ELITEA-2099/2098 (rename / open existing) - none asserts +Chat disabled/enabled toggling, default-LLM-on-blank-chat, or Private project.

## Preconditions
- Logged in (auth_state). Active project = Private (default `settings.elitea_project_id`; assert `project-selector-trigger` text contains "Private").

## Test Data
- First message: `Generate test cases for login functionality`

## Test Steps (live-confirmed)
1. `chat.navigate_to_chat()`, dismiss `platform-banner-close` if present. **Verify** `project-selector-trigger` text contains "Private" (text is `"P\nProject:\nPrivate"` - substring only).
2. **Verify** `sidebar-new-chat-button` is enabled (before click). Click it. **Verify** `chat-new-conversation-greeting` visible ("Hello, <user>! What can I do for you today?"), URL stays `/app/chat` (no id), and `sidebar-new-chat-button` is now **disabled** (`to_be_disabled`).
3. Click `chat-message-input`, fill the message. **Verify** input holds the text and `chat-send-button` appears (absent when empty).
4. **Verify** `model-selector-name` text is non-empty (default LLM; STAGE2 shows "GPT-6-Luna" - env/project-specific, DO NOT hardcode; record the name for step 6).
5. Click `chat-send-button`. **Verify** URL becomes `/app/chat/{id}?name=Generate+test+cases+for+login` (parse id), sidebar shows `chat-conversation-group-header-today` and a `chat-conversation-item-{id}`. "Naming" placeholder was observed live (poll) but is ~100ms-2.4s: tolerant `wait_for_naming_label_to_resolve()` only, never hard-assert appearance.
6. Wait for naming to resolve and AI answer (`wait_for_ai_response`, ~6s). **Verify**: conversation item title is non-empty, not "Naming"/"New Chat" (observed truncation "Generate test cases for login" - do NOT assert exact text; memory chat_naming_is_truncation...); `sidebar-new-chat-button` is **enabled** again (it re-enabled by ~0.5s after Send, not gated on generation - use `expect(...).to_be_enabled(timeout)` polling, never a synchronous read); second `chat-message-item` (AI) is present with non-empty text; `model-selector-name` still equals the step-4 name and the AI footer shows that model name.

## Expected Results
As per Verify lines; no console errors; network: POST `/api/v2/elitea_core/conversations/prompt_lib/{project}` 201, POST `select_conversation/...` 200, PUT `conversation/prompt_lib/{project}/{id}` 200 (x2).

## Coverage Map
### Axis 1
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Precondition: Private project | in Private | step 1 | selector text contains "Private" | asserted |
| 1 Navigate to Chats | Chats page shown | step 1 | project text + enabled +Chat | asserted |
| 2 Click +Chat | blank conversation, greeting, +Chat inactive | step 2 | greeting visible, URL no id, button disabled | asserted |
| 3 Type message | entered | step 3 | input value, send button | asserted |
| 4 Default LLM pre-selected | default LLM shown (e.g. GPT-5.2) | step 4 | non-empty model name | asserted; case's "GPT-5.2" is an example - name is env-specific (clarification) |
| 5 Click Send | Today entry with Naming spinner | step 5 | Today header + new conversation item; Naming not hard-asserted | asserted (spinner appearance: too brief, tolerant only) |
| 6 Naming done | auto-named, spinner gone, +Chat active, response rendered | step 6 | title non-placeholder, button enabled, AI message | asserted |
### Axis 2
- Model name unchanged after send and shown in AI footer - grounded: proves the default LLM was actually used for the request (observed live).
- URL gains `/chat/{id}` - grounded: conversation really persisted (also gives id for API cleanup).

## Clarifications (case text vs live; not defects)
- "GPT-5.2" is illustrative; STAGE2 default is "GPT-6-Luna" and varies per env/project config (also mutated by the settings default-LLM test). Assert non-empty + stability.
- Naming is client-side truncation of the first message, not an AI summary; "Naming..." is very brief.

## Concrete Handles (verified STAGE2)
| Element | rung | handle | suggested_testid | provenance |
|---|---|---|---|---|
| Project selector | 1 | `project-selector-trigger` | - | testid on STAGE2 ✓ |
| +Chat | 1 | `sidebar-new-chat-button` (`ChatPage.create_conversation_button` / `new_chat_button`; `click_new_chat`) | - | testid ✓; becomes `disabled` on blank chat |
| Greeting | 1 | `chat-new-conversation-greeting` | - | testid ✓ |
| Input / send | 1 | `chat-message-input`, `chat-send-button` | - | testid ✓ |
| Model name | 1 | `model-selector-name` (`get_selected_model_name`) | - | testid ✓ |
| Sidebar group/item | 1 | `chat-conversation-group-header-today`, `chat-conversation-item-{id}` | - | testid ✓ |
| Messages | 1 | `chat-message-item` (user, then AI) | - | testid ✓ (no role attr; order only - disambiguate by AI footer text/existing helpers) |

## Automation Hints
- All page-object members exist in `ChatPage`; likely zero new locators. Do not use `click_create_conversation()` (force-click + sleep); use `click_new_chat()`.
- Cleanup: parse id from URL, `conversation_api.delete_conversation(id)` in `finally`.
- Markers: ui, chat, p2, regression + TMS pair for ELITEA-2090.
- Do not delete the active conversation then immediately create another in the same tab (memory: console 400/500 race, not part of this case).
