# Test Case: Chat – Conversation Rename – Save with 50 Characters (Boundary)

## Metadata
- **TMS ID**: ELITEA-2102
- **Priority**: l3 (case `priority: medium` -> `@pytest.mark.p2`)
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`, EliteaUI `origin/release/2.0.9`), Private project
- **Status**: ready-for-automation
- **surface_key**: `chat-conversation-context-menu`
- **Analyst**: qa-engineer. Live run via scripted python-playwright scratch test (pytest fixtures, deleted after).

## Preconditions
Logged in; case needs >=1 conversation -> test seeds its own via `conversation_api.create_conversation(...)` and deletes it in `finally` (same as ELITEA-2099).

## Test Data
- `NAME_50 = "A" * 50` (case Test Data).

## Test Steps
1. Navigate to `/chat`; hover the seeded row, open 3-dot menu, click `chat-conversation-menu-rename-menuitem` (label "Rename"; case says "Edit" - drift). **Verify** inline input visible.
2. `fill` the input with NAME_50. **Verify** `len(input_value) == 50` (all 50 accepted; live: 50, no `maxlength` attribute - limit is enforced in JS via `event.target.value.slice(0, MAX_CONVERSATION_LENGTH=50)`).
3. Click the check icon, capturing `PUT .../conversation/prompt_lib/{pid}/{id}`. **Verify** status 200, editor closes (input count 0), row text == NAME_50.
4. **Verify** no error toast (`get_toast_alert("error")` count 0). Live: 0. Optional: API `get_conversation(id)["name"] == NAME_50` (live: length 50) - persistence ground truth.

## Expected Results
50-char name accepted, saved and shown without errors.

## Coverage Map
### Axis 1 - Case coverage
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Precond: >=1 conversation | - | API seed | fixture | asserted |
| 1 Navigate, hover, 3-dot, Edit | name editable | step 1 | input visible | asserted ("Rename" label clarification) |
| 2 Clear + type 50 chars | all 50 accepted | step 2 | input value length 50 and == NAME_50 | asserted |
| 3 Click check | renamed with 50-char name | step 3 | PUT 200, editor gone, row text | asserted |
| 4 No error shown | success | step 4 | no error toast | asserted |
### Axis 2 - Analyst additions
- API `get_conversation` name check - proves server-side persistence, not just client re-render.
- PUT status 200 - independent ground truth for save.

## Concrete Handles (verified live on STAGE2; all already declared in `ChatPage`, ELITEA-2099)
| Element | rung | handle | suggested_testid | provenance |
|---|---|---|---|---|
| Row | 1 | `get_conversation_item(id)` (`chat-conversation-item-{id}`) | - | testid ✓ |
| Menu button / Rename item | 1 | `open_conversation_context_menu`, `click_conversation_menu_item("rename")` | - | testid ✓ |
| Inline input | 4 css | `ChatPage.conversation_name_input` | `chat-conversation-name-input` | ladder - no testid on STAGE2 |
| Check icon | 4 css | `ChatPage.conversation_name_confirm_button` | `chat-conversation-name-confirm-button` | ladder - no testid |
| Error toast | existing | `get_toast_alert("error")` | - | existing helper |
No new locators needed.

## Network Behavior
`PUT /api/v2/elitea_core/conversation/prompt_lib/{pid}/{id}` -> 200 (body contains the 50-char name).

## Known Defects Found During Exploration
None.

## Clarification (case-text drift, not a defect)
Menu item "Edit" is labelled "Rename" live. Source: `MAX_CONVERSATION_LENGTH = 50` in `src/common/constants.js`; `ConversationItem.jsx` slices input to it, so 50 is exactly the max accepted (51st char silently dropped - live typing 55 chars gave 50). That over-limit behaviour is not in this case; do not assert it here.

## Blocked Steps
None.

## Cleanup
Delete seeded conversation via API in `finally`.

## Automation Hints
- Neighbour: `automation/tests/ui/chat/test_chat_rename_conversation.py` (ELITEA-2099, merged to main) - different observable (14-char name, menu/icon inventory). Not coverage for the 50-char boundary; implement as a separate test (new file e.g. `test_chat_rename_conversation_50_chars.py`) reusing the same ChatPage handles; `ChatPage.rename_conversation_via_checkmark(new_name)` exists (line ~3976) and may be reused.
- Markers: `@pytest.mark.tms("ELITEA-2102")` + `@allure.issue(<case blob URL>)`, p2 + chat + regression.
