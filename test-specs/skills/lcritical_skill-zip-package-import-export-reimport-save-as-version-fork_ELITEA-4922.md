# Test Case: Skill ZIP package — import, export, re-import, invalid ZIP, Save As Version, fork keep files

## Metadata
- **TMS ID**: ELITEA-4922
- **Linked Story**: EliteaAI/elitea_issues#7185 (AC1–AC3)
- **Priority**: critical
- **Environment Explored**: DEV (`https://dev.elitea.ai/app`, project 575 "Private"), headless Playwright probes, 2026-12-08
- **User set**: `${TEST_USER}`
- **Analyst**: qa-engineer (Sage), analyst slot
- **Status**: ready-for-automation
- **Related (not coverage)**: ELITEA-3749/3750 (`.md` export/import, `tests/ui/skills/test_skill_export_import.py`), ELITEA-2602 (fork, no merged spec for skills yet; pipeline analog `tests/ui/pipelines/test_pipeline_fork_to_different_project.py`). None asserts ZIP / Files.

## Preconditions
- Logged in via `auth_state`. Announcement dialog (`platform-banner-close`) may block clicks — `dismiss_announcement_dialog_if_present()`.
- Fork target project: `settings.elitea_team_project_id` (DEV 470 "Elitea Automation"; the fork dropdown on DEV lists 821 and 470 — pick by `select-option-{id}`, never hardcode).

