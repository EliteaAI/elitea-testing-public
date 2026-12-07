# Test Case: Create Artifact Bucket via Artifact Toolkit Creation and Verify via List Files Tool

## Metadata
- **TMS ID**: ELITEA-1866
- **Linked Story**: [EliteaAI/elitea-testing-public#257](https://github.com/EliteaAI/elitea-testing-public/issues/257) (tracking issue)
- **Priority**: l2 (high — as authored in the source TMS case frontmatter, `priority: high`)
- **Environment Explored**: local (`http://localhost:5173`, EliteaUI `automation/testids` branch →
  DEV backend, project `Private` / `${ELITEA_PROJECT_ID}`=399, freshly synced against
  `origin/main` and `origin/automation/testids` this session via `git fetch origin` — see
  § Concrete Handles for per-testid provenance).
- **User set**: `${TEST_USER}` (on localhost, `auth_state` fixture skips login via
  `VITE_DEV_TOKEN`)
- **Analyst**: qa-engineer, analyst slot
- **Status**: **ready-for-automation** — case executed end-to-end live, all 39 steps + the
  Preconditions/Test Data rows verified against the real system (Playwright MCP). The core
  flow (create Artifact toolkit → bucket created as a side effect → List files tool runs →
  bucket visible+empty in Artifacts) works correctly with **zero product defects on the
  primary path**. Two findings were filed, neither blocking:
  - [#669](https://github.com/EliteaAI/elitea-testing-public/issues/669)
    **[CLARIFICATION]** — case step 15 says "Click the info (i) icon" next to the Bucket
    field; the live product's tooltip (`InfoTooltip.jsx`, a plain MUI `Tooltip`) activates
    on **hover**, not click — confirmed via source read (decisive step of the
    interaction-discovery ladder). Content is correct either way. Not a defect — the AFS
    specs `.hover()`.
  - A root-cause **comment** added to the pre-existing, OPEN
    [#636](https://github.com/EliteaAI/elitea-testing-public/issues/636) ("Artifact bucket
    cleanup fails silently — delete returns 404") — discovered while verifying this case's
    own cleanup: the UI's bucket-delete call is query-param shaped
    (`DELETE .../buckets/default/{project_id}?name={bucket}` → confirmed live, 200 OK) while
    `automation/api/client.py`'s `ArtifactAPI.delete_bucket()` sends a path-segment shape
    (`.../buckets/default/{project_id}/{bucket}` → 404s, per #636). This is directly relevant
    to § Cleanup below: **do not use `ArtifactAPI.delete_bucket()` for this test's teardown**
    until #636 is fixed — use the UI dot-menu Delete flow instead (proven working live, see
    § Cleanup). Toolkit deletion has no equivalent defect — `ArtifactAPI`'s sibling
    `_toolkits_url()`/`delete_toolkit()` shape matches the UI's own call exactly (both hit
    `elitea_core/tool/prompt_lib/{project_id}/{toolkit_id}`, confirmed live with a clean
    `204 No Content`) and is safe to use for teardown.
  - One pre-existing, already-filed, non-blocking console warning was observed on every load
    of the type-picker screen — [#656](https://github.com/EliteaAI/elitea-testing-public/issues/656)
    (React "unique key prop" in `CategorySection.jsx`), filed by the ELITEA-1868 analyst pass.
    Not re-filed; not gating. No other console errors were observed across the entire 39-step
    run (multiple explicit console checks — see § Coverage Map Axis 2).
  - See § Known Defects below for full detail on both findings.

## Overlap check vs existing automation

`automation/toolkit_configs.py` (the credential-gated config set `test_toolkit_parameterized.py`
parametrizes over) has **no `artifact` entry** — confirmed by inspection before this run — so no
existing automated test creates an Artifact toolkit via the Save path and runs a tool against it.
This case is genuinely fresh on that half.

The type-picker search/filter flow, the Artifact toolkit's form fields (Name, Bucket), and the
post-save toolkit-detail navigation are ALREADY covered by page objects added for the sibling case
ELITEA-1868 (`test-specs/artifacts/l3_cancel-artifact-toolkit-creation-no-toolkit-no-bucket_ELITEA-1868.md`)
— that case's implementer created `automation/pages/toolkits_list_page.py` and
`automation/pages/toolkit_creation_page.py`, which this AFS extends rather than duplicates (see
§ Automation Hints). ELITEA-1868 itself only exercises the **Cancel** path (asserts nothing is
created); this case exercises the **Save** path and the entirely-new TEST SETTINGS/RUN TOOL
surface, so there is no behavioral overlap between the two cases' own assertions — confirmed by
reading the ELITEA-1868 AFS in full before this run, per the task's sibling-context brief.

`automation/pages/toolkit_detail_page.py` (read in full, 408 lines) covers an EXISTING toolkit's
detail/config view (credential-status indicators, Save/Discard on an already-created toolkit) and
has NO methods for the creation wizard OR the TEST SETTINGS tool-run panel — confirmed by grep
(`Test Settings`, `RUN TOOL`, `toolkit-test-`: zero matches in this file). **Decision: a new page
object, `automation/pages/toolkit_test_settings_page.py`, is warranted** for the TEST SETTINGS
panel (steps 25-31) rather than extending `ToolkitDetailPage` — the TEST SETTINGS panel is a
sibling region of the SAME `/toolkits/all/{id}` page, not a variant of the Configuration form
`ToolkitDetailPage` already models, and its testids (`toolkit-test-*`) form their own distinct,
self-consistent namespace. `toolkit-detail-title` (the header showing the toolkit name, steps
21-23) is a small addition that belongs on `ToolkitDetailPage` itself (it is that page's own
identity, not test-panel-specific) — see § Automation Hints for the exact method list.

Verdict: **zero behavioral overlap with any merged spec** — `ready-for-automation`, fresh
implementation, built on top of (not duplicating) the ELITEA-1868 page objects.

## Preconditions
- User is logged in (on localhost, `auth_state` fixture skips login).
- A project is selected/accessible (`Private`, id `399` in this run).
- No pre-existing toolkit named `my-artifact-toolkit` or bucket named `new-bucket`. **Confirmed
  live at the start of this run**: searching the Toolkits list for `my-artifact-toolkit` returned
  0 `entity-card` results; searching the Artifacts bucket panel for the *exact* testid
  `artifacts-bucket-row-new-bucket` returned false (a DIFFERENT, unrelated pre-existing bucket,
  `new-bucketautotest-buck1-800755`, substring-matches "new-bucket" in a bucket-count/search
  context — see § Test Data and § Known Defects/collision note below; it is not the same bucket
  and does not violate this precondition).

## Test Data

### generate-per-test, WITH mandatory pre-test AND post-test cleanup (collision-avoidance design — see rationale below)
- **Toolkit name to enter**: `my-artifact-toolkit` — literal value from the case's own Test Data
  table (not a placeholder). Unlike the sibling ELITEA-1868 case (which never persists anything
  because Cancel aborts before any mutating call), **this case's Save path DOES persist a real
  toolkit + bucket** — confirmed live via network log:
  `POST /api/v2/elitea_core/tools/prompt_lib/399 → 201 Created` (no separate bucket-create POST
  fires — the toolkit-create endpoint creates the bucket server-side as a side effect, matching
  the case's own objective text "creating an Artifact Toolkit... which also creates a bucket").
- **Bucket name to enter**: `new-bucket` — same reasoning, literal case value, created as a
  side effect of the toolkit-create POST above (no independent `create_bucket` call needed or
  observed).

**Collision-avoidance design decision (required by the task brief, not deferred to the
implementer):** the case's own Preconditions section requires these EXACT literal names be
ABSENT before the run — but literal, non-randomized names collide across repeat/CI runs unless
cleanup is both attempted AND made resilient to failure. Given the live-confirmed
`ArtifactAPI.delete_bucket()` defect (#636 — see § Status), pure "delete in teardown and trust
it" is not safe for the bucket half. The recommended pattern:

1. **Idempotent pre-test cleanup (fixture setup, before the test body runs).** Before asserting
   the Preconditions, the fixture best-effort deletes any pre-existing `my-artifact-toolkit`
   toolkit (via `ArtifactAPI.delete_toolkit(id)` — safe, matches the UI's own call shape, no
   known defect) and any pre-existing `new-bucket` bucket. For the bucket, do NOT call
   `ArtifactAPI.delete_bucket()` (broken per #636); instead drive the UI dot-menu Delete flow
   (`ArtifactsPage.open_bucket_menu("new-bucket")` → `click_bucket_menu_delete_item()` →
   `confirm_delete_bucket()`, all pre-existing ELITEA-1817 methods) if a stale bucket is found.
   Wrap both in try/except so a genuinely-clean environment (the common case) is a no-op, not a
   failure.
2. **Test body**: create fresh, assert per this AFS's 39 steps.
3. **Post-test cleanup (fixture teardown, `finally`/`yield`-based, runs even on assertion
   failure)**: delete the toolkit via `ArtifactAPI.delete_toolkit(toolkit_id)` (capture
   `toolkit_id` from the POST-save response body or the post-save URL's numeric segment,
   e.g. `/toolkits/all/1524` → `1524`) — this call is proven reliable (204 confirmed live).
   Delete the bucket via the SAME UI dot-menu Delete flow used in step 1 (NOT the broken API
   method) — proven live in this session: `DELETE .../buckets/default/399?name=new-bucket →
   200 OK`, bucket row disappeared from the list immediately after.
4. Do not fail the test itself if teardown's best-effort pre-clean finds nothing to delete (the
   normal case) — only surface a hard failure if teardown's OWN delete calls error unexpectedly
   (as opposed to 404/not-found, which just means "already absent").

This is NOT `reuse-existing`/durable fixture data — the case's Preconditions actively forbid that
(a persisted "my-artifact-toolkit"/"new-bucket" would fail precondition on every subsequent run).
It is `generate-per-test` with an explicit idempotent-pre-clean + defect-aware-post-clean shape,
which is the only design that satisfies both "the case demands these exact literal names" and
"repeat runs must not collide" simultaneously given #636's current state.

- **Tool to test**: `List files` — selected from the TEST SETTINGS panel's Tool dropdown by its
  schema key `list_files` (dynamic testid `select-option-list_files`).

## Test Steps

1. Hover on the Explore section in the left sidebar and click on 'Toolkits & Indexes' (case step 1,
   updated 2026-12). Implemented via `ToolkitsListPage.open_via_explore_menu()`: hover
   `sidebar-explore`, click `sidebar-explore-toolkits`, then `wait_for_page_load()`.
   - **Verify**: page shows the Toolkits list (`toolkits-add-button` visible;
     `ToolkitsListPage.wait_for_page_load()`).
2. Verify the Toolkits list page is displayed showing all existing toolkits with their types
   (case step 2).
   - **Verify**: at least one `entity-card` is present (this project has pre-existing toolkits
     from other automated cases — confirmed live: 6+ `Artifact`-typed cards visible on load).
     This is a non-empty-state smoke check, not a count assertion (the exact count varies run
     to run as other suites create/delete their own toolkits).
3. Click the "+ Toolkit" button (case step 3).
   - **Verify**: URL becomes `${BASE_URL}/toolkits/create?viewMode=owner`
     (`ToolkitsListPage.click_create_toolkit()`, existing ELITEA-1868 method).
4. Verify the "New Toolkit" page opens with the heading "Choose the toolkit type" (case step 4).
   - **Verify**: URL contains `/toolkits/create` AND the literal heading text "Choose the toolkit
     type" is present (confirmed live via `document.querySelectorAll` text-match — the heading
     itself still has no testid, same gap the ELITEA-1868 AFS flagged as optional; the URL check
     alone already satisfies the case's observable, per that AFS's own reasoning, carried
     forward here — `testid needed: toolkit-wizard-type-picker-heading`, optional).
5. Verify a search input field is present with placeholder text "Search toolkits" (case step 5).
   - **Verify**: `toolkit-wizard-type-search-input` visible (existing ELITEA-1868 handle,
     `ToolkitCreationPage.type_search_input`). Confirmed live the accessible placeholder text
     "Search toolkits" matches the case's expectation exactly.
6. Verify category filter tabs are displayed (case step 6).
   - **Verify**: confirmed live 12 category tabs render as buttons: "Code Repositories",
     "Communication", "Development", "Documentation", "Integrations", "Mcp", "Office", "Other",
     "Project Management", "Storage", "Test Management", "Testing". **PR #670 review round 1
     fix**: a compliant `count >= 1` testid check against `category-filter-tab` — a generic
     testid on the shared `GroupedCategory.jsx`/`Filter.CategoryFilter` component's category
     Chip (also used by the Credential type-picker), added via `add-data-testid` (see §
     Concrete Handles and § Implementer Amendments item 6). This case still never clicks an
     individual tab (it filters via the search field per steps 7-9), so no per-tab
     identification is needed — only presence/count.
7. Type "art" in the search field (case step 7).
   - **Verify**: `toolkit-wizard-type-search-input` reflects `"art"`
     (`ToolkitCreationPage.search_toolkit_type("art")`, existing ELITEA-1868 method — client-side
     filter, no debounce/Enter needed, confirmed live again this run).
8. Verify the toolkit list filters and shows only the "Artifact" toolkit under the "STORAGE"
   section (case step 8).
   - **Verify**: `document.querySelectorAll('[data-testid^="toolkit-type-card-"]')` returns
     EXACTLY one element, `toolkit-type-card-artifact`, and it renders under a section whose
     visible category label is "Storage" (confirmed live).
9. Verify no other toolkit types are displayed (case step 9).
   - **Verify**: same DOM-count check as step 8 — `count === 1` is itself the proof no other
     type card is rendered (folded together with step 8's assertion; the case's own text splits
     "shows only Artifact" vs. "no other types" into two steps for the same single observable).
10. Click on the "Artifact" toolkit card (case step 10).
    - **Verify**: URL becomes `${BASE_URL}/toolkits/create/artifact?viewMode=owner`
      (`ToolkitCreationPage.select_toolkit_type("art", "artifact")`, existing ELITEA-1868
      method — **never locate this card by text-match**, per that AFS's documented gotcha; use
      `TOOLKIT_TYPE_CARD.format("artifact")` only).
11. Verify the form opens with "Form"/"Raw Json" tabs, "CONFIGURATION" section with Toolkit Name,
    Description, Pgvector Configuration, Embedding Model, and Bucket fields (case step 11).
    - **Verify**: tab-panel labelled "New Artifact Toolkit" visible; `toolkit-form-name-input`
      and `toolkit-field-{}-input`.format("bucket") both visible (existing ELITEA-1868 handles).
      "Form"/"Raw Json" toggle buttons present (accessible-name text match — no testid, out of
      scope: this case never switches to Raw Json view). Description/Pgvector
      Configuration/Embedding Model fields confirmed present by label text (Embedding Model
      defaults to `text-embedding-3-small`; Pgvector Configuration has no default selection).
12. Verify the "TOOLS" section shows all 16 available tools with checkmarks (case step 12).
    - **Verify (NEW handle, genuinely fresh surface — not touched by ELITEA-1868)**:
      `document.querySelectorAll('[data-testid^="toolkit-tool-chip-"]')` returns EXACTLY 16
      elements, and EVERY element's `data-selected` attribute equals `"true"` (confirmed live —
      each tool renders as an MUI `Chip` with an SVG checkmark icon when `data-selected="true"`,
      which IS the case's "with checkmarks" observable). The 16 confirmed tool keys:
      `append_data`, `create_file`, `create_new_bucket`, `delete_file`, `edit_file`,
      `get_file_metadata`, `grep_file`, `index_data`, `list_collections`, `list_files`,
      `read_file`, `read_multiple_files`, `remove_index`, `search_index`,
      `stepback_search_index`, `stepback_summary_index`. This is a compliant testid=stable-
      identity + `data-*`=state pattern per `.agents/testing.md` § Locator policy (PR #581
      ruling) — filter on `[data-selected="true"]`, never a state-toggled testid.
13. Verify a "Make tools available by MCP" checkbox (unchecked by default) (case step 13).
    - **Verify (NEW handle)**: `toolkit-field-available_by_mcp-checkbox-field` (the actual
      `<input type="checkbox">` — a SIBLING `-checkbox` testid also exists on the outer
      `<span>` wrapper, use the `-checkbox-field` one for `.is_checked()`/`.checked` reads, same
      "wrapper vs. actual input" gotcha the ELITEA-1824 AFS already documented for a different
      field) is present and `checked === false` (confirmed live). Same generic
      `toolkit-field-{k}-checkbox`/`-checkbox-field` template family as the Bucket field's
      `toolkit-field-{k}-input` (`k` here is literally `available_by_mcp`), so no new template
      constant is needed on top of `TOOLKIT_FIELD_INPUT` — see § Automation Hints for the
      checkbox-variant naming.
14. Verify "Save" and "Cancel" buttons in the top-right (case step 14).
    - **Verify**: `toolkit-form-save-button` and `toolkit-form-cancel-button` both visible
      (existing ELITEA-1868 handles). At this point (before any field is dirtied) Save is
      DISABLED (`shouldDisableSave = isLoading || !formik.dirty`, per the ELITEA-1868 AFS's
      documented root cause) and Cancel is enabled — confirmed live again this run.
15. Click the info (i) icon next to the "Bucket *" field (case step 15).
    - **KNOWN CLARIFICATION — see § Known Defects (#669)**: the case text says "click"; the live
      product's tooltip activates on **hover**, confirmed via source read of the shared
      `InfoTooltip.jsx` component (a plain MUI `Tooltip`, no `onClick` wired — hover/focus is the
      MUI default and the component's only wired trigger). **Verify** using `.hover()`, not
      `.click()`, on the info-icon element. **NEW handle (testid needed)**: the icon wrapper
      currently carries only a generic `data-info-tooltip` boolean attribute (not a testid, and
      NOT unique — the same form renders 3 of these on this page: Pgvector Configuration,
      Embedding Model, and Bucket each have one) — `testid needed:
      toolkit-field-bucket-info-icon` (or, since `InfoTooltip.jsx` is shared, a caller-supplied
      `testId` prop per the shared-component testid ruling, wired specifically at the Bucket
      field's call site in `ToolBaseProperty.jsx`).
16. Verify the tooltip displays the bucket naming rules (case step 16).
    - **Verify**: confirmed live, tooltip text reads exactly:
      "Name of the artifact bucket to use for file storage operations. The bucket name must: •
      Start with a lowercase letter • Contain only lowercase letters, numbers, and hyphens • Be
      unique within your project" — matches the case's expected content (start-with-lowercase,
      lowercase/numbers/hyphens-only, unique-within-project) word for word. **PR #670 review
      round 1 fix**: read via the compliant `toolkit-field-bucket-info-tooltip-content` testid
      (an opt-in `contentTestId` prop threaded through the shared `InfoTooltip` chain, wired
      only at this Bucket-field call site — see § Concrete Handles and § Implementer
      Amendments item 6), not the ambient `[role="tooltip"]` landmark used in the first pass.
17. In the "Toolkit Name *" field enter "my-artifact-toolkit" (case step 17).
    - **Verify**: `toolkit-form-name-input` value === `"my-artifact-toolkit"`
      (`ToolkitCreationPage.fill_name()`, existing ELITEA-1868 method — MUI field, `click()` +
      `press_sequentially()`, confirmed live again this run: `fill()`-equivalent alone does not
      reliably flip `formik.dirty`).
18. In the "Bucket *" field enter "new-bucket" (case step 18).
    - **Verify**: `toolkit-field-{}-input`.format("bucket") value === `"new-bucket"`
      (`ToolkitCreationPage.fill_field("bucket", "new-bucket")`, existing ELITEA-1868 method,
      same MUI click+type pattern).
19. Leave all other fields at their default values (case step 19).
    - **Verify**: Description empty, Pgvector Configuration unselected, Embedding Model still
      `text-embedding-3-small`, MCP checkbox still unchecked (all confirmed live, unchanged from
      steps 11-13's baseline reads).
20. Click the "Save" button (case step 20).
    - **Verify**: `toolkit-form-save-button` becomes enabled once both fields are dirty
      (confirmed live) → click → URL becomes `${BASE_URL}/toolkits/all/{id}` (this run: `1524`).
      **Capture `{id}` here** — it is both the provenance for step 23's URL check AND the value
      teardown needs for `ArtifactAPI.delete_toolkit(id)` (see § Cleanup).
21. Verify the page navigates to the toolkit detail/configuration view (case step 21).
    - **Verify**: same URL check as step 20 — navigation confirmed live, no known defect on this
      path (unlike the sibling ELITEA-1868 case's Cancel path / #655, which this brief's own
      sibling-context section correctly flagged as NOT applicable here — independently
      reverified live this run: Save navigates correctly).
22. Verify the page header displays the toolkit name (case step 22).
    - **Verify (NEW handle)**: `toolkit-detail-title` text === `"my-artifact-toolkit"` (confirmed
      live). Page `<title>` also updates to `"Toolkit: my-artifact-toolkit - Private"` (secondary
      signal, not required for the assertion).
23. Verify the URL updates to reflect the new toolkit (case step 23).
    - **Verify**: URL matches `${BASE_URL}/toolkits/all/{id}?name=my-artifact-toolkit` where
      `{id}` is the numeric toolkit ID captured in step 20 (confirmed live: `1524` this run,
      value is run-specific and MUST be captured dynamically, never hardcoded).
24. Verify "Configuration" and "Indexes" tabs are shown at the top (case step 24).
    - **Verify**: both tabs are icon-only with no visible text — Configuration (default-selected)
      and Indexes (disabled until Pgvector/Embedding Model are configured). **PR #670 review
      round 1 fix**: verified via the compliant `toolkit-detail-configuration-tab` /
      `toolkit-detail-indexes-tab` testids (added via `add-data-testid`, using the same
      `tabProps` mechanism `EditToolkit.jsx` already used for the Indexes tab's `data-tour`
      attribute — see § Concrete Handles and § Implementer Amendments item 6), a 2-element
      presence check rather than a `[role="tab"]` count. A third, empty (no icon, no aria-label)
      tab element also exists in the DOM at index 2 — unexplained by this case's own steps, not
      asserted on, flagged here only for completeness (not a defect — case doesn't reference a
      third tab; the testid-based check does not pick it up).
25. Verify the "TEST SETTINGS" panel is visible with model selector, Tool dropdown, and welcome
    message (case step 25).
    - **Verify (NEW handles, the genuinely fresh surface this case introduces)**: `Test Settings`
      heading text visible; `model-selector-button`/`model-selector-name` visible (shows
      "Anthropic Claude 4.5 Sonnet" this run — model-specific, do not assert on the exact model
      name, only that the selector renders non-empty); `toolkit-test-tool-select` (the Tool
      dropdown's clickable combobox) visible; the center panel shows the literal welcome message
      "Welcome! Select a tool from the Test Settings panel and click 'RUN TOOL' to see the
      results here." (confirmed live, exact text match).
26. In the TEST SETTINGS panel click the "Tool" dropdown (case step 26).
    - **Verify**: `toolkit-test-tool-select` click opens a `[role="listbox"]` popper (confirmed
      live).
27. Verify the tool list shows all available tools including "List files" (case step 27).
    - **Verify**: the opened listbox's `[role="option"]` elements total 16, each carrying a
      dynamic testid `select-option-{tool_key}` (a pre-existing, ON-MAIN shared-component
      template — `SingleSelectMenuItem.jsx`, see § Concrete Handles); `select-option-list_files`
      is among them (confirmed live).
28. Select "List files" from the tool dropdown (case step 28).
    - **Verify**: `select-option-list_files` click closes the listbox and the Tool combobox now
      reads "List files" (confirmed live via the combobox's accessible name and its paired
      hidden textbox value `list_files`).
29. Verify the "List files" tool parameters panel shows Bucket Name, Folder, Recursive checkbox,
    Include array, Skip array, and "RUN TOOL" button (case step 29).
    - **Verify (NEW handles)**: `toolkit-test-param-bucket_name`, `toolkit-test-param-folder`,
      `toolkit-test-param-include`, `toolkit-test-param-skip` all visible (confirmed live — a
      generic `toolkit-test-param-{fieldKey}` template shared by `AnyOfPatternField.jsx` and
      `CommonStringField.jsx`, the SAME mechanism every string/array-typed test-tool parameter
      uses). The "Recursive" checkbox has **NO testid** — confirmed live via DOM inspection
      (`CommonBooleanField.jsx`'s wrapper `<Box>` omits the `data-testid={...{fieldKey}}` the
      sibling string-field components DO set) — `testid needed: toolkit-test-param-recursive`
      (same naming convention, just closing a gap in one specific field-type renderer). The
      "RUN TOOL" button ALSO has no testid — confirmed live (`TestToolSettings.jsx`'s
      `Button.BaseBtn`, no `data-testid` prop wired) — `testid needed:
      toolkit-test-run-tool-button`. Both gaps are genuinely new (no sibling AFS touches this
      panel).
30. Click the "RUN TOOL" button (case step 30).
    - **Verify**: leaving all parameter fields at their default (empty) values, per the case's
      own literal step sequence (it does not instruct filling Bucket Name first) — click
      (interim: `page.locator('button:has-text("RUN TOOL")')` until the testid above is added)
      → confirmed live the button was already enabled with all fields empty (List files evidently
      defaults to the toolkit's own configured bucket, "new-bucket", when no explicit Bucket Name
      override is given — see step 31's result).
31. Verify the tool runs and returns a result in the center chat/output panel (case step 31).
    - **Verify**: confirmed live, a new message appears in the center panel within ~3s:
      `✅ list_files (0.176s)` followed by `{'total': 0, 'rows': []}` — an empty result, which is
      the CORRECT expected outcome for a just-created, never-uploaded-to bucket (there are no
      files to list). No console errors accompanied the run (only the pre-existing #656
      warning, unchanged count). Network log confirms `POST
      /api/v2/elitea_core/conversations/prompt_lib/399 → 201` +
      `POST /api/v2/elitea_core/participants/prompt_lib/399/{id} → 200` back the test-panel's
      conversation/tool-run plumbing — no separate REST call to a `list_files`-specific endpoint
      is visible client-side (the tool executes server-side within that conversation).
32. Navigate to the Artifacts section (case step 32). Same sidebar-testid gap as step 1.
    - **Verify**: `artifacts-buckets-heading` visible (existing ELITEA-1808/1809 handle,
      `ArtifactsPage.wait_for_page_load()`).
33. Click the search icon in the "BUCKETS" header (case step 33).
    - **Verify**: `artifacts-search-buckets-button` click reveals `artifacts-bucket-search-input`
      (both existing ELITEA-1808/1809 handles, `ArtifactsPage.open_bucket_search()`).
34. Type "new" in the search field (case step 34).
    - **Verify**: `artifacts-bucket-search-input` reflects `"new"`
      (`ArtifactsPage.search_buckets("new")`, existing method).
35. Verify the bucket list filters and displays buckets containing "new" (case step 35).
    - **Verify**: `document.querySelectorAll('[data-testid^="artifacts-bucket-row-"]')` returns
      2 rows this run: `artifacts-bucket-row-new-bucket` AND
      `artifacts-bucket-row-new-bucketautotest-buck1-800755` (a DIFFERENT, pre-existing bucket
      from an earlier automated case's run that happens to also substring-match "new" — **known
      environment-state caveat, not a defect**: assert on PRESENCE of the specific
      `artifacts-bucket-row-new-bucket` testid, never on an exact row COUNT, since this shared
      DEV project accumulates other suites' `autotest-*`/`new-bucket*`-prefixed data over time —
      same caveat every sibling artifact AFS already documents).
36. Verify "new-bucket" is listed in the filtered results (case step 36).
    - **Verify**: `artifacts-bucket-row-new-bucket` present (existing `BUCKET_ROW` dynamic
      template, `artifacts_page.py`, from ELITEA-1808/1809 — no new handle needed).
37. Click on "new-bucket" to select it (case step 37).
    - **Verify**: `ArtifactsPage.click_bucket_row("new-bucket")` (existing method) → URL becomes
      `${BASE_URL}/artifacts?bucket=new-bucket` (confirmed live).
38. Verify the main panel header displays "new-bucket" (case step 38).
    - **Verify**: `artifacts-breadcrumb-bucket-label` text === `"new-bucket"` (existing
      ELITEA-1824 handle, `ArtifactsPage.get_breadcrumb_bucket_text()`).
39. Verify the main panel shows "No files in this bucket" with an "Upload files" button (case
    step 39).
    - **Verify**: `artifacts-empty-state` text === `"No files in this bucket"` (existing
      ELITEA-1824 handle, `ArtifactsPage.is_bucket_empty()`) AND
      `artifacts-upload-files-empty-state-button` text === `"Upload files"` and is visible
      (existing ELITEA-1824 handle) — both confirmed live, exact text match.

## Expected Results
- The Artifact-type toolkit-creation form opens correctly via the type-picker's search-and-click
  flow, exposes all 16 tools (checkmarked/selected by default) plus the MCP-availability
  checkbox (unchecked by default), and the bucket-field tooltip shows the correct naming rules
  on hover.
- Saving with `Toolkit Name = my-artifact-toolkit` and `Bucket = new-bucket` creates the toolkit
  AND, as a server-side side effect of the SAME create call, the bucket — no separate
  bucket-create request fires.
- The post-save detail view correctly navigates to `/toolkits/all/{id}`, shows the toolkit name
  in the header, and exposes a TEST SETTINGS panel whose Tool dropdown lists all 16 tools
  including "List files".
- Running "List files" with default (empty) parameters against the just-created, empty bucket
  returns `{'total': 0, 'rows': []}` within ~0.2s, displayed as a ✅ success result in the center
  panel.
- The new bucket is visible, searchable, and correctly shows the empty-bucket state
  ("No files in this bucket" + "Upload files" button) in the Artifacts section.
- **No blocking defects.** One case-text CLARIFICATION (#669, click-vs-hover on the info tooltip)
  and one cleanup-mechanism root-cause lead added to a pre-existing defect (#636) — see
  § Known Defects.

## Coverage Map

### Axis 1 — Case element → Coverage
| Case element | Expected result | Covered by (AFS step) | Asserted where | Disposition |
|---|---|---|---|---|
| Preconditions: user logged in | Session valid | Preconditions | `auth_state` fixture (skips login on localhost) | asserted |
| Preconditions: no existing "my-artifact-toolkit"/"new-bucket" | Names absent before run | Preconditions + Test Data (pre-clean design) | live search (0 toolkit results) + exact-testid bucket check (false) at run start | asserted |
| Test Data: Toolkit name = my-artifact-toolkit | Literal value entered | Step 17 | `toolkit-form-name-input` value check | asserted |
| Test Data: Bucket name = new-bucket | Literal value entered | Step 18 | `toolkit-field-bucket-input` value check | asserted |
| Test Data: Search term = art | Literal value entered | Step 7 | `toolkit-wizard-type-search-input` value check | asserted |
| Test Data: Tool to test = List files | Literal value selected | Step 28 | Tool combobox value === list_files | asserted |
| Step 1: Navigate to Toolkits (sidebar) | Toolkits list displayed | Step 1 | Explore menu hover + `Toolkits & Indexes` click, `toolkits-add-button` visible | asserted |
| Step 2: Verify Toolkits list shows all toolkits+types | List visible | Step 2 | `entity-card` non-empty-state check | asserted |
| Step 3: Click "+ Toolkit" | "New Toolkit" page opens | Step 3 | URL becomes `/toolkits/create` | asserted |
| Step 4: Verify "Choose the toolkit type" heading | Page title correct | Step 4 | URL check + live text-match | asserted *(heading itself still has no testid — optional gap carried from ELITEA-1868)* |
| Step 5: Verify "Search toolkits" search field | Search field visible | Step 5 | `toolkit-wizard-type-search-input` visible, placeholder text confirmed | asserted |
| Step 6: Verify category filter tabs displayed | All category tabs present | Step 6 | `category-filter-tab` count >= 1 (12 confirmed live) | asserted **(testid added PR #670 review round 1 — see § Implementer Amendments item 6)** |
| Step 7: Type "art" in search | Filter applied | Step 7 | search input value | asserted |
| Step 8: Verify only Artifact shown under STORAGE | Filter correct | Step 8 | `toolkit-type-card-artifact` sole visible card (count===1) | asserted |
| Step 9: Verify no other toolkit types displayed | No other types visible | Step 9 | same count===1 check as step 8 | asserted (folded with step 8) |
| Step 10: Click Artifact card | "New Artifact Toolkit" form opens | Step 10 | URL becomes `/toolkits/create/artifact` | asserted |
| Step 11: Verify form tabs+CONFIGURATION fields | All fields present | Step 11 | 2 testid visibility checks + label-text confirmation for the rest | asserted |
| Step 12: Verify TOOLS section — 16 tools with checkmarks | All 16 listed, checkmarked | Step 12 | `toolkit-tool-chip-*` count===16, all `data-selected="true"` | asserted **(NEW handle)** |
| Step 13: Verify MCP checkbox unchecked by default | Checkbox present, unchecked | Step 13 | `toolkit-field-available_by_mcp-checkbox-field` checked===false | asserted **(NEW handle)** |
| Step 14: Verify Save/Cancel buttons present | Both buttons present | Step 14 | `toolkit-form-save-button` (disabled pre-dirty) + `toolkit-form-cancel-button` (enabled) | asserted |
| Step 15: Click info icon next to Bucket field | Tooltip appears | Step 15 | `.hover()`, NOT `.click()` — see § Known Defects (#669) | asserted *(CLARIFICATION filed — case text says click, product uses hover)* |
| Step 16: Verify tooltip content | Correct rules text shown | Step 16 | exact tooltip text match | asserted |
| Step 17: Enter Toolkit Name | Name field shows value | Step 17 | `toolkit-form-name-input` value | asserted |
| Step 18: Enter Bucket name | Bucket field shows value | Step 18 | `toolkit-field-bucket-input` value | asserted |
| Step 19: Leave other fields at defaults | Defaults retained | Step 19 | unchanged-value re-read | asserted |
| Step 20: Click Save | Toolkit saved, navigates to detail | Step 20 | URL becomes `/toolkits/all/{id}`, `{id}` captured | asserted |
| Step 21: Verify navigates to detail view | Detail view shown | Step 21 | same URL check as step 20 | asserted |
| Step 22: Verify header shows toolkit name | Correct name shown | Step 22 | `toolkit-detail-title` text | asserted **(NEW handle)** |
| Step 23: Verify URL reflects new toolkit | URL contains toolkit ID | Step 23 | dynamic `{id}` in URL | asserted |
| Step 24: Verify Configuration/Indexes tabs shown | Both tabs present | Step 24 | `toolkit-detail-configuration-tab` + `toolkit-detail-indexes-tab` presence (2-element check) | asserted **(testids added PR #670 review round 1 — see § Implementer Amendments item 6)** |
| Step 25: Verify TEST SETTINGS panel visible | Panel + model selector + Tool dropdown + welcome msg | Step 25 | tool-selection entry point asserted via `toolkit-test-empty-tool-select`; model selector moved to Step 28b (renders only after a tool is chosen) | **partially asserted** — the welcome-message sub-observable is NOT asserted: it was relocated to `ToolkitTestEmptyState.jsx` and carries no testid there, so there is no testid-only route to it today. Live coverage gap, owned by **#1857** — see § Adjustment item 9. |
| Step 26: Click Tool dropdown | Tool list expands | Step 26 | `toolkit-test-tool-select` click opens listbox | asserted **(NEW handle)** |
| Step 27: Verify tool list incl. List files | All 16 tools incl. List files | Step 27 | `select-option-*` count===16, `select-option-list_files` present | asserted |
| Step 28: Select List files | Parameters panel appears | Step 28 | `select-option-list_files` click, combobox value updates | asserted |
| Step 29: Verify List files parameters panel | Bucket Name/Folder/Recursive/Include/Skip/RUN TOOL all present | Step 29 | 4 `toolkit-test-param-*` handles + RUN TOOL button-text match | asserted **(NEW handles; 2 gaps found — Recursive checkbox, RUN TOOL button)** |
| Step 30: Click RUN TOOL | Tool runs, returns result | Step 30 | button click (interim text-locator until testid added) | asserted |
| Step 31: Verify result in center panel | Result displayed | Step 31 | substring `list_files` in the result text + the payload parsed out after the last `✅`/`❌` marker and compared structurally to `{"total": 0, "rows": [], "truncated": False}` — **→ see § Adjustment 2026-10-07** | asserted |
| Step 32: Navigate to Artifacts | Artifacts page loads | Step 32 | direct nav to `/artifacts`, `artifacts-buckets-heading` visible | asserted *(same sidebar gap as step 1)* |
| Step 33: Click BUCKETS search icon | Search field opens | Step 33 | `artifacts-search-buckets-button` → `artifacts-bucket-search-input` visible | asserted |
| Step 34: Type "new" | Bucket list filters | Step 34 | search input value | asserted |
| Step 35: Verify filtered results contain "new" | Filtered list shown | Step 35 | `artifacts-bucket-row-*` prefix count (2 this run — see note) | asserted *(assert presence, not exact count — shared-env caveat)* |
| Step 36: Verify "new-bucket" listed | "new-bucket" present | Step 36 | `artifacts-bucket-row-new-bucket` present | asserted |
| Step 37: Click "new-bucket" | Bucket selected | Step 37 | URL becomes `/artifacts?bucket=new-bucket` | asserted |
| Step 38: Verify header shows "new-bucket" | Header shows name | Step 38 | `artifacts-breadcrumb-bucket-label` text | asserted |
| Step 39: Verify empty-bucket state | "No files..." + Upload button shown | Step 39 | `artifacts-empty-state` + `artifacts-upload-files-empty-state-button` text | asserted |
| Expected Final State: toolkit+bucket created, List files works, bucket visible+empty | Composite pass condition | Steps 20-39 | combination of the above | asserted — no known defect blocks any part of this composite |
| Pass criterion: "All steps complete without errors" | No unexpected errors | All steps | console-error check at multiple checkpoints (0 new errors beyond the pre-existing, already-filed #656) | asserted |

### Axis 2 — Observables asserted beyond the case
- **`data-selected="true"` state-attribute check on all 16 tool chips** (step 12) — *added: the
  case says "with checkmarks"; the live implementation renders this as an MUI `Chip` with a
  conditional SVG icon gated by `data-selected`, so asserting the attribute (not just chip
  presence) is what actually proves "checkmarked", and it's already a compliant
  testid+data-attribute pattern per this project's locator policy.*
- **Network-level proof of the create call's shape** (`POST .../tools/prompt_lib/399 → 201`,
  no separate bucket-create POST) — *added: directly supports and documents the case's own
  objective sentence ("which also creates a bucket") at the transport level, not just via the
  UI's eventual empty-bucket-state check.*
- **Console-error checks at 4 separate checkpoints** (after type-picker load, after form-save
  navigation, after RUN TOOL, and idle) — *added: standard side-channel discipline; confirms the
  ONLY console error across the entire 39-step run is the pre-existing, already-filed #656
  warning — no new error was introduced by the Save/RUN TOOL/List files surfaces this case is
  the first to exercise.*
- **Root-cause verification of the bucket-delete defect (#636) via a live A/B of the UI's delete
  call vs. `ArtifactAPI.delete_bucket()`'s URL shape** — *added while designing § Cleanup: not
  part of the case's own 39 steps, but directly load-bearing for making this AFS's
  collision-avoidance design actually work; documented as a comment on #636 rather than a new
  ticket (dedup discipline).*
- **CLARIFICATION filed for the info-tooltip's real activation mode** (#669) — *added per the
  interaction-discovery ladder's mandatory source-read step; prevents the implementer from
  writing a `.click()` that silently no-ops in CI.*

## Cleanup

See § Test Data above for the full collision-avoidance design rationale. Summary:

1. **Pre-test (idempotent, best-effort)**: delete any stale `my-artifact-toolkit` toolkit via
   `ArtifactAPI.delete_toolkit(id)` (look it up by name first, e.g. via
   `ToolkitsListPage.search("my-artifact-toolkit")` + reading the resulting card's ID, or an API
   list-and-filter) and any stale `new-bucket` bucket via the UI dot-menu Delete flow
   (`ArtifactsPage.open_bucket_menu` → `click_bucket_menu_delete_item` → `confirm_delete_bucket`).
   Swallow "not found" outcomes — a clean environment is the expected common case.
2. **Post-test (mandatory, `finally`/fixture-teardown)**:
   - Toolkit: `ArtifactAPI.delete_toolkit(toolkit_id)` where `toolkit_id` is captured from step
     20's post-save URL. **Proven reliable this run**: `DELETE
     /api/v2/elitea_core/tool/prompt_lib/399/1524 → 204 No Content`, toolkit confirmed absent
     from the list afterward.
   - Bucket: UI dot-menu Delete flow (same as pre-test step). **Do NOT use
     `ArtifactAPI.delete_bucket()`** — proven broken this run via #636 (path-segment URL 404s);
     the UI's own call is query-param shaped and IS reliable, proven this run: `DELETE
     /api/v2/artifacts/buckets/default/399?name=new-bucket → 200 OK`, bucket row confirmed
     absent from the list afterward.
3. Both created-entity screenshots/evidence from this exploration session (repo root, untracked,
   safe to leave per this repo's existing pattern): `ELITEA-1866-step1-2-toolkits-list.png`
   through `ELITEA-1866-step37-39-new-bucket-empty-state.png` (13 files total, see repo root).
4. This AFS's own exploration session already fully cleaned up its own `my-artifact-toolkit`
   (id `1524`) / `new-bucket` — confirmed absent from both lists as of the end of this run. The
   implementer's test does not need to account for THIS session's leftovers, only for its own.

## Concrete Handles (discovered during exploration)

**Locator policy note:** this project's locator policy (`.agents/testing.md` § Locator policy,
`.agents/role-overrides.md`) is **testid-only, no fallback ladder** —
`LocatorDescriptor(testid=...)` with no `fallback=`/`locator=`. Genuine gaps below are specced as
`testid needed:` work orders for the **implementer** to add via `add-data-testid` — not
self-fixed by this analyst pass, per the Analyst-slot rule.

**Provenance verified freshly this run**: `cd ../EliteaUI && git fetch origin` run immediately
before checking (`origin/main` at `c2e5b609`, `origin/automation/testids` at `457f5f44`, both
current as of this session), then `git grep` run against both refs for every testid below (both
literal-string and template forms).

| Element | testid | Status | Provenance | Notes |
|---|---|---|---|---|
| "+ Toolkit" sidebar button | `sidebar-create-button` | existing (shared) | **on-main ✓** | reused from ELITEA-1868 |
| Toolkits list search input | `agent-search-input` | existing (shared, default prop) | **on-main ✓** | reused from ELITEA-1868 |
| Toolkit/generic list card | `entity-card` | existing (shared) | **on-main ✓** | reused from ELITEA-1868 |
| Type-picker search input | `toolkit-wizard-type-search-input` | existing | **on-automation/testids only** | `ToolkitCreationPage.type_search_input`, reused from ELITEA-1868 |
| **Category filter tab (any, ×12)** | `category-filter-tab` | existing | **on-automation/testids only** | `GroupedCategory.jsx`/`Filter.CategoryFilter` shared component (also used by the Credential type-picker) — added PR #670 review round 1 (commit `0b61e8a2`); generic value reused across every rendered chip, same pattern as `entity-card` |
| Toolkit type card (dynamic) | `[data-testid="toolkit-type-card-{}"]` template | existing | **on-automation/testids only** | reused from ELITEA-1868 |
| Toolkit Name input | `toolkit-form-name-input` | existing | **on-automation/testids only** | reused from ELITEA-1868 |
| Schema field (dynamic, text) | `[data-testid="toolkit-field-{}-input"]` template | existing | **on-automation/testids only** | reused for `bucket`; ELITEA-1868 |
| Save button | `toolkit-form-save-button` | existing | **on-automation/testids only** | reused from ELITEA-1868 |
| Cancel button | `toolkit-form-cancel-button` | existing | **on-automation/testids only** | not exercised by this case's happy path, present for completeness |
| **Tool chips (dynamic, 16×)** | `[data-testid="toolkit-tool-chip-{tool_key}"]` template + `data-selected` attribute | existing | **on-automation/testids only** | `ToolActionsItems.jsx` — NEW to this case, compliant testid+state pattern |
| **MCP checkbox (actual input)** | `toolkit-field-available_by_mcp-checkbox-field` | existing | **on-automation/testids only** | same `toolkit-field-{k}-checkbox-field` template family as `-input`; `ToolBase.jsx` |
| MCP checkbox (outer wrapper, do NOT use for `.checked` reads) | `toolkit-field-available_by_mcp-checkbox` | existing | **on-automation/testids only** | wrapper `<span>`, not the real `<input>` — same wrapper-vs-input gotcha ELITEA-1824 already documented for a different field |
| **Bucket-field info icon** | n/a | **testid needed: `toolkit-field-bucket-info-icon`** | n/a | `InfoTooltip.jsx` shared component, only a non-unique `data-info-tooltip` boolean attribute exists (3 instances on this form); needs a caller-supplied `testId` prop per the shared-component testid ruling |
| **Bucket-field info tooltip CONTENT (popper)** | `toolkit-field-bucket-info-tooltip-content` | existing | **on-automation/testids only** | `InfoTooltip.jsx` — added PR #670 review round 1 (commit `0b61e8a2`): a NEW opt-in `contentTestId` prop threaded through the same 4-layer chain as the trigger icon above, wired ONLY at the Bucket field's call site; the other 2 `InfoTooltip` instances on this form (Pgvector Configuration, Embedding Model) don't pass the prop and are unaffected |
| "Choose the toolkit type" heading | n/a | **testid needed: `toolkit-wizard-type-picker-heading`** (optional — URL check satisfies the observable) | n/a | carried forward unresolved from ELITEA-1868 AFS |
| **Toolkit detail header (name)** | `toolkit-detail-title` | existing | **on-automation/testids only** | `EditToolkit.jsx:418` — NEW to this case |
| **Configuration tab (icon-only)** | `toolkit-detail-configuration-tab` | existing | **on-automation/testids only** | `EditToolkit.jsx` — added PR #670 review round 1 (commit `0b61e8a2`) via the `tabProps` mechanism |
| **Indexes tab (icon-only, disabled)** | `toolkit-detail-indexes-tab` | existing | **on-automation/testids only** | `EditToolkit.jsx` — added PR #670 review round 1 (commit `0b61e8a2`), alongside the pre-existing `data-tour="toolkit-indexes-tab"` attribute in the same `tabProps` object |
| **Test Settings — model selector** | `model-selector-button`, `model-selector-name` | existing | **on-automation/testids only** | present, not asserted beyond non-empty visibility |
| **Test Settings — Tool dropdown (combobox)** | `toolkit-test-tool-select`, `toolkit-test-tool-select-combobox` | existing | **on-automation/testids only** | `TestToolSettings.jsx:128` — NEW to this case |
| **Tool dropdown option (dynamic, 16×)** | `[data-testid="select-option-{tool_key}"]` template | existing (shared) | **on-main ✓** | `SingleSelectMenuItem.jsx` — a pre-existing, already-promoted shared component |
| **List files param — Bucket Name** | `toolkit-test-param-bucket_name` | existing | **on-automation/testids only** | `CommonStringField.jsx`/`AnyOfPatternField.jsx` template `toolkit-test-param-{fieldKey}` |
| **List files param — Folder** | `toolkit-test-param-folder` | existing | **on-automation/testids only** | same template |
| **List files param — Include** | `toolkit-test-param-include` | existing | **on-automation/testids only** | same template (array-type field) |
| **List files param — Skip** | `toolkit-test-param-skip` | existing | **on-automation/testids only** | same template (array-type field) |
| **List files param — Recursive (checkbox)** | n/a | **testid needed: `toolkit-test-param-recursive`** | n/a | `CommonBooleanField.jsx`'s wrapper `<Box>` omits the `data-testid={...}` the sibling field-type renderers set — same naming convention, one gap in one renderer |
| **RUN TOOL button** | n/a | **testid needed: `toolkit-test-run-tool-button`** | n/a | `TestToolSettings.jsx`, `Button.BaseBtn` with no `data-testid` prop wired |
| Artifacts buckets heading | `artifacts-buckets-heading` | existing (ELITEA-1808) | **on-automation/testids only** | reused |
| Search buckets button | `artifacts-search-buckets-button` | existing | **on-main ✓** | reused |
| Bucket search input | `artifacts-bucket-search-input` | existing (ELITEA-1809) | **on-automation/testids only** | reused |
| Bucket row (dynamic) | `[data-testid="artifacts-bucket-row-{}"]` template | existing (ELITEA-1808) | **on-automation/testids only** | reused, `BUCKET_ROW` constant in `artifacts_page.py` |
| Bucket dot-menu button (dynamic) | `[data-testid="bucket-menu-{}-menu-button"]` template | existing (ELITEA-1808) | **on-automation/testids only** | used for cleanup only, not part of the case's own 39 steps |
| Bucket dot-menu "Delete" item | `bucket-menu-delete-menuitem` | existing (ELITEA-1817) | **on-automation/testids only** | used for cleanup only |
| Bucket delete-confirm dialog/button | `delete-confirm-dialog`, `delete-confirm-button` | existing (ELITEA-1817) | **on-automation/testids only** | used for cleanup only |
| Bucket header/breadcrumb label | `artifacts-breadcrumb-bucket-label` | existing (ELITEA-1824) | **on-automation/testids only** | reused |
| Empty-state label | `artifacts-empty-state` | existing | **on-main ✓** | reused |
| Empty-state "Upload files" button | `artifacts-upload-files-empty-state-button` | existing (ELITEA-1824) | **on-automation/testids only** | reused |

## Network Behavior
- **Toolkit-create doubles as bucket-create.** `POST /api/v2/elitea_core/tools/prompt_lib/399 →
  201 Created` is the ONLY mutating call observed for the entire create-and-save flow (steps
  17-20) — no separate `POST` to any `/artifacts/buckets/...` endpoint fires. This confirms the
  case's own objective text at the transport level: creating the Artifact toolkit IS what
  creates the bucket, server-side, as part of the same request.
- **RUN TOOL's execution is conversation-based, not a direct REST call.** Clicking RUN TOOL
  (step 30) triggers `POST /api/v2/elitea_core/conversations/prompt_lib/399 → 201` +
  `POST /api/v2/elitea_core/participants/prompt_lib/399/{toolkit_id} → 200` — the tool itself
  executes server-side within that ad-hoc conversation; no separate `list_files`-specific REST
  endpoint is called client-side. The result surfaces via the SAME WebSocket/polling mechanism
  regular chat responses use (consistent with `.agents/testing.md`'s "AI responses arrive over
  WebSocket ~2s after send" note — this run's actual result landed within ~3s of the click,
  well inside any reasonable wait timeout).
- **Bucket-delete URL-shape mismatch (root cause of #636), confirmed live during cleanup
  verification**: the UI's own DELETE call for a bucket is
  `DELETE /api/v2/artifacts/buckets/default/{project_id}?name={bucket_name}` (query-param
  shape, confirmed 200 OK) — DIFFERENT from `automation/api/client.py`'s
  `ArtifactAPI._buckets_url()`, which builds a path-segment shape
  (`/artifacts/buckets/default/{project_id}/{bucket_name}`, confirmed 404 per #636). Toolkit
  delete has no equivalent mismatch: both the UI and `ArtifactAPI._toolkits_url()` /
  `delete_toolkit()` hit `elitea_core/tool/prompt_lib/{project_id}/{toolkit_id}` and both return
  a clean `204 No Content`.

## Known Defects Found During Exploration

- **[INFO/CLARIFICATION] Bucket-field info tooltip activates on hover, case text says "click"**
  — filed as [#669](https://github.com/EliteaAI/elitea-testing-public/issues/669). Root cause
  (read live, `EliteaAI/EliteaUI` `automation/testids`): `src/[fsd]/shared/ui/tooltip/
  InfoTooltip.jsx` wraps the info icon in a plain MUI `<Tooltip>` with no `onClick` handler —
  MUI's default trigger is `mouseenter`/focus, not click. Content shown on hover is correct and
  matches the case's expected text exactly. Not a product defect (reverse-masking guard —
  hover IS the intended/working mode per source); the case's own step-15 wording is what's
  stale. Automation: use `.hover()`, not `.click()`, on the info-icon element (step 15).
- **[Root-cause lead, not a new ticket] Bucket-delete cleanup mechanism** — a comment was added
  to the pre-existing, OPEN [#636](https://github.com/EliteaAI/elitea-testing-public/issues/636)
  ("Artifact bucket cleanup fails silently — delete returns 404") documenting the EXACT URL-shape
  mismatch (query-param vs. path-segment) discovered while designing this AFS's own § Cleanup —
  this is directly load-bearing for the implementer: **do not use `ArtifactAPI.delete_bucket()`
  for this test's teardown until #636 is fixed** (see § Cleanup / § Network Behavior for the
  concrete evidence and the working alternative).
- **[MINOR, pre-existing, already filed] React "unique key prop" console warning** on the
  type-picker screen — [#656](https://github.com/EliteaAI/elitea-testing-public/issues/656),
  filed by the ELITEA-1868 analyst pass, confirmed to still fire on every load of
  `/toolkits/create` this run (steps 3-10). Not re-filed (dedup discipline); not gating; no
  other console error appeared anywhere else across the full 39-step run.

## Blocked Steps
None. All 39 case steps executed and verified end-to-end against the live system.

## Automation Hints
- Framework: Playwright + pytest (confirmed from `.agents/testing.md`).
- **Extend, don't duplicate, the ELITEA-1868 page objects**:
  - `automation/pages/toolkits_list_page.py` — no changes needed, all methods used as-is
    (`wait_for_page_load`, `click_create_toolkit`, `search`, `count_visible_cards`).
  - `automation/pages/toolkit_creation_page.py` — no changes needed for the Save path itself
    (`select_toolkit_type`, `fill_name`, `fill_field`, `is_save_enabled`); ADD a
    `save_creation(timeout=15000) -> int` method that clicks `save_button`, waits for the URL
    to match `**/toolkits/all/*`, and returns the parsed numeric toolkit ID from the URL (needed
    by both step 20's assertion and § Cleanup's teardown).
  - `automation/pages/toolkit_detail_page.py` — ADD `toolkit_title` as a new
    `LocatorDescriptor(testid="toolkit-detail-title")` class field (this page's own identity,
    not test-panel-specific) and a `get_toolkit_title() -> str` convenience method.
- **New page object needed**: `automation/pages/toolkit_test_settings_page.py` (models the
  TEST SETTINGS panel — steps 25-31, a sibling region of `/toolkits/all/{id}`, not a variant of
  the Configuration form `ToolkitDetailPage` already covers). Needs:
  - `tool_select` (`toolkit-test-tool-select`), `TOOL_OPTION` template =
    `[data-testid="select-option-{}"]`.
  - `TOOL_PARAM` template = `[data-testid="toolkit-test-param-{}"]` (covers `bucket_name`,
    `folder`, `include`, `skip`, and — once added — `recursive`).
  - `select_tool(tool_key: str)` — clicks `tool_select`, clicks `TOOL_OPTION.format(tool_key)`,
    waits for the parameters panel to render (wait on the FIRST expected `TOOL_PARAM` for that
    tool becoming visible, not network-idle — same rationale the ELITEA-1868 AFS gives for the
    type-picker's background config GETs: the panel renders before any background call settles).
  - `run_tool()` — clicks the RUN TOOL button (interim: `page.get_by_role("button", name="RUN
    TOOL")` until `toolkit-test-run-tool-button` is added; SWITCH to the testid immediately once
    the implementer adds it — do not leave the interim locator in merged code).
  - `wait_for_tool_result(timeout=15000) -> str` — waits for a new list item to appear in the
    center panel's message list and returns its text content (poll on the ✅/❌ prefix appearing,
    not a fixed sleep — WebSocket-backed per `.agents/testing.md`).
- **MUI field caveat** (same as every other toolkit/artifact form in this codebase): use
  `click()` + `press_sequentially()` for `toolkit-form-name-input` /
  `toolkit-field-bucket-input` — `fill()` does not reliably flip `formik.dirty`.
- **Card-click gotcha** (carried forward from ELITEA-1868, reconfirmed this run): do NOT locate
  the Artifact type card via text-matching — always `[data-testid="toolkit-type-card-artifact"]`.
- **Tool-chip state check**: assert `data-selected="true"` on all 16 `toolkit-tool-chip-*`
  elements, not just their count — a chip present but `data-selected="false"` would silently
  fail a naive count-only check while still failing the case's real "with checkmarks" intent.
- **Info-tooltip interaction**: `.hover()`, not `.click()` — see § Known Defects (#669). If a
  future `testId` prop is added to `InfoTooltip.jsx`'s Bucket-field call site, switch off the
  ambient/duplicated `data-info-tooltip` selector immediately (it currently matches 3 elements
  on this form and is NOT safe to use as-is without additional scoping).
- **Toolkit-ID capture for cleanup**: parse the numeric ID from the post-save URL
  (`/toolkits/all/{id}`) rather than trying to read it from the response body directly in the
  page-object layer — keeps the page object UI-only; if a fixture-level API create/delete path
  is preferred instead of the full UI flow for setup, `ArtifactAPI.create_artifact_toolkit()`
  already exists in `automation/api/client.py:1634` and returns the ID directly, but note this
  AFS's own 39 steps require driving the UI form (the case IS a UI-flow verification), so API
  creation should be reserved for the pre-test idempotent-cleanup helper only, never for the
  test body itself.
- **Do not use `ArtifactAPI.delete_bucket()` for teardown** — broken per #636, confirmed broken
  again live this session. Use the UI dot-menu Delete flow (`ArtifactsPage.open_bucket_menu` →
  `click_bucket_menu_delete_item` → `confirm_delete_bucket`, all pre-existing ELITEA-1817
  methods) instead — proven working live this session.
- Test isolation: per § Test Data, this test needs BOTH a pre-test idempotent-cleanup step AND a
  guaranteed (`finally`/fixture-teardown) post-test cleanup step, because it uses literal
  (non-randomized) names the case's own Preconditions mandate. This is a deliberate deviation
  from the "generate a random suffix" pattern every sibling artifact AFS uses for its OWN test
  data — do not "fix" it by randomizing `my-artifact-toolkit`/`new-bucket`, since the case text
  explicitly specifies these exact literal values as Test Data.

## Implementer Amendments (Phase 2/4 — ELITEA-1866 implementer pass)

Per the workflow skill's amend-in-PR rule — technique-level corrections discovered while
implementing, not scope changes. All five confirmed live against `http://localhost:5173`.

1. **`toolkit-detail-title` needs a polling wait, not a bare visibility check.** Immediately
   after Save navigates to `/toolkits/all/{id}`, the header briefly renders a generic "Edit
   Toolkit" placeholder before the toolkit's own data finishes loading — a bare
   `wait_for(state="visible")` + single `text_content()` read races this and intermittently
   reads the placeholder. Use `expect(toolkit_title_locator).to_have_text(name, timeout=...)`
   (auto-retrying) instead.
2. **Bucket-tooltip text needs whitespace normalization.** The AFS's § Concrete Handles
   transcription joins the bullet list with spaces; the live DOM's `textContent` uses `\n`
   between the intro sentence, "The bucket name must:", and each `•` bullet. Both represent the
   same content — collapse internal whitespace (`" ".join(text.split())`) before comparing, not
   a defect, a `textContent()`-vs-accessibility-tree formatting artifact.
3. **The TEST SETTINGS panel's center message list REPLACES its content, it does not
   append.** Confirmed live: the pre-run welcome message and the post-RUN-TOOL result both
   render as the SOLE child of the message-list container (`data-testid="chat-message-list"` —
   an EXISTING, generic, already-on-`automation/testids` testid reused by every chat surface in
   the app; no new testid needed here). A count-based "wait for N+1 messages" strategy (the
   pattern `ChatPage.wait_for_ai_response` uses) never resolves for this panel — the
   implementation instead polls on the ✅/❌ result prefix appearing via
   `expect(...).to_contain_text(re.compile(...))`.
4. **`create_artifact_toolkit()` lives on `ToolkitAPI`, not `ArtifactAPI`** (`automation/api/
   client.py:1634`, inside the `ToolkitAPI` class alongside `list_all_toolkits()`/
   `delete_toolkit()`) — this AFS's § Automation Hints mislabels its owning class. Behavior as
   described is otherwise accurate; only the class name needs correcting for future reference.
5. **Four locators are non-testid by deliberate, dispatch-sanctioned exception**, all
   encapsulated in page-object methods (never inline in the test file): `count_category_tabs()`
   (step 6, `get_by_role("button", name=...)` × the 12 confirmed labels), `count_config_tabs()`
   (step 24, `get_by_role("tab")`), and `get_bucket_info_tooltip_text()` (step 16,
   `get_by_role("tooltip")` — the tooltip's TRIGGER icon is fully testid'd per
   `toolkit-field-bucket-info-icon`; only reading the ephemeral, portaled MUI popper CONTENT
   uses role-based access, since threading a testid through the shared
   `TooltipMarkdownContent.jsx` markdown renderer would require wrapping it in a new DOM element
   — out of scope, high blast-radius for a component reused across every tooltip in the app).
   The first two match this AFS's own "OPTIONAL — satisfied by URL/role-count checks" carve-out
   for `toolkit-wizard-type-picker-heading`/`toolkit-detail-configuration-tab`/`-indexes-tab`;
   the third is the implementer's own judgment call under the same reasoning, flagged here for
   the reviewer's visibility rather than left silent.

   **RETRACTED — see item 6.** PR #670 review round 1 (fresh-session qa-engineer, CHANGES_REQUESTED)
   correctly rejected this framing: only the type-picker heading row in § Concrete Handles
   carries an explicit `(optional)` qualifier — the Configuration/Indexes tab rows and the
   tooltip-content gap do not, and "cost to thread a testid" (the "high blast-radius" reasoning
   above) is not the same as "genuinely unplaceable," which is the actual bar for a non-testid
   exception. All 4 gaps this item claimed were exceptions are real testid work orders and have
   now been closed — see item 6.
6. **PR #670 review round 1 fix (test-automation-engineer, implementer slot) — all 3 remaining
   non-testid handles closed with real testids**, added via `add-data-testid` on
   `EliteaAI/EliteaUI` `automation/testids` (commit `0b61e8a2`, merged with `origin/main` at
   `dfd0bcd9`):
   - `toolkit-detail-configuration-tab` / `toolkit-detail-indexes-tab` — added to
     `EditToolkit.jsx`'s tab config via the existing `tabProps` mechanism (the same shape
     already used for the Indexes tab's `data-tour` attribute). `ToolkitDetailPage.
     count_config_tabs()` rewritten as a 2-element testid presence check, not a `[role="tab"]`
     count.
   - `toolkit-field-bucket-info-tooltip-content` — a new opt-in `contentTestId` prop threaded
     through the shared `InfoTooltip` chain (`ToolBaseProperty` -> `StyledInputEnhancer` ->
     `InputBase` -> `InfoLabelWithTooltip` -> `InfoTooltip`), wired only at the Bucket field's
     call site. `InfoTooltip.jsx` wraps its `titleContent` in `<Box data-testid={contentTestId}>`
     ONLY when the caller passes the prop, so the other 2 `InfoTooltip` instances on this same
     form (Pgvector Configuration, Embedding Model) are unaffected — confirmed live both before
     and after the change: still exactly 3 `data-info-tooltip` icons total, only 1 carries the
     content testid. `ToolkitCreationPage.get_bucket_info_tooltip_text()` rewritten against the
     new `bucket_info_tooltip_content` `LocatorDescriptor`, no longer `get_by_role("tooltip")`.
   - `category-filter-tab` — a generic testid added directly to `CategoryFilter.jsx`'s category
     `Chip` (the shared component `GroupedCategory.jsx` wraps, also used by the Credential
     type-picker — discovered by source read during this fix, a fact the original dispatch
     framing didn't have). Named generically (not `toolkit-*`-scoped) per the shared-component
     testid ruling, since a toolkit-scoped name would mislabel the Credential type-picker's
     identical chips — same reasoning that already produced the generic `entity-card` precedent.
     `ToolkitCreationPage.count_category_tabs()` rewritten against the new `CATEGORY_TAB`
     template constant, no longer 12 hardcoded `get_by_role("button", name=...)` calls.

   Mechanical grep re-run clean after this fix (see PR #670 for the exact command + output).

---

## Adjustment 2026-08-27 — toolkit-detail redesign (issue #1815, GHA run 32931571484)

**Triage class: A — UI drift.** Not a product bug, not data pollution, not a promotion gap.
Every replacement handle below is present on **EliteaUI `origin/main`** as well as
`origin/automation/testids` (fresh `git fetch origin` run immediately before the grep; see
§ Adjusted Handles Reference). The drift reproduces identically on `http://localhost:5173`
(EliteaUI `automation/testids`, merged with `origin/main` at `53bbab9a`) as it does on
`dev.elitea.ai`, because the removal landed on `main` — so nothing here is env-specific.

### Reproduction (local, before any change)

```
cd automation && HEADLESS=true ../.venv/bin/pytest \
  tests/ui/toolkits/test_toolkit_creation_create_bucket_verify_list_files.py::TestToolkitCreationCreateBucketVerifyListFiles::test_create_artifact_toolkit_creates_bucket_verify_list_files \
  -v -p no:cacheprovider
…
tests/ui/toolkits/test_toolkit_creation_create_bucket_verify_list_files.py:543
E   playwright._impl._errors.TimeoutError: Locator.wait_for: Timeout 20000ms exceeded.
E     - waiting for get_by_test_id("toolkit-indexes-accordion") to be visible
============== 1 failed, 3 warnings, 2 rerun in 228.14s (0:03:48) ==============
```

Steps 1–23 pass unchanged (the run reached line 543). Steps 32–39 re-verified live and
also unchanged. **The drift is confined to Steps 24–31.**

### What actually changed in the product

The `EL-5947` redesign this AFS already documented (Indexes tab → accordion inside the
Configuration tab) has been superseded by a **further** redesign. Live-confirmed
2026-08-27 against a freshly-created `my-artifact-toolkit` (toolkit id 3481):

1. **`toolkit-indexes-accordion` no longer exists on any EliteaUI ref.** The Indexes
   surface is now a **right-hand side panel** inside the Configuration tab —
   `IndexesPanel.jsx`, root `data-testid="toolkit-indexes-panel"`, rendered by
   `ConfigurationTab.jsx` whenever the toolkit's tool schema exposes index tools
   (`shouldHideIndexesTab === false`). Its header reads "Indexes".
   Evidence: ![Step 24 — Configuration form + Indexes side panel, one hidden tab](https://github.com/EliteaAI/elitea-testing-public/releases/download/evidence/ELITEA-1866-step-24-detail-configuration-indexes-panel.png)
2. **`toolkit-detail-configuration-tab` is unchanged** — still the single `role="tab"`,
   `aria-selected="true"`, still not *displayed* (one-tab strip). The existing
   attached + selected assertion stands verbatim.
3. **A bare Artifact toolkit shows an indexing blocker, so the Indexes panel's *inner*
   handles do not render.** With no PgVector connection / Embedding Model configured
   (this case's exact state — the case never configures them), `indexingBlocker` is set
   and the panel renders only its banner ("Indexing is not available. Set a PgVector
   connection and an Embedding Model in the configuration to enable indexing.").
   `toolkit-indexes-count`, `toolkit-indexes-add-button` and
   `toolkit-indexes-empty-state` are all **absent** in this state — confirmed live.
   `toolkit-indexes-panel` is therefore the ONLY handle that honestly proves "the Indexes
   surface is reachable on the detail view" for this case, and it is the panel's own root.
4. **The TEST SETTINGS surface has LEFT the toolkit-detail view entirely.** `EditToolkit.jsx`'s
   `tabs` array now holds exactly ONE entry (`Configuration`) — the former `Test` entry
   (`display: 'none'`, empty content) is gone. Confirmed live on the detail view:
   `toolkit-test-empty-tool-select`, `toolkit-test-tool-select`,
   `toolkit-test-run-tool-button`, `chat-message-list`, `model-selector-*` — **all absent**,
   and `document.body.innerText` does not contain "Test Settings".
   **This is the load-bearing finding: repairing only Step 24 would have died again at
   Step 25.**
5. **The Test surface now lives at its own route**, `/toolkits/:tab/:toolkitId/test`
   (`RouteDefinitions.ToolkitTest` → `[fsd]/pages/toolkit/ToolkitTest.jsx`). The product's
   own route to it is the **`toolkit-test-button` ("Test") in the detail view's action bar**
   (`ToolkitForm.jsx`, rendered when `isDetailsActionBar && handleShowTest`; disabled while
   the form is dirty — enabled immediately after Save, confirmed live).
6. **The Test surface itself is a two-column "Test Settings | Results" panel**
   (`ToolkitTestPanel.jsx`). Everything the case asserts there survived with the SAME
   testids: `toolkit-test-empty-tool-select` (empty state), `toolkit-test-tool-select`,
   `select-option-{tool_key}` (11 options for an Artifact toolkit — index-only tools are
   excluded, the pre-existing #1075 observation, and the test already asserts
   `count > 0` + `list_files` presence rather than an absolute count),
   `toolkit-test-param-{bucket_name,folder,recursive,include,skip}`,
   `toolkit-test-run-tool-button`, `chat-message-list`.
   Evidence: ![Step 29-31 — /test route, List files params, Run Test, result](https://github.com/EliteaAI/elitea-testing-public/releases/download/evidence/ELITEA-1866-step-31-test-route-run-test-result.png)
7. **The RUN TOOL button's LABEL is now "Run Test"** (testid unchanged). Step-text and
   docstring wording only — no locator impact.
8. **The model selector renders `LLMModelSelector` in its `variant="field"` form**, which
   emits ONLY `model-selector-name`; `model-selector-button` belongs to the `ButtonGroup`
   variant and is **not rendered on this surface** (source: `LLMModelSelector.jsx`, the
   `if (variant === 'field')` early return — confirmed live, `model-selector-button` absent,
   `model-selector-name` = "Anthropic Claude 4.5 Sonnet").
9. **The pre-run welcome message was RELOCATED and REWORDED — it was NOT removed from
   the product.** *(Corrected 2026-08-27, fix round 1 on issue #1815; the earlier
   reading of this item claimed the observable was gone, and was false.)*
   It is true that `ToolkitTestResults.jsx:29` early-returns `null` while `messages` is
   empty, so the message left the **Results** column and `chat-message-list` does not
   exist until the first run completes. But that proves absence from ONE component, not
   from the surface. On EliteaUI `origin/main` (verified with a fresh `git fetch origin`)
   the same guidance renders from the **Test Settings** column's empty state:

   ```
   src/[fsd]/features/toolkits/ui/toolkit-test/ToolkitTestEmptyState.jsx:29   'Test toolkit'
   src/[fsd]/features/toolkits/ui/toolkit-test/ToolkitTestEmptyState.jsx:35   'Choose a tool from the list to configure parameters and run the test.'
   src/[fsd]/features/toolkits/ui/toolkit-test/ToolkitTestPanel.jsx:70        <ToolkitTestEmptyState … />
   ```

   That is the **same component** carrying `data-testid="toolkit-test-empty-tool-select"`
   — the handle Step 25 already asserts. The original string ("Welcome! Select a tool from
   the Test Settings panel and click 'RUN TOOL' to see the results here.") survives on
   `main` only in the unrelated indexes-chat helper
   (`src/[fsd]/features/toolkits/indexes/lib/helpers/indexChat.helpers.js:46`).

   **This is a KNOWN COVERAGE GAP CARRIED FORWARD, not a resolved item.** The assertion is
   not restored in this repair because the text has **no testid and no testid-bearing
   container** — both `Typography` nodes and both wrapping `Box` elements are bare, and
   `toolkit-test-empty-tool-select` sits on a **sibling** select control, not a parent — so
   there is no testid-only route to it today (`.agents/testing.md` § Locator policy: a
   missing testid is *work to do*, never a deleted observable). Adding the testid inside
   this repair was ruled against by the lead: a new testid is born on `automation/testids`
   and reaches EliteaUI `main` only via a human cherry-pick, so asserting it would make
   this spec **green on localhost and RED on dev.elitea.ai** — the exact deployed-env red
   card #1815 exists to clear; and adding it *without* a reference is barred by canon
   ruling #511. **elitea-testing-public#1857 owns the restoration** (testid + assertion
   together, promotion sequenced).

   **Transferable trap:** *"component X early-returns `null`"* proves an observable is
   absent from X, not from the surface. Grep the product for the **text** — a redesign
   usually parks it in the sibling component two lines away in the same panel.
10. **The result text is unchanged**: `✅ list_files (0.281s)` + `{'total': 0, 'rows': []}`,
    reachable via the existing `RESULT_MESSAGE_ITEM` scoped sub-selector's `text_content()`
    (verified live: the `li` `textContent` is
    `"EliteatoMessage…Thought for less than a second✅ list_files (0.281s){'total': 0, 'rows': []}"`).
    The result now additionally sits inside a collapsed `chat-answer-thought-accordion`, but
    `textContent` reads through it, so `wait_for_tool_result()` needs no change.

### Steps 32–39 — re-verified live, NO drift

`artifacts-buckets-heading`, `artifacts-search-buckets-button`,
`artifacts-bucket-search-input`, `artifacts-bucket-row-new-bucket`,
`artifacts-breadcrumb-bucket-label` (= `"new-bucket"`), `artifacts-empty-state`
(= `"No files in this bucket"`), `artifacts-upload-files-empty-state-button`
(= `"Upload files"`), and the `?bucket=new-bucket` URL — all confirmed present and correct.
The substring-collision caveat this AFS already records still applies: the "new" filter
returned `new-bucket`, `new-bucketautotest-buck1-800755` **and** a newly-accumulated
`dup-bucket-1867new-bucket`. The test's presence-based assertions absorb this correctly;
do NOT reintroduce a row-count assertion.

### Side channels

Only the already-filtered `#656` signature (React "unique key prop" in
`CategorySection.jsx`) fired across the whole live walk. No new console errors on the
detail view, the `/test` route, the run, or the Artifacts flow.

### Preserve-the-nature disposition

| Case step | Observable (FROZEN) | How it is reached/identified (CHANGED) |
|---|---|---|
| 24 | Configuration surface AND Indexes surface are both present on the detail view | `toolkit-indexes-accordion` → `toolkit-indexes-panel`; Configuration-tab assertion unchanged |
| — (new 24b) | *(no new observable — pure navigation)* | click `toolkit-test-button`, assert the `/test` URL |
| 25 | Test surface's tool-selection entry point is visible | unchanged (`toolkit-test-empty-tool-select`), now on the `/test` route |
| 26–28 | Tool list includes "List files"; selecting it sets the Tool combobox | unchanged |
| 28b | A non-empty model name is shown after tool selection | `model-selector-button`-or-raw-text-fallback → `model-selector-name` only |
| 29 | All 5 parameter fields + the run button are present | unchanged (label "RUN TOOL" → "Run Test" in step TEXT only) |
| 30–31 | Running the tool returns `{'total': 0, 'rows': []}` for the empty bucket | unchanged |

**Expected-result changes: ONE, and it is a strengthening, not a weakening — it needs the
lead's explicit nod before merge.** Step 28b currently reads
`if test_settings.model_selector_button.count() > 0: … else: <raw text locator>`. Live
evidence settles what that conditional was hedging: on this surface the button variant
never renders, so today the test always takes the `else` branch and asserts through a raw
`page.locator('text=/Model.*Anthropic|Model.*Claude|Model.*GPT/i')` — a locator-policy
violation sitting in the spec file. The repair makes the assertion **unconditional** against
`model-selector-name`. Nothing is dropped or weakened; a conditional check becomes a
mandatory one and a raw handle disappears. Recorded here because the rail requires any change
to *what* is verified to be visible and signed off, in either direction.

### Adjusted Handles Reference (PROVENANCE verified 2026-08-27, `cd ../EliteaUI && git fetch origin` first)

`origin/main` @ `cf648e9a` · `origin/automation/testids` @ `53bbab9a` (0 behind main).

| Element | testid | Change | PROVENANCE |
|---|---|---|---|
| Indexes side panel (root) | `toolkit-indexes-panel` | **NEW handle** — replaces `toolkit-indexes-accordion` | **on-main ✓** (`IndexesPanel.jsx:58`) |
| Indexes count `(N)` | `toolkit-indexes-count` | NOT usable for this case | on-main ✓ but **absent at runtime** — suppressed by the indexing blocker |
| Indexes "Add" button | `toolkit-indexes-add-button` | NOT usable for this case | on-main ✓ but **absent at runtime** — same reason |
| Indexes empty state | `toolkit-indexes-empty-state` | NOT usable for this case | on-main ✓ but **absent at runtime** — same reason |
| ~~Indexes accordion~~ | ~~`toolkit-indexes-accordion`~~ | **REMOVED from the product** | **absent on BOTH refs** (deliberate UI-team removal, issue #1616) |
| ~~Indexes tab~~ | ~~`toolkit-detail-indexes-tab`~~ | already removed by the prior redesign | absent on both refs |
| Configuration tab | `toolkit-detail-configuration-tab` | unchanged | **on-main ✓** (`EditToolkit.jsx:221`) |
| Detail action-bar "Test" button | `toolkit-test-button` | **NEW handle** — the route to the Test surface | **on-main ✓** (`ToolkitForm.jsx:554`) |
| Test surface — empty-state tool select | `toolkit-test-empty-tool-select` | unchanged (moved route) | **on-main ✓** (`ToolkitTestEmptyState.jsx:39`) |
| Test surface — Tool combobox | `toolkit-test-tool-select` | unchanged (moved route) | **on-main ✓** (`ToolkitTestSettings.jsx:53`) |
| Test surface — run button | `toolkit-test-run-tool-button` | unchanged testid, label now "Run Test" | **on-main ✓** (`ToolkitTestSettings.jsx:96`) |
| Test surface — model name | `model-selector-name` | now the ONLY model handle here | **on-main ✓** (`LLMModelSelector.jsx:105`, field variant) |
| Test surface — model button | `model-selector-button` | **not rendered on this surface** | on-main ✓ but belongs to the ButtonGroup variant only |
| Tool dropdown options | `select-option-{tool_key}` | unchanged | **on-main ✓** |
| Tool params | `toolkit-test-param-{bucket_name,folder,recursive,include,skip}` | unchanged; **`recursive` now HAS its testid** (the AFS's old `testid needed` gap is closed by the redesign — `CommonBooleanField.jsx:28`) | **on-main ✓** |
| Result message list | `chat-message-list` | unchanged; absent until the first run completes | **on-main ✓** |

**No `testid needed:` rows. No `add-data-testid` work. No promotion-gap risk** — every
handle this repair introduces is already on EliteaUI `main`, so the fixed test is green
locally AND on the deployed DEV env that filed this card.

### TMS case-text drift (ELITEA-1866 — the case text is now stale in 5 places)

The case text should be updated to match the product. Recommended wording:

| # | Current | Should read |
|---|---|---|
| 24 | "Verify 'Configuration' and 'Indexes' tabs are shown at the top" / "Both tabs are present" | "Verify the Configuration form is shown with the Indexes panel beside it on the toolkit detail view" / "The Configuration form and the Indexes panel are both shown" |
| *(new)* | — | Insert a step between 24 and 25: "Click the 'Test' button in the toolkit's action bar" / "The Test Toolkit view opens at `/toolkits/all/{id}/test`" |
| 25 | "Verify the 'TEST SETTINGS' panel is visible on the right side with model selector, Tool dropdown, and welcome message" | "Verify the Test Toolkit view shows a 'Test Settings' column with a 'Select Tool' control and the guidance message 'Choose a tool from the list to configure parameters and run the test.', beside a 'Results' column" — the model selector appears only AFTER a tool is chosen; the guidance message was **relocated and reworded**, not removed (it now renders from the Test Settings column's empty state, `ToolkitTestEmptyState.jsx:29,35`, instead of the Results column). **The requirement STAYS in the case — only its wording tracks the product.** |
| 26 | "In the 'TEST SETTINGS' panel click the 'Tool' dropdown" | "In the Test Settings column click 'Select Tool'" |
| 27 | "Verify the tool list shows all available tools including 'List files'" | "Verify the tool list shows the toolkit's runnable tools including 'List files'" — index-only tools are excluded by design (11 of 16 for an Artifact toolkit) |
| 29 | "…and 'RUN TOOL' button" | "…and the 'Run Test' button" |
| 30 | "Click the 'RUN TOOL' button" | "Click the 'Run Test' button" |

The `automation_test_id` is **unchanged** (same test, same dotted path).

### Implementer note (2026-08-27 repair pass, issue #1815)

Two technique-level facts discovered while building the adjustment above. Neither
changes what the case verifies.

1. **`TOOL_RUN_TIMEOUT` was raised 15_000 -> 60_000.** The first repair run reached
   Step 31 (so Steps 24/24b/25-30 were correct) and then timed out waiting for the
   `[✅❌]` result prefix: the assistant message item was present but EMPTY
   (`"EliteatoMessageless than a minute ago"`, Copy button disabled) — the signature
   of a turn still generating, not of a failed or missing result. RUN TOOL is an
   LLM-mediated conversation turn (this AFS's own § Network Behavior: it posts a
   conversation + participant and the tool executes server-side inside it), so the
   budget must cover the model's turn, not the tool's own ~0.3s. 15_000 was an
   outlier against this suite's 30-120s norms for live LLM waits; the sibling
   `test_credential_usage_in_toolkit_flows.py` uses 20_000 and its own comment
   already warns that is tight. At 60_000 the run passed in 91.89s with 0 reruns and
   the assertions byte-identical — `list_files` and `{'total': 0, 'rows': []}` both
   read off the real system's real result. Classification: infrastructure/timing.
   Nothing was weakened; only the wait budget changed.
2. **The dead `EXPECTED_WELCOME_MESSAGE` constant was removed from the spec.** Its
   literal text no longer renders anywhere on this surface — per § Adjustment item 9 the
   guidance message was **relocated and reworded** into `ToolkitTestEmptyState.jsx` — so
   the constant matched nothing and had no caller. *(Corrected 2026-08-27, fix round 1:
   the earlier wording of this note justified the removal with the false claim that the
   message "no longer renders in any form". The removal stands; the reason did not.)*
   The message itself is a **live coverage gap owned by #1857**, not a deleted observable.
   The shared page object's `get_welcome_message_text()` was deliberately left in place —
   it lives in a file three sibling specs import, removing it would be a non-additive
   change to shared code, and #1857 is expected to use it again once the empty state
   carries a testid. Its own docstring still describes the OLD Results-column message and
   is stale; correcting it is left to #1857 rather than widened into this repair.

### Status after adjustment

**ready-for-automation (repair)** — class A drift, fully characterised, all replacement
handles on `main`, no new testids required, no product defects found, nothing masked.

---

## Adjustment 2026-09-09 — tool-result serialization drift (issue #2066, GHA red at line 744)

**Triage class: A (product render drift)** for the failing assertion, **plus a class-D
robustness finding** on the Artifacts navigation path (§ Teardown / Step 32 below) and
**one new product defect** ([#2073](https://github.com/EliteaAI/elitea-testing-public/issues/2073)).

Analyst live walk 2026-09-09, `http://localhost:5173`, project `Private` / 399,
`EliteaAI/EliteaUI@automation/testids` `6d285a00` (merged with `origin/main` `04c22cdd`).
Case Steps 20–39 were re-executed against the real system; nothing was simulated,
stubbed or injected.

### 1. What drifted — Step 31's tool-result serialization

The **observable is unchanged and still correct**: running `List files` against the
just-created bucket returns an EMPTY result. What changed is only how that result is
**serialized into the DOM**.

| | Payload as it reaches the assertion |
|---|---|
| **Before** (pinned by the test, line 744) | `{'total': 0, 'rows': []}` — Python `repr`, single quotes, compact |
| **Now** (live 2026-09-09) | `{   "total": 0,   "rows": [] }` — pretty-printed JSON |

**Mechanism** (source-confirmed, not inferred):
`EliteaUI/src/[fsd]/features/toolkits/lib/helpers/toolkits.helpers.js` →
`prettifyToolkitMessage` (line 247). A tool message that is *exactly* a JSON object
(`/^(\{[\s\S]*\})$/`) is `JSON.parse`d and re-emitted as a fenced block —
``return `\`\`\`json\n${JSON.stringify(parsed, null, 2)}\n\`\`\``;`` (line 266). A
Python-repr string is not valid JSON, so it used to fall through the `catch` and render
raw. It now takes the pretty-print path, i.e. **the tool result reaching the UI is now
valid JSON**. The helper is old; the moving part is upstream serialization.

### 2. Live ground truth (verbatim capture, 2026-09-09)

Captured from the result message item — `[data-testid="chat-message-list"] li.MuiListItem-root`,
the exact locator `ToolkitTestSettingsPage.wait_for_tool_result()` reads:

```
textContent  (what wait_for_tool_result returns — NOTE: NO newlines)
"EliteatoMessageless than a minute agoThought for less than a secondmy-artifact-toolkit: list_files✅ list_files (0.192s) {   \"total\": 0,   \"rows\": [] }"

innerText    (what a human sees on screen)
"Elitea\nto\nMessage\nless than a minute ago\nThought for less than a second\nmy-artifact-toolkit: list_files\n\n✅ list_files (0.192s)\n\n {\n   \"total\": 0,\n   \"rows\": []\n }"

the <pre> element only
  .textContent -> " {   \"total\": 0,   \"rows\": [] }"
  .innerText   -> " {\n   \"total\": 0,\n   \"rows\": []\n }"
```

**Why the two disagree, and why it matters to the repair:** the payload renders inside a
`<pre>`/`<code>` fenced block whose syntax highlighter emits one element per line with **no
newline text nodes**, so `text_content()` collapses the block — each line's two-space
indent survives as the run of spaces you see (`{   "total"`). The assertion never sees the
newlines. Any repair that assumes a `\n`-formatted payload in `result_text` is wrong.

Evidence: ![Step 31 — List files returns an empty result, rendered as pretty-printed JSON](https://github.com/EliteaAI/elitea-testing-public/releases/download/evidence/ELITEA-1866-step31-list-files-result.png)
(local: `ELITEA-1866-step31-list-files-result.png`)

### 3. Replacement observable for Step 31 — RECOMMENDED

**Parse the payload out of the result text and assert on the parsed structure.** This is
the only option that survives a serialization change in *either* direction, and it is
**stronger than the assertion it replaces on every axis that matters** — *position* (the
old pin matched anywhere in `result_text`, chat-wrapper prose included; this is anchored
to the payload after the LAST ✅/❌ marker), *extra or renamed keys* (whole-payload
equality rather than a fragment), and *a payload that stops rendering at all* (a loud
failure rather than a silent miss) — so it needs no expected-result sign-off.

**Where it is NOT stronger, stated rather than glossed** (raised at review of PR #2080):
Python dict equality compares values, not types, so `{"total": False, "rows": []}` and
`{"total": 0.0, "rows": []}` both compare equal to `{"total": 0, "rows": []}`, where the
byte-for-byte substring pin discriminated them. A row count will not be emitted as a bool
or a float, so no coverage that matters is lost — but the claim is "stronger where it
counts", not "strictly stronger".

Shape (page-object method — the regexes are module/class constants, the spec calls the
method; no locator changes, no new testid):

```python
# ToolkitTestSettingsPage — new method, e.g. parse_tool_result_payload(result_text)
_RESULT_MARKER_RE = re.compile(r"[✅❌]")          # same markers wait_for_tool_result polls on
_RESULT_PAYLOAD_RE = re.compile(r"(\{.*\})\s*$", re.S)

tail = _RESULT_MARKER_RE.split(result_text)[-1]    # drop the chat wrapper + any prose braces
m = _RESULT_PAYLOAD_RE.search(tail)
assert m, f"No result payload found after the ✅/❌ marker in: {result_text!r}"
try:
    payload = json.loads(m.group(1))               # pretty-printed JSON (live today)
except ValueError:
    payload = ast.literal_eval(m.group(1))         # Python-repr (the pre-drift form)
```

Then Step 31 asserts:

```python
assert "list_files" in result_text                 # UNCHANGED
assert payload == {"total": 0, "rows": []}, (      # was: "{'total': 0, 'rows': []}" in result_text
    f"Expected an empty result for the just-created bucket, got: {payload!r}"
)
```

**Verified by the analyst against all four shapes** (`../.venv/bin/python`, 2026-09-09):

| Input | Parsed | `== {"total": 0, "rows": []}` |
|---|---|---|
| live pretty-JSON (verbatim capture above) | `{'total': 0, 'rows': []}` | **True** |
| pre-drift Python-repr | `{'total': 0, 'rows': []}` | **True** |
| prose braces before the ✅ marker | `{'total': 0, 'rows': []}` | **True** (marker split drops them) |
| non-empty result `{"total": 1, "rows": [{"name": "a.txt"}]}` | `{'total': 1, 'rows': [{'name': 'a.txt'}]}` | **False** ✓ correctly fails |

**What it catches:** a non-empty bucket (`total > 0` or `rows` populated), a renamed or
missing key, a payload that stops being a mapping, a result that never renders. **What it
does not catch:** a change in *where* the payload renders — but that surfaces loudly as
"No result payload found", which is the correct failure, not a silent pass.

**SHIPPED AS (implementer, 2026-09-09 — amends the "page-object method" line
above):** the parser lives in **`automation/utils/toolkit_result_payload.py`**
(`parse_tool_result_payload`), not on `ToolkitTestSettingsPage`. Same logic,
same regexes, same JSON-then-`literal_eval` order; only the *home* differs.
Reason: the function is pure and browser-free, so a `utils/` module is directly
importable by a unit test with no `page`, and the four shapes the analyst
verified by hand are now **pinned in CI** by
`automation/tests/unit/test_toolkit_result_payload.py` (plus a fifth: a result
with no payload at all raises loudly and echoes the raw text). Repo precedent
for the shape: `utils/toolkit_output.py` + `tests/unit/test_toolkit_chat_error_oracle.py`.
The spec's expected value is the module constant `EMPTY_LIST_FILES_RESULT`.
No locator changed; no page object changed.

**Rejected alternatives, recorded so they are not re-proposed:**
- *Whitespace/quote-normalizing string compare* — survives this drift but not the next
  one (key reordering, added indentation inside `rows`), and keeps asserting on
  presentation instead of data.
- *Read the `<pre>` element directly* — the fenced block carries **no testid** and lives
  in the shared markdown renderer, so it is not testid-addressable, and it disappears
  entirely if serialization ever reverts to Python-repr (`prettifyToolkitMessage`'s
  `catch` path). Fails the "either direction" requirement.
- *`assert payload["total"] == 0 and payload["rows"] == []`* — tolerant of a future added
  key, but that is a **relaxation** of the current full-payload pin and therefore needs
  explicit sign-off under the preserve-the-nature rail. Not recommended; use `==`.

### 4. Steps 32–39 — re-executed live, NO observable drift

Every step after the failure point was walked live (they never executed in the red run).
All handles and all expected results hold:

| Step | Handle | Live result 2026-09-09 |
|---|---|---|
| 32 | `page.goto("/artifacts")` | reaches the page — **but see § 5, the wait is the problem** |
| 33 | `artifacts-search-buckets-button` → `artifacts-bucket-search-input` | ✓ opens |
| 34 | `artifacts-bucket-search-input` | value `"new"` ✓ |
| 35 | `artifacts-bucket-row-*` | **3** rows (`dup-bucket-1867new-bucket`, `new-bucket`, `new-bucketautotest-buck1-800755`) — `>= 1` ✓ |
| 36 | `artifacts-bucket-row-new-bucket` | count **1** ✓ (exact-testid match — the substring colliders above do not inflate it) |
| 37 | click the row | URL → `http://localhost:5173/artifacts?bucket=new-bucket` ✓ |
| 38 | `artifacts-breadcrumb-bucket-label` | `"new-bucket"` ✓ |
| 39 | `artifacts-empty-state` / `artifacts-upload-files-empty-state-button` | `"No files in this bucket"` / `"Upload files"` ✓ |

Evidence: ![Steps 38-39 — new-bucket selected, empty-bucket state](https://github.com/EliteaAI/elitea-testing-public/releases/download/evidence/ELITEA-1866-step39-empty-bucket-state.png)
(local: `ELITEA-1866-step39-empty-bucket-state.png`)

**Verdict: Steps 32–39 need no assertion changes.** The repair to line 744 will not die
at Step 39.

### 5. Teardown / Step 32 — REAL drift, not a knock-on of the failed mid-test state

The run logged `Bucket cleanup for 'new-bucket' failed (continuing): Navigate to Artifacts
— Timeout 15000ms exceeded` **twice**. Confirmed from the run's own allure attachment
(`reports/allure-results/929e3607-…-attachment.txt`, both hits at
`test_toolkit_creation_create_bucket_verify_list_files.py:209`): the two calls are the
**pre-test** cleanup (line 272) and the **post-test** cleanup (line 832). The pre-test call
runs against a pristine page state before any test step — **so this is not a knock-on of
the mid-test failure; it fails on a clean start too.**

**Mechanism — the #1847 `networkidle` class, third confirmed site.**
`ArtifactsPage.navigate_to_artifacts()` → `wait_for_page_load(15000)` →
`BasePage.wait_for_network(15000)` → `page.wait_for_load_state("networkidle", 15000)`.
`networkidle` needs 500 ms of zero connections; the app holds a persistent
`/socket.io/` poll open, and the Artifacts landing fires a single **unpaginated**
bucket-list request that this project cannot answer inside 15 s.

Measured live, project 399 (**1217 buckets**):

| Observation | Value |
|---|---|
| `GET /artifacts/s3/?project_id=399&format=json` (backend healthy) | **43.8 s**, 200 OK |
| time from `goto('/artifacts')` to the first `artifacts-bucket-row-*` (healthy) | **12.4 s** / **15.2 s** (two loads) |
| same, backend under load | 502 / 503, list never rendered inside 80 s |
| `wait_for_page_load` budget | **15 000 ms** |

So the 15 s budget sits **at or below the observed floor** — it fails deterministically
whenever the backend is anything but fast, which is why it fired on both cleanup calls.

**This is a live landmine for Step 32.** Step 32 calls the *same*
`artifacts_page.navigate_to_artifacts()` **unguarded** (cleanup swallows exceptions;
Step 32 does not). A repair that fixes only line 744 will hand the next red to Step 32.

**Recommended fix (class D — robustness only, no assertion touched):** apply #1847's own
prescription — wait on what the caller actually needs, not on network silence. In
`ArtifactsPage.navigate_to_artifacts()`, wrap the navigation in an explicit wait for the
bucket-list response and drop the `networkidle` wait from that path:

```python
BUCKET_LIST_TIMEOUT = 60_000   # measured 12.4-43.8s live; 15_000 is below the floor

with self.page.expect_response(
    lambda r: "/artifacts/s3/" in r.url and r.status == 200,
    timeout=BUCKET_LIST_TIMEOUT,
):
    super().navigate("/artifacts")
self.page.get_by_test_id("artifacts-buckets-heading").wait_for(state="visible", timeout=...)
```

Why the response and not a bucket row: it is correct for a genuinely-empty project too,
where no row will ever appear — and it is immune to defect #2073's false empty state
(below), which makes the empty-state element useless as a settle signal.

**SHIPPED AS (implementer, 2026-09-09):** exactly this, scoped to
`ArtifactsPage.navigate_to_artifacts()` only — `expect_response` **wraps** the
`super().navigate("/artifacts")` call (it cannot be applied after the fact),
then `expect(self.buckets_heading).to_be_visible(...)` (the class-level
`LocatorDescriptor`, not the inline `get_by_test_id` `wait_for_page_load` uses).
The two budgets are class constants: `BUCKET_LIST_RESPONSE_TIMEOUT = 60_000`
and `BUCKETS_HEADING_TIMEOUT = 15_000`. `ArtifactsPage.wait_for_page_load()` and
`BasePage.wait_for_network()` are **untouched** — `wait_for_page_load` has ~14
direct spec callers passing their own budgets (`COLD_PAGE_LOAD_TIMEOUT`,
`NAVIGATION_TIMEOUT`), and the wider sweep was out of scope for this card.

Measured after the change (2026-09-09, same machine, same dev server): Step 32
took **18.3 s** — it now completes where the old 15 s budget could not — and the
pre-test bucket cleanup, which had timed out on both of the red run's calls, ran
to completion in 35.4 s and actually deleted the stale `new-bucket`. Whole spec:
**115.71 s green, 0 reruns** (vs 194.97 s red).

**Blast radius — a lead/implementer call, flagged not decided here.**
`ArtifactsPage.wait_for_page_load()` is shared; the precedent (settings-w09,
`AdminUsersPage.ensure_team_project_selected`) is that removing a `networkidle` wait made
the suite both *more stable and ~56 s faster*, but the change should be scoped to
`navigate_to_artifacts()` unless the lead wants the wider sweep.

**Does it accumulate `new-bucket` rows in the shared env? No — but it does leave one
behind, permanently.** Bucket names are unique per project, so the failure leaves exactly
**one** stale `new-bucket`, not a growing pile; each subsequent run re-uses or re-creates
that same name. A stale `artifacts-bucket-row-new-bucket` **was present in project 399 at
the start of this analysis** (left by the red run) and is still there — the pre-test
cleanup that should remove it is the very call that times out. Confirmed harmless to the
case's own steps: the stale bucket is EMPTY, so Steps 36–39 pass against it unchanged, and
Step 36's `count_bucket_rows("new-bucket")` matches the **exact** testid, so the
substring-colliding neighbours (`dup-bucket-1867new-bucket`,
`new-bucketautotest-buck1-800755`) do not inflate it. The wider 1217-bucket accumulation
is the pre-existing, still-OPEN [#636](https://github.com/EliteaAI/elitea-testing-public/issues/636).

### 6. New product defect found during this walk — #2073 (non-blocking)

[#2073](https://github.com/EliteaAI/elitea-testing-public/issues/2073) — while the bucket
list is loading, the Artifacts **main panel** renders the terminal empty state
**"No buckets created yet"** with a "+ Create" CTA and `Buckets: 0  Size: 0B`, while the
**left panel** simultaneously renders skeleton loaders. Sampled DOM timeline from a fresh
`goto('/artifacts')`:

```
ms=0       empty-state-title="No buckets created yet" | role=progressbar: false | bucket rows=0
ms=12428   empty-state-title=null                     | role=progressbar: false | bucket rows=1217
```

![Left panel skeletons vs main panel "No buckets created yet"](https://github.com/EliteaAI/elitea-testing-public/releases/download/evidence/ELITEA-1866-artifacts-false-empty-state-during-load.png)
(local: `ELITEA-1866-artifacts-false-empty-state-during-load.png`)

Filed as a **sibling** of #1773 (same pattern, different surface), not a duplicate.
It does **not** block this case — Steps 32–39 all pass once the list resolves — but it is
why the empty state must not be used as the navigation settle signal in § 5.

### 7. Preserve-the-nature disposition

| Case step | Observable (FROZEN) | How it is reached/identified (CHANGED) |
|---|---|---|
| 31 | The result references `list_files` **AND** the result for the just-created bucket is EMPTY | substring match on a Python-repr string → parse the payload (JSON, then Python-repr fallback) and compare the parsed structure to `{"total": 0, "rows": []}` |
| 32 | *(no observable — pure navigation)* | `networkidle`(15 s) → explicit wait on the `GET /artifacts/s3/` response (60 s) |
| 33–39 | unchanged | unchanged |

**Expected-result changes: NONE.** Step 31 verifies exactly what it verified before —
`list_files` is referenced and the result is empty. The comparison moves from a substring
match on one serialization to structural equality on the parsed payload, which is
**stronger on every axis that matters** — position, extra/renamed keys, and a payload
that stops rendering (see § 3 for the one axis it does not discriminate, int-vs-bool/
float, which the product will not emit for a row count); nothing is dropped, relaxed,
made conditional, or lowered. No
`expect.soft()`, no skip, no weakened assertion. Step 32's change is a wait, not an
assertion.

### 8. Handles Reference (PROVENANCE verified 2026-09-09, `cd ../EliteaUI && git fetch origin` first)

`origin/main` @ `04c22cdd` · `origin/automation/testids` @ `6d285a00`.

| Element | testid | Change | PROVENANCE |
|---|---|---|---|
| Result message list | `chat-message-list` | **unchanged** — the drift is inside the message, not in the handle | **on-main ✓** |
| Test surface — run button | `toolkit-test-run-tool-button` | unchanged | **on-main ✓** |
| Test surface — empty-state tool select | `toolkit-test-empty-tool-select` | unchanged | **on-main ✓** |
| Tool dropdown option | `select-option-list_files` | unchanged | **on-main ✓** |
| Tool params | `toolkit-test-param-{bucket_name,folder,recursive,include,skip}` | unchanged, all 5 present live | **on-main ✓** |
| Buckets heading | `artifacts-buckets-heading` | unchanged | **on-main ✓** |
| Bucket search icon | `artifacts-search-buckets-button` | unchanged | **on-main ✓** |
| Bucket search input | `artifacts-bucket-search-input` | unchanged | **on-main ✓** |
| Bucket row (dynamic) | `artifacts-bucket-row-{name}` | unchanged | **on-main ✓** |
| Bucket breadcrumb | `artifacts-breadcrumb-bucket-label` | unchanged | **on-main ✓** |
| Empty-bucket state | `artifacts-empty-state` | unchanged | **on-main ✓** |
| Upload-files empty-state button | `artifacts-upload-files-empty-state-button` | unchanged | **on-main ✓** |

**No `testid needed:` rows. No `add-data-testid` work. No new locators of any kind — the
repair is a text-parsing change plus a wait change. No promotion gap:** every handle is on
`main`, so the repaired test is green locally and on the deployed DEV env that filed #2066.

### 9. TMS case-text drift

**None from this adjustment.** Case step 31's expected result is *"Result is displayed"* —
the payload-shape pin is this suite's own Axis-2 strengthening (§ Coverage Map), not case
text, so no `onetest-ai-tm-Elitea` edit is owed for the serialization change.
`automation_test_id` is unchanged.

### Status after adjustment

**ready-for-automation (repair)** — class A drift on Step 31 fully characterised with
verbatim live evidence and a bidirectionally-verified replacement; class D robustness fix
specced for Step 32 / teardown; Steps 32–39 re-verified live with no observable drift; one
new non-blocking product defect filed (#2073); every handle already on `main`; nothing
weakened, nothing masked.

---

## Adjustment 2026-10-07 — `list_files` tool response schema grew a `truncated` key (issue #2401, GHA run 37585133621)

**Triage class: A (product render/schema drift)** — the same lineage as the #2066
serialization drift above, one layer deeper: this time the *shape* of the tool's own
response grew, not just its text encoding.

### 1. Ground truth before diagnosis

`sync-base-branches` Part 1 had already fast-forwarded `automation/factory` to `main`
this session (confirmed by the lead; no conflicts, imports/collection verified) before
this repair started. `cd ../EliteaUI && git fetch origin` run before any frontend-source
read (see § 3 below).

### 2. Reproduction (DEV, clean process, before any change)

```
cd automation && HEADLESS=true ../.venv/bin/pytest \
  tests/ui/toolkits/test_toolkit_creation_create_bucket_verify_list_files.py::TestToolkitCreationCreateBucketVerifyListFiles::test_create_artifact_toolkit_creates_bucket_verify_list_files \
  -v -p no:cacheprovider
…
tests/ui/toolkits/test_toolkit_creation_create_bucket_verify_list_files.py:780 (pre-fix line 771)
E   AssertionError: Expected an empty result for the just-created bucket, got:
    {'total': 0, 'rows': [], 'truncated': False}
    (raw: 'EliteatoMessageless than a minute agoThought for less than a second'
    'my-artifact-toolkit: list_files✅ list_files (0.209s) {   "total": 0,'
    '   "rows": [],   "truncated": false }')
1 failed
```

Identical to the CI failure reported on issue #2401 (run 37585133621, commit `fdc2d37`,
branch `main`). Reached Step 31 cleanly — Steps 1–30 and the pre-test cleanup all passed
on this run, confirming the failure is isolated to this one assertion, same as the CI
report.

### 3. What actually changed — and what did NOT

The **observable is unchanged and still correct**: `list_files` against the
just-created, never-uploaded-to `new-bucket` returns an empty listing — `total: 0`,
`rows: []`. What changed is that the tool's own response payload now carries a
**third key**, `truncated: False`, that did not exist before.

This is **not** a presentation/serialization artifact like #2066 (that one was JSON vs.
Python-repr of the *same* two keys) — it is a genuine addition to the business payload
the `list_files` tool returns. Confirmed by comparing against the plain REST surface for
the same operation, which carries no such key:

```
GET /api/v2/artifacts/artifacts/default/{project_id}/{bucket}   (OpenAPI-documented,
  dev.elitea.ai/shared/openapi/?all=true — "List Artifacts")
→ {"retention_policy": {...}, "total": 1, "rows": [{"name": "...", "size": "...", "modified": "..."}]}
  — no `truncated` key, confirmed live against an existing non-empty bucket.

GET /api/v2/artifacts/buckets/default/{project_id}
→ {"total": 37, "rows": [...]}   — no `truncated` key either.
```

So `truncated` is specific to the `list_files` **tool's** own response shape (it runs
server-side inside an ad-hoc conversation, per this AFS's own § Network Behavior — there
is no direct REST endpoint for it to inherit a schema from), not something the generic
artifact-listing REST surface exposes. Read as a pagination-style flag ("were there more
results than were returned") rather than a presentational choice, it is the kind of field
a listing tool naturally grows once it supports `skip`/`include`-style limiting — which
this tool's own TEST SETTINGS parameter panel already exposes (Step 29: Bucket Name,
Folder, Recursive, Include, Skip).

### 4. Is `False` ever wrong here? — checked, not assumed

Per `.agents/role-overrides.md`'s spirit (verify a contract before accepting a new field
as benign, don't just wave it through): `truncated: False` is the **only value that can
ever be correct** for this exact case state — a bucket that has never had anything
uploaded to it has nothing to truncate, with or without a `skip`/`limit`. There is no
reading of this run's live evidence (payload parses cleanly, `total: 0`, `rows: []`,
`truncated: False`, all internally consistent) that suggests the flag is reporting a real
truncation falsely, or that the field is dead/always-false regardless of state — both of
which would need the opposite classification (B, a new product bug) rather than A. No
regression is hiding behind this: the case's own observable (nothing to list, confirmed
visually in Steps 32–39's empty-bucket state) and the new field agree.

### 5. Preserve-the-nature disposition

| Case step | Observable (FROZEN) | How it is reached/identified (CHANGED) |
|---|---|---|
| 31 | The result references `list_files` **AND** the result for the just-created bucket is EMPTY | `EMPTY_LIST_FILES_RESULT` widened from `{"total": 0, "rows": []}` to `{"total": 0, "rows": [], "truncated": False}` — same **full-payload `==` equality** as the #2066 repair, now pinning the schema's third key at its only-correct value |

**Expected-result changes: NONE — and this is a strengthening, not a relaxation,**
stated explicitly because adding a key to the expected literal could be misread as
loosening the check. It is the opposite: the comparison stays exact dict equality (no
subset check, no `.get()`-with-default, no key ignored), and now ALSO fails if
`truncated` were ever anything but `False` for this bucket state — a case the pre-fix
2-key constant could not detect at all (it never looked at the key). Nothing is dropped,
made conditional, or compared more loosely than before. The rejected tolerant
alternative — asserting `payload["total"] == 0 and payload["rows"] == []` while ignoring
any other key — was considered and set aside for the same reason the AFS's #2066 section
already rejected it: it stops discriminating a future wrong value on a key the test does
look at, which is a real loss of coverage this widen-the-literal fix does not take.

### 6. Handles Reference — unchanged

No locator touched. `truncated` is a payload *value*, read by the same
`parse_tool_result_payload()` call already in place — the parser needs no change (its
own unit pins, `tests/unit/test_toolkit_result_payload.py`, assert against fixed
input/output pairs that never included this key and are unaffected). Confirmed by
re-running that suite unmodified — see implementer gate evidence.

### 7. TMS case-text drift

**None.** Case step 31's expected result is *"Result is displayed"* — same reasoning the
#2066 adjustment already recorded: the payload-shape pin is this suite's own Axis-2
strengthening, not case text, so no `onetest-ai-tm-Elitea` edit is owed for the value.
`automation_test_id` is unchanged. (A TMS PR is still raised per this skill's standard
two-PR output, to update `automation_pr` on the case file — see § Report below.)

### 8. Gate evidence

3 separate, consecutive, clean-process invocations against DEV — see the implementer's
Run Report / PR body for the pasted output of all three.

### Status after adjustment

**ready-for-automation (repair)** — class A schema drift on Step 31, confirmed via a live
A/B against the plain REST artifact-listing surface (which carries no `truncated` key,
ruling out a generic serialization change) and against the case's own empty-bucket
observable (Steps 32–39, re-verified unaffected); no new testid, no handle change, no
product defect found; the fix widens an exact-match literal to pin a new field rather
than relaxing anything; nothing masked.

## Adjustment 2026-10-31

**Class B — known product defect (EliteaAI/elitea-testing-public#2827, OPEN).** The
"no console errors" side-channel checks (steps 1-19 and later) failed with
`Failed to load resource: the server responded with a status of 404 ()`. Cause: DEV's
toolkit type picker requests `/app/application_tool_icon/dataverse.svg`, which 404s —
a product asset defect, not test drift.

**Change (test file only):** a narrowly-scoped known-defect filter next to
`KNOWN_NONGATING_CONSOLE_SIGNATURES` (`# Known defect: #2827`). A console error is
ignored ONLY when its text is a "Failed to load resource ... status of 404" AND
`ConsoleMessage.location["url"]` contains `application_tool_icon/dataverse.svg`
(the text carries no URL, so `location` is required). Any other 404 or console error
still fails. The `assert not console_errors` assertions are unchanged.

**Expected-result changes:** none. Markers, `@allure.issue` and `allure.step` structure
preserved verbatim. Remove the filter when #2827 is fixed.

### Adjustment 2026-10-31 (b) — class A UI drift, Steps 25-28

DEV's Test Toolkit panel empty state changed from a 'Select Tool' popover
(`toolkit-test-empty-tool-select` + `select-option-{key}` options) to a searchable list:
a 'Search tools...' input plus one chip button per tool, grouped Read / Create & update /
Delete (ToolkitTestEmptyState.jsx). Only *how* the tool is reached/identified changed.

| Step | Old | New |
|---|---|---|
| 25 | empty-state select visible | `start_search` visible AND `tool_select` (Test Settings panel's Tool dropdown) count 0 = entry point shown, no tool selected |
| 26 | click the Tool dropdown | click the search entry point (no dropdown to open) |
| 27 | `select-option-*` count > 0, `list_files` option visible | tool chips count > 0, chip "List files" visible |
| 28 | click `list_files` option; `tool_select` contains "List files" | click chip "List files"; same `tool_select` assertion |

Handles (no new declarations; all pre-existing in `ToolkitTestSettingsPage`, added by #2683):

| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 testid | `toolkit-test-start-search` | n/a | testid on DEV ✓ (search input) |
| 1 testid | `toolkit-test-start-tool-chip` (filtered by tool display-name text) | n/a | testid on DEV ✓ |
| 1 testid | `toolkit-test-tool-select` | n/a | testid on DEV ✓ |

Page object: two additive Locator-returning helpers `get_tool_chips()` / `get_tool_chip(name)`.

**Expected-result changes:** none — every assertion keeps its meaning; Step 25 is asserted
on the equivalent new UI. Gate: node-id green once locally (1 passed).

### Adjustment 2026-12-07 — class A UI drift, Step 1 (card #3184)

Case step 1 now reads "Hover on the Explore section in the left sidebar and click on 'Toolkits & Indexes'"
(Expected: Toolkits list page displayed). Only *how* Step 1 reaches the list changed (was direct nav to
`/toolkits/all`); no assertion or other step touched.

| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 testid | `sidebar-explore` (hover trigger) | n/a | testid on STAGE2 ✓ (ExploreMenu.jsx @ release/2.0.9; confirmed by green run) |
| 1 testid | `sidebar-explore-toolkits` ('Toolkits & Indexes') | n/a | testid on STAGE2 ✓ (same) |

Page object: additive `ToolkitsListPage.open_via_explore_menu()`.

Also: STAGE2 (release/2.0.9) removed the sidebar `sidebar-create-button`; the Toolkits list now renders a
direct `toolkits-add-button` (SectionAddMenu.jsx, direct-add mode). `ToolkitsListPage.sidebar_create_button`
was replaced by `toolkits_add_button` (same role: list-loaded marker + '+ Toolkit' click); no assertion meaning changed.

| 1 testid | `toolkits-add-button` | n/a | testid on STAGE2 ✓ (SectionAddMenu.jsx @ release/2.0.9; confirmed by green run) |

**Expected-result changes:** none.

**Declared improvisation (seeding):** no sanctioned shape for the empty-project redirect. On STAGE2
(release/2.0.9, `ToolkitsList.jsx`) the list navigates to `/toolkits/create` on first render when the
project has zero toolkits, and the precondition cleanup leaves the project empty, so Step 2 ("list displayed")
and `toolkits-add-button` were unreachable. Chose: seed ONE placeholder toolkit (`el-1866-seed-<rand>`, type
`custom`) via `toolkit_api.create_toolkit` before Step 1, deleted in the existing `finally` with a loud
`logger.error` on failure. Reason: keeps Step 2 reachable without changing any assertion or step meaning.
Also: `open_via_explore_menu()` calls `dismiss_banner_if_present()` (existing BasePage helper) before the hover,
since the platform banner intercepts pointer events on `sidebar-explore`.
