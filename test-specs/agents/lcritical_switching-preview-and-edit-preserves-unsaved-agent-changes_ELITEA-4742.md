# Test Case: Switching Preview and Edit preserves unsaved agent changes without auto-saving

## Metadata
- **TMS ID**: ELITEA-4742 (snapshot `.agents/automation/agent-preview-edit-unsaved/cases/ELITEA-4742.md`; requirement EliteaAI/elitea_issues#7377)
- **Priority**: critical
- **Environment Explored**: STAGE2 `https://stage2.elitea.ai/app` (release/2.0.9), headless Chromium via repo Python Playwright + `.playwright-mcp/target-storage-state.json` (Playwright MCP Chrome absent on this host: scripted probes substituted)
- **Status**: `ready-for-automation` (sanctioned-RED entry, `.agents/testing.md` § Merge gate "Analysis-time entry")
- **Known defect**: #3198 (step 7 Cancel loses draft) - deterministic 3/3 (4 runs), single-cause, open, filed. Implementer: write step 7's "draft still in editor" assertions as the CORRECT expected behaviour with `expect.soft()` / soft-failure aggregation + `# Known defect: #3198`; everything else asserts hard.
- **Neighbours checked**: `AgentFormPage` (instructions toggles/editor/preview, `save_button`, `discard_button`, `click_save`), `AgentDetailPage.select_version_by_name`, `open_save_as_version_dialog`, `VERSION_OPTION`; spec `tests/ui/agents/test_agent_instructions_default_mode.py` (ELITEA-4741: no append/draft/version-switch asserts, so not covered); fixtures `agent_api` / `AgentAPI.create_agent/delete_agent`.

## Live observations (all 10 steps executed)
- Setup: `AgentAPI.create_agent(name, desc)` -> open `/agents/all/{id}?viewMode=owner`. Save As Version (`agent-save-as-version-button` -> `agent-version-dialog-name-input` -> `agent-version-dialog-save-button`) creates `regression-v2` AND switches to it; reselect `base` via `agent-version-selector-trigger` + `version-option-base`. On `base` fresh: Save and Discard disabled. New API agent opens in Preview; click `markdown-edit-mode-toggle` for Edit.
- Typing: CodeMirror - use `keyboard.insert_text` after clicking `agent-instructions-input` (typing triggers list auto-continuation). Using `Control+End` then `insert_text("\n## Added section REGRESSION-MARKER\n- new bullet item")` works. NOTE: appending right after a list item (`- Bold item...`) makes CodeMirror continue the list: raw becomes `- ## Added section...` / `- - new bullet`; if text is inserted as ONE `insert_text` right after a list line it keeps those literal lines. For a clean heading append, ensure a blank line before it (`"\n\n## Added section REGRESSION-MARKER\n- new bullet item"` ) or compare raw-to-raw only (the case's "matches exactly what was typed" = editor text before == after the mode switch).
- Step 2: Save + Discard `is_enabled` true after the edit.
- Step 3: Preview: `agent-instructions-preview h2` contains "Added section REGRESSION-MARKER"; `li` contains "new bullet item" (with the blank-line-separated append). Save/Discard still enabled. No mutating request fired (only the setup `POST .../versions/prompt_lib/100/{id}` from Save As Version).
- Step 4/5: Edit again: `inner_text` identical to before; 5x Preview<->Edit: identical, marker count 1, no dup.
- Step 6: `location.reload()` with draft raises a native `beforeunload` dialog (`page.on("dialog")`, type `beforeunload`, empty message); dismissing keeps the draft. Playwright's `page.reload()` hangs while the dialog is pending: use `page.on("dialog", handler)` + `evaluate("location.reload()")` or `page.reload()` with handler registered before. Source: `UnsavedModal.jsx` `beforeunload` listener gated on `isBlockNav`.
- Step 7: VERSION trigger -> `version-option-regression-v2` opens MUI modal "Warning / There are unsaved changes. Are you sure you want to leave?" buttons Close (aria-label), Cancel, Leave. Only the confirm has a testid: `alert-dialog-confirm-button` (text "Leave"). Cancel = `role=button name="Cancel"` (no testid), rung 2. **DEFECT #3198**: the editor behind the modal is already EMPTY and after Cancel stays empty (trigger shows `base`, Save/Discard disabled). Draft lost; unsaved flag cleared. (Also reproduced with a 2nd edit on an already-saved base.)
- Step 8: select `regression-v2` -> modal -> `alert-dialog-confirm-button` -> trigger `regression-v2`, no dialog. Back to `base` (no dialog since nothing dirty): `aria-pressed` Preview=false (editor mode kept). Instructions of `base` do not contain the marker; verify not-saved via both no PUT/POST application request AND `AgentAPI` GET (or page text). Note that given #3198 this is trivially true; it still proves no save.
- Step 9: edit again, `agent-save-button` click -> `PUT .../elitea_core/application/prompt_lib/100/{id}` 201; Save and Discard disabled.
- Step 10: goto same URL: Preview active (`aria-pressed` true), `h2` "Added section REGRESSION-MARKER"; Edit: raw tail `## Added section REGRESSION-MARKER\n- new bullet item`.
- Side channels: not collected as a case requirement (case step 5 says "no errors"): implementer should attach a console-error listener (reuse `_is_known_noise` pattern from the 4741 spec incl. STAGE2 429 noise).
- Platform banner (`platform-banner-close`) and an NPS survey card may overlay; dismiss banner via BasePage helper.
- Cleanup: `AgentAPI.delete_agent(id)` in finally. Case's "remove appended section" is moot with a per-run `autotest_` agent; use unique name (never the literal "Regression Instructions Agent").

## Handles Reference
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `markdown-edit-mode-toggle`, `markdown-preview-mode-toggle` (`aria-pressed`) | - | testid on STAGE2 OK (existing `AgentFormPage` fields) |
| 1 | `agent-instructions-input` (Edit only), `agent-instructions-preview` (Preview only) | - | testid on STAGE2 OK (existing fields) |
| 1 | `agent-save-button`, `discard-button` (enabled state) | - | testid on STAGE2 OK (existing `save_button`/`discard_button`) |
| 1 | `agent-version-selector-trigger`, `version-option-{name}` | - | testid on STAGE2 OK (`AgentDetailPage`) |
| 1 | `alert-dialog-confirm-button` ("Leave") | - | testid on STAGE2 OK (UnsavedModal.jsx on release/2.0.9) - needs a new class-level field |
| 2 | unsaved-warning "Cancel" `role=button name="Cancel"` scoped to `role=dialog` | `unsaved-modal-cancel-button` | ladder - no testid on STAGE2; unique within the single open dialog |
| 2 | warning text `role=dialog` containing "There are unsaved changes" | `unsaved-modal-message` | ladder - no testid |
| 4 | preview `h2`/`li` scoped under preview | `agent-instructions-preview-h2` etc. | third-party markdown output; existing ScopedLocators `instructions_preview_h1/...` (check for h2/li) |
| - | native `beforeunload` | - | `page.on("dialog")`, type == "beforeunload" |

## Steps for implementation
One test, `AgentFormPage` + `AgentDetailPage` + `AgentAPI` (setup via `agent_api.create_agent`, cleanup in finally). Create `regression-v2` via the Save As Version UI (helper exists). Track mutating `/api/` requests after the draft starts (expect none through steps 2-8). Step 6: register dialog handler (assert type `beforeunload`, `dismiss()`), trigger reload via `page.evaluate("location.reload()")`, assert draft still present. Step 7: assert modal text; assert via `expect.soft` that after Cancel the editor still contains the marker and Save is enabled (#3198); then continue regardless: re-select `regression-v2`, `alert-dialog-confirm-button`, return to `base`, assert no marker. Steps 9-10 re-type the draft (the draft is gone anyway). Waits on elements/responses, no sleeps. Add page-object methods: `append_instructions(text)` (click, Control+End, insert_text), `get_instructions_raw()`, unsaved-modal fields.

## Coverage Map
| Case element | Expected | Covered by | Disposition |
|---|---|---|---|
| Precond. agent + v2 | exists | API create + Save As Version UI | covered (per-run agent) |
| Step 1 | raw Markdown in editor | edit toggle + editor visible | covered |
| Step 2 | text added; Save/Discard enabled | editor contains marker; both enabled | covered |
| Step 3 | heading + list item in Preview; buttons enabled | h2/li asserts | covered |
| Step 4 | raw identical | text equality | covered |
| Step 5 | 5x switch unchanged, no dup | loop + count==1 + no console error | covered |
| Step 6 | warning on reload; stay keeps draft | beforeunload dialog | covered |
| Step 7 | warning on version switch; stay keeps base + draft | modal + soft draft assert | covered, **defect #3198 on the draft part** |
| Step 8 | leave -> v2 opens; base has no marker | confirm, reselect base | covered |
| Step 9 | Save; buttons disabled | PUT 201 | covered |
| Step 10 | reload: change in Preview and Edit | goto + both modes | covered |
| Pass criterion "no save without Save" | no mutations | request listener | covered |
Axis 2: aria-pressed state of toggles after each switch (grounded in 4741 contract); no-mutation listener (case's "never saves automatically").

## Known Defects
- #3198 - Cancel in the version-switch unsaved warning wipes the Instructions draft and clears dirty state (STAGE2 release/2.0.9).
