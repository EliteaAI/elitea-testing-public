# Test Case: Chat – Folder Name Edited Inline During Creation – Cancel Discards Folder

## Metadata
- **TMS ID**: ELITEA-2120
- **Priority**: l3 (case: medium)
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`), scripted python-playwright probe with storage state (Playwright MCP chrome binary missing on host)
- **User set**: `${TEST_USER}`
- **Status**: ready-for-automation

Neighbours read: ELITEA-2132 AFS (create-folder via header icon; confirm path), ELITEA-2458/2131 spec `automation/tests/ui/chat/test_chat_folder_rename_no_change_checkmark_inactive.py` (uses `folder_name_cancel_button` only in rename flow, line ~74; asserts rename-cancel, NOT create-cancel with typed text). Not already-covered: no merged spec drives create -> type -> X -> folder absent.

## Preconditions
- Logged in, on `/chat`.

## Test Data
- Folder name typed: `Temp Folder` (case data). Use a unique-ish baseline folder created via `ChatPage.create_folder_via_api()` so "list unchanged" is a real comparison (live STAGE2 account had an empty folder list; empty-vs-empty is a weak check). Delete baseline via `delete_folder_via_api()` in finally. Beware leftover "Temp Folder" from other runs: assert on count of folders named exactly `Temp Folder` before == after rather than absolute absence if shared project.

## Test Steps
1. Navigate to `/chat`; record folder names (`[data-testid^="chat-folder-item-"]` texts) and the count of folders named "Temp Folder" as baseline.
   - Dismiss platform banner (`dismiss_platform_banner_dialog`) first.
2. Click `chat-create-folder-button` (`ChatPage.click_create_folder_button()`).
   - Verify: `chat-folder-name-input` visible, value "New folder", focused (observed live).
3. Replace the value with `Temp Folder` via `ChatPage.set_folder_name("Temp Folder")` (click + clear + press_sequentially; never bare Control+a).
   - Verify: input value == "Temp Folder". Observed `chat-folder-name-confirm-button[data-disabled="false"]` (valid name).
4. Start `start_recording_write_requests()`, click `chat-folder-name-cancel-button`.
   - Verify: `chat-folder-name-input` count 0 (editor closed) — observed immediately.
5. Verify no folder item contains "Temp Folder": names count == baseline count (observed 0 matches in DOM and by text).
   - Verify no folder write request fired (POST/PUT/DELETE containing `/folder/`) — observed none.
6. Verify folder list identical to baseline (same ordered names, same item count) after a short condition wait (e.g. `expect(...).to_have_count(n)`), no reload needed; optionally reload and re-compare to prove nothing persisted server-side.

## Coverage Map
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Pre: logged in, on Chats | – | step 1 | navigate | asserted |
| 1 click folder icon in CHATS header | editable entry appears | step 2 | input visible, "New folder" | asserted |
| 2 type 'Temp Folder' | name in input | step 3 | input value | asserted |
| 3 click X | input closes without saving | step 4 | input count 0, no folder write request | asserted |
| 4 no 'Temp Folder' in list | not created | step 5 | no matching folder items | asserted |
| 5 list unchanged | unchanged | step 6 | names/count == baseline, post-reload too | asserted |
| Expected final state / Fail "folder created despite cancel" | – | steps 5-6 | as above | asserted |

Axis 2 additions: no-write-request assertion (grounds "without saving" at the network layer); post-reload comparison (server-side proof).

## Concrete Handles (all verified live on STAGE2, rung 1 testid, all already in ChatPage)
| Element | Handle | ChatPage field |
|---|---|---|
| Create folder icon | `chat-create-folder-button` | `create_folder_button` / `click_create_folder_button()` |
| Name input | `chat-folder-name-input` | `folder_name_input` |
| Confirm | `chat-folder-name-confirm-button` (`data-disabled`) | `folder_name_confirm_button` |
| Cancel X | `chat-folder-name-cancel-button` | `folder_name_cancel_button` |
| Folder rows | `chat-folder-item-{id}` | `FOLDER_ITEM` / `get_folder_item(id)` |
No new locators needed; no page-object work except possibly a small helper to list folder names (use `[data-testid^="chat-folder-item-"]` as UPPER_CASE constant if added; check ledger first).

## Network Behavior
No folder POST/PUT/DELETE on cancel (observed). Console errors: none on STAGE2.

## Known Defects
None. Case text matches product.

## Cleanup
Delete baseline folder via `delete_folder_via_api(folder_id)` in `finally` (API route avoids the #1309 menu-delete testid regression noted in `_surface.md`).

## Automation Hints
- Reuse patterns from the rename spec (setup via API + reload because sidebar reflects API create only after reload).
- Markers: `@pytest.mark.tms("ELITEA-2120")` + `@allure.issue` pair, chat/regression/p3.
