# AFS — ELITEA-1182 · Agent and Pipeline Toolkits panel credential indicators

**Status:** ready-for-automation (adjusted 2026-11-23, class A; fix-analysis 2026-12-28: stale Jira env data + LLM-node Advanced accordion)
**Case:** `onetest-ai-tm-Elitea/tests/automated-full-regression-ui/toolkits_UI/ELITEA-1182_agent-and-pipeline-toolkits-panel-shows-all-three-credential-indicator.md` (30 steps)
**Test:** `tests.ui.toolkits.test_toolkit_indicators_for_credentials.TestPipelineCredentialIndicators.test_pipeline_credential_indicators_e2e` (Agent half, steps 1-11: `TestAgentCredentialIndicators`, unchanged)

## Adjustment (2026-11-23)
- **Triage: class A (UI/flow drift).** Test red at Step 4: `div[data-tour="agent-tools"] button` (the "+ Toolkit" button) no longer exists — the pipeline TOOLS section is a read-only list (EL-7157/EL-7159, `PipelineToolsSection.jsx`); toolkits reach it only through nodes.
- **What changed:** toolkit is added through a Toolkit node (toolkit + tool) and an LLM node (Toolkits multi-select) on the Flow canvas; TOOLS then lists the toolkit with "Used by" chips; the pipeline header shows a warning icon next to VERSION when the saved version has toolkit errors (`VersionSelect.jsx`: aria-label/tooltip `Toolkit(s) configuration issue in <version>`).
- **Validation timing (DEV-verified):** the banner (`credential-warning-banner`) and header icon appear only for the SAVED version after a reload (validate-version runs on load); the test therefore Saves + reloads before checking them.
- **Expected-result changes:** Reload icon/tooltip verification steps for Pipeline A DROPPED per the case update (human decision #3009; the case is now 30 steps, pipeline steps 12-30, no Reload check for Pipeline A; step 28 still asserts Reload absent for Pipeline B). Nothing else weakened. Added: Pipeline B (valid credential) checks (steps 23-30), header icon checks (21-22, 30), Used-by chips (17, 26). Post-fix extras are labelled `Fix 1-5` (Open in new tab, fix credential via API, close tab, reload, indicators gone).
- **Declared changes to existing checks:** (1) "click Reload icon, then indicators disappear" → the pipeline card has no Reload icon on DEV, so re-validation after the credential fix is triggered by a page reload; the "indicators disappear / Open in new tab remains" assertions are kept, and the header icon disappearing is added. (2) Open/Reload tooltip texts are now the DEV ones: `Open toolkit in new tab` (was `open in new tab`).
- **Former mismatch resolved:** the pipeline card has no Reload icon on DEV; the case text was corrected (#3009), so no soft failure remains.

## Fix analysis (2026-12-28, scope: tests — red on DEV, both halves)
Live re-run on DEV (`test_toolkit_indicators_for_credentials.py -k "agent or pipeline"`): both red. Two independent causes, neither a product defect.

**Cause 1 — env data, not product (both halves + the toolkit-page sibling).** The JIRA_USERNAME/JIRA_API_KEY in `.env.test` are rejected by Jira itself (`GET /rest/api/3/myself` and `/rest/api/2/myself` -> 401, checked directly). A "valid" Jira credential therefore stays invalid: `status_ok:false`, banner `Authentication failed: Invalid username or API key` persists after the Reload/page-reload re-validation (`version_validator` GET 400 on every reload). This is why Agent step 13 "status indicator should disappear after fixing credentials" fails. The reload mechanics are fine: with a GitHub credential (GIT_HUB_TOKEN, `api.github.com/user` -> 200) the same flow works live (invalid: banner `Authentication failed: Invalid credentials` + reload tooltip `refresh toolkit` + open tooltip `open in new tab`; after `PUT` credential with the valid `access_token` and clicking Reload: banner 0, Reload button 0).
- **Fix direction (implementer):** build the invalid/valid credential + toolkit through the GitHub path (`credential_api.create_github_credential(display_name, base_url=settings.github_base_url, token=...)` invalid = any bogus token; fix = `update_credential` with `data.access_token = settings.git_hub_token`, payload keys `base_url, access_token, saved_login` as returned by GET; toolkit via `toolkit_api.create_github_toolkit(..., repository=settings.git_repo, active_branch="main", base_branch="main", selected_tools=[...])`). Skip on `settings.git_hub_token` unset (replace the Jira skip). Credential type is incidental to the case ("invalid / valid credential"); every assertion stays. Pipeline half needs a tool name valid for the GitHub toolkit (probe used `get_issue`; implementer to confirm it appears in the Toolkit node Tool select).
- Do NOT file a product bug: the app correctly reports 401 credentials as invalid. Env data issue -> `question` for the lead: the Jira secret in `.env.test` is stale.
- The toolkit-detail sibling (`TestToolkitCredentialIndicators`, ELITEA-1180/1181/1183) is red for the same reason (Reload never clears `aria-invalid`, `toolkit_detail_page.py:725`) but is outside this unit's case id.

**Cause 2 — pipeline UI drift (Pipeline half, step 15-16).** `pipeline-llm-node-toolkits-select` exists (testid still valid) but is `hidden` right after adding an LLM node: it sits inside the LLM panel's collapsed ADVANCED accordion (probe: after `expand_node_panel_advanced_section(node_type="llm")` it is visible, 350x33). `PipelineDetailPage.add_llm_node_with_toolkit` -> `select_llm_node_toolkit` -> `_ensure_node_panel_open` only waits for visibility and times out at 15s.
- **Fix direction:** in `select_llm_node_toolkit` (pipeline_detail_page.py ~10895) call `expand_node_panel_advanced_section(node_type="llm")` before clicking the select (idempotent). Page-object change only; no locator change.

## Handles Reference (verified on DEV 2026-11-23)
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| testid | `pipeline-add-node-menu-item-{toolkit|llm}` (via `add_node`) | — | testid on DEV ✓ |
| testid | `pipeline-toolkit-node-toolkit-select`, `…-select-option`, `pipeline-toolkit-node-tool-select` | — | testid on DEV ✓ |
| testid | `pipeline-llm-node-toolkits-select`, `pipeline-llm-node-toolkits-select-option` | — | testid on DEV ✓ |
| testid | `pipeline-tool-card`, `pipeline-tool-card-used-by`, `pipeline-tool-card-open` | — | testid on DEV ✓ |
| testid | `credential-warning-banner` (aria-label = message) | — | testid on DEV ✓ |
| testid | `agent-version-selector-trigger` | — | testid on DEV ✓ |
| label | `Toolkit(s) configuration issue in` (header icon wrapper, aria-label) | `pipeline-version-warning-icon` | ladder — no testid on DEV |
| css | `#RefreshButton` (absence check on pipeline card) | `pipeline-tool-card-reload-button` | ladder — no testid on DEV |
| role | `tooltip` (existing `tooltip` field) | — | existing |
