# Test Case (extend-existing): Chat – Folder Creation Cancel Discards New Folder

## Metadata
- **TMS ID**: ELITEA-2134
- **Status**: extend-existing
- **Target env**: STAGE2 (`https://stage2.elitea.ai/app`)

## Dedup proof
Covering spec (merged to origin/main, commit 548e0593): `automation/tests/ui/chat/test_chat_folder_create_cancel_discards_folder.py`
(`TestChatFolderCreateCancelDiscardsFolder.test_folder_create_cancel_discards_folder`, TMS ELITEA-2120). AFS: `test-specs/chat-interface/l3_chat-folder-create-cancel-discards-folder_ELITEA-2120.md`.

Behavioural equivalence, step by step:
| ELITEA-2134 step | Covering assertion |
|---|---|
| 1 click folder icon -> input appears | `click_create_folder_button()` + `folder_name_input` visible (line ~58) |
| 2 type name -> in input | `set_folder_name(TYPED_NAME)` + `to_have_value` (line ~62) |
| 3 click X -> input closes without saving | `folder_name_cancel_button.click()` + input count 0 + no `/folder/` write request (lines 74-77) |
| 4 no folder with typed name | name-count == baseline (line ~81) |
| 5 list unchanged | count + ordered names == baseline, also after reload (lines 80-89) |

Only difference: typed data ("Cancelled Folder" vs "Temp Folder") - same actions, same order, same expected result; data-only, no behavioural difference (the product does not treat the name specially on cancel). Live execution of the covering spec on STAGE2 this session: 1 passed (37s). The ELITEA-2134 flow was exercised by that run (same handles: `chat-create-folder-button`, `chat-folder-name-input`, `chat-folder-name-cancel-button`).

## Recommendation
Add `@pytest.mark.tms("ELITEA-2134")` + its `@allure.issue` link to the covering test only if the lead wants TMS back-write for this case (per-param pattern would be needed to carry the second name); otherwise close as covered.

## Extension target / implementation note
Status converted from `already-covered` to `extend-existing` per lead ruling: the covering spec is parametrized (`@pytest.mark.parametrize` over `(case_id, typed_name)`, per-param `pytest.mark.tms`, one `@allure.issue` per case) so ELITEA-2134 runs as `[ELITEA-2134]` with typed name 'Cancelled Folder'. Original ELITEA-2120 body unchanged in behaviour (now `[ELITEA-2120]`). Green on STAGE2 for both params.
