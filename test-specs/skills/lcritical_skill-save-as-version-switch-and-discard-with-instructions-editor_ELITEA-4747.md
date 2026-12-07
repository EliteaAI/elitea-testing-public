# Test Case: Skill Save As Version, version switching, and Discard work with the Preview/Edit Instructions editor

## Metadata
- **TMS ID**: ELITEA-4747 (snapshot `.agents/automation/elitea-4747-skill-save-as-version-discard/cases/ELITEA-4747.md`; requirement EliteaAI/elitea_issues#7377)
- **Priority**: critical
- **Environment Explored**: STAGE2 `https://stage2.elitea.ai/app` (release/2.0.9), headless Chromium via scratch pytest probes (repo fixtures `page`, `skill_api`); Playwright MCP not used. All 7 steps executed live.
- **Status**: `ready-for-automation` (no defect observed)
- **Neighbours checked**: `tests/ui/skills/test_skill_instructions_unsaved_draft.py` (4746: setup via `skill_api` + Save As Version, helpers `_expect_mode`, `_is_known_noise`; no Discard/Cancel-keeps-draft/delete-version/per-version both-mode assertions) and `test_skill_instructions_default_mode.py` (4745); agent twin `test-specs/agents/lcritical_agent-save-save-as-version-discard-with-instructions-editor_ELITEA-4743.md`. None assert the 4747 observables, so no coverage claim. Existing `SkillDetailPage`: `save_as_version`, `switch_version`, `append_instructions`, `read_instructions_editor_text`, `discard_button`, `save_button`, `get_version_selector_value`; `SkillFormPage`: toggles, `instructions_preview_saved`.
- **Known defect**: none.

## Live observations
- Setup: per-run `autotest-` skill via `skill_api.create_skill(name, "Regression skill for Instructions editor checks", "# Skill regression heading\nBase skill instructions.")` (never the literal "regression-instructions-skill"); `detail.navigate(id)`, `dismiss_banner_if_present()`; cleanup `skill_api.delete_skill(id)` in `finally`.
- Step 1: `instructions_edit_mode_button.click()`, `append_instructions("\nVERSION-MARKER")` (raw ends `...Base skill instructions.\nVERSION-MARKER`), `detail.save_as_version("regression-version")` -> POST `v2/elitea_core/skill/prompt_lib/{project}/{skillId}`; trigger text `regression-version`. AFTER Save As Version: Save AND Discard DISABLED, and the section is in PREVIEW (edit aria-pressed=false, no editor). Assert the version via trigger, then click Edit/Preview explicitly.
- Step 2: `switch_version("base")` (no unsaved dialog; draft was saved into the new version). Mode lands in PREVIEW: text `Skill regression heading\n\nBase skill instructions.`. Click Edit: raw `---\nname: <n>\ndescription: ...\nmetadata:\n  elitea-model: ...\n  elitea-reasoning-effort: medium\n---\n\n# Skill regression heading\nBase skill instructions.`. No marker in either mode; frontmatter absent in Preview, present in Edit.
- Step 3: `switch_version("regression-version")` -> PREVIEW again (always re-click the mode). Edit raw frontmatter additionally has `metadata.elitea-version: regression-version` (expected per-version difference, not leftover); body ends `VERSION-MARKER`. Preview `Skill regression heading\n\nBase skill instructions.\nVERSION-MARKER`.
- Step 4: Edit, `append_instructions("\nDISCARD-MARKER")`, wait `expect(discard_button).to_be_enabled()`; click `discard_button` -> MUI dialog (role=dialog) text `Warning\nAre you sure you want to discard changes?\nCancel\nDiscard`; buttons have NO testids (icon close button, Cancel, Discard).
- Step 5: dialog Cancel -> dialog count 0; editor still ends `VERSION-MARKER\nDISCARD-MARKER`; Save and Discard enabled.
- Step 6: Discard again, dialog "Discard" -> editor back to `...VERSION-MARKER` (no DISCARD-MARKER, frontmatter identical), Save and Discard disabled, edit toggle aria-pressed=true (STAYS in Edit). Only mutation request so far: the Save As Version POST (discard does not call the API).
- Step 7: `skill-controls-menu-button` -> `delete-version-menuitem` -> dialog "Delete confirmation / Are you sure to delete the regression-version version? It can't be restored." (testids `delete-confirm-title|message|entity-name|cancel-button|button`) -> `delete-confirm-button`. Afterwards URL becomes `/skills/all/{id}/{baseVersionId}`, trigger shows `base`, options = `['base']` (+ pin icon). `get_version_option_order()` timed out in a probe (waits for options without opening the selector first): click `version_selector` first, then list `version-option-*` excluding pin/set-default.

## Handles Reference
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `markdown-edit-mode-toggle`, `markdown-preview-mode-toggle` (`aria-pressed`) | - | testid on STAGE2 OK (`SkillFormPage` fields) |
| 1 | `skill-instructions-editor-content` (Edit), `skill-instructions-preview` (Preview) | - | testid on STAGE2 OK (existing fields `instructions_editor_content`, `instructions_preview_saved`) |
| 1 | `skill-save-button` | - | testid on STAGE2 OK |
| 2 | Discard: `role=button name="Discard" exact` | `skill-discard-button` | ladder - existing `SkillDetailPage.discard_button`, unique on page (with dialog open, scope the dialog's Discard inside the dialog) |
| 2 | discard dialog: `role=dialog`, buttons `role=button name="Cancel"` / `name="Discard"` scoped inside the dialog | `discard-confirm-cancel-button`, `discard-confirm-button` | ladder - no testid on STAGE2 for skills (agents have `discard-confirm-*`); verified unique inside the dialog; new class-level ScopedLocator/fields needed (check `SkillDetailPage.unsaved_modal` for reuse of the dialog field) |
| 1 | `skill-version-select`, `version-option-{name}` | - | testid on STAGE2 OK (`version_selector`, `VERSION_OPTION`) |
| 1 | `skill-save-as-version-button`, `skill-create-version-name-input-field`, `skill-create-version-save-button` | - | testid on STAGE2 OK (via `save_as_version`) |
| 1 | `skill-controls-menu-button`, `delete-version-menuitem`, `delete-confirm-button` | - | testid on STAGE2 OK; no existing `SkillDetailPage` delete-version helper (grep before adding; declare class-level `[data-testid=` fields) |

## Steps for implementation
One test in `tests/ui/skills/` (new file, or the 4746 file if the implementer prefers; separate test function). Reuse `_expect_mode`/`_is_known_noise` pattern. Assert mode explicitly after every version switch / Save As Version (observed: Preview), click toggle before reading each mode. Step 1 hard-assert trigger text and marker via Edit. Step 6 assert `aria-pressed="true"` on Edit toggle + editor count 1 and Save/Discard disabled. Step 7 assert option list == ['base'] (open selector first) and extra: `skill_api` get of base has no DISCARD-MARKER/VERSION-MARKER if a getter exists. Track mutating requests: expect only Save As Version POST and the version DELETE. Use expect-waits only.

## Coverage Map
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Precond. skill, no leftover version, base clean | exists | per-run API skill | setup | covered |
| Step 1 | version created, selected, in dropdown, has marker | trigger text + Edit raw | after Save As Version | asserted |
| Step 2 | base: no marker both modes; frontmatter hidden Preview / shown Edit with `name:` | preview + edit reads | per mode | asserted |
| Step 3 | version: marker both modes, no leftovers | preview + edit reads | per mode | asserted |
| Step 4 | discard dialog text | dialog text | role=dialog | asserted |
| Step 5 | Cancel keeps draft; Save/Discard enabled | editor + buttons | | asserted |
| Step 6 | reverted, frontmatter unchanged, buttons disabled, stays Edit | editor, aria-pressed | | asserted |
| Step 7 | version removed | version options | | asserted |
| Expected final state | only base, no stored discard text | options + request list | | asserted |
Axis 2: explicit mode assertion after each switch (observed Preview reset; grounded in 4746 contract); `elitea-version:` frontmatter line on non-base versions tolerated; mutation list limited to POST/DELETE (grounded in "no discarded text is stored").

## Findings (not defects)
- Skill vs agent twin 4743: after Save As Version and after version switches the skill section is in PREVIEW; the case's "then in Edit" steps need an explicit Edit click. Case text unaffected (it says "check in Preview, then in Edit").
- Step 1 expected "shown in the VERSION dropdown, with VERSION-MARKER in its body" is satisfied via trigger + Edit view.

## Known Defects
None. Blocked steps: none.
