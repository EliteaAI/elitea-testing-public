# Test Case: Compare skill versions - header Save stores Instructions + file edits to one version; blank Instructions and unsaved changes guarded

## Metadata
- **TMS ID**: ELITEA-4966 (EliteaAI/elitea_issues#7675; source functional ELITEA-4961/4962)
- **Priority**: critical
- **Status**: ready-for-automation
- **surface_key**: skill-compare-versions-header-save
- **Environment explored**: DEV (`https://dev.elitea.ai/app`, project 575), scripted Playwright probes (headless, storage state), 2026-12-08, `${TEST_USER}`, viewport 1600x1000
- **Analyst**: qa-engineer (Sage)
- **Neighbours read (reuse, not coverage)**: ELITEA-4965 spec `automation/tests/ui/skills/test_skill_compare_files_step.py` (on main) + page object `pages/skill_compare_versions_page.py`. It covers the Files step read-only; nothing asserts Save, blank guard or discard. Verdict is NOT extend-existing: different observables, and the fixture differs (no differences wanted). Reuse `_build_zip`/`_import` pattern, `SkillCompareVersionsPage`, `SkillDetailPage`.
- **Frontend ref read**: `origin/main` `entities/compare-versions/ui/{CompareSaveButton,CompareVersionHeader,CompareVersionsModal}.jsx`, `steps/CompareInstructionsStep.jsx`, `features/skill/ui/skill-compare-files/SkillCompareFileText.jsx`, `features/skill/lib/hooks/useCompareSkillVersions.hooks.js`.

## Fixture (per test, unique suffix; setup via UI import, no API mutation needed)
1. Skill `regression-compare-files-<uuid6>`: build ZIP (`SKILL.md` + `references/guide.md` = `# Guide\nalpha beta gamma\n` + a second small file) with `_build_zip`-style helper; `_import(list_page, detail, zip)`.
2. `detail.navigate(id)` + `wait_for_page_load` + `dismiss_banner_if_present` (drops stale import toast), then `detail.save_as_version("v2")`; navigate again. Versions `base` and `v2` are IDENTICAL (copy). No `_mutate_v2` needed; this satisfies the case precondition (no REG markers).
3. Cleanup in `finally`: `skill_api.delete_skill(id)` (204). Replaces the case's step 10 (remove markers) - case-text drift, see Clarifications.

## Steps (all executed live on DEV)
1. `detail.open_actions_menu()` -> `compare-versions-menuitem` -> dialog `Compare` (use `SkillCompareVersionsPage.open_compare(detail)`). Instructions step shows two header Saves `compare-header-save-left` (BASE) / `compare-header-save-right` (V2), text `Save`, both `disabled`. No other Save under the fields (in-dialog buttons: step bars, header Saves, `Select versions`, `Next`).
2. Instructions are two CodeMirror-like editors: `[contenteditable="true"]` inside the dialog, DOM order left=base, right=v2 (inner_text `# Compare\nBody.`). Click right editor, `ControlOrMeta+End`, `page.keyboard.insert_text(" REG-INSTR")` -> right Save enabled, left Save disabled. (Editor text becomes `# Compare\nBody. REG-INSTR`.)
3. `Next` -> Files step. NOTE fixture reality: with identical versions summary reads `No differences in files`, Only changed ON shows NO rows -> uncheck `Only changed` switch to list `references/guide.md`; click row `skill-compare-file-row-references/guide.md`. Both sides show an editable `<textarea data-testid="skill-compare-file-field">` (readOnly=false) inside `skill-compare-file-text-{left|right}`. Click right field, `ControlOrMeta+End`, `insert_text(" REG-FILE")` (appends after the trailing newline: value `# Guide\nalpha beta gamma\n REG-FILE`). Right Save still enabled, left Save still disabled. Summary becomes `1 changed`.
4. Click `compare-header-save-right`: toast (`toast-message`) `Version "v2" has been updated.`; right Save becomes disabled (within ~2s); file field keeps `REG-FILE`; editors keep the edit.
5. Click `Previous` -> Instructions step: right editor still `... REG-INSTR`. Click left editor, `ControlOrMeta+A`, `Delete` -> left Save disabled; hover the Save's wrapper span (`left_save.locator("xpath=..")`, the disabled button itself swallows hover) -> `[role="tooltip"]` text `Instructions cannot be empty.`.
6. Click `compare-select-versions`: confirm dialog `Discard unsaved changes?` (text `You have unsaved changes in the compared versions. This action will discard them.`) with buttons `Keep editing` / `Discard and continue`.
7. Click `Discard and continue`: compare dialog returns to the selection phase (`Base version base`, `Compare with v2`, buttons Cancel / Compare). Click `Compare` -> left editor shows `# Compare\nBody.` (not blank), right shows saved `... REG-INSTR`; both Saves disabled.
8. Close the modal (Escape closes; dialog count 0). Reload skill page, `detail.pick_version_option("v2")` (URL gains version id segment, e.g. `/app/skills/all/<skill>/<versionId>`). Instructions pane `skill-instructions-pane` text contains `REG-INSTR`. `detail.open_files_tab()` + `detail.skill_file_row("references/guide.md").click()` -> page body text contains `REG-FILE` (file viewer `skill-file-editor`; read its text, I only verified via body text).
9. `pick_version_option("base")`: body text has no `REG-` (verified instructions pane view; implementer must also open Files tab > guide.md on base and assert no `REG-FILE`, not probed by me).
10. Cleanup = delete the skill (case's marker removal is not needed with per-test skill).

## Handles Reference (verified DEV 2026-12-08)
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `compare-header-save-left`, `compare-header-save-right` (button; `disabled` attr toggles; text `Save`/`Saving...`) | - | testid on DEV ✓ |
| 1 | `compare-select-versions` | - | testid on DEV ✓ |
| 1 | `toast-message` (existing `SkillDetailPage.version_toast_message`) | - | testid on DEV ✓ |
| 1 | `compare-step-instructions|files|run-settings`, `skill-compare-files-step|summary`, `skill-compare-file-row-{path}`, `skill-compare-file-text-{side}`, `skill-compare-file-field` | - | testid on DEV ✓ (field: 2 per file, one per side; scope under `skill-compare-file-text-{side}`) |
| 3 | Instructions editors: `[contenteditable="true"]` inside compare dialog (2, DOM order base, v2) | `compare-instructions-editor-{}` | ladder - no testid on DEV (TextDiffHighlight has none); unique-enough scope = dialog; side picked by enumerating via ScopedLocator within a declared per-side column is NOT available -> implementer may use `.nth(0/1)` ONLY if declared as left/right columns; otherwise raise question. Terminal css (third-party-like contenteditable) |
| 2 | dialog buttons `Compare`, `Next`, `Previous` (existing `DIALOG_BUTTON.within(compare_dialog, name)`) | existing hints | ladder, existing |
| 2 | Discard dialog: `get_by_text("Discard unsaved changes?")`, buttons role=button names `Discard and continue`, `Keep editing` | `compare-discard-dialog`, `compare-discard-confirm-button`, `compare-discard-keep-button` | ladder - no testid on DEV (BaseModal simple variant); unique on page while open |
| 3 | tooltip `[role="tooltip"]` (MUI Tooltip popper, text `Instructions cannot be empty.`) after hover on Save's parent span | `compare-header-save-tooltip` | ladder - generic ARIA role, one tooltip at a time; hover target = Save's wrapper span (`xpath=..` of the testid button - declare as ScopedLocator xpath with description) |
| 1 | `skill-instructions-pane`, `skill-view-files` tab (via `open_files_tab`), `skill-file-row-{path}`, `skill-file-editor` | - | testid on DEV ✓ (existing in SkillDetailPage) |
| 2 | version switch: existing `pick_version_option` / `version_selector` (`skill-version-select`) | - | existing |

## Coverage Map
### Axis 1
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Pre: skill with base+v2 draft, files same as 4965 | exist, no REG markers | fixture (import + save_as_version, identical versions) | fixture | covered-by-fixture (smaller; differences between versions not needed) |
| 1 Open Compare, Compare | each header one Save right, disabled; no Save under fields | step 1 | both saves disabled; dialog has only the two header Saves | asserted |
| 2 Append REG-INSTR to V2 | V2 Save enabled, BASE disabled | step 2 | `to_be_enabled`/`to_be_disabled` | asserted |
| 3 Next, guide.md, append REG-FILE | V2 Save still enabled | step 3 | enabled; BASE disabled | asserted (switch must be turned OFF first - fixture-specific) |
| 4 Save V2 | toast `Version "v2" has been updated.`; V2 Save disabled | step 4 | toast text, disabled | asserted |
| 5 Previous, clear BASE instructions, hover BASE Save | disabled + tooltip | step 5 | disabled, tooltip text | asserted |
| 6 Select versions | `Discard unsaved changes?` | step 6 | dialog text | asserted |
| 7 Confirm discard, Compare again | BASE shows saved text (not blank) | step 7 | left editor text | asserted |
| 8 v2 on skill page: Instructions + Files | REG-INSTR; guide.md has REG-FILE | step 8 | pane text; file viewer text | asserted |
| 9 base: neither marker | absent | step 9 | pane text + guide.md in Files tab | asserted |
| 10 Cleanup | back to test data | skill deleted | finally | covered by teardown |
### Axis 2
- Left Save stays disabled throughout steps 2-4 (isolation of dirty state; observed, grounds "only v2 holds both edits").
- v2 editor/file field keep edits after Save (observed).

## Clarifications (case-text drift / scope, not defects)
1. Case step 3 "select guide.md" presumes the file is listed; on identical versions `Only changed` ON lists nothing (`No differences in files`), so the test unchecks the switch. In the case's own data (v2 differs) it would be listed; per-test fixture with identical versions is simpler and equivalent for Save behaviour.
2. File edit appends after the trailing newline of the fixture text; assert `contains "REG-FILE"`, not exact whole-text.
3. Cleanup step replaced by deleting the per-test skill.
4. Not covered by the case and not asserted: partial save failure, CRLF/BOM, published version, Viewer role.
5. Console: no errors captured in probe. Probe-only, no screenshots kept; DEV scratch skills deleted (204).
