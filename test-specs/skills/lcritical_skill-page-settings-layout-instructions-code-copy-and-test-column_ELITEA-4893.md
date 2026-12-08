# Test Case: Skill page - Settings layout, Instructions preview/code with Copy, Test column with Full screen

## Metadata
- **TMS ID**: ELITEA-4893 (case file `skills/ELITEA-4893_skill-page-settings-layout-instructions-code-mode-and-test-column.md`)
- **Linked Story**: EliteaAI/elitea_issues#7573 (AC1-AC4, AC6, AC7)
- **Priority**: critical
- **Status**: ready-for-automation
- **surface_key**: skill-detail-split-layout
- **Environment explored**: DEV (`https://dev.elitea.ai/app`, project 575), scripted Playwright probes (MCP Chrome not installed on this host), 2026-12-08, `${TEST_USER}`, viewport 1600x900
- **Analyst**: qa-engineer (Sage), analyst slot
- **Neighbours read (reuse only, not coverage)**: ELITEA-4745/4746/4747 (instructions mode toggles, `SkillFormPage`), ELITEA-4635 (`open_test_skill_panel`), ELITEA-4922 (ZIP import fixture), ELITEA-4923 (`skill_api`, import flow). None asserts Copy placement, test-column banner, fullscreen or discard-keeps-chat.

