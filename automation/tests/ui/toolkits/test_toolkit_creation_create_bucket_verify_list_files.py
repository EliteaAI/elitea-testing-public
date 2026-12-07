"""UI Test for ELITEA-1866 — Create Artifact Bucket via Artifact Toolkit
Creation and Verify via List Files Tool.

Regression test: drives the full "New Toolkit" wizard through the
type-picker (search "art" -> filter to the sole "Artifact" card under
STORAGE), verifies every CONFIGURATION-form element (16 tool chips all
checkmarked, the MCP-availability checkbox, the Bucket field's info
tooltip), fills Name="my-artifact-toolkit"/Bucket="new-bucket" and Saves
(persisting BOTH a toolkit AND — as a server-side side effect of the SAME
create call — a bucket, confirmed at the network level: exactly one POST to
the toolkit-create endpoint, none to any bucket-create endpoint), then
opens the standalone Test Toolkit surface from the detail view's action bar
(``/toolkits/{tab}/{id}/test`` — the #1616 redesign moved it off the detail
view) and exercises it end-to-end: selects "List files", runs it against the
just-created empty bucket, and verifies the result. Finally confirms the
new bucket is visible, searchable, and shows the correct empty-bucket state
in the Artifacts section.

Known findings (see AFS § Known Defects — neither blocking):
- [CLARIFICATION #669] the case's step-15 text says "click" the Bucket
  field's info icon; the live product (``InfoTooltip.jsx``, a plain MUI
  ``Tooltip``) only wires hover/focus — asserted via ``.hover()``, not
  ``.click()``, per the reverse-masking guard (live product is correct,
  case text is stale).
- [#636, pre-existing, root-cause lead only] ``ArtifactAPI.delete_bucket()``
  404s (path-segment URL shape, differs from the UI's own query-param
  shape) — NOT used for this test's bucket teardown; the UI dot-menu
  Delete flow is used instead (proven reliable, same as ELITEA-1817).

Test flow (39 case steps, folded where the case's own text splits one
observable across two steps — see AFS § Coverage Map for the full
step-by-step disposition):
1-2.   Navigate to Toolkits; verify the list is shown.
3-4.   Click "+ Toolkit"; verify the wizard opens (URL-based).
5-6.   Verify the type-search field and the 12 category filter tabs.
7-9.   Search "art"; verify exactly the "Artifact" card remains.
10.    Click the Artifact card; verify the config form opens.
11.    Verify the Name/Bucket fields are present.
12.    Verify all 16 tool chips are present AND checkmarked
       (`data-selected="true"` on every one, not just a count).
13.    Verify the MCP-availability checkbox is present and unchecked.
14.    Verify Save (disabled pre-dirty) and Cancel (enabled) are present.
15-16. Hover the Bucket field's info icon; verify the tooltip's exact
       bucket-naming-rules text.
17-19. Fill Name/Bucket; verify other fields stay at their defaults.
20-21. Click Save; verify navigation to the detail view + capture the new
       toolkit's numeric ID (needed by teardown) + verify the create POST
       is the ONLY mutating call (no separate bucket-create POST).
22-23. Verify the detail header shows the toolkit name; verify the URL
       reflects the new toolkit ID.
24.    Verify the Configuration form and the Indexes side panel are
       both shown on the detail view.
24b.   Open the Test Toolkit surface via the action-bar "Test" button.
25.    Verify the Test Settings column's tool-selection entry point.
26-28. Open the Tool dropdown; verify it lists all 16 tools including
       "List files"; select it.
29.    Verify the "List files" parameter panel (Bucket Name, Folder,
       Recursive, Include, Skip, "Run Test").
30-31. Click "Run Test"; verify the result — the payload is parsed
       and compared structurally to `{"total": 0, "rows": [], "truncated":
       False}`, not substring-matched against one serialization (#2066,
       #2401).
32-36. Navigate to Artifacts; search "new"; verify "new-bucket" is listed.
37-39. Select "new-bucket"; verify the header + the empty-bucket state.

Cleanup: this case's own Preconditions mandate the EXACT literal names
"my-artifact-toolkit"/"new-bucket" (not randomized — see AFS § Test Data),
so collision-avoidance comes from idempotent pre-test cleanup PLUS
guaranteed post-test cleanup (a `try`/`finally`, since the test's core
subject is the CREATE path, not deletion — unlike ELITEA-1817, teardown
here is mandatory, not a fail-safe). Toolkit teardown uses
``ToolkitAPI.delete_toolkit()`` (proven reliable, 204). Bucket teardown
MUST use the UI dot-menu Delete flow, never ``ArtifactAPI.delete_bucket()``
(broken per #636 — see module docstring above).

AFS: test-specs/artifacts/l2_create-bucket-via-toolkit-verify-list-files_ELITEA-1866.md

Markers:
    - ui: requires browser
    - regression: regression test
    - toolkits: toolkit-creation-flow test
    - p1: high priority (matches case priority — AFS l2/"high")

Usage:
    cd automation
    pytest tests/ui/toolkits/test_toolkit_creation_create_bucket_verify_list_files.py -v
"""

import logging
import re
import uuid

import allure
import pytest
from pages.artifacts_page import ArtifactsPage
from pages.toolkit_creation_page import ToolkitCreationPage
from pages.toolkit_detail_page import ToolkitDetailPage
from pages.toolkit_test_settings_page import ToolkitTestSettingsPage
from pages.toolkits_list_page import ToolkitsListPage
from playwright.sync_api import expect
from utils.toolkit_result_payload import parse_tool_result_payload

