# Skills surface — exploration digest

Confirmed handles/quirks from live runs on `http://localhost:5173`
(`automation/testids` branch). Cache only — verify a handle as you use it,
don't take it on faith. One writer at a time (whoever is the active
analyst); update in place, don't append duplicate entries.

## Pin/unpin — `/skills/all` list + `/skills/all/{id}` detail overflow menu

- List-view "Pin to top" / "Unpin from top" icon button (`PinButton.jsx`,
  shared across entity types via `DataTableRow.jsx`) — **confirmed live,
  PRE-EXISTING testid**: `data-testid="skill-pin-toggle-button-{id}"`
  (`getPinTestIdSlug()` maps skill cards → `'skill'`). Appears to have
  landed generically for all entity types when `EliteaAI/EliteaUI#569`
  fixed the credential-specific gap (ELITEA-1974) — no separate
  `add-data-testid` round-trip needed for this element.
- Detail page → three-dot overflow menu button:
  `data-testid="skill-controls-menu-button"` (`SkillControls.jsx`'s
  `anchorButtonProps`) — pre-existing, already wired as
  `SkillDetailPage.controls_menu_button`.
- Detail page → pin-toggle menu item ("Pin to top" / "Unpin from top",
  `usePinMenu.hooks.jsx` rendered via `DotMenu`'s `BasicMenuItem`) —
  **CONFIRMED LIVE GAP, no `data-testid`.** `SkillControls.jsx`'s
  `menuItems` array spreads `pinMenuItem` with no `key:` field (unlike the
  sibling `delete-skill` item), and `DotMenu.jsx` derives
  `testId: item.key` per entry — no key ⇒ no testid. Same shape as the
  credential case's pre-#569 gap. Fix: add `key: 'pin-toggle-skill'` to the
  spread → produces `data-testid="pin-toggle-skill-menuitem"` via
  `DotMenu`'s `${testId}-menuitem` convention. Not yet fixed as of this run
  (ELITEA-2435 analysis) — implementer work via `add-data-testid`.
- Pin endpoint: `POST /api/v2/social/pin/prompt_lib/{project_id}/skill/{id}`
  → `201 Created`. Unpin: `DELETE` same path → `204 No Content`. (Note the
  path segment is `skill`, not `configuration` as for credentials —
  `PinEntityType.Skill` drives this.)
- List response (`GET .../elitea_core/skills/prompt_lib/{project}/...`)
  carries `is_pinned: bool` per row — usable for a data-level assertion
  alongside the visual one.
- `usePin()` for Skills runs the **local-state branch** (no `formikContext`
  passed from `EditSkill.jsx`'s `<SkillControls initialPinned={data?.is_pinned}>`),
  unlike Credentials which drives `isPinned` off Formik values. No dead-prop
  typo bug here (unlike the harmless Cyrillic-`ш` one documented in
  ELITEA-1974's AFS for `CredentialsControls.jsx`) — confirmed functionally
  correct live both ways.
- **Gotcha:** pinning a skill that's already the list's newest/topmost item
  (sorted `created_at desc`) produces no visible reordering — only the
  icon/menu-label flips. To prove actual reordering, pin/observe a
  **bottom-ranked** skill instead (confirmed live: `changelog-editor`, the
  oldest of 10 skills, moved from last to first on pin).
  Full details: `test-specs/skills/l3_skill-pin-unpin-flow_ELITEA-2435.md`.

## VERSION dropdown — set-as-default (ELITEA-2437) — `SkillTabBar.jsx` (`skill-version-select`)

**Distinct from the entity-level "Pin to top" flow above** — same "pin"
visual language, unrelated mechanism. This is per-*version* default-setting
within one skill, not per-*skill* list pinning.

- Trigger: `data-testid="skill-version-select"` (`SkillTabBar.jsx`) — the
  live clickable `role=combobox` node inside it resolves as
  `[data-testid="skill-version-select-combobox"]`.
- Dropdown options: `data-testid="version-option-{name}"` (existing
  `VERSION_OPTION` template, shared by skill/agent/pipeline consumers via
  `buildVersionOption()` in `entities/version/lib/helpers/version.helpers.jsx`).
- Current-default row: static `data-testid="version-option-pin-icon"`
  (**confirmed live, existing testid** — unconditional whenever
  `defaultVersionID === id`, no hover needed).
- Non-default/non-published row: hover-revealed "set as default" icon
  button — **CONFIRMED LIVE GAP, no `data-testid`.** Only a non-unique CSS
  `id="show-on-hover"` (styling-only, not a valid handle). Clicking it opens
  a `SetDefaultVersionDialog` ("Set as default?") confirmation dialog.
  Fix: add a name-keyed dynamic testid in `version.helpers.jsx`, e.g.
  `data-testid={`version-option-set-default-${name}`}` — mirrors the
  sibling `version-option-{name}` convention in the same function. Shared
  by skill/agent/pipeline consumers; not yet fixed for any of them as of
  this run (ELITEA-2437 analysis).
- Confirm dialog's "Set as a default" button — **CONFIRMED LIVE GAP for the
  Skill flow only.** `SetDefaultVersionDialog.jsx` already supports an
  optional `confirmButtonTestId` prop (forwarded to the button), and the
  **Agent** flow already wires it
  (`useSetDefaultVersion.hooks.jsx:104` →
  `confirmButtonTestId="agent-set-default-version-confirm-button"`) — but
  `EditSkill.jsx`'s call site (line ~271) never passes it. One-line fix:
  add `confirmButtonTestId="skill-set-default-version-confirm-button"` at
  that call site, copying the Agent precedent exactly.
- Endpoint: `PATCH /api/v2/elitea_core/skill_default_version/prompt_lib/
  {project_id}/{skill_id}` → `200 OK`.
- Confirmation toast: reuses the app-wide `toast-message` testid (same one
  `save_as_version()` waits on for "Version created"). Exact text confirmed
  live: **"Default version has been set successfully"**.
- After confirming, the newly-default version's dropdown row gains
  `version-option-pin-icon` and the option list re-sorts it to the top
  (all `buildVersionOption` consumers sort `defaultVersionID` first) — a
  second, data-independent confirmation signal beyond the toast.
- The VERSION dropdown's own collapsed-trigger summary (`SkillTabBar.jsx`'s
  `renderVersionValue`) also renders its own small pin glyph next to the
  default version's name — **no testid on this one either**, but out of
  scope for ELITEA-2437 since the toast + list-level `version-option-pin-icon`
  already satisfy the case's pass criterion (only what a test's own code
  path touches gets a testid request, per `.agents/testing.md` § Locator
  policy).
  Full details: `test-specs/skills/l3_skill-version-dropdown-set-default_ELITEA-2437.md`.

## Build with AI (skill creation) — `/skills/create` → `GenerateSkillModal`

- Modal shell (`GenerateEntityModal.jsx`) is shared with the Agent "Build
  with AI" flow via `GenerateEntityModalPageBase` — same loading/error/retry
  mechanics, entity-specific testids (`generate-skill-*` vs `generate-agent-*`).
- Steps: `input` (prompt) → `loading` → `review` (Name/Description/
  Instructions only — no Welcome Message/conversation starters, unlike Agent).
- Generate-draft endpoint: `POST /api/v2/elitea_core/generate_skill_draft/prompt_lib/{projectId}`.
- Create endpoint: `POST /api/v2/elitea_core/skills/prompt_lib/{projectId}`
  → `201`, payload `{name, description, versions: [{name: "base"|"latest", instructions}]}`
  — no `temperature`/`reasoning_effort` fields (unaffected by bug #524, which
  is Agent-only via a different endpoint/payload shape).
- Review-form fields are fully client-validated, synchronously, no network
  call: `validateSkillDraft()` in
  `../EliteaUI/src/[fsd]/features/skill/lib/helpers/skillDraftValidation.helpers.js`.
  Name regex: `/^[a-z0-9]([a-z0-9-]*[a-z0-9])?$/` (lowercase/digits/hyphens,
  no leading/trailing hyphen), max 64 chars — **and the Name `<input>` also
  carries a native HTML `maxlength="64"`, so an over-64-char value can never
  actually be entered manually (typed or `.fill()`'d) — it silently truncates
  at 64 before validation ever runs.** The `Create <Entity>` button's
  `disabled` prop is `isApproving || !isDraftValid`
  (`GenerateEntityModal.jsx:189`) — `isDraftValid` flows from
  `onValidationChange` in the review-form component.
- Testids (all `generate-skill-*`): `open-button`, `modal`, `close-button`,
  `prompt-input`, `error-alert`, `loading-indicator`, `submit-button`
  (Generate, also the retry control), `cancel-button`, `back-button`,
  `approve-button` (Create Skill), `review-name-input`,
  `review-description-input`, `review-instructions-input` (all pre-existing
  as of ELITEA-1990), plus **`review-name-helper-text`** (added ELITEA-1993,
  commit `8e78723b` on `automation/testids`) — the Name field's validation-
  error / `{len}/64`-counter helper text; only the Name field's helper text
  has a testid so far (Description/Instructions helper text untouched — no
  case has asserted them yet).
- Page object: `automation/pages/generate_skill_modal_page.py`
  (`GenerateSkillModalPage`, extends `GenerateEntityModalPageBase`).
  `set_review_name()`/`set_review_description()`/`set_review_instructions()`
  all use plain `.click()` + `.fill()` — confirmed live this correctly
  triggers React's controlled-component `onChange` (the testid resolves to
  the native `<input>`/`<textarea>` via MUI `slotProps.htmlInput`), unlike
  the general MUI-fill gotcha documented in `.claude/rules/mui-patterns.md`.
- Test file: `automation/tests/ui/skills/test_skill_build_with_ai.py` —
  covers ELITEA-2001 (generation failure/retry), ELITEA-1990 (fields
  editable, create with edits), ELITEA-1991 (create with no edits, keeps
  generated values), ELITEA-1989 (loading text + no extra sections),
  ELITEA-1988 (modal open + static elements), ELITEA-1993 (Name-field
  validation on invalid manual edits, pending implementation).
- Skill cleanup: `SkillAPI.delete_skill(skill_id)` (cookie-auth,
  `automation/api/client.py:1270`) in a `try/finally`; get `skill_id` from
  the post-create redirect URL regex `/skills/all/(\d+)$`. Never use a raw
  `fetch()`-from-page-JS-context DELETE — CORS-fails on this app's DEV
  backend (redirects through a Keycloac forward-auth path with no
  `Access-Control-Allow-Origin`); use the UI delete flow or the API client
  instead.

**Resolved/added during ELITEA-2435 implementation:** the AFS-flagged
`pin-toggle-skill-menuitem` testid gap is now landed —
`SkillControls.jsx`'s `pinMenuItem` spread got the same one-line `key`
fix already used for Credentials (`{ ...pinMenuItem, key:
'pin-toggle-skill' }`, matching `EliteaAI/EliteaUI#569`'s shape), pushed
to `automation/testids` (commit `292fcd02`). `SkillDetailPage` now exposes
`pin_toggle_menuitem` (`LocatorDescriptor(testid="pin-toggle-skill-menuitem")`)
+ `get_pin_toggle_menu_label()` / `click_pin_toggle_menu_item()` (waits on
`POST`/`DELETE .../social/pin/prompt_lib/{project}/skill/{id}`, mirrors
`CredentialDetailPage`'s pin-toggle methods). `SkillsListPage` gained the
list-row pin toggle (pre-existing testid, no gap): `SKILL_PIN_TOGGLE_BUTTON`
template + `pin_toggle_button()` / `get_pin_toggle_label()` /
`click_pin_toggle()`, plus `click_skill_card(name)` (was missing — no prior
skills-list page object exposed a click-through-to-detail method by name).
Existing `open_actions_menu()` (JS-click bypass, waits on
`skill-delete-menu-item`) is reused to open the overflow menu for the
pin-toggle flow — no new "open menu" method needed. Test:
`automation/tests/ui/skills/test_skill_pin_unpin.py`.

## Import — invalid-file validation error (ELITEA-2438) — `useSkillImport.hooks.js`

Distinct from the valid-import round trip (ELITEA-3749/1738, above the
`Concrete Handles` sections of those AFS — not duplicated here).

- Uploading a `.md` file whose frontmatter block IS present but is
  **missing `name` and/or `description`** never opens the "Import
  parameters" dialog. Instead `stageFile()`
  (`useSkillImport.hooks.js:31-63`) shows an error toast and returns
  before the import mutation is ever called — **confirmed live: zero
  `POST .../skill_import/...` requests fire**, validation is 100%
  client-side.
- Error toast reuses the app-wide `toast-alert` (root, carries
  `data-severity="error"`) / `toast-message` (text) testids — **both
  pre-existing, no new testid needed.** `SkillsListPage` currently only
  exposes `import_success_toast_message` (unscoped `toast-message`); it
  does NOT yet have the `toast_alert` / `TOAST_ALERT_SEVERITY` /
  `get_toast_alert(severity)` trio that `ChatPage`
  (`automation/pages/chat_page.py:965-972,1946-1955`) and
  `PipelineDetailPage` already have — implementer should copy that
  pattern onto `SkillsListPage` verbatim rather than add a new testid.
- Exact live message text: `The [<filename>.md] is missing required
  metadata: frontmatter must contain "name" and "description".` — names
  the uploaded filename and both required keys verbatim.
- **`SkillsListPage.import_skill()` is NOT reusable for the invalid-file
  path** — it unconditionally calls `Dialog.wait_for(...)` after upload,
  which times out when no dialog appears. A separate upload-only method
  (click Import + handle file chooser + set file, no dialog wait) is
  needed so both valid- and invalid-file tests can share the upload step.
- Distinct, out-of-scope adjacent case: a `.md` file that doesn't start
  with a valid `---` frontmatter block at all (vs. one that has a
  frontmatter block missing a required key) hits a different parser path
  (`importWizardParser.helpers.js:20-24`) and shows a differently-worded
  `Not supported file [<filename>]: <parser error>` toast — not the same
  code path, not covered by ELITEA-2438.
- No skill entity is ever created by the invalid-file path — confirmed via
  the page-header "Skills: N" stat unchanged (`11` before/after in this
  run) and zero `skill_import` network calls.
  Full details: `test-specs/skills/l3_import-skill-missing-frontmatter_ELITEA-2438.md`.

## Test panel + version instructions (ELITEA-2440) — SkillTestPanel reflects the currently selected version

- **Confirmed live: no testid gaps anywhere in this flow** — create form,
  Save As Version dialog, VERSION dropdown, test panel input/send/response,
  and the delete-confirmation dialog are all already testid'd.
- Create-skill form (`/skills/create`): `skill-name-input-field` /
  `skill-description-input-field` / `skill-instructions-editor-content` /
  `skill-save-button`. Save navigates straight to
  `/skills/all/{skillId}` — **no separate creation-confirmation toast**;
  navigation itself is the confirmation signal (matches
  `test_skill_management.py::TestCreateSkill`).
  Create endpoint: `POST /api/v2/elitea_core/skills/prompt_lib/{project}` →
  `201 Created`.
- **`save_as_version(name)` saves the CURRENT (possibly just-edited)
  instructions-editor content as the new version — `base`'s own stored
  instructions are untouched.** To make a version whose instructions differ
  from `base`, call `fill_instructions(new_text)` BEFORE
  `save_as_version(name)`, not after. Endpoint:
  `POST /api/v2/elitea_core/skill/prompt_lib/{project}/{skillId}` →
  `201 Created`. Toast text confirmed live: `Version "{name}" created`
  (exact match, no variation seen). **`save_as_version()` auto-navigates to
  the newly-created version** — the URL gains the new version's id segment
  immediately, so a subsequent explicit `switch_version(name)` to the
  version you just created is a confirmed-live no-op (safe to call anyway
  for 1:1 step-fidelity with a TMS case, just doesn't change any state).
- Switching versions (`switch_version(name)` / clicking a
  `version-option-{name}` row) re-fetches
  `GET /api/v2/elitea_core/skill/prompt_lib/{project}/{skillId}/{versionId}`
  → `200 OK`, and the instructions-editor content updates to that version's
  stored instructions (confirmed both directions: `v1`'s edited text and
  `base`'s original text both reload correctly after switching away and
  back).
- SkillTestPanel correctly runs against the **currently selected version's**
  instructions, not a stale/cached one — confirmed live with a minimal
  "Always say X" instruction pair (`base`="Always say BASE",
  `v1`="Always say V1"): sending the identical prompt
  ("What should you say?") on each version returned the bare word `"V1"`
  or `"BASE"` respectively, exact match, no other content. Test panel
  testids used: `chat-message-input` / `chat-send-button` (both already
  wired inline in `SkillDetailPage.send_test_message()`) and
  `skill-test-last-response` (`get_last_test_response()`).
- Delete-skill flow (used for this run's cleanup, already
  `SkillDetailPage.delete_skill_via_menu()`): overflow menu
  (`skill-controls-menu-button` → `skill-delete-menu-item`) opens a
  type-to-confirm dialog (`delete-confirm-name-input`, must match the
  skill's exact name to enable `delete-confirm-button`). Delete endpoint:
  `DELETE /api/v2/elitea_core/skill/prompt_lib/{project}/{skillId}` →
  `204 No Content`. **Gotcha:** deleting a skill while its detail page is
  still mid-refetch produces one benign `404` console error on the
  now-stale in-flight `GET .../skill/.../{skillId}/{versionId}` request —
  harmless (fires after the entity is already gone), not a product defect,
  but don't be alarmed if a post-delete console-error check catches it;
  scope the console-error assertion to the case's own steps, not through
  cleanup.
  Full details: `test-specs/skills/l3_test-panel-uses-selected-skill-version-instructions_ELITEA-2440.md`.

## Card view — per-card fields (ELITEA-2428) — `Card.jsx` (shared, `/skills/all`)

- Card view is the **default** view on fresh `/skills/all` load — no click
  needed; the toggle's Card-view button is `[pressed]` immediately.
  Confirmed live via a11y snapshot: no interaction required to see the
  card grid.
- View-toggle buttons carry `agent-*`-prefixed testids
  (`agent-card-view-button` / `agent-table-view-button`) even on the Skills
  page — **not a defect**, `ViewToggle.jsx`'s default prop values, no
  override at `Skills.jsx:70`'s `<ViewToggle />` call site. Same naming
  quirk already documented for `search_input` (`agent-search-input`). Both
  testids on `main`.
- Card fields and their testids: icon = `entity-card-icon` (outer) /
  `entity-card-icon-img` (inner `<img>`) — **on `automation/testids` only**
  (ELITEA-1899, awaiting human cherry-pick to `main`), no page-object field
  on `SkillsListPage` yet (only `AgentsListPage` has one — same shared
  component, straightforward to mirror). Name = `entity-card-name` (on
  main ✓, existing `SkillsListPage.skill_card_name`). Tags =
  `entity-card-tag-chip` (on main ✓, existing
  `SkillsListPage.get_card_tags()`).
- **Description is NEVER shown on the un-hovered card** — it renders ONLY
  inside a hover tooltip (MUI `Tooltip`, `role="tooltip"`, ~1s
  `enterDelay`) triggered by hovering the card's name/title area. Tooltip
  content = two app-owned `<Typography>` nodes (name, then description),
  both inside `Card.jsx`'s own `StyledTooltip` `title` JSX — **confirmed
  live gap: zero `data-testid` on either node**, neither on `main` nor
  `automation/testids`. This is NOT the #579 third-party-render-node
  exception (the JSX is app-owned, MUI's `Tooltip` renders arbitrary
  `title` content verbatim) — a `data-testid="entity-card-description-tooltip"`
  can and should be added directly to the description `Typography` (only
  that one; the sibling name/title node doesn't need one yet since no case
  has asserted it independently of `entity-card-name`). Not yet fixed as
  of this run (ELITEA-2428 analysis) — implementer work via
  `add-data-testid`.
  Full details: `test-specs/skills/l2_skills-card-view-fields_ELITEA-2428.md`.

## Back button (skill editor header) — `back-button` (ELITEA-2429)

- The skill editor's Back button is the shared `BackButton.jsx` component
  (`EliteaUI/src/components/BackButton.jsx`, rendered via `StyledTabs.jsx`'s
  `leftButton` slot) — **pre-existing testid, `data-testid="back-button"`**,
  same element already exposed as `AgentDetailPage.back_button` on the Agent
  detail page. Confirmed live: clicking it from `/skills/all/{id}` navigates
  straight to `/skills/all` (Skills list) — never `/chat`.
- Source-traced root cause of *why* this is a meaningful regression guard
  (not asserted in the test, informational): `BackButton.jsx`'s `onBack()`
  falls back to `gotoListPage()` →
  `NavigationHelpers.getListRouteByPageType(pageType, RouteDefinitions.Chat)`
  whenever `useBackPath()` (`EliteaUI/src/hooks/useBackPath.js`) has no
  `prevPath` for the current route — true for the Skills editor, since
  `useBackPath.js`'s `hasMultiplePaths`/`getPrevPath` have no case for the
  Skills route prefix (unlike Applications/Pipelines/Toolkits/Apps). `Chat`
  is only the **fallback** when `pageType` is unmapped in
  `navigation.helpers.js`'s `pageTypeToListRoute`; that map DOES include
  `SkillDetails: RouteDefinitions.Skills`, so the fallback is never actually
  reached for Skills today — but the code shape for a fallback-to-Chat
  regression genuinely exists (an unmapped `pageType` would hit it), making
  this a real, well-targeted guard.
- **CONFIRMED LIVE GAP, now fixed**: `SkillsListPage.page_header`
  (`testid="skills-page-header"`) was a pre-existing page-object field
  pointing at a testid that did not exist anywhere in EliteaUI src (neither
  `main` nor `automation/testids`) — `Skills.jsx`'s `<StickyTabs>` call never
  passed a `titleTestId` prop, unlike `Applications.jsx` (Agents page),
  which passes `titleTestId="agents-page-header"` to the same shared
  component (`StickyTabs.jsx` already renders `data-testid={titleTestId}`
  unconditionally). Fixed via `add-data-testid`: one-line
  `titleTestId="skills-page-header"` addition to `Skills.jsx`'s
  `<StickyTabs>` call, pushed to `automation/testids` (commit `b29c9b03`).
  This was dead tech debt in the page object (the field had zero other
  usages before this run) — not a new element, just newly exercised.
- Page object additions (additive-only, no existing method bodies touched):
  `SkillDetailPage.back_button` + `click_back_button()` (mirrors
  `AgentDetailPage.click_back_button()` exactly);
  `SkillsListPage.verify_dashboard_header_visible()` +
  `get_skill_card_names()` (mirror `AgentsListPage`'s equivalents).
  Test: `automation/tests/ui/skills/test_skill_back_navigation.py`.
  Full details: `test-specs/skills/l2_skill-editor-back-button-returns-to-skills-list_ELITEA-2429.md`.

## Edit existing skill — Name/Description/Instructions persistence (ELITEA-2431) — `EditSkill.jsx` (`SkillDetailPage`, extends `SkillFormPage`)

- **Confirmed live, no testid gaps.** The detail/edit page reuses every
  field handle already wired on `SkillFormPage` — `skill-name-input-field`,
  `skill-description-input-field`, `skill-instructions-editor-content`,
  `skill-save-button`.
- **The edit-flow Save button is the SAME `skill-save-button` testid as the
  create-flow Save, but a DIFFERENT hook and outcome — do not reuse
  `save_and_wait_for_navigation()` for an edit.** Editing an existing skill
  drives `useSaveSkill.hooks.js`'s `onSave()`: `PUT
  /api/v2/elitea_core/skill/prompt_lib/{project}/{skillId}` (no
  `versionId` segment — updates name/description AND the currently
  selected version's instructions in one call) → `200 OK`, then
  `resetForm()` + `toastSuccess('Skill saved')` — **no navigation**. The
  create-flow's `save_and_wait_for_navigation()` completion check
  (`"/skills/all/" in url and "/create" not in url`) is already true
  *before* the click on a detail page, so calling it for an edit-save
  would return immediately without ever waiting for the PUT — a silent
  false pass, not a real wait.
- New method `SkillDetailPage.save_edits()` added for this (additive-only,
  no existing method body touched): waits on the PUT response
  (URL-ends-with-skillId + method PUT) and the reused `toast-message`
  testid (`SkillDetailPage.version_toast_message`, already wired for the
  Save-As-Version flow) showing exact text `"Skill saved"`.
- Confirmed live: editing Name/Description/Instructions and clicking Save
  persists all three; navigating away (Skills list) and re-opening the
  skill (list card click by its NEW name — `SkillsListPage.
  click_skill_card()`, pre-existing from ELITEA-2435) shows the updated
  values, not the originals.
  Full details: `test-specs/skills/l3_skill-edit-name-description-instructions_ELITEA-2431.md`.

## Instructions Edit/Preview toggle (ELITEA-2432) — `CreateSkillForm.jsx` (`skill-instructions-*`)

- Shared by both `/skills/create` and `/skills/all/{id}` (edit) — same
  `CreateSkillForm.jsx` renders the Instructions accordion's
  summary-action toggle (`TabGroupButton` fed a 2-entry `modeButtons`
  array, `value: 'edit' | 'preview'`, local `useState('edit')` — 100%
  client-side, zero network calls on toggle).
- **CONFIRMED LIVE GAP, now fixed**: neither toggle button nor the
  rendered-preview wrapper `<Box>` had a `data-testid`. `TabButtonItem.jsx`
  (the shared component under `modeButtons`) already spreads
  `{...item.buttonProps}` onto the underlying MUI `ToggleButton`, so the
  fix is caller-side only — `CreateSkillForm.jsx`'s `modeButtons` array
  entries each gained `buttonProps: { 'data-testid': '...' }`; no change to
  the shared `TabButtonItem.jsx`/`TabGroupButton.jsx` components. Fixed via
  `add-data-testid`, pushed to `automation/testids` (commit `b6e1c7c9`):
  `markdown-edit-mode-toggle`, `markdown-preview-mode-toggle`,
  and `skill-instructions-preview-content` (the preview wrapper `<Box>`,
  wraps either `<Markdown>{instructions}</Markdown>` or the "No
  instructions yet." empty state).
- Preview renders via the app's shared `Markdown` component (`marked`-based
  lexer, same renderer as chat messages) — confirmed live:
  `**Bold text**` → `<strong>Bold text</strong>`, `- Item one` / `- Item two`
  → a real `<ul><li>` list, both with the raw Markdown syntax characters
  (`**`, `- `) stripped from the rendered/accessible text. This is what
  makes a content-based `text_content()` assertion on the one preview-content
  testid sufficient — no need to address the rendered `<strong>`/`<li>`
  nodes individually (and thus no need for the `#579` scoped-raw-handle
  exception here).
- Switching Edit → Preview → Edit does not mutate the stored/typed Markdown
  source — confirmed live: the CodeMirror content after the round trip is
  byte-identical to what was typed before switching to Preview.
- **Two confirmed-live automation-technique gotchas for MULTI-LINE
  instructions content (single-line instructions, every other caller's
  usage, are unaffected):**
  1. This editor's markdown language mode
     (`@codemirror/lang-markdown`) auto-continues an unordered list on
     Enter — typing `"- Item one\n- Item two"` via
     `page.keyboard.type()` (discrete Enter keydown per `\n`) renders as
     `"- Item one\n- - Item two"` (a real editor UX feature, not a
     product bug). Fix: `page.keyboard.insert_text()` instead of
     `.type()` for the insertion step — one atomic op, no discrete Enter
     keydown, continuation keymap never fires. New method:
     `SkillFormPage.fill_instructions_markdown()`.
  2. `get_instructions()`'s `text_content()` concatenates CodeMirror's
     per-line `<div class="cm-line">` elements with no separator —
     silently flattens multi-line content into one unbroken string. Fix:
     `inner_text()` instead (layout-aware, inserts a newline between
     block-level elements). New method:
     `SkillFormPage.get_instructions_multiline()`.
  3. A blank line (`"\n\n"`) between two content lines produces one EXTRA
     `"\n"` via `inner_text()` (an empty `cm-line`'s inner `<br>` seems to
     contribute its own break beyond the block-separator one) — sidestep
     rather than fight it: use single `"\n"` line breaks in multi-line
     test data. `marked` (the Preview renderer) still parses a list
     correctly without a blank-line paragraph separator.
- Page object: new `SkillFormPage.instructions_edit_mode_button` /
  `instructions_preview_mode_button` / `instructions_preview_content`
  `LocatorDescriptor` fields (Instructions accordion is shared, so these
  live on the base form page like the other Instructions handles) +
  `click_edit_mode()` / `click_preview_mode()` / `get_preview_content()`
  / `fill_instructions_markdown()` / `get_instructions_multiline()`
  methods. `fill_instructions()` / `get_instructions()` / `save_edits()`
  themselves are unchanged (additive-only) — still correct for every
  other caller's single-line instructions.
  Full details: `test-specs/skills/l3_skill-instructions-markdown-edit-preview-toggle_ELITEA-2432.md`.

## Create form — Save-button mandatory-field gating (ELITEA-2430) — `CreateSkillForm.jsx`

- **Confirmed live, no testid gaps.** Every element the case needs
  (`skill-name-input-field`, `skill-description-input-field`,
  `skill-instructions-editor-content`, `skill-save-button`) is already
  wired on `SkillFormPage` — no `add-data-testid` round-trip needed.
- Save-state gating (`Name` and `Description` both required, `Instructions`
  required but held constant/filled throughout the case) is 100%
  client-side, synchronous Formik/yup validation
  (`skillValidationSchema.validation.js`) — confirmed live, zero network
  calls fire on field edit; the Save button's `disabled` attribute flips
  immediately.
- Per-field MUI helper text ("Name is required" / "Description is
  required") renders live but carries **no `data-testid`**
  (`CreateSkillForm.jsx`'s `helperText={formik.touched?.x && formik.errors.x}`
  — a plain MUI helper-text string, not a dedicated node like the
  Build-with-AI review form's `review-name-helper-text`). Out of scope for
  ELITEA-2430 — the case only asserts the Save button's enabled/disabled
  state, never the helper text's content, so no testid was requested.
- **Page-object gap (implementer work, not a testid gap):**
  `SkillFormPage` has `set_description()` (click + `select_text()` +
  Backspace + type — reliably clears a *populated* field) but no
  symmetric `set_name()`. `fill_form()`'s internal `_fill_text_input()`
  (Ctrl+A + type) does NOT reliably clear a populated field to empty (an
  empty `type("")` after Ctrl+A leaves the field's prior value in place).
  ELITEA-2430 needs to clear a *populated* Name field (case step 6) — add
  `SkillFormPage.set_name(name: str)` mirroring `set_description()`
  exactly.

## Tags — add/remove on an existing Skill (ELITEA-2433) + multiple tags on create+edit (ELITEA-2434)

- **Tags field validation — hyphens are REJECTED, confirmed live.**
  `TagEditor.jsx` → `AutoCompleteDropDown.jsx` validates every freeSolo tag
  value against `NormalTagNameInputRegExp = /^[\w,\s]+$/g` (input-level
  error state) and, decisively, `onChangeMulti` filters the committed value
  against `NormalSingleTagNameInputRegExp = /^[ \t]*[\w]*[ \t]*$/g`
  (`EliteaUI/src/common/constants.js:92-93`) before adding it to the tag
  list — both allow only word chars (letters/digits/underscore), comma,
  whitespace. Typing `regression-v1` + Enter clears the input but adds
  **no chip** (silently filtered, zero network calls). `regression_v1`
  (underscore) commits normally. This is case-text drift for ELITEA-2433's
  literal test data (case says `"regression-v1"`) — filed as a
  CLARIFICATION, not a bug: `EliteaAI/elitea-testing-public#1445`. Use
  `regression_v1` in automation. Sibling pattern to issue #20 (Skill
  *Name* field — opposite direction: Name REQUIRES hyphens/kebab-case,
  Tags FORBIDS them).
- **CONFIRMED LIVE GAP — tag-chip delete icon has no testid.**
  `AutoCompleteDropDown.jsx`'s `renderValue()` supports a `chipDeleteTestId`
  prop (function or string, same pattern as `chipTestId`/`getOptionTestId`)
  on the MUI `Chip`'s `deleteIcon` (`RemoveIcon`), but
  `CreateSkillForm.jsx`'s `<TagEditor>` call site (`skill-tags-input`
  section, ~line 249) never passes it — only `chipTestId="skill-tag-chip"`
  and `getOptionTestId` are wired. The rendered delete `<img>`/SVG inside
  each committed-tag chip is therefore unaddressable by testid today.
  Fix (`add-data-testid`, one-line, mirrors the existing
  `getOptionTestId={option => 'skill-tag-option-${option?.name}'}` shape):
  add `chipDeleteTestId={option => 'skill-tag-chip-delete-${option?.name}'}`
  to the same `<TagEditor>` call site. Dynamic testid, name-keyed (same
  convention as `SKILL_TAG_OPTION`). **Confirmed live: only the delete
  icon itself removes the tag — clicking elsewhere on the chip (its label
  text / the chip body) does NOT** (verified directly: a click centered on
  the chip button, away from the icon's bounding box, left the tag intact
  and Save stayed disabled; a click on the icon's own `<img>`/SVG node
  removed it and dirtied the form). MUI's `onDelete` only wires to the
  `deleteIcon` sub-element, not the whole `Chip`. **Workaround confirmed
  live in the meantime (until the fix lands):** scope to the specific
  chip via `page.get_by_test_id("skill-tag-chip").filter(has_text=tag_name)`
  then click that chip's only child element (the icon `<img>`/SVG,
  addressed positionally — no other child exists inside a `skill-tag-chip`
  node) — not a `#579` scoped-raw-handle exception (this is 100%
  app-owned JSX, addressable via `add-data-testid`), just the interim
  shape.
- **Edit-flow tag add/remove round-trips through `SkillDetailPage.save_edits()`**
  (existing method, PUT `.../skill/prompt_lib/{project}/{skillId}` → 200,
  "Skill saved" toast, no navigation) — same mechanism as any other field
  edit. No new endpoint.
- **Create-flow: Tags field is available and committable BEFORE the first
  Save** (confirmed live — `/skills/create`'s `CreateSkillForm.jsx` renders
  the same `TagEditor` pre-save; tags added pre-save ride the `POST
  .../skills/prompt_lib/{project}` payload's top-level `tags` field intact).
  Adding MORE tags after the skill exists (edit mode) uses the same PUT as
  above — confirmed live, all 4 tags (2 pre-save + 2 post-save) persist
  through a full page navigate-away-and-back reload, not just client state.
- **Skill card + list-level tag rendering**: `SkillsListPage.get_card_tags()`
  / `CARD_TAG_CHIP` (`entity-card-tag-chip`) already covers "tag appears on
  the card" / "tag no longer appears on the card" assertions — no new
  page-object work needed there, reused as-is from ELITEA-3752.
- Test files: `automation/tests/ui/skills/test_skill_tag_add_remove.py`
  (ELITEA-2433), `automation/tests/ui/skills/test_skill_tag_multiple.py`
  (ELITEA-2434) — pending implementation.
  Full details: `test-specs/skills/l3_add-save-remove-skill-tag_ELITEA-2433.md`,
  `test-specs/skills/l3_multiple-tags-persist-on-creation-and-edit_ELITEA-2434.md`.
  Full details: `test-specs/skills/l3_skill-creation-mandatory-fields-validation_ELITEA-2430.md`.

## Copy Link / Share (ELITEA-2439) — `SkillControls.jsx` (`share-version-menuitem` / `share-skill-menuitem`)

- **Confirmed live, no testid gaps.** `SkillControls.jsx` wires the exact same
  `useCopyLinkMenu()` hook the Agent flow uses (ELITEA-1898) — two "Share" menu
  items inside the `skill-controls-menu-button` overflow menu:
  `share-version-menuitem` (VERSION group, `useProjectEntityLink({ versionId:
  currentVersionId })` → URL gains `/{versionId}`) and `share-skill-menuitem`
  (SKILL group, no `versionId` override → generic skill URL, no version
  segment). Confirmed live via a11y snapshot of the open menu on skill 951
  (`content-reviewer`) — both items present and clickable.
- Confirmation toast: same `toast-message`/`toast-alert[data-severity="info"]`
  mechanism, exact text `"The link has been copied to the clipboard."`
  (source-confirmed, `useCopyLinkMenu`'s `handleCopy()` → `toastInfo(...)`) —
  identical string to the Agent flow's ELITEA-1898/#1288 toast.
- Direct navigation to a skill+version URL (confirmed live:
  `/skills/all/951/979?viewMode=owner`) opens the correct skill (tab title +
  selected tab both show the skill name, Information panel shows matching
  Skill ID/Version ID) — no "not found"/404 state.
- **`SkillDetailPage` has no page-object fields for either Share menuitem
  yet** — implementer work (additive `LocatorDescriptor`s), no `add-data-testid`
  round trip needed.
- **Gotcha:** the base version's Information-panel "Version ID" can differ
  from the Skill ID even though the URL shows only one digit segment while on
  `base` (confirmed live: skill 951 shows Version ID 979 in the Information
  panel while its URL is just `/skills/all/951`) —
  `SkillDetailPage.get_version_id()`'s URL-only parsing returns the skill id
  for `base`, not the true version id. Not a bug for THIS case (it only
  matters for a **named**, non-base version, where the URL always carries the
  real version id as its second digit segment), but a trap for any future case
  that wants "the base version's real version id" — read it from the
  Information panel's `Copy version ID` button text instead of the URL in
  that specific scenario.
  Clarification filed: [EliteaAI/elitea-testing-public#1451](https://github.com/EliteaAI/elitea-testing-public/issues/1451)
  (case text says a standalone "Copy Link" button — live product has two
  separate "Share" menu items instead; sibling of #1288/ELITEA-1898 and
  #1337/ELITEA-2049, same pattern, different entity).
  Full details: `test-specs/skills/l2_copy-link-copies-valid-url-to-correct-skill-version_ELITEA-2439.md`.

## Test panel — model selector + Model Settings dialog (ELITEA-2436)

The Skill test panel (`SkillTestPanel.jsx`) embeds the SAME
`NewChatInput`/`llm-model-selector` shared widget the Agent detail page
uses (ELITEA-1880) — **confirmed live: every testid ELITEA-1880 added to
that shared widget resolves correctly on `/skills/all/{id}` with zero new
`add-data-testid` work**, even though `SkillDetailPage` has no
model-selector/model-settings methods yet (new page-object surface, not an
extension of `AgentDetailPage`'s):

- `model-selector-button` / `model-selector-name` — model picker trigger +
  current-name display. Dropdown options: `model-selector-option-{name}`
  (dynamic, API `name` suffix — same 12-model catalog as agents/pipelines).
- `model-settings-button` (aria-label `"model settings menu"`, gear icon)
  → opens `model-settings-dialog` (MUI dialog, title "Model settings").
- Dialog contents are MODEL-TYPE CONDITIONAL
  (`model?.supports_reasoning ? <ReasoningSlider/> : <CreativitySlider/>`,
  `LLMSettings.jsx:119`):
  - Reasoning-capable model (e.g. `gpt-5.2`, `Anthropic Claude 4.5 Sonnet`)
    → `model-settings-reasoning-slider`, 3 discrete positions
    `model-settings-reasoning-level-{1,2,3}`, rendered labels lowercase
    `low`/`medium`/`high`.
  - Non-reasoning model (e.g. `gpt-5-mini`) → Creativity slider instead,
    **NO testid** on this branch (`CreativitySlider.jsx` never got the
    `testId` prop-threading `ReasoningSlider.jsx` did) — `add-data-testid`
    gap: `model-settings-creativity-slider`, same
    `DiscreteSlider.jsx`-threading pattern. Underlying range input in the
    meantime: `[aria-label="Creativity level"]`.
  - `model-settings-max-tokens-section` — always rendered regardless of
    model type (Default/Custom toggle).
  - `model-settings-capabilities-section` — chips per model capability
    (`Reasoning`, `Image analysis`; a model can show both).
  - `model-settings-cancel-button` / `model-settings-apply-button` — **NEW
    FINDING (2026-08-11, ELITEA-2436 run): Apply now HAS a testid.** At
    ELITEA-1880 analysis time it did not (`agent_detail_page.py`'s
    `model_settings_*` comment block explicitly says "Apply button
    intentionally has NO testid here... do not add unless a future case
    needs it") — someone added it since. `AgentDetailPage` has no
    `LocatorDescriptor` field for it yet; back-fill when convenient.
- **Discrete-slider interaction — MUI quirk, confirmed live:** clicking the
  visual `<span class="MuiSlider-thumb">` directly times out (intercepts
  pointer events over the underlying `<input type="range">`). Working
  pattern: `page.locator('[aria-label="<Slider> level"]').focus()` then
  `page.keyboard.press("ArrowRight"/"ArrowLeft")` — mirrors
  `user_profile_settings_page.py`'s `set_speed()`
  (`automation/pages/user_profile_settings_page.py:690-714`). A value
  change enables the dialog's Apply button.
- **Model selection + Settings-dialog edits are pure client-side state on
  the Skill test panel — ZERO network calls** (confirmed via
  `browser_network_requests` across a full run: no `PUT`/`PATCH` to the
  skill entity). Different from the Agent detail page instance, where a
  real Save PUTs the change to the entity — the Skill test panel has no
  persistent "Save" for these settings at all, so **any existing skill is
  safe to reuse for this kind of case** without disposable-fixture/cleanup
  concerns.
  Full details: `test-specs/skills/l3_llm-model-settings-configurable_ELITEA-2436.md`.
  Clarification filed: [EliteaAI/elitea-testing-public#1447](https://github.com/EliteaAI/elitea-testing-public/issues/1447)
  (step 2's "gpt5-mini ... reasoning slider" case-text drift — gpt-5-mini
  isn't reasoning-capable; sibling of ELITEA-1880's Clarification 1 on the
  Agent detail page).

## SkillTestPanel does NOT create a Chat conversation (ELITEA-2441) — confirmed live

- Running a prompt through the SkillTestPanel produces **zero** requests to
  any `elitea_core/conversations*` endpoint — confirmed via
  `browser_network_requests` across a full create-skill + send-test-message
  + wait-for-response cycle. The only "conversation"-shaped traffic seen is
  the unrelated `support_assistant/conversations/` widget (Support Bot, not
  Chat) plus the skill's own `elitea_core/skills*`/`elitea_core/
  skill_categories*` calls.
- **Two ground truths for "conversation count", confirmed to agree exactly:**
  `ConversationAPI.list_conversations()` (`{"total": int, "rows": [...]}`,
  fixture `conversation_api` in `automation/fixtures/api_fixtures.py:115`)
  and the Chat sidebar's DOM count of `ChatPage.CONVERSATION_ITEM_PREFIX`
  (`'[data-testid^="chat-conversation-item-"]'`) — both read `1` (same
  conversation id `7929`) before and after a full skill-create +
  test-panel-run + skill-delete cycle, in a project (`Private`/399) with a
  dozen leftover `ELITEA2459RenameTest`/`ABC` **folders** cluttering the
  sidebar.
- **Gotcha — don't count sidebar `<button>`/`<heading>` elements broadly.**
  Those leftover folders render as `heading > button` pairs in the a11y
  snapshot and look, at a glance, like a much larger conversation list (~2
  dozen buttons). They are folders, not conversations — `ChatPage`'s own
  `get_conversation_list_items()` (a pre-testid-policy `:has(h6) > button`
  CSS selector, tracked tech debt) would very likely miscount here too.
  Always scope conversation-count assertions to the testid-based
  `CONVERSATION_ITEM_PREFIX`/`CONVERSATION_ITEM` constants, never a raw
  structural selector or a bare visual count.
  Full details: `test-specs/skills/l3_test-panel-does-not-create-new-chat-conversation_ELITEA-2441.md`.

## Test panel response action buttons — Read aloud / Copy to clipboard (ELITEA-2442) — `ApplicationAnswer.jsx` (shared with Chat)

- **Confirmed live, no testid gaps** — both buttons already carry testids on
  the SAME shared `ApplicationAnswer.jsx` component the Chat `ChatBox.jsx`
  uses (per the ELITEA-2436 precedent above: SkillTestPanel embeds the same
  message-rendering tree). `chat-read-out-button` (aria-label `"Read out"`)
  and `chat-copy-button` — both resolve to exactly one element scoped to the
  last (AI) response.
- **Gap is page-object wiring, not testids**: `ChatPage` already exposes
  these as `read_out_button` (`chat_page.py:526`) and `copy_action_button`
  (`chat_page.py:481`), but `SkillDetailPage` (extends `SkillFormPage`, no
  shared base with `ChatPage`) has neither field yet — implementer adds
  both, mirroring `ChatPage`'s exactly.
- **Enabled-state gating, source-confirmed**: Read out disables on
  `VOICE_FEATURES_TEMPORARILY_DISABLED || isProcessing || !realAnswer ||
  !!speakingMessageId`; Copy disables on `isProcessing || !realAnswer`. Both
  clear the instant a response finishes streaming — confirmed live via
  `.disabled === false` on both testids once `wait_for_test_response()`
  completes.
- **Voice features are ON by default on localhost**: `VOICE_FEATURES_ENABLED`
  defaults `true`, `VOICE_FEATURES_TEMPORARILY_DISABLED` defaults `false`
  (`common/constants.js`, both env vars unset in `EliteaUI/.env`) —
  confirmed live via the test-panel input bar's "enter speaking mode" /
  "start voice input" controls rendering, and the Read-out button rendering
  at all (it's conditionally rendered on `VOICE_FEATURES_ENABLED`, not just
  disabled).
- **Click-through, not just `disabled` state, confirmed live**: clicking
  `chat-copy-button` produces the toast `"The message has been copied to
  the clipboard."`; clicking `chat-read-out-button` opens
  `chat-voice-mini-player` (pre-existing `ChatPage.voice_mini_player`
  `OptionalLocatorDescriptor`) with a live `chat-voice-play-stop-button`.
  Both actions are 100% client-side — zero network requests fired by either
  click (confirmed via `browser_network_requests`).
- **Don't match "Copy to clipboard" by text/role** — the user's own message
  row ALSO renders a same-labelled "Copy to clipboard" button
  (`UserMessage.jsx`, inline `title` prop) but with NO `chat-copy-button`
  testid — a text-based selector would be ambiguous; the testid scopes
  correctly to just the AI response.
  Full details: `test-specs/skills/l3_test-panel-response-actions-enabled_ELITEA-2442.md`.

## Fork wizard — skill entity (ELITEA-2602/ELITEA-2603)

- **Skill Fork reuses the SAME shared `ImportWizardModal`/`IWModal*` tree
  Agent Fork (ELITEA-1893) and Pipeline Fork (ELITEA-2051) already use** —
  literal `agent-` prefix on nearly every handle is naming tech debt, not
  entity scoping. Confirmed live, zero new testids needed for the wizard
  body itself: `agent-import-preview-dialog` / `agent-import-complete-dialog`,
  `agent-import-wizard-project-select-combobox`, `select-option-{projectId}`
  (dynamic), `agent-import-preview-name`, `agent-import-preview-card-toggle`,
  `agent-fork-confirm-button`, `agent-import-complete-got-it-button`.
- **Only the Fork MENUITEM is entity-scoped, and it's NOT the shared
  `ForkEntityButton.jsx`/`useForkEntityMenu()` hook Agent/Pipeline/Toolkit
  use.** `SkillControls.jsx` implements Fork as its own menu item
  (`key: 'fork'`, wired via a dedicated `useForkSkill()` hook that still
  dispatches into the same shared `importWizard` Redux slice) — confirmed
  via source read. Result: the skill Fork menuitem's testid is the GENERIC
  `fork-menuitem` (not `agent-actions-fork-menuitem`/
  `pipeline-actions-fork-menuitem` — those come from the shared hook's
  `FORK_MENU_ITEM_KEY_BY_ENTITY` map, which Skill never uses). Still unique
  and functionally sufficient within the skill controls menu (only one Fork
  item), just don't assume naming parity with Agent/Pipeline when writing
  new tests.
- **The Fork wizard's "Main entity" card NEVER shows Tags** — confirmed
  live via DOM text-content check with two tags present on the source. Only
  Name, "Type: {entity}", Description, Instructions render. Same omission
  applies to Agent/Pipeline Fork (their AFS/memory files never document
  tags in the preview either) — consistent shared-component behavior, not
  a skill-specific gap. Filed as clarification (case-text overstatement,
  ELITEA-2602 step 7 promised "tags, etc."):
  https://github.com/EliteaAI/elitea-testing-public/issues/1455.
- **Version-scoped Fork**: forking a NON-base version correctly captures
  THAT version's instructions/tags (confirmed via `skill_export_fork` GET
  firing with the active version's id, and the resulting fork's
  `meta.parent_version_id` pointing at the SOURCE's non-base version id,
  not its base version id). The forked copy's own version is always named
  `"base"` in the target project regardless of which source version was
  forked — confirmed live (`versions` array has exactly one entry,
  `name: "base"`).
- **Icon is preserved by reference, not re-uploaded per fork** — the
  forked skill's `meta.icon_meta.url` is byte-identical to the source's
  (same file path under the SOURCE project's `skill_icon/{sourceProjectId}/`
  folder), confirmed live across a cross-project fork (399→400). Not a
  defect — the icon renders correctly in the target project regardless of
  which project's storage path it physically lives under.
- **Skill icon upload — the two gaps below were FIXED during ELITEA-2602's
  implementation** (`skill-form-icon-button`/`skill-form-icon-img` and
  `agent-icon-picker-upload-button` all confirmed LIVE and in active use by
  `SkillFormPage` as of ELITEA-2604's analysis run, 2026-08-12 — do not
  re-add or re-request them):
  1. ~~`EntityIcon` in `CreateSkillForm.jsx` passes no `data-testid`~~ — FIXED,
     `skill-form-icon-button`/`skill-form-icon-img` live on both
     `/skills/create` and `/skills/all/{id}` (same shared component, both
     modes confirmed).
  2. ~~`SelectIconDialog.jsx`'s Upload `IconButton` has no testid~~ — FIXED,
     `agent-icon-picker-upload-button` live (entity-agnostic, shared dialog).
  3. Same TWO-CLICK quirk as the Agent icon avatar (first click only mounts
     the hover-triggered edit-pencil overlay; second click actually opens
     the dialog) — confirmed live, same as
     `.agents/memory/qa-engineer/agent_form_dual_component_and_icon_picker_quirks.md`,
     automation-only artifact, not a product defect. Still applies as of
     2026-08-12.
  4. **NEW GAP found during ELITEA-2604 (icon upload/validation case,
     2026-08-12), NOT yet fixed**: the per-uploaded-icon delete `IconButton`
     inside `UserIconItem.jsx`
     (`../EliteaUI/src/[fsd]/features/settings/ui/project-general/general/
     select-project-icon/UserIconItem.jsx`) has NO `data-testid` at all —
     only a non-unique `className="deleteButton"`. It's hover-revealed
     (`visibility:hidden` → `visible` on `:hover`, the button IS in the DOM
     the whole time). Needed for automating "delete an uploaded icon"
     (reverts to default if it was the selected one, confirmed live —
     `DELETE .../upload_skill_icon/prompt_lib/{project}/{icon_name}` → 200).
     Recommended fix: forward a `deleteButtonTestId` prop from
     `SelectIconDialog.jsx`'s existing per-item
     `data-testid={`agent-icon-picker-uploaded-${index}`}` call site →
     `agent-icon-picker-uploaded-{index}-delete-button`. Full detail:
     `test-specs/skills/l2_skill-custom-icon-upload-and-validation_ELITEA-2604.md`
     Part D step 17.
  5. **The "Default" tile (`agent-icon-picker-default-icon`) is a SECOND,
     already-testid'd revert-to-default mechanism** distinct from deleting
     an uploaded icon — in edit mode it fires
     `PUT .../upload_skill_icon/prompt_lib/{project}/{versionId}` with
     `{name: "", url: ""}`, toast "The icon has been reset to default icon"
     (vs the delete path's "The icon has been successfully deleted."). Both
     confirmed live to revert `skill-form-icon-img` to ABSENT (no `<img>`
     element — the live product's default state, NOT a literal
     `skill-icon.svg` file reference despite what some case text says), and
     both confirmed to persist across a full page reload.
  6. **Create mode vs edit mode upload persistence differs** (case-relevant
     for any icon-upload test, not just ELITEA-2604): create mode (no
     `entityId` yet) fires ONE `POST .../upload_skill_icon/prompt_lib/
     {project}` → 200 and applies the icon to local form state only (persists
     when the skill itself is saved). Edit mode (entityId present) fires the
     SAME `POST` (still 200) **followed by** a second `PUT
     .../upload_skill_icon/prompt_lib/{project}/{versionId}` → 200 that
     applies+persists the icon to that skill version immediately,
     independent of the main Save button (which stays disabled after an
     icon-only edit-mode change — same mechanism as `AgentDetailPage`/
     ELITEA-1899). A test asserting the upload-success toast text must
     account for this: create mode shows exactly one toast ("The image has
     been uploaded"); edit mode shows that toast followed by a second one
     ("The icon has been changed") from the replace call.
  7. **The oversized-file (>500KB) rejection is 100% server-side** — no
     client pre-flight size check exists in `useUploadSkillIconMutation`.
     Confirmed live: `POST` with a ~1.25MB valid PNG → **400 Bad Request**,
     body `{"error": "File size exceeds 512 KB"}` (note: the picker
     dialog's own tooltip says "less than 500KB" — same limit, inconsistent
     unit-label string, cosmetic only). The dialog stays open and the
     previous icon is retained (unchanged `skill-form-icon-img` src) on
     rejection.
- **Cross-project direct-URL navigation 404s** — `GET
  .../skill/prompt_lib/{currentlySelectedProjectId}/{skillId}` uses the
  SIDEBAR's currently-selected project, not any project encoded in the
  visited URL path (`/skills/all/{id}` carries no project segment). A test
  navigating between a fork's source and target projects MUST switch the
  sidebar project selector (`project-selector-trigger-combobox` →
  `select-option-{projectId}`) BEFORE navigating to a detail page in the
  other project — confirmed live (a naive direct nav 404s and shows a
  blank/error state).
- **Tags field silently rejects hyphens** (see
  `skill_tags_field_hyphen_rejected_and_chip_delete_icon_only.md` for the
  full regex detail) — reconfirmed for THIS case's literal test data
  (`test-tag`, `fork-demo`, `v2-tag` all rejected; `enhanced` accepted, no
  hyphen). The Create-Version dialog's Name field does NOT share this
  restriction — `v2-enhanced` (with hyphen) is accepted there, confirmed
  live. Don't assume all text fields on the skill surface share one
  validation ruleset.
- **Custom skill icon renders consistently across all 5 UI surfaces that show a
  skill** (ELITEA-2605, 2026-08-12, confirmed live end-to-end with one
  freshly-uploaded icon): Skills list card, Skill detail/edit page, Agent
  "+ Skill" SkillMenu attach-dropdown, Agent SKILLS-section `SkillCard`, and the
  chat/instructions `~mention` autocomplete. All five render the byte-identical
  uploaded-icon `src` — no product defect, but only 2 of the 5 have a usable
  testid chain today:
  - **List card**: `entity-card-icon-img` (inner `<img>`) EXISTS (ELITEA-2428)
    but has no `SkillsListPage` field yet — page-object plumbing only, no
    `add-data-testid` needed.
  - **Detail page**: `skill-form-icon-img` fully wired already (ELITEA-2602/2604).
  - **SkillMenu dropdown item, Agent SkillCard, mention-autocomplete item — ALL
    THREE have zero `data-testid` on the icon `<img>` itself**, confirmed via
    source read: `SkillMenu.jsx`, `SkillCard.jsx`
    (`src/[fsd]/features/skill/ui/SkillCard.jsx`), and `MentionSkillList.jsx`
    each independently implement the SAME `icon_meta?.url ? <EliteAImage/> :
    <SkillIcon/>` ternary with no testid prop on either branch — three separate
    JSX call sites of one shared pattern, each needs its OWN fix (not one shared
    testid). Recommended names: `skill-menu-item-icon-img`, `skill-card-icon-img`,
    `skill-mention-item-icon-img` (custom-icon branch only — leave `SkillIcon`
    untagged, per the same-element-conditional-pair "only the used branch is
    named" convention). Full detail:
    `test-specs/skills/l2_skill-custom-icon-visibility-across-ui_ELITEA-2605.md`.
  - Note: `EliteAImage` (`src/components/EliteAImage.jsx`) DOES accept a
    `data-testid` prop already — it's the three call sites above that never pass
    one, not a limitation of the shared image component itself.

## Custom icon persists across "Save As Version" (ELITEA-2606) — confirmed live

- **The "create version" endpoint copies `meta.icon_meta` forward into the
  new version at creation time — server-side, not a client-state
  carryover.** Confirmed via the `POST /api/v2/elitea_core/skill/
  prompt_lib/{project}/{skillId}` response body itself (fired by
  `SkillDetailPage.save_as_version()`): the new version's `meta.icon_meta`
  is present in that SAME response, `url` byte-identical to the base
  version's icon, before any subsequent GET/reload. Verified further by a
  full hard reload of the new version's URL (`/skills/all/{skillId}/
  {newVersionId}`) — `skill-form-icon-img`'s `src` unchanged, ruling out
  "looked persisted only because the client never re-fetched" as a false
  positive.
- **The base version's icon is unaffected** by creating a new version —
  switching back to `base` after creating `v2` shows the identical icon
  `src`, confirmed live (not merely assumed from "nothing touched it").
- **Same `meta.icon_meta` shape and "preserved by reference" guarantee as
  Fork** (ELITEA-2602/ELITEA-2603, above) — but a DIFFERENT endpoint. Fork's
  copy happens via `skill_export_fork`; Save-As-Version's copy happens via
  the plain `POST skill/prompt_lib/{project}/{skillId}` "create version"
  call. Corroborating precedent, not the same code path — don't assume a
  fix/regression in one automatically implies the same for the other.
  Full detail:
  `test-specs/skills/l3_skill-custom-icon-persistence-on-save-as-version_ELITEA-2606.md`.
- **No testid gaps** — every element this flow touches (`skill-form-icon-
  img`, `skill-save-as-version-button`, `skill-create-version-dialog`/
  `-name-input-field`/`-save-button`, `skill-version-select`(-combobox),
  `version-option-{name}`, `toast-message`) is pre-existing, reused from
  ELITEA-3750/ELITEA-2437/ELITEA-2604 rework.
- **`SkillAPI.get_skill(skill_id)` cannot target a specific version's icon**
  — it always hits the bare `/skill/prompt_lib/{project}/{skillId}`
  endpoint (no `versionId` segment). An API-level per-version assertion
  needs a small additive extension (optional `version_id` param appending
  `/{version_id}` to the URL) — not yet added as of this run; the DOM-level
  `skill-form-icon-img` src read is sufficient and was this run's primary
  evidence.

## Skill Run History (`/skills/all/{id}/history`) + Restore chat — ELITEA-4631 (DEV, 2026-11-11)

Source: `SkillRunHistoryView.jsx` + shared `entities/run-history` (same list component as
Agent/Pipeline history). Probed live on `https://dev.elitea.ai/app` (headless Python Playwright;
Playwright MCP chrome binary was missing in this sandbox).

- Reach: detail page `skill-controls-menu-button` -> menu item `skill-run-history-menu-item`
  ("Run History"), OR the test-panel header button `skill-run-history-button`; URL becomes
  `/skills/all/{id}/history`. Direct goto works.
- Columns (header testid `run-history-header`, text `Date | Version | Duration`) - NO Status
  column/icons, NO User column; case text is stale. Row `run-history-list-item`
  (`data-selected="true"` on the selected row; first row auto-selected). Row text e.g.
  `11-11-2026, 01:02 PM | base | 3.01 s` (absolute date, not relative).
- Row actions: `run-history-menu-menu-button` (3-dot, hover-revealed, id `run-history-menu-action`);
  menu items are `role=menuitem` WITHOUT testids: Share link, Delete, Restore chat, Analytics.
  Reach by role+name. (Unit tests reference `menu-item-Restore chat` testid, NOT rendered on DEV.)
- Right panel renders `chat-message-list` / `chat-message-item` with the selected run's messages.
- Restore chat for a test-panel run -> `/skills/all/{id}?run={conversationId}`, test panel reopens
  with the full prior transcript; a new send appends to the SAME conversation (history stays 1 row).
- Runs are created by sending in the SkillTestPanel (`skill-test-button`, `chat-message-input`,
  `chat-send-button`, `skill-test-last-response`); one panel session = one conversation = one history row.
  `chat-clear-button` starts a fresh conversation (second row).
- History list API: `GET /api/v2/elitea_core/conversations/prompt_lib/{pid}?source=skill&entity_name=skill&entity_meta_id={id}&...`
- Fixture: `SkillAPI.create_skill(...)` (client.py) + `delete_skill`. Existing DEV skills have 0 history.
- Gotcha: DEV corner banner `platform-banner-corner` / `platform-banner-center` (close:
  `platform-banner-close`, "Got it") intercepts clicks on send/menu - dismiss first.

## Skill Run Analytics (`/skills/all/{id}/history/analytics?run=&history_run_id=`) - ELITEA-4632 (DEV, 2026-11-11)

- Reach: Run History row hover -> `run-history-menu-menu-button` -> menuitem "Analytics" (no testid).
- Page testids: `run-analytics-page`, `run-analytics-run-info` ("Run: <date> · Version: base · Model: <name>"), `run-analytics-refresh-button`,
  `run-analytics-export-button`, `run-analytics-costs-info-button`, tabs `run-analytics-tab-{costs,tokens,health}`,
  empty states `run-analytics-costs-empty` / `run-analytics-tokens-empty`, `analytics-costs-tool-spend`, breadcrumbs (`breadcrumb-item` x3 + `breadcrumb-current`).
- Costs/Tokens data lags the run by ~10-40 s: empty state until ingested; refresh button re-fetches. Health fills sooner.
- Cards/tables (TOTAL COST, INPUT/OUTPUT/CACHE costs, Cost by User, Cost by Model, Cost by Paid Tool) have NO testids.
- API: `GET /api/v2/usage/analytics_run_detail/prompt_lib/{pid}?run_id=<uuid>&root_entity_type=skill&root_entity_id={id}&root_entity_project_id={pid}` and `.../analytics_costs/...` (same params) -> `{kpis{total_cost,total_input_tokens,total_output_tokens,total_tokens,total_input_cost,total_output_cost,...}, by_model[], by_skill[], ...}`.
  Haiku 5.5 rates: in $0.10/M, out $0.50/M. UI rounds to 5 dp, `< $0.00001` below.
- Leaving the test panel (e.g. to Run History) while a response streams or just finished shows a "Switch" confirm dialog (role button "Switch").
- `chat-clear-button` in test panel starts a new conversation -> new history row (row 0 = newest).

**Added during ELITEA-4632 implementation:** `RunAnalyticsPage` (`pages/run_analytics_page.py`) declares KPI cards / Cost-by-User / Cost-by-Model cells as scoped xpath rungs (no testids on DEV). Header `run-analytics-run-info` first renders `Version: … · Model: …` (ellipsis) before data loads - use a web-first wait. Run-history row menu button testid repeats once per row plus once in `run-history-list-column`: scope it within the row. `chat-clear-button` starts a new conversation without a Switch dialog when the response is complete.

## Catalog -> Skills tab -> Run button -> chat (`/elitea-catalog?tab=skills`) - ELITEA-4633 (DEV, 2026-11-11)

- `catalog-skill-run-button` (aria-label "run skill", tooltip "Run") x16, one per card; **no `catalog-skill-card-*` testid on DEV** (page object's `SKILL_CARD_PREFIX` matches 0). Search `catalog-search-input` ("Search for skills") filters live -> 1 run button for `code-reviewer`.
- Run click persists conversation at once (`POST conversations` 201 + `select_conversation` 200) -> `/chat/{id}?name=Run+code-reviewer`; sidebar item `chat-conversation-item-{id}` "Run code-reviewer" (**appears only after the first message is sent**, per ELITEA-4633 implementation); no greeting message; participant row `code-reviewer | Catalog | v1.0` with `chat-participant-catalog-tag`. Panel collapsed by default.
- Skill reply ~7s; sender label on DEV reads "Elitea to Message" (not "Skill: code-r..."); pick the reply by its "Thought for" footer, not position. Cleanup: `DELETE .../elitea_core/conversation/prompt_lib/575/{id}` (204); once an extra conversation was created after send - delete by name too.
- `platform-banner-corner` appears ~3-5s after load and intercepts clicks (incl. send button) -> close it, `force=True` on send.
Full: `test-specs/skills/l1_run-catalog-skill-from-catalog-and-message-exchange_ELITEA-4633.md`.

## Run action (own skill) — Skills list row menu → skill detail test panel (ELITEA-4634, 2026-11-11, DEV)

- Run for a **private** skill is in the **table-view** row three-dot menu only (card view has Move/Pin only). Toggle: `agent-table-view-button`. Row overflow button: `button[id="{skillId}-skill-action"]` (aria-label "more", no testid). Menu items: Run / Move to folder / Delete. `skill-run-menu-item` exists on every row's hidden menu (20 DOM matches) — not unique; use role=menuitem name "Run" exact.
- Run -> `/skills/all/{id}?focus=run` (no new chat; opens `skill-test-panel`, input focused). Send persists a `source=skill` conversation; URL becomes `?run={convId}`; reload restores. Not in Chats sidebar nor `list_conversations()`. Delete via `ConversationAPI.delete_conversation(convId)`.
- Catalog Run (ELITEA-4633) is a different flow: opens `/chat/{id}` with participants panel.
- Corner banner (`platform-banner-close`) covers the test-panel send button; a click lands on it and does not send. Close it first.
- First load of `/skills/all` on DEV can exceed 30s before `entity-card` renders.

## Skill editor "Test Skill" button -> test panel execution chips (ELITEA-4635, 2026-11-11, DEV)

- Toolbar: `edit-skill-with-ai-button` + `skill-test-button` ("Test Skill"); panel `skill-test-panel` hidden until click. After click, a 2nd click on the button timed out (covered) - don't assert toggle.
- Panel input placeholder here = "Type your message..." (empty in Run-from-list flow, 4634). Reply ~7s.
- AI message chips (all testids): `chat-answer-thought-accordion` ("Thought for 2 secs"), `chat-answer-tool-chip` ("Skill: <name>"), `chat-answer-model-chip`, `chat-answer-chip-duration`. Instruction "UPPERCASE" + "run" -> reply `RUN`.
- Env gotcha: without `APP_PREFIX=/app` (no `.env.test` in sandbox) pages 404 at `https://dev.elitea.ai/skills/all`. Direct `SkillDetailPage.navigate` before visiting the list can fail on `skill-information-section`; visit list first.
- Full details: `test-specs/skills/l1_test-skill-button-opens-panel-and-executes-skill_ELITEA-4635.md`.

**Added during ELITEA-4635 implementation:** the `chat-send-button` is NOT rendered while the input is empty (a voice-input button occupies the slot); assert it only after typing. `SkillDetailPage` gained `edit_with_ai_button` (`edit-skill-with-ai-button`) and a panel-scoped `TEST_PANEL_ALERT` (role=alert, hint `skill-test-panel-alert`). Spec: `tests/ui/skills/test_skill_editor_test_button_execution.py`.

## Test panel — Copy markdown / Copy text icons (ELITEA-4757, DEV 2026-11-20)
- Replaces the single `chat-copy-button` (ELITEA-2442 note above is stale for copy): DEV renders `chat-copy-markdown-button` + `chat-copy-text-button` under the response (EL-5838), both visible+enabled once `wait_for_test_response` completes; exactly 1 each inside `skill-test-panel`.
- Tooltips `Copy markdown` / `Copy text` (2 `[role=tooltip]` nodes in DOM on hover -> take `.last`); toasts `Markdown copied to clipboard.` / `Text copied to clipboard.`, `toast-alert` data-severity=info; wait toast count 0 before 2nd click.
- Page object gap: SkillDetailPage lacks markdown icon / toast / tooltip descriptors (copy_text_button exists). Mirror AgentDetailPage:199,506,514-520,3091-3121.
- Playwright MCP chrome missing in sandbox; scratch pytest probe via page objects worked (create skill via UI, `skill_api.delete_skill` cleanup).
- Full: `test-specs/skills/l1_skill-test-panel-copy-markdown-and-copy-text-icons-toast_ELITEA-4757.md`.

## Instructions default mode (ELITEA-4745, STAGE2 release/2.0.9 - live 2026-12-07)

- Create form `/skills/create`: toggles `markdown-edit-mode-toggle`/`markdown-preview-mode-toggle` (`aria-pressed`); Edit default; frontmatter prefilled (`name:`/`description:`/`metadata: elitea-model, elitea-reasoning-effort`); counter text `50000 characters left` (no testid found).
- Preview containers: create form `create-skill-instructions-preview`; saved skill `skill-instructions-preview` (inside `skill-instructions-pane`). `skill-instructions-preview-content` (page-object field) has 0 matches on STAGE2.
- Saved skill opens in Preview (immediately after Save, after reload, after revisit). Fields `skill-name-input-field` / `skill-description-input-field`; frontmatter not live-synced from the fields before Save.
- Delete: `skill-controls-menu-button` -> `skill-delete-menu-item` -> type name -> `delete-confirm-button`.
- STAGE2 announcement dialog `platform-banner-center` blocks clicks; dismiss `platform-banner-close`.
- Playwright MCP Chrome missing on this host; scripted Python probes used.

## Instructions draft: Preview/Edit, unsaved warnings, version switch (ELITEA-4746, STAGE2)

- Saved skill opens in Preview; Edit toggle `markdown-edit-mode-toggle`; append via click editor + `Control+End` + `insert_text("\n\n## ...")` (blank line avoids CodeMirror list continuation). Counter via existing `instructions_char_counter` (49925 -> 49871 for the 54-char append).
- Unsaved state: Save enabled + Discard (`role=button name=Discard`, no testid). Reload -> native `beforeunload`; version switch -> MUI dialog (Cancel no testid, Leave `alert-dialog-confirm-button`). Skill Cancel KEEPS the draft (agent #3198 does not apply).
- After a version switch the form returns in Preview mode. Save: `PUT .../elitea_core/skill/prompt_lib/{project}/{versionId}` 200.
- Save As Version (`skill-save-as-version-button` -> name field -> save) creates and switches to the new version.
  Full details: `test-specs/skills/lcritical_switching-preview-and-edit-preserves-unsaved-skill-changes_ELITEA-4746.md`.

## Save As Version / switch / Discard with Instructions editor (ELITEA-4747, STAGE2 - live 2026-12-07)

- After Save As Version (from a dirty Edit draft) Save+Discard are disabled and the section is in Preview; version switches also land in Preview. Non-base frontmatter has extra `metadata.elitea-version: <name>`.
- Discard dialog: `role=dialog` "Warning / Are you sure you want to discard changes? / Cancel / Discard", no testids on buttons. Confirm Discard keeps Edit mode, reverts text, disables Save/Discard.
- Delete version: `skill-controls-menu-button` -> `delete-version-menuitem` -> dialog (`delete-confirm-*` testids) -> URL moves to base version, trigger `base`. Open the selector before listing options.
- Full AFS: `test-specs/skills/lcritical_skill-save-as-version-switch-and-discard-with-instructions-editor_ELITEA-4747.md`.

## ZIP package import/export/fork (ELITEA-4922, DEV, 2026-12-08)

- Import accepts `.zip` through the same Add -> `skills-import-button` file chooser. Preview dialog adds a `FILES (N):` block (no testid) listing relative paths. Imported skill shows `skill-view-files` = `Files – N`, `skill-files-card`/`skill-files-bar` = `References 1 · Scripts 1`, and `?view=files` renders `skill-file-row-{path}` rows.
- Invalid ZIP (no SKILL.md): `toast-message` "Not supported file [x.zip]: A skill ZIP must hold exactly one SKILL.md, at the root or inside one top-level folder; found 0"; no dialog.
- Export (`export-version-menuitem`) on a skill with files downloads `<skill>.zip`, entries nested under `<skill>/`.
- Save As Version and Fork both preserve `Files – 2`. Fork wizard project dropdown on DEV listed ids 821 and 470; fork opens at `/skills/all/{id}?viewMode=owner&name=...`.
- Announcement dialog (`platform-banner-close`) and tooltips can intercept clicks on `skills-add-button`; dismiss banner / move mouse away.

## Skill files in chat (ELITEA-4923, DEV, 2026-12-08)

- Skill ZIP with 5 files imports to `Files - 5`; attach to agent via API needs the skill VERSION id (`get_skill(id)["version_details"]["id"]`, differs from skill id).
- Agent needs `meta.internal_tools=["attachments"]` or `chat-attach-menuitem-button` stays disabled (create_agent default does not set it).
- Chat tool chips (`chat-answer-tool-chip`): `Attachments: read_multiple_files`, `Skill: <name>`, `Skills: read_skill_file`, `Skills: run_skill_script`; they sit inside the collapsed `chat-answer-thought-accordion` after reload.
- Clicking the `Skill:` chip opens a panel with INPUT `{"skill": ...}` and OUTPUT containing `Skill "<name>" is now active`, the instructions, `<skill_files>` list; no testid on the panel.
- Output files: `chat-artifact-file-card[data-name]` in `chat-artifact-file-list` (two `result.txt` cards observed); click does not download.
- `.sh` refused ("only executes .py"); `net.py` prints `URLError <urlopen error unknown url type: https>`.
- "What's New in ELITEA 2.0.8" modal ("Got it") can cover the chat and block clicks, including send.

## Skill detail split layout (ELITEA-4893, DEV 2026-12-08)

- Settings tab default (`skill-view-settings` `aria-pressed=true`), `skill-view-files` text `Files – N`; GENERAL accordion expanded (no testid), `skill-run-settings-section` / `skill-information-section` collapsed (`aria-expanded=false`). Right pane `skill-instructions-pane` > `skill-instructions-header` (`skill-test-button`, `markdown-preview-mode-toggle`, `markdown-edit-mode-toggle`); saved skill opens in preview (`skill-instructions-preview`).
- Code mode adds `skill-instructions-copy` (aria "Copy to clipboard"; toast `The instructions have been copied to the clipboard.`; clipboard = full source incl. frontmatter). Not rendered in preview. No fullscreen button for instructions.
- Test column: `skill-test-panel` + `skill-test-unsaved-banner` + `skill-test-panel-close`; "Fullscreen mode"/"Exit fullscreen mode" buttons have no testid and hide Settings+Instructions panes. Test opening sends nothing. Discard button has no testid; its confirm dialog ("Are you sure you want to discard changes?") has Cancel/Discard, no testids.
- Skill overflow menu item for delete is NOT `delete-skill-menuitem` on DEV (not resolved; delete via API).
- MCP Chrome absent on this host (`/opt/google/chrome`); scripted Playwright chromium with `.playwright-mcp/target-storage-state.json` works.

## Files tab (ELITEA-4894, verified DEV 2026-12-08)
- `Open Files` = `skill-files-bar-action`; Files tab URL `?view=files`, selected file `&file=<enc path>`, panel `&panel=instructions`. Rows `skill-file-row-{path}` (folders end `/`, `aria-expanded`), row menu buttons `skill-file-menu-{path with / . -> _}-button` visible only on row hover; menuitems `{key}-menuitem` (rename, replace, download, copyPath, delete, renameFolder, uploadHere, deleteFolder).
- File column: `skill-file-header` (title + `skill-open-instructions` + `skill-test-button`), text file `skill-file-editor` (CodeMirror, `aria-readonly=true`), binary `skill-file-binary`, empty `skill-files-empty` / `skill-files-upload`.
- Instructions panel: `skill-instructions-pane` with `skill-instructions-copy` + `skill-instructions-close`; link spans `.cm-skill-file-link` (Ctrl-click opens), mention highlight class `.cm-skill-mention-line`. Preview-mode links are plain `<a href="references/guide.md">`.
- Deep-link loads may show `platform-banner-center` dialog that blocks clicks: `dismiss_banner_if_present()`.

## Compare versions - Files step (ELITEA-4965, verified DEV 2026-12-08)
- Entry: skill detail overflow `open_actions_menu()` -> `compare-versions-menuitem`; dialog button `Compare` (no testid). Steps: `compare-step-instructions|files|run-settings` (aria-label `Step N: ...`, `aria-current=step`), `compare-select-versions`, `Next`/`Previous`/`Finish` role buttons (no testid). Files step absent (only 2 bars) when neither version has files.
- Files step: `skill-compare-files-step`, `skill-compare-files-summary` (`N changed · N new · N removed · N replaced`), `skill-compare-file-tree`, rows `skill-compare-file-row-{path}` (folders no trailing slash), chips `skill-compare-file-status-{changed|new|removed|replaced}`; switch role=switch name `Only changed` (default ON; OFF adds unchanged rows w/o chip, summary unchanged).
- Sides: `skill-compare-file-text-{left|right}`, `-absent-{side}` (`Not in base`), `-card-{side}` + `-download-{side}` (binary; border rgba(233,121,18,.4)), `skill-compare-file-highlights` > `span[data-differing=true]`.
- Fixture recipe: import ZIP, `save_as_version("v2")`, then mutate v2 via `context.request` PUT (multipart `file`) / DELETE `{api}/elitea_core/skill_file/prompt_lib/{pid}/{skill}/{version}/{path}`; version ids from `GET .../skill/prompt_lib/{pid}/{skill}` -> `versions`. Skill delete 204.

**Added during ELITEA-4965 implementation:** page object `pages/skill_compare_versions_page.py` (`SkillCompareVersionsPage`). Fixture realities: `save_as_version` right after `confirm_import` reads the stale `Skill imported successfully.` toast (shared `toast-message`), so navigate to the skill (`detail.navigate(id)` + `wait_for_page_load`) before saving the version. Dialog has no testid (role=dialog rung, hint `compare-versions-dialog`).

## Compare versions - header Save, blank guard, discard (ELITEA-4966, verified DEV 2026-12-08)
- Header Saves: `compare-header-save-left` (base) / `-right` (v2), disabled until that side is dirty; Saving updates only its version, toast `Version "v2" has been updated.` (`toast-message`), Save disabled again ~2s later. Skill steps use `compare-header-save-*` too (Instructions + Files steps share dirty state).
- Instructions editors in compare dialog: `[contenteditable="true"]` x2 (no testid; order base, v2); type via click + `ControlOrMeta+End` + `keyboard.insert_text`. Files text: `<textarea data-testid=skill-compare-file-field>` under `skill-compare-file-text-{side}` (editable). With identical versions Files step says `No differences in files` and Only changed ON lists nothing - uncheck switch.
- Blank Instructions -> Save disabled; tooltip `Instructions cannot be empty.` on hover of the Save's wrapper span (hover the button itself does not work), `[role=tooltip]`.
- `compare-select-versions` with dirty edits -> modal `Discard unsaved changes?` buttons `Keep editing` / `Discard and continue` (no testids); discard returns to selection phase, re-Compare shows saved texts. Escape closes the compare dialog.
- Read back: `detail.pick_version_option("v2")` after reload; `skill-instructions-pane` text; Files tab + `skill-file-row-{path}` + `skill-file-editor`.