## Preconditions / fixtures
Create the skill fresh per test (case's `regression-skill-layout` may not exist; unique suffix `regression-skill-layout-<uuid6>`): the case needs a bundled file ("Files - N"). Cheapest verified route: build a ZIP in tmp_path (`<name>/SKILL.md` + `<name>/references/guide.md`) and import via `SkillsListPage.import_skill` + `confirm_import` (as in `test_skill_files_in_chat.py`), then `skill_id = int(SkillDetailPage.get_skill_id())`. SKILL.md body: `# Layout skill\nSee references/guide.md for details.\nReply with LAYOUT-OK.` Verified: import lands on `/skills/all/<id>` with Settings active, `Files - 1`. Cleanup in `finally`: `skill_api.delete_skill(skill_id)`.

## Steps (all executed live on DEV)
1. Open skill (post-import landing or `SkillDetailPage.navigate(id)`). OBSERVED: `skill-view-settings` `aria-pressed=true`, `skill-view-files` text `Files - 1` (`aria-pressed=false`), `edit-skill-with-ai-button` visible. Sections: GENERAL expanded; `skill-run-settings-section` `aria-expanded=false`; `skill-information-section` (INFORMATION) collapsed (its `aria-expanded=false`; section header text GENERAL/INFORMATION is a MUI accordion button, no testid on GENERAL header). `skill-instructions-pane` on the right with `skill-instructions-preview` visible; `markdown-preview-mode-toggle` `aria-pressed=true`. Position "right": assert `skill-instructions-pane` bounding box x > `skill-name-input` box x (page-object helper may compute; not positional locator).
2. Header `skill-instructions-header` contains `skill-test-button` (aria-label "Test skill", text Test), `markdown-preview-mode-toggle` (aria-label "Preview mode"), `markdown-edit-mode-toggle` (aria-label "Edit mode"). ABSENT in preview: `skill-instructions-copy` count 0; no button with aria-label containing "creen" inside the header (count 0). Same in code mode (verified).
3. Click `markdown-edit-mode-toggle` (`aria-pressed=true`). `skill-instructions-editor` shows `.cm-lineNumbers` (line numbers, count 1) and `skill-instructions-editor-content` text starts `---\nname: ...` (frontmatter). `skill-instructions-copy` (aria-label "Copy to clipboard") appears. Append marker: click `.cm-content`, `Control+End`, `keyboard.insert_text("\nLAYOUT-MARKER")` (existing `SkillFormPage` fill helpers / ELITEA-4746 append technique). Then `skill-save-button` enabled (disabled before edit - verified `disabled=true`), Discard button enabled (`get_by_role("button", name="Discard")`, no testid). Copy left of Test: compare bounding boxes (copy.x < test.x) within the header.
4. Click `skill-instructions-copy`. Toast `toast-message` text `The instructions have been copied to the clipboard.` Clipboard (grant `clipboard-read`/`clipboard-write` on the context) = full source: `---\nname: ...\nmetadata:\n  elitea-model: ...\n---\n\n# Layout skill\n...\nLAYOUT-OK.\nLAYOUT-MARKER` (assert contains frontmatter `name: <skill>`, body and ends with `LAYOUT-MARKER`).
5. Click `markdown-preview-mode-toggle`: `skill-instructions-preview` inner_text contains `LAYOUT-MARKER`, `skill-instructions-copy` count 0. Click edit toggle: `.cm-content` contains `LAYOUT-MARKER`.
6. Click `skill-test-button` (with unsaved edit). `skill-test-panel` opens (right column) with `skill-test-unsaved-banner` text `Testing unsaved changes - this run is not saved to history`; `chat-message-item` count 0 (no run started).
7. Type `hello` in `chat-message-input` (click + `press_sequentially`), `chat-send-button`. Reply appears in `chat-message-list` containing `LAYOUT-OK` (observed within ~15 s on Haiku 5.5; wait condition on text, timeout 90 s). 2 `chat-message-item`.
8. Click button named `Fullscreen mode` (no testid; `get_by_role("button", name="Fullscreen mode")`). OBSERVED: `skill-view-settings`, `skill-name-input`, `skill-instructions-pane`, editor all hidden (visible count 0); the test panel remains. Button `Exit fullscreen mode` (no testid) appears; click: all four visible again and `.cm-content` still contains `LAYOUT-MARKER`.
9. Click `skill-test-panel-close` (aria-label "Close test panel"): `skill-test-panel` count 0. Click `skill-test-button` again: panel reopens, 2 chat items still shown, text has `LAYOUT-OK`. Click `Discard` button: confirm dialog (role=dialog) text `Warning / Are you sure you want to discard changes?` with buttons `Cancel`, `Discard` (no testids; scope to dialog). Confirm Discard: editor goes back to saved text (`LAYOUT-MARKER` absent, `skill-save-button` disabled).

## Handles Reference (verified DEV 2026-12-08)
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `skill-view-settings`, `skill-view-files`, `edit-skill-with-ai-button`, `skill-run-settings-section`, `skill-information-section`, `skill-instructions-pane`, `skill-instructions-header`, `skill-instructions-preview`, `skill-instructions-editor`, `skill-instructions-editor-content`, `skill-test-button`, `markdown-preview-mode-toggle`, `markdown-edit-mode-toggle`, `skill-save-button`, `skill-name-input` | - | testid on DEV; most already fields in `SkillDetailPage`/`SkillFormPage` (verify which: `skill_view_settings_tab`, `instructions_header`, `test_skill_button`, `instructions_*_mode_button`) |
| 1 | `skill-instructions-copy` | - | testid on DEV, NEW field needed (no existing field; grep before declaring) |
| 1 | `skill-test-panel`, `skill-test-unsaved-banner`, `skill-test-panel-close`, `chat-message-input`, `chat-send-button`, `chat-message-list`, `chat-message-item`, `toast-message` | - | testid on DEV; `test_panel`, `test_panel_input`, `toast_message` exist; banner/close likely new |
| 2 | Fullscreen / Exit fullscreen buttons | `skill-test-panel-fullscreen-button` | ladder - `role=button name="Fullscreen mode"` / `"Exit fullscreen mode"`, no testid on DEV; unique on page |
| 2 | Discard button | `skill-discard-button` | ladder - `role=button name="Discard"` (page-level; the confirm dialog also has "Discard" - scope the dialog one via `get_by_role("dialog")` ScopedLocator) |
| 2/4 | GENERAL accordion header | `skill-general-section` | ladder - no testid; state via `aria-expanded=true` on the header button (text GENERAL). RUN SETTINGS/INFORMATION use `skill-run-settings-section` testid (`aria-expanded`) |
| 4 | `.cm-lineNumbers` | - | third-party CodeMirror internal, terminal css rung (testing.md exception) |

## Coverage Map
### Axis 1
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Pre: skill with instructions + file | exists | fixture | import, `Files - 1` | covered-by-fixture (created, not pre-existing; name uniquified) |
| 1 Settings active, tab bar Files - N + Edit with AI | as case | step 1 | aria-pressed, text | asserted |
| 1 GENERAL expanded, RUN SETTINGS/INFORMATION collapsed | as case | step 1 | aria-expanded | asserted |
| 1 Instructions on right, in preview | right, preview | step 1 | bbox x + preview visible/aria-pressed | asserted |
| 2 header Test + eye + code; no Copy; no fullscreen | as case | step 2 | visible / count 0 | asserted |
| 3 code mode: line numbers, frontmatter, Copy left of Test, Save/Discard enabled | as case | step 3 | | asserted |
| 4 toast + clipboard whole source | as case | step 4 | toast text, clipboard | asserted |
| 5 marker in both modes, Copy hidden in preview | as case | step 5 | | asserted |
| 6 Test column + unsaved banner, no message sent | as case | step 6 | banner text, 0 items | asserted |
| 7 hello -> LAYOUT-OK | as case | step 7 | reply text | asserted |
| 8 Fullscreen hides Settings+Instructions, exit restores, marker kept | as case | step 8 | | asserted |
| 9 close/reopen keeps chat; Discard restores saved text | as case | step 9 | | asserted |
| Final state: skill unchanged | | cleanup | skill deleted anyway | clarification: fixture skill is deleted, "unchanged" verified via Discard step |
### Axis 2
- Save disabled before edit and after Discard (observed live, supports "Save/Discard become enabled" and restore). Mode toggles' `aria-pressed` state (reliable mode signal).

## Clarifications (case-text drift, not defects)
1. Case says `Files - N` with "at least one bundled file" and "add a file via Files -> +": fixture imports a ZIP instead (equivalent precondition).
2. After Discard confirm, panel stays open and the editor returns to the saved text but the AFS-observed mode is code (editor present), not preview; case says only "Instructions go back to the saved text" - assert text only.
3. After Discard the earlier chat in the Test column: in one probe the chat items count read 0 after discard (panel reopened state). Case step 9 asserts chat shown BEFORE Discard ("earlier chat is still shown", observed 2 items); do not assert chat after Discard (live: cleared). Possible product behaviour to confirm with lead; not filed.
4. Banner uses an em dash: assert with regex `Testing unsaved changes`.
5. The probe's `Copy ID` / `Copy version ID` buttons (INFORMATION) share the "Copy" word: match Copy by testid `skill-instructions-copy`, never by name substring.

## Automation Hints
- Page objects: extend `SkillDetailPage`/`SkillFormPage`; add `instructions_copy_button`, `test_panel_banner`, `test_panel_close_button`, `fullscreen_button`/`exit_fullscreen_button`, `discard_button`, `confirm_discard_button` (ScopedLocator in dialog), GENERAL header (role button name "GENERAL"? verify uniqueness at impl).
- Context needs `permissions=["clipboard-read","clipboard-write"]` for the clipboard assertion - check whether the shared `page` fixture grants it; if not, escalate to lead (fixture change) or assert toast only and say so.
- Single test, 9 `allure.step`s, markers `@pytest.mark.tms("ELITEA-4893")` + `@allure.issue(<blob URL of the case file above>)`, p0/skills/regression. LLM reply: wait on text `LAYOUT-OK`.