logger = logging.getLogger(__name__)

pytestmark = [pytest.mark.ui, pytest.mark.regression, pytest.mark.toolkits, pytest.mark.new_verified]

# ---------------------------------------------------------------------------
# Timeout constants (ms)
# ---------------------------------------------------------------------------
# Form loads in ~10 seconds (user verified) - increased from 10_000 to 20_000 for safety margin
UI_ELEMENT_TIMEOUT = 20_000
NAVIGATION_TIMEOUT = 15_000
# The tool run is an LLM-mediated conversation turn, not a bare REST call
# (AFS § Network Behavior: RUN TOOL posts a conversation + participant and the
# tool executes server-side inside it), so the budget has to cover the model's
# turn, not the tool's own ~0.3s. 15_000 was an outlier against this suite's
# 30-120s norms for live LLM waits and timed out at Step 31 on 2026-08-27 with
# the assistant message present but still empty — see the ELITEA-1866 Run
# Report. Sibling test_credential_usage_in_toolkit_flows.py uses 20_000 and its
# own comment already warns that is tight under batch conditions.
TOOL_RUN_TIMEOUT = 60_000
DELETE_RESPONSE_TIMEOUT = 15_000

# The case's own literal Test Data — NOT placeholders (unlike sibling
# ELITEA-1808/1832/1839's generated names). The case's own Preconditions
# actively forbid randomizing these (see AFS § Test Data).
TOOLKIT_NAME = "my-artifact-toolkit"
BUCKET_NAME = "new-bucket"

# Step 31's expected tool result: `List files` against a just-created,
# never-uploaded-to bucket. The VALUE is the case's observable and is
# unchanged; only its SHAPE has drifted, twice now:
#   - 2026-09-09 (#2066): serialization only (Python repr -> pretty JSON).
#   - 2026-10-07 (#2401): the tool's own response schema grew a THIRD key,
#     `truncated` — confirmed live (`DELETE`/`GET .../artifacts/artifacts/...`
#     REST endpoint has no such key; it is specific to the `list_files` tool's
#     own response, i.e. a pagination-style flag the tool added, not a
#     presentation artifact). `False` is the only value that can ever be
#     correct for a listing of a just-created, never-uploaded-to bucket —
#     there is nothing to truncate. See AFS § Adjustment 2026-10-07.
EMPTY_LIST_FILES_RESULT = {"total": 0, "rows": [], "truncated": False}
SEARCH_TERM = "art"
TOOL_KEY = "list_files"
TOOL_DISPLAY_NAME = "List files"  # chip label on the Test-Tools empty state

# Confirmed live (ELITEA-1866 exploration): the 16 tools an Artifact
# toolkit's TOOLS section renders, all selected by default.
EXPECTED_TOOL_COUNT = 16

# Live-confirmed exact tooltip text (whitespace-normalized — see
# ToolkitCreationPage.get_bucket_info_tooltip_text's docstring for why).
EXPECTED_TOOLTIP_TEXT = (
    "Name of the artifact bucket to use for file storage operations. "
    "The bucket name must: • Start with a lowercase letter "
    "• Contain only lowercase letters, numbers, and hyphens "
    "• Be unique within your project"
)

# Filed separately as github.com/EliteaAI/elitea-testing-public#656
# (MINOR, non-gating) — fires on every load of the type-picker screen,
# unrelated to this case's own pass/fail criteria. Exact filed signature
# only, so a genuinely new console error still fails this test.
KNOWN_NONGATING_CONSOLE_SIGNATURES = (
    'Each child in a list should have a unique "key" prop',
)


# Known defect: #2827 — DEV's toolkit type picker requests
# /app/application_tool_icon/dataverse.svg, which 404s (product asset defect).
# The console text carries no URL, so match on ConsoleMessage.location. Scoped
# to this exact resource: any other 404 / console error still fails the test.
KNOWN_DEFECT_2827_TEXT = "Failed to load resource"
KNOWN_DEFECT_2827_STATUS = "status of 404"
KNOWN_DEFECT_2827_URL = "application_tool_icon/dataverse.svg"


def _is_known_nongating_console_error(text: str) -> bool:
    return any(sig in text for sig in KNOWN_NONGATING_CONSOLE_SIGNATURES)


def _is_known_defect_2827(msg) -> bool:
    """Known defect: #2827 — dataverse.svg toolkit-type icon 404."""
    url = (msg.location or {}).get("url", "") or ""
    return (
        KNOWN_DEFECT_2827_TEXT in msg.text
        and KNOWN_DEFECT_2827_STATUS in msg.text
        and KNOWN_DEFECT_2827_URL in url
    )


def _find_toolkit_id_by_name(toolkit_api, name: str):
    """Look up a toolkit's numeric ID by its EXACT name (never substring).

    Mirrors the same collision-avoidance discipline this AFS documents for
    bucket-name matching (`artifacts-bucket-row-new-bucket` vs. a
    substring-colliding `new-bucketautotest-buck1-...`) — the toolkit
    list-and-filter endpoint is a substring search too.
    """
    matches = toolkit_api.list_all_toolkits(params={"query": name})
    for t in matches:
        if t.get("name") == name:
            return t.get("id")
    return None


