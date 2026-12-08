# Test Case: Skill Files tab - tree, viewers, menus, Instructions beside the file, SKILL.md links, URL state

## Metadata
- **TMS ID**: ELITEA-4894 (EliteaAI/elitea_issues#7573 AC5, AC10-AC12)
- **Priority**: critical
- **Status**: ready-for-automation
- **surface_key**: skill-files-tab
- **Environment explored**: DEV (`https://dev.elitea.ai/app`, project 575), scripted Playwright probes (MCP Chrome not installed on this host), 2026-12-08, `${TEST_USER}`, viewport 1600x900
- **Analyst**: qa-engineer (Sage)
- **Neighbours read (reuse only, not coverage)**: ELITEA-4893 AFS + `test_skill_page_layout.py` (ZIP fixture, `SkillDetailPage`), ELITEA-4922 (`skill_file_row`, `skill-files-bar`). None asserts tree order, viewers, menus, panel, links, URL state or empty state. Transit via those page objects worked.

## Preconditions / fixtures (per test, unique suffix `regression-skill-files-<uuid6>`)
Skill A: build a ZIP in tmp_path (`<name>/SKILL.md` frontmatter `name`/`description` + body from Test Data, `references/guide.md`, `scripts/run.py`, `assets/logo.png` (1x1 PNG bytes), `README.txt`); import via `SkillsListPage.import_skill` + `confirm_import`; `detail.dismiss_banner_if_present()`. Skill B: import a `.md` (frontmatter + body, no files) -> `Files - 0`. Delete both in `finally` via `skill_api.delete_skill`. Platform banner dialog (`platform-banner-center`) can intercept clicks on deep-linked loads: call `dismiss_banner_if_present()` after each `goto`/reload.

## Steps (all executed live on DEV)
1. Land on Skill A. `skill-files-bar` inner text `Files: / Assets 1 - References 1 - Scripts 1 - Other 1 / Open Files` (normalise whitespace; separator is `·`). Button `skill-files-bar-action` (text `Open Files`).
2. Click it. URL `?view=files`. `skill-view-files` text `Files – 4`, `aria-pressed=true`. `skill-file-tree` rows in DOM order: `skill-file-row-assets/`, `.../assets/logo.png`, `references/`, `references/guide.md`, `scripts/`, `scripts/run.py`, `README.txt` (folders `aria-expanded=true` and listed before root file). Compare `skill-file-row-*` testid order via `eval_on_selector_all`.
3. Click `skill-file-row-references/guide.md`: URL gains `&file=references%2Fguide.md`. `skill-file-header` text `guide.md | Instructions | Test` (`Instructions` button testid `skill-open-instructions`, aria-label "Open the instructions beside the file"). `skill-file-editor` has `.cm-lineNumbers` (1) and `.cm-content` `aria-readonly=true` (read-only). Click `skill-file-row-assets/logo.png`: `skill-file-binary` text `logo.png | Binary file · 70 Bytes. The agent can pass it to a script, not read it. | Download` (assert prefix `Binary file` + `The agent can pass it to a script, not read it.` + `Download` button; size varies with the PNG). `skill-file-editor` absent.
4. Menus: the `...` buttons (`skill-file-menu-<path with / and . -> _>-button`, aria-label `More`) are NOT visible until the row is hovered: `row.hover()` then click. File (`logo.png`) menuitems (role=menuitem, testid `<key>-menuitem`): `Rename`(rename), `Replace with upload…`(replace), `Download`(download), `Copy path`(copyPath), `Delete`(delete). Folder (`assets/`): `Rename folder`(renameFolder), `Upload here`(uploadHere), `Delete folder`(deleteFolder). Escape closes; run no action.
5. Select `guide.md`, click `skill-open-instructions`. URL gains `&panel=instructions`. `skill-instructions-pane` visible beside the file; `skill-instructions-header` text `Instructions (SKILL.md)` with `skill-instructions-copy` (aria-label "Copy to clipboard") and `skill-instructions-close` (the X). Editor `skill-instructions-editor-content` (CodeMirror, includes frontmatter). Highlight = CSS class `cm-skill-mention-line` (computed bg rgba(106,232,250,0.16)) on every `.cm-line` that mentions the open file: observed on BOTH `See references/guide.md for details.` and `Open [the guide](references/guide.md).`; the `Run scripts/run.py` line has no highlight. Assert via `.cm-line.cm-skill-mention-line` filtered by text. Divider between Copy and X not testable (no handle) - not asserted.
6. In the pane, Ctrl-click (`modifiers=["Control"]`) the span `.cm-skill-file-link` with text `scripts/run.py` (title "Ctrl-click to open"). Header becomes `run.py | Test` (no Instructions button while panel open), URL `file=scripts%2Frun.py`, and `cm-skill-mention-line` now only on `Run scripts/run.py when needed.` (the two guide lines lose it).
7. `page.reload()`: URL unchanged `?view=files&file=scripts%2Frun.py&panel=instructions`; `skill-view-files aria-pressed=true`, header `run.py | Test`, `skill-instructions-pane` count 1. Assert `parse_qs(url)` for `view`, `file`, `panel` (encoded `%2F`).
8. Click `skill-view-settings` (URL drops view/panel, keeps `?file=scripts%2Frun.py`). Click `markdown-preview-mode-toggle`; `skill-instructions-preview` shows `Open the guide.` as an `<a href="references/guide.md">` (role link has no testid; use `get_by_role("link", name="the guide")` scoped to the preview). Click it: URL `?file=references%2Fguide.md&view=files`, `skill-view-files aria-pressed=true`, `skill-file-header` text starts `guide.md`.
9. Skill B: `skill-view-files` text `Files – 0`; click: URL `?view=files`, `skill-files-empty` text `No files yet` + `References, templates and scripts the agent reads when it needs them.`, button `skill-files-upload` (`Upload files`). Do not click it.

## Handles Reference (verified DEV 2026-12-08)
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `skill-files-bar`, `skill-files-bar-action`, `skill-files-card`, `skill-view-files`, `skill-view-settings`, `skill-file-tree`, `skill-file-column`, `skill-file-header`, `skill-file-editor`, `skill-file-binary`, `skill-open-instructions`, `skill-instructions-pane`, `skill-instructions-header`, `skill-instructions-copy`, `skill-instructions-close`, `skill-instructions-editor-content`, `skill-files-empty`, `skill-files-upload`, `markdown-preview-mode-toggle`, `skill-instructions-preview` | - | testid on DEV ✓ (existing fields: view tabs, `skill_files_bar`, `skill_files_card`, `skill_file_row()`; the rest new fields - grep before declaring) |
| 1 | `skill-file-row-{path}`, `skill-file-menu-{key}-button` (key = path with `/` and `.` -> `_`; folders end `_`) | - | testid on DEV ✓; menu button hidden until row hover |
| 1 | menuitems `rename-menuitem`, `replace-menuitem`, `download-menuitem`, `copyPath-menuitem`, `delete-menuitem`, `renameFolder-menuitem`, `uploadHere-menuitem`, `deleteFolder-menuitem` | - | testid on DEV ✓ (generic DotMenu convention); assert visible text too |
| 3 | `.cm-skill-mention-line`, `.cm-skill-file-link`, `.cm-lineNumbers` | - | third-party CodeMirror + app extension classes under testid-bearing parent; terminal css rung, no hint possible |
| 2 | link `the guide` in preview | `skill-instructions-preview-link-{}` | ladder - `role=link name="the guide"` scoped to `skill-instructions-preview`; no testid on DEV |

## Coverage Map
### Axis 1
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Pre: Skill A with 4 files, Skill B no files | exist | fixture | ZIP / .md import, unique names | covered-by-fixture |
| 1 Files card counts + Open Files | as case | step 1 | bar text | asserted |
| 2 Files - 4 active; folders before README.txt | as case | step 2 | tab text, aria-pressed, row order | asserted |
| 3 guide.md read-only, line numbers, Instructions+Test header | as case | step 3 | header text, cm attrs | asserted |
| 3 logo.png binary message + Download | as case | step 3 | binary text | asserted (size differs: 70 Bytes for fixture PNG) |
| 4 file + folder menu items | as case | step 4 | menuitem texts | asserted (hover required) |
| 5 Instructions beside file, Copy, divider, X, highlight | as case | step 5 | pane, copy, close, highlight class | asserted; divider not asserted (no handle) |
| 6 Ctrl-click opens run.py, highlight moves | as case | step 6 | header, URL, class | asserted |
| 7 URL keeps view/file/panel after reload | as case | step 7 | query + restored UI | asserted |
| 8 Settings preview link opens Files tab with guide.md | as case | step 8 | URL, header | asserted |
| 9 Skill B empty state + Upload files | as case | step 9 | text | asserted |
| Final state unchanged | | cleanup | no file action run | covered (skills deleted anyway) |
### Axis 2
- Binary editor absent when logo.png open; panel-open header drops the `Instructions` button (observed), the second highlighted line in step 5 (observed, grounds the "line is highlighted" assertion as "at least these lines").

## Clarifications (case-text drift, not defects)
1. Step 5 highlights two lines (plain mention and markdown link), not one.
2. Step 8: clicking the preview link drops `panel` and keeps nothing else beyond `file`/`view`; Instructions panel is closed.
3. Binary size text is fixture-dependent ("70 Bytes" here vs "…" in case).
4. Console: no errors seen during probes. Fixtures: the case's pre-existing skills are created per test instead.
