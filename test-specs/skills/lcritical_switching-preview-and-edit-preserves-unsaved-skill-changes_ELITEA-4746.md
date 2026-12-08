# Test Case: Switching Preview and Edit preserves unsaved skill changes without auto-saving

## Metadata
- **TMS ID**: ELITEA-4746 (snapshot `.agents/automation/elitea-4746-preview-edit-preserves-unsaved/cases/ELITEA-4746.md`; requirement EliteaAI/elitea_issues#7377)
- **Priority**: critical
- **Environment Explored**: STAGE2 `https://stage2.elitea.ai/app` (release/2.0.9), headless Chromium via repo Python Playwright + `.playwright-mcp/target-storage-state.json` (Playwright MCP browser not used: scripted probes substituted; API-created per-run skill)
- **Status**: `ready-for-automation`
- **Neighbours checked**: agent sibling `test-specs/agents/lcritical_switching-preview-and-edit-preserves-unsaved-agent-changes_ELITEA-4742.md` (same flow, template); `tests/ui/skills/test_skill_instructions_default_mode.py` (ELITEA-4745: helpers `_expect_mode`, `_counter_value`, `_is_known_noise` reusable; no append/draft/version-switch/reload-warning asserts, so not covered); ELITEA-2432 spec covers only basic toggle + save-reopen (explicitly excluded by this case). `SkillFormPage` already declares toggles, editor, preview containers, `instructions_char_counter`, `save_button`; `SkillDetailPage` has `save_as_version_button`, `create_version_*`, `version_selector`, `VERSION_OPTION`.
- **Known defect**: none. Unlike agents (#3198), Cancel in the skill version-switch warning KEEPS the draft.

## Live observations (all 10 steps executed)
- Setup: `skill_api.create_skill(name, desc, body)` (body = Test Data heading/list/bold+code) -> `/skills/all/{id}?viewMode=owner`. `skill-save-as-version-button` -> `skill-create-version-name-input-field` = `regression-v2` -> `skill-create-version-save-button` creates AND switches to v2. Reselect `base`: `skill-version-select` click -> `version-option-base`. On fresh `base`: Save disabled; Discard (button text "Discard", no testid) present, disabled expected (not asserted separately in probe for fresh state: only Save checked disabled; assert Discard via role).
- Opens in **Preview** (saved skill). Click `markdown-edit-mode-toggle`. Editor raw = `---\nname: <n>\ndescription: <d>\nmetadata:\n  elitea-model: <m>\n  elitea-reasoning-effort: medium\n---\n\n\n# Skill regression heading\n1. First step\n- **Bold item** with \`inline code\``. Counter `49925 characters left` for that body.
- Step 2: CodeMirror: click `skill-instructions-editor-content`, `Control+End`, `keyboard.insert_text("\n\n## Added section REGRESSION-MARKER\n- new bullet item")` (blank line before heading avoids list auto-continuation). Counter 49925 -> 49871; Save enabled, Discard enabled.
- Step 3: Preview: `skill-instructions-preview h2` = "Added section REGRESSION-MARKER"; `li` = First step / Bold item with inline code / new bullet item; `elitea-model` text absent; Save still enabled. No mutating `/api/` request fired.
- Step 4/5: back to Edit: `inner_text` identical to pre-switch, counter 49871; 5x Preview<->Edit: identical, marker count 1, counter unchanged, no mutations.
- Step 6: `evaluate("location.reload()")` with a registered `page.on("dialog")` handler: native `beforeunload` dialog (empty message); `dismiss()` keeps the draft (marker still in editor).
- Step 7: VERSION `skill-version-select` -> `version-option-regression-v2` opens MUI dialog "Warning / There are unsaved changes. Are you sure you want to leave?" with buttons Close (icon, no name/testid), Cancel (no testid), Leave (`alert-dialog-confirm-button`). **Cancel: trigger stays `base`, marker still in editor, Save still enabled** (draft preserved, per case).
- Step 8: re-select v2 -> `alert-dialog-confirm-button` -> trigger `regression-v2`, no mutations. Select `base`: no dialog; **mode is Preview** (aria-pressed Preview=true: version switch resets to the saved-skill default, unlike agents where Edit was kept); click Edit: marker NOT in base instructions, Save disabled, no mutating requests.
- Step 9: re-append, click `skill-save-button`: `PUT .../elitea_core/skill/prompt_lib/{project}/{versionId}` 200; Save disabled after.
- Step 10: reload: Preview active, `h2` "Added section REGRESSION-MARKER", frontmatter hidden; Edit: frontmatter intact (`name:` ... `---`), raw tail `## Added section REGRESSION-MARKER\n- new bullet item`.
- Side channels: no console collection in probe; attach a listener reusing `_is_known_noise` from the 4745 spec (case step 5 "no errors").

## Handles Reference
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `markdown-edit-mode-toggle`, `markdown-preview-mode-toggle` (`aria-pressed`) | - | testid on STAGE2 OK (`SkillFormPage` fields) |
| 1 | `skill-instructions-editor-content` (Edit), `skill-instructions-preview` (Preview, saved skill) | - | testid on STAGE2 OK (existing fields) |
| 1 | `skill-save-button` | - | testid on STAGE2 OK (`save_button`) |
| 2 | Discard: `role=button name="Discard"` (enabled state) | `skill-discard-button` | ladder - no testid on STAGE2; unique on the page; needs a class-level field on `SkillFormPage`/`SkillDetailPage` (agent equivalent `AgentFormPage.discard_button`) |
| 4 | counter `\d+ characters left` | `skill-instructions-char-counter-text` | existing `SkillFormPage.instructions_char_counter` (xpath, declared) - verified live, unique |
| 1 | `skill-version-select`, `version-option-{name}` | - | testid on STAGE2 OK (`SkillDetailPage.version_selector`, `VERSION_OPTION`) |
| 1 | `skill-save-as-version-button`, `skill-create-version-name-input-field`, `skill-create-version-save-button` | - | testid on STAGE2 OK (existing fields) |
| 1 | `alert-dialog-confirm-button` ("Leave") | - | testid on STAGE2 OK; reuse `AgentDetailPage.unsaved_modal_leave_button` pattern, needs a skill-page field |
| 2 | unsaved warning "Cancel": `role=button name="Cancel"` scoped to `role=dialog` | `unsaved-modal-cancel-button` | ladder - no testid; unique within the dialog (see `AgentDetailPage.unsaved_modal_cancel_button`) |
| - | native `beforeunload` | - | `page.on("dialog")`, assert `type == "beforeunload"`, `dismiss()` |

## Steps for implementation
One test in `tests/ui/skills/` (new file or extend nothing: 4745 spec is a different test). Setup via `skill_api.create_skill` with a unique `autotest_` name (never the literal "regression-instructions-skill"), Save As Version UI for `regression-v2`, reselect `base`; cleanup `skill_api.delete_skill` in `finally`. Track mutating `/api/` requests from the first edit through step 8 (expect none). Step 6: handler registered before `evaluate("location.reload()")`. Step 7: Cancel -> assert trigger text `base`, marker present in editor, Save enabled (hard asserts). Add page-object methods: `append_instructions(text)`, `get_instructions_raw()`, unsaved-modal fields on skill pages. Expect Preview (not Edit) after returning to `base` in step 8; click Edit before checking raw.

## Coverage Map
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Precond. skill + `regression-v2` | exist, base clean | API create + Save As Version UI; Save disabled, Discard disabled | setup | covered (per-run skill) |
| Step 1 | frontmatter + raw body + counter | Edit toggle | editor text keys, counter visible | asserted |
| Step 2 | text added, Save/Discard enabled, counter down | append | editor, enabled states, counter < start | asserted |
| Step 3 | heading + list item, no frontmatter, buttons enabled | Preview | h2/li text, no `elitea-model`, enabled | asserted |
| Step 4 | raw and counter identical | Edit | text eq, counter eq | asserted |
| Step 5 | 5x switch unchanged, no dup, no errors | loop | eq, marker count 1, console | asserted |
| Step 6 | reload warning; stay keeps draft | beforeunload | dialog type, marker present | asserted |
| Step 7 | version warning; stay keeps base + draft | dialog Cancel | trigger `base`, marker, Save enabled | asserted |
| Step 8 | leave -> v2 opens; base lacks marker | Leave, reselect base | trigger texts, raw, no mutations | asserted |
| Step 9 | Save; buttons disabled | PUT 200 | response status, disabled | asserted |
| Step 10 | reload: both modes show change, fm hidden in Preview | reload | h2, Edit raw | asserted |
| Pass: no save without Save | no mutations | request listener | list empty | asserted |
Axis 2: aria-pressed state of toggles after switches (grounded in 4745 contract); Discard enabled state (case text names Discard); mode after version switch is Preview (observed; asserted only as a navigation aid, not contract).

## Findings (not defects)
- Agent/skill difference: skill Cancel keeps the draft (agent #3198 does not reproduce here); after version switch the skill form resets to Preview.
- Save endpoint for skills is `PUT .../elitea_core/skill/prompt_lib/{project}/{versionId}` -> 200 (agents: 201).

## Known Defects
None. Blocked steps: none.