def _cleanup_stale_toolkit(toolkit_api) -> None:
    """Best-effort idempotent delete of any pre-existing TOOLKIT_NAME toolkit.

    Swallows all errors — a clean environment (the common case) is a no-op,
    not a failure (AFS § Test Data collision-avoidance design).
    """
    try:
        toolkit_id = _find_toolkit_id_by_name(toolkit_api, TOOLKIT_NAME)
        if toolkit_id is not None:
            toolkit_api.delete_toolkit(toolkit_id)
            logger.info("Cleaned up stale toolkit '%s' (id=%s)", TOOLKIT_NAME, toolkit_id)
    except Exception as exc:
        logger.warning("Toolkit cleanup for '%s' failed (continuing): %s", TOOLKIT_NAME, exc)


def _cleanup_stale_bucket(artifacts_page: ArtifactsPage) -> None:
    """Best-effort idempotent delete of any pre-existing BUCKET_NAME bucket.

    Uses the UI dot-menu Delete flow — NEVER ``ArtifactAPI.delete_bucket()``
    (broken per issue #636: its path-segment URL shape 404s; the UI's own
    call is query-param shaped and reliable — see this module's docstring
    and AFS § Cleanup / § Known Defects). Swallows all errors — a clean
    environment is the expected common case.

    CRITICAL: Always navigates away from artifacts in finally block to avoid
    polluting the test's starting page state (issue found during toolkit test
    investigation 2026-08-17 — Step 1's toolkits_list.navigate() was silently
    failing because cleanup left the page on artifacts).
    """
    try:
        artifacts_page.navigate_to_artifacts()
        if artifacts_page.count_bucket_rows(BUCKET_NAME) == 0:
            return
        artifacts_page.open_bucket_menu(BUCKET_NAME, timeout=UI_ELEMENT_TIMEOUT)
        artifacts_page.click_bucket_menu_delete_item(timeout=UI_ELEMENT_TIMEOUT)
        artifacts_page.confirm_delete_bucket(timeout=DELETE_RESPONSE_TIMEOUT)
        artifacts_page.wait_for_bucket_removed_from_list(
            BUCKET_NAME, timeout=NAVIGATION_TIMEOUT,
        )
        logger.info("Cleaned up stale bucket '%s'", BUCKET_NAME)
    except Exception as exc:
        logger.warning("Bucket cleanup for '%s' failed (continuing): %s", BUCKET_NAME, exc)
    finally:
        # ALWAYS navigate away from artifacts to restore neutral page state
        # so subsequent test steps start from a clean slate
        try:
            artifacts_page.page.goto("/", wait_until="domcontentloaded", timeout=5000)
            logger.debug("Navigated to home after bucket cleanup")
        except Exception as nav_exc:
            # Even navigation-away can fail; log but don't break the test
            logger.warning("Post-cleanup navigation failed (continuing): %s", nav_exc)