## Test Data (generate per test; build ZIPs in a tmp dir in test setup with `zipfile`)
- Package ZIP `regression-skill-pkg.zip`: `regression-skill-pkg/SKILL.md` (frontmatter `name: <unique kebab name>`, `description`, body instructions), `regression-skill-pkg/references/format.md`, `regression-skill-pkg/scripts/count.py`. **Use a uuid-suffixed skill name** and name the ZIP/folder to match it (the export file name follows the skill name; case's fixed `regression-skill-pkg` is fine only when no leftover exists).
- Invalid ZIP `regression-noskill.zip`: only `references/format.md`.
- Version name `v2` (use a unique name if re-run collisions occur; I used `v2`/`v4` live).
- Cleanup (try/finally, API): `DELETE /api/v2/elitea_core/skill/prompt_lib/{project}/{id}` → 204 for source, re-imported and forked skill (fork lives in the TARGET project — delete with that project id; `SkillAPI.delete_skill` uses its configured project, so for the fork use a raw request with the target project id).

## Test Steps (all observed live)
1. `/skills/all` → `skills-add-button` (use `force`/dismiss banner first) → `skills-import-button` ("Import from file") → file chooser → upload package ZIP.
   - **Verify**: "Import parameters" dialog: PROJECT, MAIN ENTITY name, `Type: Skill | Version: base` (`skill-import-preview-type-version`), `FILES (2):` listing `references/format.md`, `scripts/count.py` (dialog text; no testid on the FILES block).
2. Dialog **Import** button → URL `/skills/all/{id}`, toast "Skill imported successfully."
   - **Verify**: `skill-view-files` text `Files – 2`; `skill-files-bar`/`skill-files-card` text contains `References 1 · Scripts 1`. Files tab (`?view=files`) shows `skill-file-row-references/format.md` and `skill-file-row-scripts/count.py`.
3. Import the invalid ZIP (same flow, `upload_skill_file`).
   - **Verify**: `toast-message` text == `Not supported file [regression-noskill.zip]: A skill ZIP must hold exactly one SKILL.md, at the root or inside one top-level folder; found 0`; no `[role=dialog]`; URL stays `/skills/all`; skill count not increased (compare list/API count before and after).
4. On the imported skill: `skill-controls-menu-button` → `export-version-menuitem` ("Export") with `expect_download`.
   - **Verify**: `suggested_filename == "<skill-name>.zip"`; `zipfile.namelist()` = `<skill>/SKILL.md`, `<skill>/references/format.md`, `<skill>/scripts/count.py` (live: contents are nested under a top-level folder; the case says "containing SKILL.md, references/…, scripts/…" — assert by suffix after stripping the single top-level folder).
5. Import the downloaded ZIP → preview shows same name, `FILES (2)` → Import.
   - **Verify**: new id != first id; `Files – 2`; instructions text equals source (`Instructions (SKILL.md)` pane showed "Always answer PKG."). Note: name equals the first skill's name; no uniqueness error occurred on DEV (live), so a second same-named skill is created.
6. On the first skill: `skill-save-as-version-button` → `skill-create-version-name-input-field` fill `v2` → `skill-create-version-save-button`.
   - **Verify**: URL gains version id (`/skills/all/{id}/{versionId}`); `skill-version-select` text `v2`; `skill-view-files` == `Files – 2`; Files tab rows both present. Existing page-object method: `SkillDetailPage.save_as_version("v2")`.
7. Menu → `fork-menuitem` → `fork_wizard_dialog` ("Fork parameters") → `agent-import-wizard-project-select` → `select-option-{target_id}` → dialog Fork button (`agent-fork-confirm-button`) → "Fork Complete" (lists `1 Skills: <name>`) → `agent-import-complete-got-it-button`.
   - **Verify**: URL `/skills/all/{forkId}?viewMode=owner&name=<skill>`, `forkId` differs from source; `project-selector-trigger` shows target project name; version `base`; `skill-view-files` == `Files – 2`. Page-object methods exist: `open_fork_wizard`, `select_fork_target_project`, `confirm_fork`, `confirm_fork_complete`.
   - Observation: forking from the `v2` version page forked as `base` with 2 files (the case forks from the first skill after v2 was created; either path gave Files – 2 — I forked while on the v2 page).

## Expected Results
Three copies (import, re-import, fork) each `Files – 2`; Save As Version `v2` `Files – 2`; invalid ZIP refused with the exact reason and creates nothing. No console errors observed in flow.

## Concrete Handles Reference
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `skills-add-button`, `skills-import-button` | — | testid on DEV ✓ (existing `SkillsListPage.skills_add_button`/`import_button`) |
| 1 | `skill-import-preview-type-version`, `-name`, `-description`, `-instructions` | — | testid on DEV ✓ (existing fields) |
| 4 | Import dialog `FILES (2):` block + file lines | `skill-import-preview-files` | ladder — no testid on DEV; assert via `get_by_role("dialog")` text contains `FILES (2)` and both paths (scoped to dialog, not positional) |
| 1 | `skill-view-files` (text `Files – N`) | — | testid on DEV ✓ (existing `skill_view_files_tab`) |
| 1 | `skill-files-bar` / `skill-files-card` (`References 1 · Scripts 1`) | — | testid on DEV ✓ — NEW declaration needed |
| 1 | `skill-file-row-{path}` (e.g. `skill-file-row-references/format.md`) | — | testid on DEV ✓ — NEW template constant `[data-testid="skill-file-row-{}"]` |
| 1 | `skill-controls-menu-button`, `export-version-menuitem`, `fork-menuitem` | — | testid on DEV ✓ (existing) |
| 1 | `toast-message` | — | testid on DEV ✓ (existing `version_toast_message`/import toast) |
| 1 | `skill-save-as-version-button`, `skill-create-version-*`, `skill-version-select` | — | testid on DEV ✓ (existing) |
| 1 | fork wizard: `agent-import-wizard-project-select`, `select-option-{id}`, `agent-fork-confirm-button`, `agent-import-complete-got-it-button` | — | testid on DEV ✓ (existing) |
| 1 | `project-selector-trigger` | — | testid on DEV ✓ |

## Existing machinery to reuse
`SkillsListPage.upload_skill_file/import_skill/confirm_import`, `SkillDetailPage.export_base_version_via_menu`, `save_as_version`, fork methods (above). Export currently typed for `.md`; the ZIP download needs only `download.save_as` + `zipfile`. `confirm_import` scopes the Import button to the dialog (works for ZIP — confirmed).

## Coverage Map
### Axis 1
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| 1 import ZIP | preview MAIN ENTITY + FILES (2) list | step 1 | dialog text | asserted |
| 2 click Import | Files – 2, "References 1 · Scripts 1" | step 2 | `skill-view-files`, `skill-files-bar` | asserted |
| 3 invalid ZIP | exact toast, no dialog, no skill | step 3 | toast text, dialog count, skill count | asserted |
| 4 Export | ZIP with 3 entries | step 4 | download name + namelist | asserted (nested top-level folder — case text imprecise, clarification) |
| 5 re-import | 2nd skill, Files – 2, same instructions | step 5 | files tab + instructions | asserted |
| 6 Save As Version v2 | v2 opens Files – 2 | step 6 | version select + files tab | asserted |
| 7 Fork to Project B | Fork Complete lists skill; fork Files – 2 in B | step 7 | dialog text, URL, project selector, files tab | asserted |
### Axis 2
- Cleanup of all three skills + the forked one in target project (DELETE 204) — hygiene.

## Known Defects / Clarifications
None filed. Case text drift (note, not a bug): export ZIP nests entries under `<skill-name>/`; Project B is any second project the user can fork to (DEV: 470 via `settings.elitea_team_project_id`).
