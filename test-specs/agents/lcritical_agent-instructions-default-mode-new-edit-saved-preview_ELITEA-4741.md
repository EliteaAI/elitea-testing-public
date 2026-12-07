# Test Case: Agent Instructions default mode - new unsaved agent opens in Edit, saved agent opens in Preview

## Metadata
- **TMS ID**: ELITEA-4741 (snapshot `.agents/automation/agent-instructions-default-mode/cases/ELITEA-4741.md`; requirement EliteaAI/elitea_issues#7377)
- **Priority**: critical
- **Environment Explored**: STAGE2 `https://stage2.elitea.ai/app` (`FACTORY_TARGET_ENV=STAGE2`), headless Chromium via repo Python Playwright with `.playwright-mcp/target-storage-state.json` (Playwright MCP Chrome is absent on this host: substitution, scripted probes instead)
- **Status**: `ready-for-automation`
- **Neighbours checked**: `AgentFormPage` already declares `instructions_input`, `instructions_preview`, `instructions_edit_mode_button`, `instructions_preview_mode_button` (`automation/pages/agent_form_page.py:41-59`), `click_edit_mode`/`click_preview_mode`. `AgentCanvasPage` + `ChatPage.open_create_new_agent_canvas()` and spec `tests/ui/chat/test_create_agent_via_chat_canvas.py` give the canvas flow (it never asserts the Instructions mode). No spec asserts default mode or `aria-pressed`: grep `aria-pressed` / `markdown-edit-mode-toggle` in `tests/` -> only incidental toggling. Not already-covered.

## Live observations (all 12 steps executed or probed)
- Step 1-2: `/agents/create?viewMode=owner` (or Agents -> + Agent). Without any click: `markdown-edit-mode-toggle` aria-label "Edit mode" `aria-pressed="true"`, `markdown-preview-mode-toggle` "Preview mode" `aria-pressed="false"`; `agent-instructions-input` count 1, `agent-instructions-preview` count 0.
- Step 3: editor is CodeMirror (`role=textbox`, contenteditable). **`press_sequentially`/`keyboard.type` corrupts lists** (Enter triggers list auto-continuation: `2. 2. Second rule`, `- - Bold`). Use `keyboard.insert_text(md)` after clicking the editor (same finding as `SkillFormPage.fill_instructions_markdown`).
- Step 4: Preview toggle -> preview `aria-pressed=true`, editor count 0, preview count 1. Rendered: `h1`, `h2`, `ol/li`, `ul/li`, `a[href][target=_blank]`, fenced block as `pre` (NO `code` element; text `fenced code line`), table `table/th x2/td x2` (plus a "Download as xlsx" control inside the preview text). Inline `code`/`strong` for bold/inline-code not individually probed in the final run (earlier run rendered the list items). Zero POST/PUT/PATCH `/api/` requests fired before Save, so nothing is saved.
- Step 5: back to Edit: text equals what was inserted (with insert_text; type() would differ).
- Step 6: `agent-name-input`, `agent-description-input`, `agent-save-button`; Save -> `POST .../applications/prompt_lib/{project}` 201, URL -> `/agents/all/{id}?destTab=configuration&name=...&viewMode=owner`. Immediately after save: Preview active.
- Step 7: reload: Preview `aria-pressed=true`, preview rendered.
- Step 8: preview link `a[href="https://elitea.ai"][target=_blank]` opens a NEW tab (`context.expect_page`); original page stays in Preview, content unchanged.
- Step 9: Agents list then back to agent URL: Preview active.
- Step 10: Chat -> new conversation -> plus menu -> Agents -> "+ Create New Agent" (`ChatPage.open_create_new_agent_canvas`). **Canvas opens with Instructions in EDIT (`aria-pressed` Edit=true, editor present), same as the create page.** After Save (`POST applications/prompt_lib` 201) the canvas turns to Preview (URL `/chat?edited_participant_id={id}`).
- Step 11: no console errors in either flow.
- Step 12: cleanup via `AgentAPI.delete_agent(id)` (works with browser cookies).
- The platform announcement dialog (`platform-banner-center`) intercepts clicks on STAGE2; dismiss via `platform-banner-close` (BasePage helper) before clicking editor.

## Finding (clarification, not a defect)
Case Step 10 / Pass criteria say the Chat-canvas agent "opens in Preview ... Preview is the active option in the canvas", right after the canvas is opened. Live: the canvas opens in **Edit** (identical to `/agents/create`) and flips to Preview only after Save. The product behaviour is self-consistent with "new unsaved => Edit, saved => Preview", so the case text is stale/ambiguous. Assert live: canvas opens in Edit (before save) and Preview after save. Needs a lead/author decision whether elitea_issues#7377 intended Preview-on-canvas-open; if so it is a product bug. Not filed (reverse-masking guard; ambiguity).

## Handles Reference
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `markdown-edit-mode-toggle` (`aria-pressed`, aria-label "Edit mode") | - | testid on STAGE2 OK (existing field `instructions_edit_mode_button`) |
| 1 | `markdown-preview-mode-toggle` ("Preview mode") | - | testid on STAGE2 OK (existing field) |
| 1 | `agent-instructions-input` (Edit only) / `agent-instructions-preview` (Preview only) | - | testid on STAGE2 OK (existing fields) |
| 1 | `agent-name-input`, `agent-description-input`, `agent-save-button` | - | testid on STAGE2 OK |
| 2 | preview link `role=link name="ELITEA"` scoped in `agent-instructions-preview` | `agent-instructions-preview-link` | ladder - no testid; css `a[href]` scoped to the preview testid is unique |
| 4 | preview structure `h1`,`h2`,`ol`,`ul`,`pre`,`table` scoped in preview | `agent-instructions-preview-{}` | third-party markdown render output: permanent css rung under testid parent |
| 1 | canvas: `plus-menu-button`, `agents-menuitem`, `agents-create-new-button`, `agent-canvas-*` | - | existing, via `ChatPage`/`AgentCanvasPage` |
Pressed-state assertion: `expect(toggle).to_have_attribute("aria-pressed","true")`.

## Steps for implementation
Single test, `AgentFormPage` + `AgentCanvasPage` + `ChatPage` + `AgentAPI` for cleanup (try/finally). Use a unique `autotest_` name (never the literal "Regression New Agent"). Fill instructions with `page.keyboard.insert_text` after clicking `instructions_input` (add a page-object method, mirror `SkillFormPage.fill_instructions_markdown`). Wait on elements/response, no sleeps; expect the `POST applications/prompt_lib` response for Save. Track mutating requests before Save to prove "nothing saved". Collect console errors (filter known noise as in the chat-canvas spec). Step 8: `context.expect_page()` on link click.

## Coverage Map
| Case element | Expected | Covered by | Disposition |
|---|---|---|---|
| Step 1 | form opens | navigate/create | covered |
| Step 2 | Edit aria-pressed true, Preview false | attribute asserts, no click | covered |
| Step 3 | typing works w/o mode change | insert_text + editor content | covered |
| Step 4 | rendered md; nothing saved | preview structure asserts; no mutating request | covered |
| Step 5 | raw equals typed | editor text equality | covered |
| Step 6 | created | Save 201 | covered |
| Step 7 | Preview after reload | aria-pressed + preview | covered |
| Step 8 | link opens, no mode switch | new-page + pressed state | covered |
| Step 9 | Preview on return | other agent -> back | covered (second agent created via API fixture, deleted in cleanup) |
| Step 10 | canvas: Preview, agent created | canvas flow | **clarification**: opens in Edit before save, Preview after save; assert live |
| Step 11 | no console errors | console listener | covered |
| Step 12 | cleanup | API delete (in finally) | covered |
Axis 2: aria-pressed on the opposite toggle (false), editor/preview testid exclusivity - grounded in the case's own aria-pressed wording.

## Known Defects
None.
