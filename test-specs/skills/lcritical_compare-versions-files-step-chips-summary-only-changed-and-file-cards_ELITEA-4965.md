# Test Case: Compare skill versions - Files step (chips, summary, Only changed, file cards; hidden without files)

## Metadata
- **TMS ID**: ELITEA-4965 (EliteaAI/elitea_issues#7675; source functional ELITEA-4958/4959/4960)
- **Priority**: critical
- **Status**: ready-for-automation
- **surface_key**: skill-compare-versions-files
- **Environment explored**: DEV (`https://dev.elitea.ai/app`, project 575), scripted Playwright probes (MCP Chrome not installed on host), 2026-12-08, `${TEST_USER}`, viewport 1600x1000
- **Analyst**: qa-engineer (Sage)
- **Neighbours read (reuse only, not coverage)**: ELITEA-4894/4922 AFS + specs (ZIP fixture, `SkillsListPage.import_skill/confirm_import`, `SkillDetailPage.save_as_version/open_actions_menu`). No spec or page object touches Compare versions (grep "compare version" over tests/pages/test-specs: 0 hits). Transit worked.
- **Frontend ref read**: `origin/main` `src/[fsd]/features/skill/ui/skill-compare-files/*`, `entities/compare-versions/ui/*`.

## Fixture (per test, unique suffix; ALL setup via UI import + HTTP, no UI file editing)
1. Skill A `regression-compare-files-<uuid6>`: build ZIP (`<name>/SKILL.md` + base files) and import via `SkillsListPage.import_skill` + `confirm_import`; `detail.dismiss_banner_if_present()`; wait ~2s for page load. The imported version is named `base`.
2. `detail.save_as_version("v2")` (copies files to v2; save-as-version from a fresh import works; toast `Version "v2" created`).
3. Mutate v2 through the files API with the browser context (`context.request`, cookie auth), version id from `GET {elitea_api_base}/elitea_core/skill/prompt_lib/{project}/{skill_id}` -> `versions[{id,name}]` (select name == `v2`). Endpoint `{elitea_api_base}/elitea_core/skill_file/prompt_lib/{project}/{skill_id}/{version_id}/{path}`:
   - `PUT` multipart field `file` (name, mimeType, buffer) -> 200: overwrite text (changed), add new file (new), overwrite a png with different bytes (replaced; sha differs).
   - `DELETE` -> 200 (removed). Observed all 200. NOTE: `old-only.txt` must be deleted from v2 (it exists in base only).
   - `GET .../skill_files/prompt_lib/{project}/{skill_id}/{version_id}` -> `{files:[{path,size,sha256,content_type,is_text}]}` (use to assert fixture before UI).
   Fixture used live: base = SKILL.md, references/guide.md (`alpha beta gamma`), references/unchanged.md, assets/old-only.txt, assets/logo.png (1x1 png), assets/same.png. v2: guide.md -> `alpha delta gamma`, +scripts/new-only.sh, logo.png -> different valid PNG bytes, old-only.txt deleted. Live summary: `1 changed . 1 new . 1 removed . 1 replaced` (case text expects 4 changed; fixture here is smaller by design - see Clarifications).
4. Skill B `regression-compare-nofiles-<uuid6>`: import a `.md` skill (no files), then `save_as_version("v2")`.
5. Cleanup in `finally`: `skill_api.delete_skill(id)` for both (204).

## Steps (all executed live on DEV)
1. Skill A detail -> `detail.open_actions_menu()` -> click `compare-versions-menuitem` ("Compare versions"). Dialog "Compare versions" shows Base version `base` and Compare with `v2` (defaults already base/v2). Click dialog button `Compare` (role button name "Compare").
2. Step 1 active: step bars `compare-step-instructions` (aria-current="step"), `compare-step-files`, `compare-step-run-settings` (aria-labels `Step 1: Instructions`, `Step 2: Files`, `Step 3: Run settings`; three bars, DOM order). Bottom bar buttons: `compare-select-versions` (text `Select versions`, left) and `Next` (right). (Header also has two `compare-header-save-*` Save buttons, disabled.)
3. Click `Next` (role button). `skill-compare-files-step` visible. Switch `Only changed` (role=switch name "Only changed", `get_by_label` also works, checked=true). `skill-compare-files-summary` text `1 changed · 1 new · 1 removed · 1 replaced` (separator `·`; normalise whitespace).
4. Tree `skill-compare-file-tree`; rows `skill-compare-file-row-{path}` (folders `assets`, `references`, `scripts` have no trailing slash; files e.g. `skill-compare-file-row-references/guide.md`). Chip inside a row: `skill-compare-file-status-{changed|new|removed|replaced}` (texts `Changed`/`New`/`Removed`/`Replaced`; scope to the row). With Only changed ON the rows were: assets/logo.png Replaced, assets/old-only.txt Removed, references/guide.md Changed, scripts/new-only.sh New; `unchanged.md` and `same.png` absent.
5. Click row guide.md: `skill-compare-file-text-left` / `-right` both visible with the document text (`# Guide alpha beta gamma` / `alpha delta gamma`). Highlights overlay `skill-compare-file-highlights` (one per side) contains `span[data-differing="true"]` wrapping only the differing word (`beta` on left, `delta` on right). Red/green colour not asserted (colour not stable handle); assert `data-differing` text per side. Column headers show version names BASE / V2 (`CompareVersionHeader`). The case's "BASE and V2 columns show `references/guide.md`": the file path is not rendered as a column title in the live UI; selected row is the evidence (see Clarifications).
6. Click row new-only.sh: left `skill-compare-file-absent-left` text `Not in base`; right `skill-compare-file-text-right` shows `echo hi`.
7. Click row logo.png: `skill-compare-file-card-left` and `-right`, each text `logo.png` + `70 Bytes` (size fixture dependent), each with `skill-compare-file-download-{left|right}` button; no `skill-compare-file-text-*` / `-field` present (count 0). Card border colour is orange (computed `rgba(233, 121, 18, 0.4)`); assert via computed style only if the implementer wants it, otherwise assert "no text field + card present".
8. Turn switch OFF (`uncheck`): rows add `references/unchanged.md` and `assets/same.png` WITHOUT a chip; summary text unchanged.
9. Click `Next`: Step 3 - bottom bar buttons `Select versions`, `Previous`, `Finish` (role buttons). Click `Finish`: dialog closes (0 dialogs), URL stays on the skill.
10. Skill B (2 versions, no files): Compare versions -> Compare. Only two step bars: `compare-step-instructions` (`Step 1: Instructions`), `compare-step-run-settings` (aria-label `Step 2: Run settings`); no `compare-step-files`. Click `Next`: `skill-compare-files-step` count 0; bottom bar `Select versions`, `Previous`, `Finish`.

## Handles Reference (verified DEV 2026-12-08)
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `compare-versions-menuitem` (skill-detail overflow menu; open via existing `open_actions_menu`) | - | testid on DEV ✓ |
| 2 | dialog button `Compare` (`get_by_role("dialog").get_by_role("button", name="Compare")`) | `compare-versions-confirm-button` | ladder - no testid on DEV; unique inside dialog |
| 1 | `compare-step-instructions`, `compare-step-files`, `compare-step-run-settings` (aria-label `Step N: ...`, `aria-current=step` on active) | - | testid on DEV ✓ |
| 1 | `compare-select-versions` | - | testid on DEV ✓ |
| 2 | dialog buttons `Next`, `Previous`, `Finish` (role button, exact names) | `compare-next-button`, `compare-previous-button`, `compare-finish-button` | ladder - no testid on DEV; unique in dialog (`Next` at step 1 and 2) |
| 1 | `skill-compare-files-step`, `skill-compare-files-summary`, `skill-compare-file-tree` | - | testid on DEV ✓ |
| 2 | switch `get_by_role("switch", name="Only changed")` | `skill-compare-files-only-changed-switch` | ladder - no testid on DEV (MUI switch input) |
| 1 | `skill-compare-file-row-{path}` (template), `skill-compare-file-status-{status}` (scope inside the row) | - | testid on DEV ✓ |
| 1 | `skill-compare-file-text-{side}`, `skill-compare-file-absent-{side}`, `skill-compare-file-card-{side}`, `skill-compare-file-download-{side}`, `skill-compare-file-highlights` | - | testid on DEV ✓ (side = left/right) |
| 3 | `[data-differing="true"]` inside `skill-compare-file-highlights` | `skill-compare-file-highlight-differing` | ladder - attribute on spans under testid parent; terminal css |

## Coverage Map
### Axis 1
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Pre: skills with versions/files, no unsaved changes | exist | fixture | import + save_as_version + files API | covered-by-fixture (smaller file set) |
| 1 Open Compare, Base/Compare with, Compare | step 1, 3 bars, bottom bar | steps 1-2 | step bars aria-labels, `Select versions`/`Next` | asserted |
| 2 Next -> Files, Only changed ON, summary | as case | step 3 | switch checked, summary text | asserted (counts per fixture) |
| 3 Chips per file, unchanged not listed | as case | step 4 | row + chip text | asserted for fixture subset (changed/new/removed/replaced) |
| 4 guide.md columns + red/green word highlights | highlighted words | step 5 | text per side, `data-differing` | asserted (colour not asserted) |
| 5 new-only.sh BASE shows `Not in base` | as case | step 6 | absent-left text | asserted |
| 6 logo.png card w/ name, size, Download, orange frame, no text field | as case | step 7 | card/download visible, no text field | asserted (orange via computed style optional) |
| 7 Only changed OFF -> unchanged.md w/o chip, summary same | as case | step 8 | rows, summary | asserted |
| 8 Next -> Run settings with Previous + Finish | as case | step 9 | buttons | asserted |
| 9 Finish; no-files skill: two step bars, Run settings is step 2, no Files | as case | steps 9-10 | step bars, files step count 0 | asserted |
| Final state: no version data changed | read-only | cleanup | skills deleted | covered |
### Axis 2
- Step-bar `aria-current="step"` on step 1 (observed; grounds "Instructions is the open step").
- Bottom bar on the no-files skill step 2 shows `Previous` + `Finish` (observed).

## Clarifications (case-text drift / scope, not defects)
1. Fixture is deliberately smaller than the case Test Data (1 changed text file instead of guide/long/crlf/run.py = 4; summary `1 changed . 1 new . 1 removed . 1 replaced`). Case's `long.md` (>50,000 chars), `crlf.md`, nested folder and `scripts/run.py` were NOT executed live (case "Not covered" list also omits them); the implementer may add `scripts/run.py` + `references/crlf.md` changed files (assert count 3 changed) only if re-verified. Do not claim long.md/CRLF behaviour.
2. Step 4 "BASE and V2 columns show references/guide.md": no file-path caption observed in the columns (headers show version name/date/author); path identity is carried by the selected tree row. Assert the row's selection + the two text panes.
3. Skill file mutation of v2 uses the REST files API instead of the case's UI uploads (fixture only; the case itself is read-only). Not a coverage claim on upload UI.
4. Console: no errors seen. No screenshots kept (probe-only); /tmp scratch deleted. DEV scratch skills deleted (204).
