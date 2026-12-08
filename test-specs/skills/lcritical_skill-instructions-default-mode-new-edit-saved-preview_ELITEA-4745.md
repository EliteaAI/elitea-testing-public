# Test Case: Skill Instructions default mode - new unsaved skill opens in Edit, saved skill opens in Preview

## Metadata
- **TMS ID**: ELITEA-4745 (snapshot `.agents/automation/elitea-4745-skill-instructions-default-mode/cases/ELITEA-4745.md`; requirement EliteaAI/elitea_issues#7377)
- **Priority**: critical
- **Environment Explored**: STAGE2 `https://stage2.elitea.ai/app` (release/2.0.9), headless Chromium via repo Python Playwright + `.playwright-mcp/target-storage-state.json` (Playwright MCP Chrome absent on this host: substituted scripted probes)
- **Status**: `ready-for-automation`
- **Neighbours checked**: agent sibling `test-specs/agents/lcritical_agent-instructions-default-mode-new-edit-saved-preview_ELITEA-4741.md` + `tests/ui/agents/test_agent_instructions_default_mode.py` (same pattern, template for structure). `SkillFormPage` already declares the toggles/editor (`skill_form_page.py:39-62`), `fill_instructions_markdown()`. ELITEA-2432 AFS covers saved-skill rendering/toggle only (explicitly excluded by this case). No spec asserts default mode / `aria-pressed` on skills: not already-covered.

## Preconditions
- Logged in (`auth_state`), project private. No skill named `regression-new-skill` (check list; delete leftover). The case's "other saved skill" is only needed for step 8: create it via API/UI (`regression-other-skill`, any name) and delete it in teardown, do not rely on pre-existing skills.
- Dismiss the platform announcement dialog (`platform-banner-close`, BasePage helper) before clicking the editor on STAGE2 (it intercepts pointer events).

## Live observations
- Step 1-2: `/skills/create`, no click: `markdown-edit-mode-toggle` (aria-label "Edit mode") `aria-pressed="true"`, `markdown-preview-mode-toggle` ("Preview mode") `false`. Editor `skill-instructions-editor-content` text starts `---\nname:\ndescription:\nmetadata:\n  elitea-model: <default model>\n  elitea-reasoning-effort: medium\n---`. Counter text `50000 characters left` (found in body text; no testid located). Preview container absent (count 0). No console errors on the create page.
- Step 3: CodeMirror: use `click()` + `Control+End` + `keyboard.insert_text(body)` (type() corrupts lists, per ELITEA-2432). Counter after the body from Test Data: `49925 characters left` (drop 75, = body length). Body goes below the frontmatter with no mode change.
- Step 4: Preview toggle -> unsaved-create preview container is **`create-skill-instructions-preview`** (NOT `skill-instructions-preview-content`, which was 0 here): renders `h1`, `ol`, `ul`, `strong`, `code` (1 each). Frontmatter text (`elitea-model`) not shown; counter not shown in Preview. No POST/PUT fired; skill not in `/skills/all`.
- Step 5: back to Edit: counter identical to step 3, editor tail equals typed body.
- Step 6: name via `skill-name-input-field`, description via `skill-description-input-field`, `skill-save-button` -> `POST .../skills...` 201, URL -> `/skills/all/{id}`; immediately Preview active (`aria-pressed` Preview true), frontmatter not shown. Quirk: right after typing Name/Description the editor frontmatter still showed empty `name:`/`description:` (sync is not live); after Save + switching to Edit on the saved skill, frontmatter shows `name: regression-new-skill`, `description: ...` (verified).
- Step 7: reload `/skills/all/{id}?viewMode=owner`: Preview `aria-pressed=true`; saved preview container is **`skill-instructions-preview`** (testid inside `skill-instructions-pane`); editor count 0; no `elitea-model` text, no counter in body.
- Step 8: open another skill (list card), back via list -> Preview still active (url `/skills/all/{id}?viewMode=owner&name=...`).
- Step 9: console errors: none observed on create page / saved page.
- Step 10: delete: `skill-controls-menu-button` -> `skill-delete-menu-item` -> type name in dialog input -> `delete-confirm-button`; redirect `/skills/all`, skill gone. Existing `SkillDetailPage.delete_skill_via_menu(name)` does this.

## Handles Reference
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `markdown-edit-mode-toggle` (`aria-pressed`) | - | testid on STAGE2 OK (`SkillFormPage.instructions_edit_mode_button`) |
| 1 | `markdown-preview-mode-toggle` (`aria-pressed`) | - | testid on STAGE2 OK (`instructions_preview_mode_button`) |
| 1 | `skill-instructions-editor-content` | - | testid on STAGE2 OK (`instructions_editor_content`) |
| 1 | `create-skill-instructions-preview` (create-form Preview container) | - | testid on STAGE2 OK; **no page-object field yet** (existing `instructions_preview_content` = `skill-instructions-preview-content` is stale: 0 matches on STAGE2 create AND saved pages) |
| 1 | `skill-instructions-preview` (saved-skill Preview container) | - | testid on STAGE2 OK; no page-object field yet |
| 1 | `skill-name-input-field`, `skill-description-input-field`, `skill-save-button` | - | testid on STAGE2 OK |
| 1 | `skill-controls-menu-button`, `skill-delete-menu-item`, `delete-confirm-button` | - | testid on STAGE2 OK |
| 1 | `platform-banner-close` | - | testid on STAGE2 OK (BasePage) |
| 4 | "characters left" counter: text match `\d+ characters left` in the Instructions pane | `skill-instructions-char-counter-text` | ladder - no testid on STAGE2 (not located); implementer should scope it to the instructions pane/`skill-instructions-pane` ancestor or `create-skill-instructions-pane` if present; if no unique rung, raise as question |

## Test Steps (assertions)
1. Open `/skills/create` (via Skills list + Skill button is equivalent; either). 
2. No click: Edit `aria-pressed=true`, Preview `false`; editor present; editor text contains `name:`, `description:`, `metadata:`, `elitea-model:` (non-empty value); counter visible and reads `50000 characters left`; preview container absent.
3. Click editor, `insert_text` body: editor text ends with body; counter value < 50000 (record value C3).
4. Click Preview: Preview `aria-pressed=true`; `create-skill-instructions-preview` has h1/ol/ul/strong/code; visible text lacks `elitea-model`; GET `/skills/all` (list) does not include the name, and no POST/PUT fired on the toggle (collect requests).
5. Click Edit: editor text equals frontmatter+body as before; counter == C3.
6. Fill Name/Description, Save: POST 201 (expect_response); Preview active after save; frontmatter hidden.
7. Reload: Preview `aria-pressed=true`, `skill-instructions-preview` rendered, editor absent, no `elitea-model` text.
8. Open other skill, return to it: Preview active.
9. Console: no errors (collect `console` errors, filter to those mentioning instructions/markdown/codemirror; generic infra 500s on socket.io are known noise).
10. Delete via `delete_skill_via_menu`; assert absent from list. Teardown: delete both skills in `finally` (API or UI).

## Coverage Map
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| 1 Open create form | form opens | step 1 | url + editor visible | asserted |
| 2 Default Edit + frontmatter + counter | Edit pressed, fm keys, counter | step 2 | aria-pressed, editor text, counter text | asserted |
| 3 Type body | text appears, counter drops | step 3 | editor text, counter < 50000 | asserted |
| 4 Preview | rendered, no fm, not saved | step 4 | element counts, text, list/requests | asserted |
| 5 Back to Edit | same text, same counter | step 5 | text eq, counter eq | asserted |
| 6 Fill + Save | created, fm shows saved values | step 6 | POST 201; fm values asserted after reopening Edit on the saved skill (not live-synced before Save, see quirk) | asserted |
| 7 Reload | Preview, fm hidden | step 7 | aria-pressed, no fm text | asserted |
| 8 Other skill and back | Preview | step 8 | aria-pressed | asserted |
| 9 Console | no errors | step 9 | console collector | asserted |
| 10 Delete | removed | step 10 | list absent | asserted |
Axis 2: after-Save-immediately Preview (observed, same default-mode contract); frontmatter name/description values after Save checked via Edit toggle.

## Findings (not defects)
- Preview container testid differs between create form (`create-skill-instructions-preview`) and saved skill (`skill-instructions-preview`); existing page-object field `instructions_preview_content` (`skill-instructions-preview-content`) matches neither on STAGE2 (stale, probably from the localhost-era build). Update the field or add two fields (class-level, testid rung).
- Case step 6 expects frontmatter to show saved name/description "after Save" - live: shown when Edit is toggled on the saved skill; the page is in Preview right after Save. Assert via Edit toggle.

## Cleanup
Delete `regression-new-skill` and the helper other-skill; verify no leftovers.

## Known Defects
None. Blocked steps: none.
