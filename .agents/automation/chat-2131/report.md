# Batch report — chat-2131

Base `main` · trunk `tests/batch-chat-2131` · **Totals:** 1 automated.

| Case | Outcome | Note |
|---|---|---|
| ELITEA-2131 | automated | — |

Branch `tests/ELITEA-2131-folder-rename-no-change-checkmark` · PR 3153 · AFS `test-specs/chat-interface/l2_chat-folder-rename-no-change-checkmark-inactive_ELITEA-2131.md`

## Findings

### clarification
- Case text says 'Edit' but the live menu label is 'Rename'. Same drift as ELITEA-2099.
- Case text says click Edit but the live menu label is Rename. The AFS records this as a clarification and the spec asserts the live contract. The TMS case wording could be updated. (ELITEA-2131)

### note
- ChatPage.FOLDER_MENU_DELETE_ITEM is likely dead on STAGE2 too (#1309). (#1309)
- Step 4's no-write check runs right after the click, once the editor and data-disabled expects have passed. A write fired late by an async handler could be missed. The observable is deterministic (data-disabled=true) and the AFS saw zero writes live, so this is not blocking. A short expect-based settle, such as asserting the input is still visible, is already there. (automation/tests/ui/chat/test_chat_folder_rename_no_change_checkmark_inactive.py:68)
- The new folder_menu_rename_item uses rung 2 (role=menuitem, name=Rename) with suggested_testid=chat-folder-menu-rename-menuitem. This matches the AFS Handles row. The retired FOLDER_MENU_RENAME_ITEM constant has no remaining references on the branch (git grep shows only the comment). Declared at class level with a description, no positional pick. (automation/pages/chat_page.py:1554)
- The AFS flags this folder-menu testid as likely dead on the target (tracked in #1309). It is not touched by this unit. Left as existing debt. (FOLDER_MENU_DELETE_ITEM)
- Locator mechanical grep: 0 hits on the unit diff for automation/pages and automation/tests (command and full text clipped in the unit's receipt under `.agents/automation/_returns/`). The one new LocatorDescriptor declaration was read.
- TMS pair check: spec has `@pytest.mark.tms("ELITEA-2131")` plus `@allure.issue` pointing at the case file, which exists in the sibling TMS clone with the same id. `tms_backwrite.py check` was not run (static review); the implementer's pasted line is the evidence.

## Gate

Verdict: **green** — 3 runs, 30.9s / 30.5s / 30.5s, no failures.

Quality flags: none · quota halted: no · expected red: none · parked: none
