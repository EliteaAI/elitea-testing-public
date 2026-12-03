# Test Case: Chat – Delete Confirmation Modal UI Validation

## Metadata
- **TMS ID**: ELITEA-2116
- **Priority**: l3 (case priority: medium)
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`, EliteaUI ref `origin/release/2.0.9`), headless python-playwright probe with target storage state (Playwright MCP chrome binary missing on host)
- **User set**: `${TEST_USER}`
- **Analyst**: qa-engineer (agent)
- **Status**: ready-for-automation

Related but NOT coverage: ELITEA-2114 (`l2_conversation-deletion_ELITEA-2114.md`) opens the same modal but its own assertions are the delete flow (cancel/confirm/auto-select). It is not merged to main as a spec (the old `test_conversation_management.py` delete tests were removed). 2116 asserts modal UI (backdrop, title, body, button order and styling) and Escape / outside-click dismissal, which 2114 does not. Page-object fields for the dialog already exist in `ChatPage` (`delete_confirm_*`, `get_conversation_menu_button`, `open_conversation_context_menu`, `CONVERSATION_MENU_ITEM`); no new locators are required except any style helpers.

## Preconditions
- Logged in. Test creates its own conversation via `conversation_api.create_conversation(f"autotest_2116_{ts}")` (pattern: `tests/ui/chat/test_pin_conversation.py`), deletes it in `finally` via `conversation_api.delete_conversation`.

## Steps (live-executed, all observations on STAGE2)
1. Navigate to chat; hover `chat-conversation-item-{id}`; click `[data-testid="conversation-menu-menu-button"]` scoped inside the item; click `[data-testid="chat-conversation-menu-delete-menuitem"]`.
   - Verify: `[data-testid="delete-confirm-dialog"]` visible; a `.MuiBackdrop-root` (last in DOM) is present, full viewport (1440x900), `background-color: rgba(0, 0, 0, 0.5)` (dims background).
2. Title: `[data-testid="delete-confirm-title"]` text == `"Delete confirmation"` (LIVE; case says "Delete conversation?" -> case-text drift, see Clarifications).
3. Body: `[data-testid="delete-confirm-message"]` text == `"Are you sure to delete the {conversation name} chat? It can't be restored."` (LIVE; case wording "Are you sure to delete conversation? It can't be restored." is stale). Name is truncated by the UI for long names; use a short unique name (`autotest_2116_<ts>`) and assert exact string.
4. Cancel: `[data-testid="delete-confirm-cancel-button"]` text "Cancel"; class `MuiButton-eliteaSecondary`; computed bg `rgba(255,255,255,0.1)`, color white, 1px solid transparent border. It is the secondary variant (translucent fill, NOT a literally outlined button) -> assert via class `MuiButton-eliteaSecondary` / non-red background.
5. Delete: `[data-testid="delete-confirm-button"]` text "Delete"; class `MuiButton-eliteaAlarm`; computed bg `rgb(215, 22, 22)` (red), color white. Position: bounding box x of Cancel (785) < x of Delete (872) -> Cancel left, Delete right.
6. Press `Escape` -> dialog count 0 (observed). Re-open the modal (hover, menu, Delete) then click outside the dialog on the backdrop (`page.mouse.click(5, 5)`) -> dialog count 0 (observed). Neither triggers a DELETE request (start `start_recording_delete_requests()` before and assert empty).
7. After each dismissal `chat-conversation-item-{id}` is still present/visible (observed count 1 both times), and `conversation_api` GET still returns the conversation.

Console: no errors during the run (observed `[]`).

## Coverage Map (Axis 1)
| Case element | Expected | Covered by | Asserted | Disposition |
|---|---|---|---|---|
| 1 open modal | background dimmed | step 1 | backdrop bg + dialog visible | asserted |
| 2 title | "Delete conversation?" | step 2 | live "Delete confirmation" | asserted (case drift, clarification) |
| 3 body | per case | step 3 | live string | asserted (case drift) |
| 4 Cancel left, outlined | | step 4 + 5 position | class + x-order | asserted (secondary, not outlined, clarification) |
| 5 Delete right, red | | step 5 | class + bg + x-order | asserted |
| 6 Escape / outside click closes, no delete | | step 6 | dialog gone + no DELETE | asserted both modes |
| 7 conversation remains | | step 7 | item visible + API GET | asserted |

Axis 2 additions: no DELETE request issued on dismiss (guards "Escape triggers deletion" fail criterion); no console errors.

## Concrete Handles
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `delete-confirm-dialog` | - | testid on STAGE2 (verified) |
| 1 | `delete-confirm-title` | - | testid on STAGE2 (verified) |
| 1 | `delete-confirm-message` | - | testid on STAGE2 (verified) |
| 1 | `delete-confirm-cancel-button` | - | testid on STAGE2 (verified) |
| 1 | `delete-confirm-button` | - | testid on STAGE2 (verified) |
| 1 | `chat-conversation-item-{id}`, `conversation-menu-menu-button` (scoped in item), `chat-conversation-menu-delete-menuitem` | - | testid on STAGE2 (verified) |
| 4 | backdrop `.MuiBackdrop-root` (last) | `delete-confirm-backdrop` | ladder - MuiBackdrop is a public MUI component class (not css-*); no testid on STAGE2. Dialog root has role=presentation, backdrop is its direct child. Scope under `delete-confirm-dialog` -> `.MuiBackdrop-root` (unique inside it). |
Style assertions: use `to_have_class(re.compile("MuiButton-eliteaAlarm"))` / `to_have_css("background-color", "rgb(215, 22, 22)")` on existing testid locators; no new locators needed.

## Clarifications (case-text drift, not product defects)
- Title live = "Delete confirmation", body live = "Are you sure to delete the {name} chat? It can't be restored." Already tracked for the sibling case as #695. Cancel is the secondary variant (translucent fill), not an outlined one.
- Known unrelated defect #694 (dialog `aria-labelledby` points to non-existent id; dialog has no accessible name). Do not use role=dialog+name; use testids.

## Automation Hints
- Escape works via `page.keyboard.press("Escape")`; outside click via `page.mouse.click(5, 5)` (backdrop covers viewport).
- Wait with `expect(dialog).to_be_hidden()`, never sleep.
- Cleanup in `finally` via API; run ELITEA-2116 conversation name short to avoid truncation.
- Markers: p3, chat, regression; `@pytest.mark.tms("ELITEA-2116")` + `@allure.issue` pair.
