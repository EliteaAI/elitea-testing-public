# Test Case: Chat – Folder Name Edited Inline During Creation with Custom Name

## Metadata
- **TMS ID**: ELITEA-2119
- **Priority**: l3 (case: medium)
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`), scripted python-playwright probe with target storage state (project 100)
- **User set**: `${TEST_USER}`
- **Status**: ready-for-automation
- **Case file**: `onetest-ai-tm-Elitea/tests/automated-full-regression-ui/chat/ELITEA-2119_chat-folder-name-edited-inline-during-creation-with-custom-name.md`

Neighbours read: ELITEA-2132 AFS (header-icon create + default-name confirm; NO spec for it merged to origin/main), ELITEA-2120/2134 spec `test_chat_folder_create_cancel_discards_folder.py` (create -> type -> X; cancel path only), rename specs (confirm button after rename). No merged spec drives create -> type custom name -> checkmark -> saved. Not already-covered, not extend-existing (ELITEA-2132's spec is not on main). Fresh spec; may live in a new file; reuses ChatPage fully, no page-object additions required.

## Preconditions
- Logged in, on `/chat`.

## Test Data
- Custom folder name: `My Sprint Folder` (valid per 3-64 chars regex; stored verbatim).
- Pre-existing folders may exist in the shared project: assert on the new folder's id/name, never on absolute list emptiness. Count of folders named exactly `My Sprint Folder` before vs after (+1) tolerates leftovers.
- Cleanup (finally): `ChatPage.delete_folder_via_api(folder_id)` (API route; menu-delete is dead per #1309). Id obtained from the POST response (`page.expect_response`) or from the `chat-folder-item-{id}` testid of the new row.

## Test Steps
1. Navigate to `/chat` (`navigate_to_chat`, `wait_for_page_load`, `dismiss_platform_banner_dialog`); record count of folder items named `My Sprint Folder`.
   Click `chat-create-folder-button` (`ChatPage.click_create_folder_button()`).
   - Verify: `chat-folder-name-input` visible, value "New folder" (observed).
2. `ChatPage.set_folder_name("My Sprint Folder")` (click+clear+press_sequentially; never bare fill / Control+a).
   - Verify: input value == "My Sprint Folder" (observed).
3. Verify checkmark active: `chat-folder-name-confirm-button` has `data-disabled="false"` (observed `false`).
4. Wrap click in `page.expect_response` for POST `**/elitea_core/folder/prompt_lib/*`; click `folder_name_confirm_button`.
   - Verify: status 201, JSON `name == "My Sprint Folder"`, capture `id` (observed `{"name": "My Sprint Folder", "meta": {}, "id": 57, "owner_id": 158, "position": 1000000}`).
5. Verify editor closed and name is plain text: `chat-folder-name-input` count 0; `chat-folder-item-{id}` visible, text contains "My Sprint Folder", `data-expanded="false"`, no `<input>` inside the item (observed 0). Optionally reload and assert the folder persists with the same name (observed).

## Coverage Map
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Pre: logged in, on Chats | - | step 1 | navigate | asserted |
| 1 click folder icon in CHATS header | new entry in editable mode | step 1 | input visible, "New folder" | asserted |
| 2 clear default, type name | custom name in input | step 2 | input value | asserted |
| 3 checkmark active | active | step 3 | `data-disabled="false"` | asserted |
| 4 click checkmark | saved with custom name in folder list | step 4 + 5 | POST 201 body name + `chat-folder-item-{id}` text | asserted |
| 5 input closes, plain text | folder visible | step 5 | input count 0, no input inside item | asserted |
| Expected final state | folder visible in panel | step 5 | item visible (+ post-reload) | asserted |

Axis 2 additions: POST 201 body name (server-side proof the custom name, not the default, was persisted); post-reload persistence.

## Concrete Handles (all verified live on STAGE2; all rung 1 testid, all already in ChatPage)
| Element | Handle | ChatPage member | Provenance |
|---|---|---|---|
| Create folder icon | `chat-create-folder-button` | `create_folder_button` / `click_create_folder_button()` | testid on STAGE2 ✓ |
| Name input | `chat-folder-name-input` | `folder_name_input` | testid on STAGE2 ✓ |
| Checkmark | `chat-folder-name-confirm-button` (`data-disabled`) | `folder_name_confirm_button` | testid on STAGE2 ✓ |
| Folder row | `chat-folder-item-{id}` (`data-expanded`) | `get_folder_item(id)`, `get_folder_items()` | testid on STAGE2 ✓ |
No new locators needed.

## Network Behavior
`POST /api/v2/elitea_core/folder/prompt_lib/{project_id}` -> 201 on checkmark; no other folder writes. Console errors: none.

## Known Defects
None. Case text matches product.

## Automation Hints
- Seed nothing; the created folder is the observable. Clean up in `finally` by id via `delete_folder_via_api`.
- Markers: `pytest.mark.ui, chat, p3, regression`, `@pytest.mark.tms("ELITEA-2119")` + `@allure.issue(<case blob/main URL above>, "onetest-ai Test Case link")`. Allure steps 1-5.
- Beware the shared-project leak of "New folder" folders; use the unique-count comparison, and a unique suffix is NOT needed since the case data is fixed.
