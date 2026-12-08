# Test Case: Agent Save, Save As Version, and Discard work with the Preview/Edit Instructions editor

## Metadata
- **TMS ID**: ELITEA-4743 (snapshot `.agents/automation/elitea-4743-agent-save-versions/cases/ELITEA-4743.md`; requirement EliteaAI/elitea_issues#7377)
- **Priority**: critical
- **Environment Explored**: STAGE2 `https://stage2.elitea.ai/app` (release/2.0.9), headless Chromium via a scratch pytest probe (repo fixtures `page`, `agent_api`); Playwright MCP not used.
- **Status**: `ready-for-automation` (no defect observed)
- **Neighbours checked**: `test_agent_instructions_unsaved_draft.py` (ELITEA-4742: version switch with dirty draft, no discard); `test_agent_save_as_version.py` (1888), discard spec 1873 (form-field discard, no Cancel-keeps-draft, no Instructions mode assertion). None assert the 4743 observables (version-specific Instructions in both modes, Discard Cancel keeps draft, mode stays Edit after Discard), so no coverage claim.

## Live observations (all 7 steps executed, 2 probe runs)
- Setup: `agent_api.create_agent(name, desc, "# Regression heading\nBase agent instructions.")`, `detail.navigate(id)`, `dismiss_banner_if_present()`. Use a per-run `autotest_` agent, never the literal "Regression Instructions Agent"; cleanup `agent_api.delete_agent(id)` in finally.
- Step 1: `form.click_edit_mode()`, `form.append_instructions("\nVERSION-MARKER")` (editor text becomes `# Regression heading\nBase agent instructions.\nVERSION-MARKER`; Save/Discard enabled), `detail.save_as_version("regression-version")` -> POST `v2/elitea_core/versions/prompt_lib/{project}/{agent_id}` and the trigger shows `regression-version`; editor stays in Edit with the marker; Save and Discard become DISABLED afterwards.
- Step 2: `detail.select_version_by_name("base")` -> trigger `base`. Preview text `Regression heading\n\nBase agent instructions.` ; Edit raw `# Regression heading\nBase agent instructions.` - no marker in either.
- Step 3: select `regression-version` -> Preview `...Base agent instructions.\nVERSION-MARKER`, Edit raw contains the marker. Nothing from base left over. NOTE: after a version switch the section can land in PREVIEW mode (aria-pressed Edit=false observed after switching back to regression-version): always call `click_edit_mode()` / `instructions_preview_mode_button.click()` explicitly and assert the mode, do not assume it persists.
- Step 4: on `regression-version` in Edit, `append_instructions("\nDISCARD-MARKER")`; Save and Discard enabled (allow ~1s for dirty state; wait via `expect(...).to_be_enabled`). `form.click_discard()` -> modal `discard-confirm-modal` text "Warning / Are you sure you want to discard changes? / Cancel / Discard".
- Step 5: Cancel inside the modal -> modal closes (count 0); editor still `...VERSION-MARKER\nDISCARD-MARKER`; Save and Discard enabled.
- Step 6: `click_discard()` then `confirm_discard()` (`discard-confirm-button`) -> editor `# Regression heading\nBase agent instructions.\nVERSION-MARKER` (no DISCARD-MARKER), Save and Discard disabled, `markdown-edit-mode-toggle` aria-pressed=true and `agent-instructions-input` present (stays Edit). Stable over 3s. A second type+discard cycle gave the same result.
- Step 7: `agent-actions-menu-button` -> `delete-version-menuitem` -> dialog "Are you sure to delete the regression-version version? It can't be restored." -> `delete-confirm-button` (cancel `delete-confirm-cancel-button`) -> DELETE `v2/elitea_core/version/prompt_lib/{project}/{agent_id}/{version_id}`; version list then `['base']` (`detail.open_version_selector()` + `get_version_option_order()`).
- Side channels: no console errors in probe, no unexpected mutating requests (only the Save As Version POST and the version DELETE).

## Handles Reference
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `markdown-edit-mode-toggle`, `markdown-preview-mode-toggle` (`aria-pressed`) | - | testid on STAGE2 OK (`AgentFormPage.instructions_edit_mode_button` / `_preview_mode_button`) |
| 1 | `agent-instructions-input`, `agent-instructions-preview` | - | testid on STAGE2 OK (existing fields) |
| 1 | `agent-save-button`, `discard-button` | - | testid on STAGE2 OK |
| 1 | `discard-confirm-modal`, `discard-confirm-button` | - | testid on STAGE2 OK (`AgentFormPage.discard_confirm_modal/_button`) |
| 2 | discard modal Cancel: `role=button name="Cancel"` scoped inside `discard-confirm-modal` | `discard-confirm-cancel-button` | ladder - no testid on STAGE2; verified unique inside the modal (new class-level field needed; `click_discard`/`confirm_discard` exist, no cancel helper) |
| 1 | `agent-version-selector-trigger`, `version-option-{name}` | - | testid on STAGE2 OK (`AgentDetailPage.select_version_by_name`, `save_as_version`, `open_version_selector`, `get_version_option_order`) |
| 1 | `agent-actions-menu-button`, `delete-version-menuitem`, `delete-confirm-button` | - | testid on STAGE2 OK; check whether `AgentDetailPage` already has delete-version fields (grep before adding; fall back to new class-level testid fields) |

## Steps for implementation
One test. Setup via API agent; then Steps 1-7 as observed. Use `read_instructions_editor_text()` for raw and `instructions_preview` inner text for Preview; assert marker absence/presence with `in`. Step 2/3: assert both modes per version. Step 6 assert `aria-pressed="true"` on edit toggle and editor count 1. Step 7 assert option list == ['base'] and (extra) `agent_api.get_agent(id)` instructions have no DISCARD-MARKER. Use expect-waits, no sleeps (dirty-state enable may lag ~1s).

## Coverage Map
| Case element | Expected | Covered by | Disposition |
|---|---|---|---|
| Precond. agent/no leftover version | exists | per-run API agent | covered |
| Step 1 | version created, selected, has marker | dropdown trigger + editor text | covered |
| Step 2 | base has no marker, both modes | preview + edit asserts | covered |
| Step 3 | regression-version has marker, both modes, no leftovers | preview + edit asserts | covered |
| Step 4 | discard dialog text | modal text assert | covered |
| Step 5 | Cancel keeps draft; Save/Discard enabled | editor + buttons | covered |
| Step 6 | reverts; buttons disabled; stays Edit | editor, buttons, aria-pressed | covered |
| Step 7 | version removed | dropdown list | covered |
| Expected Final State | only base, unchanged, no discarded text | version list + API get_agent | covered |
Axis 2: explicit mode assertion after each version switch (observed mode can reset to Preview); no mutating requests besides POST version / DELETE version (grounded in "no discarded text is stored").

## Known Defects
None observed.