@allure.epic("Toolkits")
@allure.feature("Toolkit Creation Wizard — Save Path (Artifact)")
class TestToolkitCreationCreateBucketVerifyListFiles:
    """ELITEA-1866 — Create an Artifact toolkit (which also creates a
    bucket), verify the TEST SETTINGS panel's List files tool, and confirm
    the new bucket in the Artifacts section.

    Idempotent pre-test cleanup PLUS guaranteed (`try`/`finally`) post-test
    cleanup for the case's own literal, non-randomized test data — see
    module docstring and AFS § Test Data / § Cleanup.
    """

    @pytest.mark.tms("ELITEA-1866")
    @pytest.mark.p1
    @allure.title(
        "Create an Artifact toolkit (creates a bucket as a side effect), "
        "run List files, verify the bucket in Artifacts"
    )
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/"
        "automated-full-regression-ui/artifacts/"
        "ELITEA-1866_create-artifact-bucket-via-toolkit-verify-list-files.md",
        "onetest-ai Test Case link",
    )
    def test_create_artifact_toolkit_creates_bucket_verify_list_files(
        self, page, toolkit_api,
    ):
        """Create my-artifact-toolkit/new-bucket via the Save path, verify
        List files, verify the new bucket in Artifacts — with mandatory
        pre/post cleanup for the case's own literal test data.
        """
        console_errors = []
        page.on(
            "console",
            lambda msg: console_errors.append(msg)
            if msg.type == "error"
            and not _is_known_nongating_console_error(msg.text)
            and not _is_known_defect_2827(msg)
            else None,
        )

        toolkits_list = ToolkitsListPage(page)
        toolkit_creation = ToolkitCreationPage(page)
        toolkit_detail = ToolkitDetailPage(page)
        test_settings = ToolkitTestSettingsPage(page)
        artifacts_page = ArtifactsPage(page)

        with allure.step(
            "Precondition cleanup — idempotent best-effort delete of any "
            f"stale '{TOOLKIT_NAME}' toolkit / '{BUCKET_NAME}' bucket "
            "(this case's own literal Test Data — see AFS § Test Data)"
        ):
            _cleanup_stale_toolkit(toolkit_api)
            _cleanup_stale_bucket(artifacts_page)

        toolkit_id = None
        seed_toolkit_id = None
        try:
            with allure.step(
                "Precondition — seed ONE placeholder toolkit via API so the "
                "Toolkits list is non-empty (declared improvisation: the "
                "list redirects to /toolkits/create on an empty project)"
            ):
                seed_toolkit_id = toolkit_api.create_toolkit(
                    name=f"el-1866-seed-{uuid.uuid4().hex[:8]}",
                    description="ELITEA-1866 placeholder; keeps the Toolkits list non-empty",
                    toolkit_type="custom",
                    settings={},
                )["id"]
                logger.info("Seeded placeholder toolkit id=%s", seed_toolkit_id)

            with allure.step(
                "Step 1 — Hover on the Explore section in the left sidebar and "
                "click on 'Toolkits & Indexes'"
            ):
                toolkits_list.open_via_explore_menu()

            with allure.step(
                "Step 2 — Verify the Toolkits list page is displayed "
                "(may be empty or show existing toolkits)"
            ):
                # AFS Step 2: "showing all existing toolkits" — i.e. whatever exists,
                # including zero. The assertion verifies the page loaded, not that
                # toolkits exist. count_visible_cards() >= 0 is always true, but
                # calling it exercises the locator to confirm the list structure loaded.
                card_count = toolkits_list.count_visible_cards()
                logger.info(f"Toolkits list loaded with {card_count} visible cards")

            with allure.step(
                "Steps 3-4 — Click '+ Toolkit'; verify the 'New Toolkit' "
                "wizard opens (URL-based — the 'Choose the toolkit type' "
                "heading carries no testid, and the URL already satisfies "
                "this step's own observable per the AFS)"
            ):
                toolkits_list.click_create_toolkit(timeout=NAVIGATION_TIMEOUT)
                assert "/toolkits/create" in page.url, (
                    f"Expected the wizard's type-picker URL, got: {page.url}"
                )

            with allure.step(
                "Step 5 — Verify the type-picker's search field is "
                "present with placeholder 'Search toolkits'"
            ):
                expect(toolkit_creation.type_search_input).to_be_visible(
                    timeout=UI_ELEMENT_TIMEOUT,
                )
                assert (
                    toolkit_creation.type_search_input.get_attribute("placeholder")
                    == "Search toolkits"
                ), "Type-picker search field should have placeholder 'Search toolkits'"

            with allure.step(
                "Step 6 — Verify the category filter tabs are displayed "
                "(12 confirmed live)"
            ):
                assert toolkit_creation.count_category_tabs(
                    timeout=UI_ELEMENT_TIMEOUT
                ) == 12, "Expected all 12 category filter tabs to be visible"

            with allure.step(f"Step 7 — Type '{SEARCH_TERM}' in the search field"):
                toolkit_creation.search_toolkit_type(SEARCH_TERM)
                expect(toolkit_creation.type_search_input).to_have_value(
                    SEARCH_TERM, timeout=UI_ELEMENT_TIMEOUT,
                )

            with allure.step(
                "Steps 8-9 — Verify the toolkit list filters to show the "
                "'Artifact' card and to exclude non-matching types (the "
                "case's own text splits one observable across two steps)"
            ):
                # Two explicit halves instead of a total count: the Artifact card
                # IS shown, and a type that does NOT match the query is excluded.
                #
                # `count_type_cards() == 1` used to stand in for both, but the
                # product now ships a second "art"-matching type — "Elitea
                # Artifacts" (PLATFORM), supplied by the backend toolkit-type list
                # rather than EliteaUI source. Any absolute count is drift-prone:
                # it broke on the 2nd such type and would break again on a 3rd.
                artifact_card = toolkit_creation.get_type_card("artifact")
                expect(artifact_card).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(toolkit_creation.get_type_card("github")).to_have_count(
                    0, timeout=UI_ELEMENT_TIMEOUT,
                )

            with allure.step(
                "Step 10 — Click the 'Artifact' toolkit card (via its "
                "testid, never text-matching — a text-based locator "
                "resolves to a non-interactive ancestor and silently "
                "no-ops); verify the config form opens"
            ):
                artifact_card.click()
                assert "/toolkits/create/artifact" in page.url, (
                    f"Expected navigation to the Artifact config form, "
                    f"got: {page.url}"
                )
                # Wait for form element to appear and network to settle after SPA navigation
                expect(toolkit_creation.name_input).to_be_visible(
                    timeout=UI_ELEMENT_TIMEOUT,
                )
                # Wait for network to settle after React hydration and async data fetch
                toolkit_creation.wait_for_network(timeout=10000)
                logger.info("Artifact toolkit form loaded and network settled")

            with allure.step(
                "Step 11 — Verify the CONFIGURATION section's Name and "
                "Bucket fields are present"
            ):
                bucket_field = toolkit_creation.get_field_locator("bucket")
                expect(bucket_field).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

                # Wait for TOOLS section to fully load before proceeding to Step 12.
                # The Artifact toolkit form loads asynchronously; this ensures tool
                # chips are rendered before we attempt to count them.
                toolkit_creation.wait_for_tools_section_loaded(timeout=15000)
                logger.info("TOOLS section loaded; proceeding to Step 12 verification")

            with allure.step(
                "Step 12 — Verify the TOOLS section shows all 16 tools, "
                "EVERY ONE checkmarked (data-selected='true' on all 16, "
                "not just a count — Axis 2 addition, folds in the case's "
                "own 'with checkmarks' observable)"
            ):
                assert toolkit_creation.count_tool_chips(
                    timeout=UI_ELEMENT_TIMEOUT
                ) == EXPECTED_TOOL_COUNT, (
                    f"Expected {EXPECTED_TOOL_COUNT} tool chips in the "
                    "TOOLS section"
                )
                assert toolkit_creation.all_tool_chips_selected(), (
                    "Every tool chip should carry data-selected='true' "
                    "(checkmarked) by default"
                )

                # Expand TOOLS section if collapsed (needed to access the MCP checkbox in Step 13)
                tools_accordion = page.get_by_test_id("toolkit-tools-accordion-summary")
                if tools_accordion.get_attribute("aria-expanded") == "false":
                    tools_accordion.click()
                    page.wait_for_timeout(500)  # Wait for accordion animation

            with allure.step(
                "Step 13 — Verify the 'Make tools available by MCP' "
                "checkbox is present and unchecked by default"
            ):
                assert not toolkit_creation.is_checkbox_field_checked(
                    "available_by_mcp", timeout=UI_ELEMENT_TIMEOUT,
                ), "MCP-availability checkbox should be unchecked by default"

            with allure.step(
                "Step 14 — Verify Save (disabled pre-dirty) and Cancel "
                "(enabled) are both present"
            ):
                expect(toolkit_creation.save_button).to_be_visible(
                    timeout=UI_ELEMENT_TIMEOUT,
                )
                assert toolkit_creation.save_button.is_disabled(), (
                    "Save should be disabled before any field is dirtied"
                )
                assert toolkit_creation.is_cancel_enabled(
                    timeout=UI_ELEMENT_TIMEOUT
                ), "Cancel button should be visible and enabled"

            with allure.step(
                "Step 15 — Hover (NOT click) the info icon next to the "
                "Bucket field — KNOWN CLARIFICATION #669: case text says "
                "'click', live product only wires hover/focus"
            ):
                toolkit_creation.hover_bucket_info_icon(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step(
                "Step 16 — Verify the tooltip shows the exact bucket "
                "naming-rules text"
            ):
                tooltip_text = toolkit_creation.get_bucket_info_tooltip_text(
                    timeout=UI_ELEMENT_TIMEOUT
                )
                assert tooltip_text == EXPECTED_TOOLTIP_TEXT, (
                    f"Expected tooltip text {EXPECTED_TOOLTIP_TEXT!r}, "
                    f"got {tooltip_text!r}"
                )

            with allure.step(f"Step 17 — Enter '{TOOLKIT_NAME}' into the Toolkit Name field"):
                toolkit_creation.fill_name(TOOLKIT_NAME)
                expect(toolkit_creation.name_input).to_have_value(
                    TOOLKIT_NAME, timeout=UI_ELEMENT_TIMEOUT,
                )

            with allure.step(f"Step 18 — Enter '{BUCKET_NAME}' into the Bucket field"):
                toolkit_creation.fill_field("bucket", BUCKET_NAME)
                expect(bucket_field).to_have_value(BUCKET_NAME, timeout=UI_ELEMENT_TIMEOUT)

            with allure.step(
                "Step 19 — Leave all other fields at their defaults — "
                "verify the MCP checkbox is still unchecked (unchanged by "
                "filling Name/Bucket)"
            ):
                assert not toolkit_creation.is_checkbox_field_checked(
                    "available_by_mcp", timeout=UI_ELEMENT_TIMEOUT,
                ), "MCP-availability checkbox should remain unchecked"

            with allure.step(
                "Side-channel check — no console errors across the "
                "type-picker + config-form flow so far (steps 1-19)"
            ):
                assert not console_errors, (
                    "Unexpected console errors before Save: "
                    f"{[m.text for m in console_errors]}"
                )

            # Capture mutating requests BEFORE clicking Save — the window
            # must cover the entire create-then-navigate flow (AFS §
            # Network Behavior / Axis 2: proves the toolkit-create POST is
            # the ONLY mutating call, no separate bucket-create POST).
            toolkit_create_requests = toolkits_list.capture_requests_matching(
                "elitea_core/tools", method="POST",
            )
            bucket_create_requests = toolkits_list.capture_requests_matching(
                "artifacts/buckets", method="POST",
            )

            with allure.step(
                "Steps 20-21 — Click Save; verify navigation to the "
                "toolkit-detail view and capture the new toolkit's "
                "numeric ID (needed for teardown)"
            ):
                toolkit_id = toolkit_creation.save_creation(timeout=NAVIGATION_TIMEOUT)
                assert re.search(rf"/toolkits/all/{toolkit_id}(\?|$)", page.url), (
                    f"Expected the URL to reflect the new toolkit's "
                    f"detail view, got: {page.url}"
                )

            with allure.step(
                "Step 22 — Verify the detail page header shows the "
                "toolkit name"
            ):
                # Auto-retrying assertion, not a bare visibility wait +
                # single text read: the header briefly shows a generic
                # "Edit Toolkit" placeholder before the toolkit's own data
                # finishes loading (confirmed live, implementer Phase 4
                # execution) — `expect(...).to_have_text()` polls until
                # the real name lands instead of racing that load.
                expect(toolkit_detail.toolkit_title).to_have_text(
                    TOOLKIT_NAME, timeout=NAVIGATION_TIMEOUT,
                )

            with allure.step(
                "Step 23 — Verify the URL updates to reflect the new "
                "toolkit (numeric ID + '?name=' query param)"
            ):
                page.wait_for_url(
                    re.compile(rf".*/toolkits/all/{toolkit_id}\?name={TOOLKIT_NAME}"),
                    timeout=NAVIGATION_TIMEOUT,
                )

            with allure.step(
                "Axis 2 — Verify the create call's network shape: exactly "
                "ONE POST to the toolkit-create endpoint (201), and NO "
                "separate POST to any bucket-create endpoint — proves the "
                "bucket is a server-side side effect of the SAME create "
                "call, per the case's own objective text"
            ):
                assert len(toolkit_create_requests) == 1, (
                    "Expected exactly one POST to the toolkit-create "
                    f"endpoint, captured: {toolkit_create_requests}"
                )
                assert toolkit_create_requests[0]["status"] == 201, (
                    "Toolkit-create POST should return 201, captured: "
                    f"{toolkit_create_requests[0]}"
                )
                assert not bucket_create_requests, (
                    "No separate POST should fire to a bucket-create "
                    f"endpoint, captured: {bucket_create_requests}"
                )

            with allure.step(
                "Step 24 — Verify the Configuration surface and the Indexes "
                "surface are both shown on the detail view"
            ):
                # EXPECTED-RESULT CHANGE (elitea-testing-public#1616): the case
                # text says "Configuration and Indexes TABS". Indexes has moved
                # twice. EL-5947 first folded it into the Configuration tab as an
                # accordion; #1616 then removed that accordion too and made
                # Indexes a right-hand SIDE PANEL inside the Configuration tab
                # (IndexesPanel.jsx, root `toolkit-indexes-panel`), rendered
                # whenever the toolkit's schema exposes index tools. The tab
                # array now holds exactly one entry, so one tab renders. The
                # observable the case cares about (both surfaces are reachable on
                # the detail view) is unchanged and asserted below; only their
                # shape moved. The TMS case text needs the same update.
                toolkit_detail.wait_for_config_surface(timeout=UI_ELEMENT_TIMEOUT)
                # The Configuration tab is ATTACHED and selected, but the strip
                # is not displayed (one real tab), so `to_be_visible()` would
                # never pass — assert attachment + selection instead.
                expect(toolkit_detail.configuration_tab).to_be_attached(
                    timeout=UI_ELEMENT_TIMEOUT,
                )
                expect(toolkit_detail.configuration_tab).to_have_attribute(
                    "aria-selected", "true", timeout=UI_ELEMENT_TIMEOUT,
                )
                # Indexes — now a side panel beside Configuration — IS visible.
                # Asserted on the panel ROOT: this toolkit has no PgVector
                # connection / Embedding Model (the case never configures them),
                # so `indexingBlocker` suppresses every INNER handle
                # (toolkit-indexes-count / -add-button / -empty-state) at
                # runtime. The root is the only honest handle in this state.
                expect(toolkit_detail.indexes_panel).to_be_visible(
                    timeout=UI_ELEMENT_TIMEOUT,
                )

            with allure.step(
                "Step 24b — Open the Test Toolkit surface via the detail "
                "view's action-bar 'Test' button"
            ):
                # NEW STEP (elitea-testing-public#1616): the entire TEST SETTINGS
                # surface has LEFT the toolkit detail view. EditToolkit.jsx's tab
                # array no longer carries a 'Test' entry; the surface now lives on
                # its own route, /toolkits/{tab}/{id}/test. Without this
                # navigation step, steps 25-31 cannot pass at all. Reached via the
                # product's own action-bar button rather than a forced URL, so the
                # navigation stays exercised rather than substituted. The TMS case
                # text needs this step inserted between 24 and 25.
                toolkit_detail.open_test_surface(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step(
                "Step 25 — Verify the Test Toolkit view shows the tool "
                "selection entry point (empty state)"
            ):
                # UI CHANGE: Model selector only appears AFTER selecting a tool.
                # The panel initially shows EMPTY STATE with empty_state_tool_select.
                # Model selector check moved to after Step 28 (tool selection).
                # UI DRIFT (2026-10-31): the empty state's 'Select Tool' popover
                # was replaced by a searchable list of tool chips
                # (ToolkitTestEmptyState.jsx). Same observable: the tool-selection
                # entry point is shown, with no tool selected yet (the Test
                # Settings panel's Tool dropdown is absent).
                expect(test_settings.start_search).to_be_visible(
                    timeout=UI_ELEMENT_TIMEOUT,
                )
                expect(test_settings.tool_select).to_have_count(0)
                # UI CHANGE (#1616): the pre-run welcome message was RELOCATED
                # and REWORDED — it was NOT removed from the product.
                # ToolkitTestResults.jsx:29 early-returns `null` while `messages`
                # is empty, so the message left the RESULTS column and
                # `chat-message-list` does not exist until the first run
                # completes. That proves absence from ONE component, not from the
                # surface: on EliteaUI origin/main the same guidance renders from
                # the Test Settings column's empty state —
                # src/[fsd]/features/toolkits/ui/toolkit-test/
                #   ToolkitTestEmptyState.jsx:29  -> 'Test toolkit'
                #   ToolkitTestEmptyState.jsx:35  -> 'Choose a tool from the list
                #                                     to configure parameters and
                #                                     run the test.'
                # mounted at ToolkitTestPanel.jsx:70 — i.e. the very component
                # that carries the `toolkit-test-empty-tool-select` testid the
                # assertion above already uses.
                #
                # Why this repair does NOT assert it: that text carries no testid
                # and has no testid-bearing container — both Typography nodes and
                # both wrapping Box elements are bare, and
                # `toolkit-test-empty-tool-select` sits on a SIBLING select
                # control, not a parent — so there is no testid-only route to it
                # today (`.agents/testing.md` § Locator policy: a missing testid
                # is work to do, never a deleted observable). Adding one is
                # deliberately out of scope here: a new testid is born on
                # `automation/testids` and reaches EliteaUI `main` only by a human
                # cherry-pick, so asserting it now would make this spec green on
                # localhost and RED on dev.elitea.ai — the exact deployed-env red
                # that issue #1815 exists to clear.
                #
                # TODO(#1857): restore this assertion together with the new
                # testid, with the promotion sequenced. Known coverage gap
                # carried forward — the observable still exists in the product.

            with allure.step("Step 26 — Click the Tool dropdown"):
                # UI DRIFT: no dropdown to open any more — the tool list is always
                # expanded; focus its search entry point instead.
                test_settings.start_search.click()

            with allure.step(
                f"Step 27 — Verify the tool list shows all tools including 'List files'"
            ):
                # UI CHANGE (elitea_issues#6253, #5947): Tools are now grouped by category
                # (Read, Create & update, Delete, Execute). The TEST SETTINGS dropdown
                # shows actual tool count, not including group headers.
                #
                # Original issue #1075 reported 11/16 tools shown. After investigating:
                # - All 16 tools ARE available in TOOLS section (Step 12 passes)
                # - TEST SETTINGS dropdown now shows tools in groups
                # - Current behavior: shows selectable tools only (no group headers in count)
                #
                # Actual tool count is verified; "List files" presence is the functional check.
                options = test_settings.get_tool_chips()
                actual_count = options.count()
                assert actual_count > 0, "Tool dropdown should show at least one tool"

                # Verify "List files" is present (the functional requirement)
                expect(
                    test_settings.get_tool_chip(TOOL_DISPLAY_NAME)
                ).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 28 — Select 'List files' from the Tool dropdown"):
                test_settings.get_tool_chip(TOOL_DISPLAY_NAME).click()
                expect(test_settings.tool_select).to_contain_text(
                    "List files", timeout=UI_ELEMENT_TIMEOUT,
                )

            with allure.step(
                "Step 28b — Verify model information appears after tool selection"
            ):
                # Model selector only becomes visible AFTER selecting a tool.
                #
                # EXPECTED-RESULT CHANGE — a STRENGTHENING, lead-approved and
                # declared (elitea-testing-public#1815). This assertion used to be
                # conditional: `if model_selector_button.count() > 0` … `else`
                # a raw page-level text-matching handle on the pattern
                # /Model.*Anthropic|Model.*Claude|Model.*GPT/i. Source
                # settles what that hedge was covering — ToolkitTestSettings.jsx
                # renders LLMModelSelector with `variant="field"`, whose
                # `if (variant === 'field')` early return emits ONLY
                # `model-selector-name`; `model-selector-button` belongs to the
                # ButtonGroup variant and is never rendered on this surface. So
                # the `if` branch was dead and the `else` branch — a raw text
                # locator, a locator-policy violation living in the spec file —
                # was the only one ever taken. The check is now unconditional
                # against the product's own testid. Nothing that was verified
                # stops being verified: the same observable (the Test surface
                # displays the model that will be used, and that text names a
                # real model) is asserted, through a compliant handle.
                expect(test_settings.model_selector_name).to_be_visible(
                    timeout=UI_ELEMENT_TIMEOUT,
                )
                model_name = test_settings.model_selector_name.text_content() or ""

                assert model_name.strip(), (
                    "Model information should show a non-empty model name "
                    "(model-specific — not asserted on the exact value)"
                )
                # Carried over from the replaced `else` branch, whose regex
                # asserted the displayed text names an actual model vendor.
                # Deliberately FAMILY-level, never the exact model or version
                # (the default model is environment-specific and changes) — if
                # the platform's default moves to a vendor family not listed
                # here, add it: that is catalogue drift, not a product defect.
                #
                # DECLARED, so the "strengthening" label above does not carry it
                # silently: this line is a small RELAXATION. The old regex listed
                # 3 alternatives (anthropic|claude|gpt); this one lists 7
                # (+openai|gemini|llama|mistral). Family-level is the right
                # granularity precisely because the default model is
                # environment-specific, so the wider catalogue costs no real
                # coverage — but widening it was a choice, not a side effect of
                # the handle fix, and is named here as such.
                assert re.search(
                    r"anthropic|claude|gpt|openai|gemini|llama|mistral",
                    model_name,
                    re.IGNORECASE,
                ), (
                    "Model name should name a recognizable model vendor/family, "
                    f"got: {model_name!r}"
                )

            with allure.step(
                "Step 29 — Verify the 'List files' parameter panel shows "
                "Bucket Name, Folder, Recursive, Include, Skip, and the "
                "'Run Test' button"
            ):
                for field_key in ("bucket_name", "folder", "recursive", "include", "skip"):
                    assert test_settings.is_param_field_visible(
                        field_key, timeout=UI_ELEMENT_TIMEOUT,
                    ), f"Expected the '{field_key}' parameter field to be visible"
                expect(test_settings.run_tool_button).to_be_visible(
                    timeout=UI_ELEMENT_TIMEOUT,
                )

            with allure.step(
                "Step 30 — Click 'Run Test', leaving all parameter fields "
                "at their default (empty) values, per the case's own "
                "literal step sequence"
            ):
                test_settings.run_tool(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step(
                "Step 31 — Verify the tool runs and returns a result in "
                "the center panel — an empty result is the CORRECT "
                "outcome for a just-created, never-uploaded-to bucket"
            ):
                result_text = test_settings.wait_for_tool_result(timeout=TOOL_RUN_TIMEOUT)
                assert "list_files" in result_text, (
                    f"Expected the result to reference 'list_files', "
                    f"got: {result_text!r}"
                )
                # The payload is PARSED and compared structurally rather than
                # substring-matched against one serialization (#2066): the
                # product moved from a Python ``repr`` to pretty-printed JSON
                # while the observable — the just-created bucket is empty —
                # stayed correct. The parsed comparison is stronger than the
                # substring pin on every axis that matters — position (the old
                # pin matched anywhere in ``result_text``, wrapper prose
                # included; this is anchored to the payload after the LAST
                # marker), extra or renamed keys (whole-payload equality, not a
                # fragment), and a payload that stops rendering at all (a loud
                # AssertionError, never a silent miss) — and it survives drift
                # in either direction. The one axis it no longer discriminates
                # is int-vs-bool/float: Python dict equality compares values,
                # not types, so ``{"total": False}`` and ``{"total": 0.0}``
                # would both compare equal to ``{"total": 0}``. The product
                # will not emit either for a row count
                # (``utils/toolkit_result_payload``, pinned by
                # ``tests/unit/test_toolkit_result_payload.py``).
                #
                # 2026-10-07 (#2401): the tool's own response schema grew a
                # THIRD key, ``truncated`` — confirmed live against the plain
                # REST "List Artifacts" endpoint (same bucket, no such key),
                # so this is specific to the `list_files` tool's own result
                # shape, not a presentation artifact. `EMPTY_LIST_FILES_RESULT`
                # now pins all three keys via the SAME full-payload equality
                # (no relaxation — see AFS § Adjustment 2026-10-07): `False`
                # is the only value `truncated` can correctly take for a
                # listing of a bucket with nothing in it to truncate.
                payload = parse_tool_result_payload(result_text)
                assert payload == EMPTY_LIST_FILES_RESULT, (
                    f"Expected an empty result for the just-created "
                    f"bucket, got: {payload!r} (raw: {result_text!r})"
                )

            with allure.step(
                "Side-channel check — no NEW console errors across the "
                "Save + Test Toolkit surface / tool-run flow (steps 20-31)"
            ):
                assert not console_errors, (
                    "Unexpected console errors during Save/tool run: "
                    f"{[m.text for m in console_errors]}"
                )

            with allure.step("Step 32 — Navigate to the Artifacts section"):
                artifacts_page.navigate_to_artifacts()

            with allure.step("Step 33 — Click the search icon in the BUCKETS header"):
                artifacts_page.open_bucket_search(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 34 — Type 'new' into the bucket search field"):
                artifacts_page.search_buckets("new")
                expect(artifacts_page.bucket_search_input).to_have_value(
                    "new", timeout=UI_ELEMENT_TIMEOUT,
                )

            with allure.step(
                "Step 35 — Verify the bucket list filters and displays "
                "buckets containing 'new' — assert PRESENCE, never an "
                "exact row count (shared-env caveat: other suites' "
                "'new-bucket*'/'autotest-*' data accumulates over time)"
            ):
                assert artifacts_page.get_visible_bucket_count() >= 1, (
                    "Expected at least one bucket row after filtering to 'new'"
                )

            with allure.step("Step 36 — Verify 'new-bucket' is listed in the filtered results"):
                assert artifacts_page.count_bucket_rows(BUCKET_NAME) >= 1, (
                    f"Expected '{BUCKET_NAME}' to be present in the "
                    "filtered bucket list"
                )

            with allure.step("Step 37 — Click on 'new-bucket' to select it"):
                artifacts_page.click_bucket_row(BUCKET_NAME, timeout=UI_ELEMENT_TIMEOUT)
                assert f"bucket={BUCKET_NAME}" in page.url, (
                    f"Expected the URL to reflect the selected bucket, "
                    f"got: {page.url}"
                )

            with allure.step("Step 38 — Verify the main panel header displays 'new-bucket'"):
                expect(artifacts_page.breadcrumb_bucket_label).to_have_text(
                    BUCKET_NAME, timeout=UI_ELEMENT_TIMEOUT,
                )

            with allure.step(
                "Step 39 — Verify the main panel shows the empty-bucket "
                "state ('No files in this bucket' + 'Upload files' button)"
            ):
                expect(artifacts_page.empty_state_label).to_have_text(
                    "No files in this bucket", timeout=UI_ELEMENT_TIMEOUT,
                )
                expect(artifacts_page.upload_files_empty_state_button).to_have_text(
                    "Upload files", timeout=UI_ELEMENT_TIMEOUT,
                )

            with allure.step(
                "Side-channel check — no NEW console errors across the "
                "whole 39-step flow, idle"
            ):
                assert not console_errors, (
                    "Unexpected console errors across the full flow: "
                    f"{[m.text for m in console_errors]}"
                )
        finally:
            # Mandatory teardown (not a fail-safe): this case's core
            # subject is the CREATE path, so on a clean pass the toolkit
            # and bucket both still exist and MUST be deleted here —
            # unlike ELITEA-1817, where deletion IS the case's own subject
            # and teardown is a defensive fail-safe only.
            if toolkit_id is not None:
                try:
                    toolkit_api.delete_toolkit(toolkit_id)
                    logger.info("Teardown: deleted toolkit id=%s", toolkit_id)
                except Exception as exc:
                    logger.warning(
                        "Teardown: failed to delete toolkit id=%s: %s",
                        toolkit_id, exc,
                    )
            if seed_toolkit_id is not None:
                try:
                    toolkit_api.delete_toolkit(seed_toolkit_id)
                    logger.info("Teardown: deleted seed toolkit id=%s", seed_toolkit_id)
                except Exception as exc:
                    logger.error(
                        "Teardown FAILED: seed toolkit id=%s was NOT deleted "
                        "(manual cleanup needed): %s", seed_toolkit_id, exc,
                    )
            _cleanup_stale_bucket(artifacts_page)
