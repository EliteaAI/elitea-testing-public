"""Skills List Page - Dashboard view for browsing skills.

Handles: /skills/all
- Skills list display
- Navigate to create skill
"""

import re
import time
import logging
from playwright.sync_api import Locator, Page, Response, TimeoutError as PlaywrightTimeoutError

from .base_page import BasePage
from .locator_descriptor import LocatorDescriptor, ScopedLocator
from components.mui import Dialog
from utils.actions import action


logger = logging.getLogger("elitea.pages.skills_list")


class SkillsListPage(BasePage):
    """Page object for the skills list/dashboard page.

    URL: /skills/all
    """

    page_header = LocatorDescriptor(
        testid="skills-page-header",
        description="Skills page header"
    )

    skills_add_button = LocatorDescriptor(
        testid="skills-add-button",
        description="Skills list '+' Add button that opens the add menu"
    )

    import_button = LocatorDescriptor(
        testid="skills-import-button",
        description="'Import from file' item of the Skills Add menu (only rendered once the menu is open)"
    )

    import_preview_name = LocatorDescriptor(
        testid="skill-import-preview-name",
        description="Import parameters dialog — previewed skill name"
    )

    import_preview_type_version = LocatorDescriptor(
        testid="skill-import-preview-type-version",
        description="Import parameters dialog — previewed 'Type: ... | Version: ...' label"
    )

    import_preview_description = LocatorDescriptor(
        testid="skill-import-preview-description",
        description="Import parameters dialog — previewed skill description (expanded details)"
    )

    import_preview_instructions = LocatorDescriptor(
        testid="skill-import-preview-instructions",
        description="Import parameters dialog — previewed skill instructions (expanded details)"
    )

    import_preview_files = LocatorDescriptor(
        testid="skill-import-preview-files",
        description="Import parameters dialog — 'Files (N)' block listing the ZIP package's file paths"
    )

    import_dialog = LocatorDescriptor(
        role="dialog",
        description="Import parameters dialog (MUI dialog); its text carries the 'Files (N):' heading of the ZIP package",
        suggested_testid="skill-import-dialog",
    )

    import_success_toast_message = LocatorDescriptor(
        testid="toast-message",
        description="App-wide Toast component's message container"
    )

    # Toast severity root (Toast.jsx's MUI <Alert>) — ELITEA-2438 addition,
    # mirroring ChatPage.toast_alert / PipelineDetailPage's identical field.
    # Testid is the stable identity; severity is state carried via
    # data-severity, per the "testid = identity, state via data-*" policy —
    # never a severity-suffixed testid.
    toast_alert = LocatorDescriptor(
        testid="toast-alert",
        description="App-wide toast Alert root; carries data-severity (info/warning/error/success)."
    )

    # Severity-scoped toast alert selector — testid identity + data-severity
    # state filter, the compliant shape for a state-dependent assertion.
    TOAST_ALERT_SEVERITY = '[data-testid="toast-alert"][data-severity="{}"]'

    # Scoped sub-selector — the toast message text node, read from inside a
    # severity-scoped toast_alert (see ``get_toast_text()``).
    TOAST_MESSAGE_SELECTOR = '[data-testid="toast-message"]'

    # NOTE: no `toast_dismiss_button` field here (removed ELITEA-2428 round 2
    # fix). It was added in ELITEA-2438 mirroring `ChatPage.toast_dismiss_
    # button`, but — unlike ChatPage, which wires it via `dismiss_toast_
    # alert()` — no method or test on THIS page ever called it; it was
    # genuinely dead code, only masked because a since-fixed reference-
    # scoping bug in `test_skills_list_page_locator_inventory.py` credited
    # `ChatPage`'s own `self.toast_dismiss_button.click()` as a (false)
    # reference for this page's field. Re-add it only alongside a real
    # dismiss method/caller on SkillsListPage — same rule as
    # `entity_card_icon` / `table_view_button` above.

    search_input = LocatorDescriptor(
        testid="agent-search-input",
        description=(
            "Page-header search input. Shared SearchBar component "
            "(EliteaUI/src/components/SearchBar.jsx, rendered from "
            "RightPanel.jsx) — the testid literally says 'agent' even "
            "though this same instance renders on the Skills page "
            "(ELITEA-3751 AFS Concrete Handles); not a functional defect."
        )
    )

    search_send_button = LocatorDescriptor(
        testid="search-send-button",
        description=(
            "Send-icon button next to the search input (StyledSendIcon, "
            "SearchBar.jsx onClick={onSearch}) — one of the two intended "
            "activation modes that trigger the grid-fetch (the other is "
            "pressing Enter in the input). Renamed from "
            "skills-search-send-button by EliteaUI PR #581 review fix e0407b70."
        )
    )

    skill_card_name = LocatorDescriptor(
        testid="entity-card-name",
        description=(
            "Skill card name (title) — shared component testid (Card.jsx, "
            "renders for skills/agents/pipelines alike); collection locator, "
            "one per visible card."
        )
    )

    skill_card = LocatorDescriptor(
        testid="entity-card",
        description=(
            "Skill card outer container (Card.jsx wrapper Box) — scopes "
            "per-card queries (e.g. that card's own tag chips) without an "
            "xpath-ancestor/CSS-class hack. Shared component testid; "
            "collection locator, one per visible card."
        )
    )

    # ELITEA-2428 — card-view toggle button. Shared ViewToggle.jsx component
    # hardcodes 'agent-*' as its default prop values and Skills.jsx renders
    # <ViewToggle /> with no override, so the Skills page's toggle literally
    # carries this agent-prefixed testid (confirmed live + via source,
    # ViewToggle.jsx lines 14-15 / Skills.jsx:70 — functionally correct on
    # this page, not a defect; do not rename). Mirrors
    # AgentsListPage.card_view_button minus the legacy `fallback=` param
    # (forbidden in new code). NOTE: the companion `table_view_button` field
    # is intentionally NOT added here — this case never switches to table
    # view, and a field this test never calls would be unreferenced dead
    # code per the "referenced = called on the test's actual code path"
    # ruling (fix round 2 — round 1's own regression guard had a scoping bug
    # that let an earlier version of this field ship unreferenced; see
    # test_skills_list_page_locator_inventory.py). A future case that
    # exercises table view adds it then.
    card_view_button = LocatorDescriptor(
        testid="agent-card-view-button",
        description="Switch to card view (Skills page reuses the shared "
                     "ViewToggle.jsx default testid)"
    )

    # ELITEA-2428 — card icon (shared Card.jsx/EntityIcon; pre-existing on
    # `automation/testids` only, from ELITEA-1899 — awaiting human
    # cherry-pick to `main`; see the AFS's Concrete Handles PROVENANCE
    # note). NOTE: a freshly created skill has no custom icon set, so
    # EntityIcon.jsx renders the generic `EntityTypeIcon` SVG glyph inside
    # this container, NOT the `entity-card-icon-img` <img> (that inner
    # testid only renders when `icon.url` is set — confirmed live this
    # run; AFS amended accordingly). Only the outer container testid is
    # wired here since this case's test data is always icon-less; a future
    # case asserting a CUSTOM icon's src would add the img field then.
    #
    # Scoped sub-selector ONLY — no unscoped page-wide LocatorDescriptor
    # field for this testid. `entity-card-icon` repeats once per visible
    # card, so the only thing that's ever exercised is a *specific* card's
    # icon via ``card_icon_locator()`` below (mirrors ``CARD_TAG_CHIP``'s
    # pattern of a class-level testid constant used inside a
    # `card.locator(...)` scope); an unscoped field would resolve to the
    # first card page-wide and go unreferenced (reviewer finding, ELITEA-2428
    # round 1 — see AgentsListPage.entity_card_icon for the same dead-code
    # shape, pre-existing tech debt, not replicated here).
    CARD_ICON_SELECTOR = '[data-testid="entity-card-icon"]'

    # Card's custom-icon `<img>` (inner, shared `Card.jsx`/`EntityIcon`
    # testid — pre-existing since ELITEA-1899, already flagged as a
    # page-object gap by ELITEA-2428's own AFS/Automation Hints). Only
    # renders when the skill has a custom icon set (`icon.url` truthy) —
    # its presence/absence IS the "custom vs default" signal, distinct from
    # `entity-card-icon` (the outer container, present unconditionally for
    # both the `<img>` and the generic `EntityTypeIcon` SVG glyph cases).
    # Wired here for ELITEA-2605, which is the first case asserting a
    # CUSTOM icon's src rather than just the container's presence. Scoped
    # sub-selector only — see :meth:`card_icon_img_locator`.
    CARD_ICON_IMG_SELECTOR = '[data-testid="entity-card-icon-img"]'

    tags_panel_clear_all = LocatorDescriptor(
        testid="tags-panel-clear-all",
        description=(
            "\"Clear all\" button in the page-header Tags filter panel "
            "(Categories.jsx) — only rendered while a tag filter is active."
        )
    )

    tags_panel_empty_state = LocatorDescriptor(
        testid="tags-panel-empty-state",
        description=(
            "Page-header Tags filter panel's empty-state message "
            "(Categories.jsx, `No {title} to display.`) — rendered instead "
            "of any chip once the project has zero tags to show. Added "
            "ELITEA-2433 (was previously untestid'd prose)."
        )
    )

    # Dynamic (runtime-parameterized) testid template — Tags filter panel's
    # per-tag chip (Categories.jsx StyledChip). See ``filter_by_tag()``.
    TAGS_PANEL_CHIP = '[data-testid="tags-panel-chip-{}"]'

    # Scoped sub-selector — a skill card's own (non-overflow) tag chip.
    # See ``get_card_tags()``.
    CARD_TAG_CHIP = '[data-testid="entity-card-tag-chip"]'

    # Scoped sub-selector — a skill card's "+N" tag-overflow badge (rendered
    # instead of further chips once the card holds more tags than
    # ``CardTagSection.jsx``'s ``MAX_NUMBER_TAGS_SHOWN`` (2) — ELITEA-2434
    # exploration finding: a skill with >2 tags never renders every tag as
    # its own chip). See ``get_card_tag_overflow_text()``.
    CARD_TAG_OVERFLOW = '[data-testid="entity-card-tag-overflow"]'

    # Dynamic (runtime-parameterized) testid template — a skill card's own
    # "Pin to top"/"Unpin from top" icon button (shared PinButton.jsx
    # component; getPinTestIdSlug() maps skill cards -> 'skill'). Confirmed
    # live PRE-EXISTING testid for ELITEA-2435 (see test-specs/skills/
    # l3_skill-pin-unpin-flow_ELITEA-2435.md, Concrete Handles) — no
    # add-data-testid round-trip needed for this element. See
    # ``pin_toggle_button()``.
    SKILL_PIN_TOGGLE_BUTTON = '[data-testid="skill-pin-toggle-button-{}"]'

    # ELITEA-4634 — table view + row "Run" action (Skills list).
    table_view_button = LocatorDescriptor(
        testid="agent-table-view-button",
        description="Switch to table view (Skills page reuses the shared ViewToggle.jsx default testid)",
    )

    # Row overflow ("more") button; id is stable per skill. Use .within(page, skill_id).
    ROW_ACTION_BUTTON = ScopedLocator(
        css='button[id="{}-skill-action"]',
        description="Table-row three-dot menu button (id template, aria-label 'more'); no testid on DEV",
        suggested_testid="skill-row-action-menu-button-{}",
    )

    # 'skill-run-menu-item' exists on every row's hidden menu (non-unique page-wide), so use the
    # role rung, unique while exactly one row menu is open.
    ROW_RUN_MENU_ITEM = ScopedLocator(
        role="menuitem",
        name="Run",
        exact=True,
        description="'Run' item of the open row menu (testid skill-run-menu-item is non-unique page-wide)",
        suggested_testid="skill-row-run-menu-item",
    )

    def row_action_button(self, skill_id) -> Locator:
        """Return the table-row overflow button of *skill_id*."""
        return self.ROW_ACTION_BUTTON.within(self.page, skill_id)

    @action("Run skill from table-row menu")
    def run_skill_from_row(self, skill_id, timeout: int = 10000) -> None:
        """Open the row menu of *skill_id* and click 'Run' (opens the skill detail with the test panel)."""
        self.row_action_button(skill_id).click(timeout=timeout)
        run_item = self.ROW_RUN_MENU_ITEM.within(self.page)
        run_item.wait_for(state="visible", timeout=timeout)
        run_item.click()

    def __init__(self, page: Page):
        super().__init__(page)

    # ------------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------------

    @action("Navigate to skills list")
    def navigate(self):
        """Navigate to the skills dashboard and wait until ready."""
        super().navigate("/skills/all")
        self.wait_for_page_load()
        logger.info("Navigated to skills dashboard and page loaded")

    @action("Navigate to create skill")
    def navigate_to_create(self):
        """Navigate directly to the create skill page.

        Uses direct URL navigation for reliability.
        """
        super().navigate("/skills/create")
        self.wait_for_network(timeout=10000)
        logger.info("Navigated to create skill page")

    # ------------------------------------------------------------------
    # Wait helpers
    # ------------------------------------------------------------------

    def wait_for_page_load(self, timeout: int = 15000):
        """Wait for the skills list page to fully load.

        Uses a regex with $ anchor to ensure we are on /skills/all and not
        on /skills/all/{id} (the detail page URL).  Glob patterns like
        **/skills/all also match /skills/all/4, so regex is required here.
        """
        self.page.wait_for_url(
            re.compile(r".*/skills/all/?$"),
            timeout=timeout,
        )
        self.wait_for_network(timeout=5000)
        self.dismiss_banner_if_present()
        logger.info("Skills list page loaded")

    def verify_dashboard_header_visible(self):
        """Verify the Skills header is visible.

        Mirrors ``AgentsListPage.verify_dashboard_header_visible()``.
        Uses global timeout (10s) configured in conftest.py.
        """
        self.page_header.wait_for(state="visible")
        logger.info("Verified dashboard header is visible")

    # ------------------------------------------------------------------
    # List queries
    # ------------------------------------------------------------------

    def get_skill_card_names(self, timeout: int = 5000) -> list[str]:
        """Return names of all skill cards visible on the dashboard.

        Mirrors ``AgentsListPage.get_agent_card_names()``.

        Returns:
            List of skill name strings.
        """
        self.wait_for_network(timeout=timeout)
        cards = self.skill_card_name

        try:
            cards.first.wait_for(state="visible", timeout=timeout)
        except PlaywrightTimeoutError:
            return []

        names = []
        for i in range(cards.count()):
            names.append(cards.nth(i).text_content().strip())
        return names

    def skill_exists_in_list(self, name: str) -> bool:
        """Return True if a skill with the given name is currently visible.

        Point-in-time check — no waiting.  Uses case-insensitive match
        because the UI title-cases skill names.

        Args:
            name: Skill name to look for (case-insensitive substring).

        Returns:
            True if the skill is visible right now, False otherwise.
        """
        cards = self.skill_card_name.all()
        return any(name.lower() in (c.text_content() or "").lower() for c in cards)

    def get_visible_skill_names(self) -> list[str]:
        """Return the names of all skill cards currently visible in the grid.

        Point-in-time check — no waiting. Companion to
        :meth:`skill_exists_in_list`, used when a test needs the exact set
        of visible skills (e.g. tag-filter exclusion checks), not just a
        single name's presence.

        Returns:
            List of card name strings, in display order (as rendered — not
            lower-cased; callers doing case-insensitive comparison should
            lower-case both sides themselves).
        """
        cards = self.skill_card_name.all()
        return [(c.text_content() or "").strip() for c in cards]

    def get_card_tags(self, skill_name: str) -> list[str]:
        """Return the tag chip texts currently rendered on a specific skill's card.

        LOCATOR: each tag chip carries its own ``entity-card-tag-chip``
        testid, set on ``CardTagSectionItem``'s root element
        (``EliteaUI/src/components/CardTagSectionItem.jsx``, rendered via
        ``CardTagSection.jsx``) — distinct from the "+N" overflow badge,
        which now carries ``entity-card-tag-overflow`` instead (a boolean
        ``isOverflow`` prop drives which testid renders; ELITEA-3752
        rework). Scoped to the specific card via the ``entity-card``
        container testid on ``Card.jsx``'s outer wrapper, filtered to the
        card whose ``entity-card-name`` matches ``skill_name`` — so two
        cards can't cross-contaminate each other's tags, and the "+N"
        overflow badge / ``Like.jsx``'s like-count element (previously a
        collision risk under the shared ``.MuiTypography-bodySmall`` CSS
        class) can no longer be picked up by this query.

        Args:
            skill_name: The skill's exact name shown on its card
                (case-insensitive substring match, consistent with
                :meth:`skill_exists_in_list`).

        Returns:
            List of tag text strings currently rendered on that card, in
            display order. Empty list if the card isn't found.
        """
        card_name = self.skill_card_name.filter(
            has_text=re.compile(re.escape(skill_name), re.IGNORECASE)
        ).first
        if card_name.count() == 0:
            return []
        card = self.skill_card.filter(has=card_name).first
        tag_labels = card.locator(self.CARD_TAG_CHIP)
        return [
            (tag_labels.nth(i).text_content() or "").strip()
            for i in range(tag_labels.count())
        ]

    def get_card_tag_overflow_text(self, skill_name: str) -> str:
        """Return a specific skill card's "+N" tag-overflow badge text.

        LOCATOR: :attr:`CARD_TAG_OVERFLOW`, scoped to the card the same way
        as :meth:`get_card_tags`. ``CardTagSection.jsx`` only ever renders
        the first ``MAX_NUMBER_TAGS_SHOWN`` (2) tags as individual chips —
        a skill with more tags than that shows this overflow badge instead
        of a 3rd/4th chip (confirmed live/source-side, ELITEA-2434).

        Args:
            skill_name: The skill's exact name shown on its card
                (case-insensitive substring match, consistent with
                :meth:`skill_exists_in_list`).

        Returns:
            The overflow badge's text (e.g. ``"+2"``), or ``""`` if the
            card isn't found or has no overflow badge (≤2 tags).
        """
        card_name = self.skill_card_name.filter(
            has_text=re.compile(re.escape(skill_name), re.IGNORECASE)
        ).first
        if card_name.count() == 0:
            return ""
        card = self.skill_card.filter(has=card_name).first
        overflow = card.locator(self.CARD_TAG_OVERFLOW)
        if overflow.count() == 0:
            return ""
        return (overflow.first.text_content() or "").strip()

    def card_icon_locator(self, name: str) -> Locator:
        """Return the ``entity-card-icon`` element for a specific skill's card.

        LOCATOR: scopes ``skill_card`` by visible name text, then reads the
        card's own ``entity-card-icon`` container testid — the case only
        requires the icon glyph to be present (see AFS Concrete Handles: "a
        generic skill glyph, visually present on every card regardless of
        whether the skill has a custom icon set"), which this container
        renders for both the custom-icon (``<img>``) and generic-glyph
        (``EntityTypeIcon`` SVG) cases alike.

        Args:
            name: Exact skill name to match the card by.

        Returns:
            The ``Locator`` for that card's icon container.
        """
        card = self.skill_card.filter(has_text=name).first
        return card.locator(self.CARD_ICON_SELECTOR)

    def card_icon_img_locator(self, name: str) -> Locator:
        """Return the ``entity-card-icon-img`` inner `<img>` for a specific
        skill's card — present ONLY when the skill has a custom icon set.

        LOCATOR: scopes ``skill_card`` by visible name text (same idiom as
        :meth:`card_icon_locator`), then reads the card's inner
        ``entity-card-icon-img`` testid (:attr:`CARD_ICON_IMG_SELECTOR`).
        Unlike :meth:`card_icon_locator` (the outer container, present for
        both custom-icon and default-glyph cards), this element's very
        presence IS the "has custom icon" signal — absent entirely for a
        skill with no custom icon (ELITEA-2605 AFS Concrete Handles).

        Args:
            name: Exact skill name to match the card by.

        Returns:
            The ``Locator`` for that card's inner icon `<img>` (count() == 0
            when the skill has no custom icon).
        """
        card = self.skill_card.filter(has_text=name).first
        return card.locator(self.CARD_ICON_IMG_SELECTOR)

    def is_card_view_active(self) -> bool:
        """Check if card view is currently the active list view.

        Mirrors ``AgentsListPage.is_card_view_active()`` — MUI ToggleButton
        sets ``aria-pressed="true"`` when active.

        Returns:
            True if card view is active, False otherwise.
        """
        try:
            pressed = self.card_view_button.get_attribute("aria-pressed")
            return pressed == "true"
        except Exception:
            classes = self.card_view_button.get_attribute("class") or ""
            return "selected" in classes.lower() or "active" in classes.lower()

    # ------------------------------------------------------------------
    # Pin/Unpin (ELITEA-2435)
    # ------------------------------------------------------------------

    def pin_toggle_button(self, skill_id) -> Locator:
        """Return the list-row "Pin to top"/"Unpin from top" icon button for *skill_id*."""
        return self.page.locator(self.SKILL_PIN_TOGGLE_BUTTON.format(skill_id))

    def click_skill_card(self, skill_name: str, timeout: int = 10000) -> None:
        """Click the already-rendered skill card matching *skill_name*.

        Assumes the caller is already on ``/skills/all`` (e.g. right after
        asserting card order) — mirrors
        ``CredentialsListPage.click_credential_card()``. Does not wait for
        the detail page to load; callers should follow up with
        ``SkillDetailPage(page).wait_for_page_load()``.

        Args:
            skill_name: The skill's exact name (card title text).
            timeout: Maximum wait time in milliseconds for the card to render.
        """
        card = self.skill_card.filter(has_text=skill_name)
        card.first.wait_for(state="visible", timeout=timeout)
        card.first.click()

    def get_pin_toggle_label(self, skill_id) -> str:
        """Return the button's current accessible label ("Pin to top" / "Unpin from top").

        Read as an attribute off the already-testid-located button — not used
        as a locator strategy (testid-only policy, .agents/testing.md).
        """
        return self.pin_toggle_button(skill_id).get_attribute("aria-label") or ""

    @action("Toggle skill pin (list view)")
    def click_pin_toggle(self, skill_id) -> Response:
        """Click the list-row pin/unpin button and wait for the underlying
        ``POST``/``DELETE .../social/pin/prompt_lib/{project}/skill/{id}``
        response, per the AFS's wait-on-network-response guidance (no fixed sleep).

        Returns:
            The matched Playwright ``Response``.
        """
        pattern = "/social/pin/prompt_lib/"
        with self.page.expect_response(
            lambda r: pattern in r.url and r.url.rstrip("/").endswith(f"/skill/{skill_id}")
        ) as response_info:
            self.pin_toggle_button(skill_id).click()
        return response_info.value

    def wait_for_skill_absent(self, name: str, timeout: int = 10000):
        """Wait until a skill is no longer visible in the list.

        Use after deletion — waits for the list to re-fetch and remove the
        skill card.  Succeeds immediately if the skill is already absent.

        Args:
            name: Skill name (case-insensitive).
            timeout: How long to wait in ms.
        """
        deadline = time.time() + timeout / 1000
        while time.time() < deadline:
            if not self.skill_exists_in_list(name):
                return
            self.page.wait_for_timeout(500)
        raise TimeoutError(
            f"Skill '{name}' still visible in list after {timeout}ms"
        )

    # ------------------------------------------------------------------
    # Search (ELITEA-3751)
    # ------------------------------------------------------------------
    #
    # SearchBar.jsx's onChange handler deliberately only updates local
    # component state — it never fetches. The grid-fetching endpoint
    # (GET .../elitea_core/skills/prompt_lib/{project}?...&query=<text>)
    # only re-fires on one of two intended activation events: pressing
    # Enter in the input, or clicking the send-icon button. A fill-and-wait
    # alone does NOT activate the filter — this is confirmed, intended
    # product behavior (see AFS ELITEA-3751), not a workaround for a bug.

    SKILLS_GRID_ENDPOINT = "/elitea_core/skills/prompt_lib/"

    def _wait_for_grid_response(self, timeout: int):
        """Context manager waiting for the grid-fetching GET to resolve."""
        return self.page.expect_response(
            lambda r: self.SKILLS_GRID_ENDPOINT in r.url and r.request.method == "GET",
            timeout=timeout,
        )

    def _settle_after_grid_response(self):
        """Give the grid a moment to re-render after its response resolves.

        Mirrors :meth:`filter_by_tag`'s documented lag: the response
        resolving doesn't guarantee the grid has re-rendered yet (RTK
        Query → Redux store → React re-render is one more tick) — querying
        ``entity-card-name`` immediately after the response can still
        return the pre-filter card set.
        """
        self.wait_for_network(timeout=5000)
        self.page.wait_for_timeout(300)

    def _type_query(self, query: str, timeout: int):
        """Type a query into the search input via real keyboard events.

        ``StyledInputBase`` (MUI ``InputBase``) needs real keyboard events
        to trigger React's ``onChange`` — Playwright's ``.fill()`` sets the
        DOM value directly and React's controlled-input tracking doesn't
        see it as user input (``.claude/rules/mui-patterns.md`` § MUI Form
        Fields), so ``searchString`` component state never updates and the
        subsequent Enter/send-icon activation submits a stale (empty)
        query. ``press_sequentially`` fires the same keydown/input events a
        real user typing would.

        Args:
            query: Text to type.
            timeout: Maximum wait time in milliseconds for the input to be visible.
        """
        self.search_input.wait_for(state="visible", timeout=timeout)
        self.search_input.click(force=True)
        self.search_input.press_sequentially(query, delay=50)

    @action("Search skills (Enter activation)")
    def search(self, query: str, timeout: int = 10000):
        """Type the query and press Enter to activate the grid fetch.

        Args:
            query: Text to search for.
            timeout: Maximum wait time in milliseconds for the grid response.
        """
        logger.info("Searching skills for: %r (Enter activation)", query)
        self._type_query(query, timeout)
        with self._wait_for_grid_response(timeout):
            self.search_input.press("Enter")
        self._settle_after_grid_response()
        logger.info("Search activated via Enter for query: %r", query)

    @action("Search skills (send-icon activation)")
    def search_via_send_button(self, query: str, timeout: int = 10000):
        """Type the query and click the send-icon to activate the grid fetch.

        Alternate activation mode to :meth:`search` — both are intended
        entry points per ``SearchBar.jsx`` (``onKeyDown`` on Enter,
        ``onClick={onSearch}`` on the send-icon).

        Args:
            query: Text to search for.
            timeout: Maximum wait time in milliseconds for the grid response.
        """
        logger.info("Searching skills for: %r (send-icon activation)", query)
        self._type_query(query, timeout)
        with self._wait_for_grid_response(timeout):
            self.search_send_button.click()
        self._settle_after_grid_response()
        logger.info("Search activated via send-icon for query: %r", query)

    @action("Clear skills search")
    def clear_search(self, timeout: int = 10000):
        """Clear the search box, restoring the full grid.

        Bare ``.fill("")`` was unreliable during analyst exploration on
        this input (one attempt left stale characters concatenated with
        new input) — see AFS ELITEA-3751 Concrete Handles. Clears via the
        native ``HTMLInputElement`` value-setter + a bubbling ``input``
        event instead (mirrors a real backspace-to-empty).

        Confirmed live (Phase 2 exploration): this alone re-fetches the
        grid — ``SearchBar.jsx``'s ``onChange`` handler (``handleInputChange``)
        calls ``onClear()`` directly whenever the value becomes empty with
        no active tag filters, which dispatches ``resetQuery()`` and causes
        an immediate re-fetch; no Enter/send-icon press is needed or wanted
        here. (Pressing Enter afterward would instead re-run ``onSearch()``
        with an empty, sub-minimum-length string, surfacing the "at least 3
        letters" toast for no benefit — see :meth:`search_below_min_length`.)

        A re-fetch only happens if the Redux ``query`` state actually
        changes. If the field held leftover text from a query that was
        NEVER actually dispatched (e.g. a sub-minimum-length attempt via
        :meth:`search_below_min_length` — state stayed at its previous
        value the whole time), clearing is a no-op transition and no
        request fires; this is tolerated rather than treated as a failure.

        Args:
            timeout: Maximum wait time in milliseconds for the grid response.
        """
        logger.info("Clearing skills search")
        self.search_input.wait_for(state="visible", timeout=timeout)
        clear_js = (
            "el => {"
            " const setter = Object.getOwnPropertyDescriptor("
            "   window.HTMLInputElement.prototype, 'value').set;"
            " setter.call(el, '');"
            " el.dispatchEvent(new Event('input', { bubbles: true }));"
            "}"
        )
        try:
            with self._wait_for_grid_response(timeout=min(timeout, 3000)):
                self.search_input.evaluate(clear_js)
            self._settle_after_grid_response()
            logger.info("Search cleared and grid re-fetched")
        except PlaywrightTimeoutError:
            logger.info(
                "Search cleared — no grid re-fetch (query state was already "
                "empty, e.g. a prior sub-minimum-length query never activated)"
            )

    @action("Attempt skills search below minimum query length")
    def search_below_min_length(self, query: str, timeout: int = 3000):
        """Type a sub-minimum-length query and press Enter; verify no fetch.

        EliteaUI enforces a client-side minimum search length
        (``MIN_SEARCH_KEYWORD_LENGTH = 3``, ``EliteaUI/src/common/
        constants.js``) inside ``SearchBar.jsx``'s ``onSearch()`` — below
        that length it shows a "must be at least 3 letters" toast instead
        of dispatching a query, for BOTH activation modes (Enter and the
        send-icon share the same ``onSearch`` callback). Confirmed live
        during ELITEA-3751 Phase 2 exploration — a 2-character query
        (e.g. the case's literal "Co") cannot activate the grid filter;
        see AFS Known Defects — Clarification #4 (case-text drift, not a
        product bug).

        Does not raise if the grid unexpectedly DOES fire — it returns
        ``False`` so the caller can assert honestly either way, rather
        than this helper silently swallowing a product regression.

        Args:
            query: A query string shorter than the minimum (e.g. ``"Co"``).
            timeout: Grace window in milliseconds to detect an unexpected fetch.

        Returns:
            True if the grid-fetching endpoint did NOT fire (expected,
            current product behavior); False if it unexpectedly did.
        """
        logger.info("Attempting sub-minimum-length skills search: %r", query)
        self._type_query(query, timeout=10000)
        try:
            with self._wait_for_grid_response(timeout):
                self.search_input.press("Enter")
            logger.warning(
                "Grid unexpectedly re-fetched for sub-minimum-length query %r", query
            )
            return False
        except PlaywrightTimeoutError:
            logger.info(
                "Confirmed: grid did not re-fetch for sub-minimum-length query %r", query
            )
            return True

    # ------------------------------------------------------------------
    # Tag filtering
    # ------------------------------------------------------------------

    @action("Filter skills by tag")
    def filter_by_tag(self, tag_name: str, timeout: int = 10000):
        """Click a tag chip in the page-header "Tags" filter panel.

        LOCATOR: the Tags-panel chip (``StyledChip`` in
        ``EliteaUI/src/components/Categories.jsx``) carries a dynamic
        ``tags-panel-chip-{name}`` testid (ELITEA-3752 rework) via the
        :attr:`TAGS_PANEL_CHIP` template constant.

        Waits for the grid-fetching endpoint
        (``GET .../elitea_core/skills/prompt_lib/{project}?...``) to re-fire
        with the new ``tags=<id>`` query param before returning — the URL
        updates synchronously via React Router, but the grid re-render
        depends on the API round trip.

        Args:
            tag_name: Tag chip text to click (e.g. ``"formatting"``).
            timeout: Maximum wait time in milliseconds for the grid response.
        """
        logger.info("Filtering skills by tag: %r", tag_name)
        with self.page.expect_response(
            lambda r: "/elitea_core/skills/prompt_lib/" in r.url
            and r.request.method == "GET",
            timeout=timeout,
        ):
            self.page.locator(self.TAGS_PANEL_CHIP.format(tag_name)).click()
        # The response resolving doesn't guarantee the grid has re-rendered
        # yet (RTK Query → Redux store → React re-render is one more tick) —
        # confirmed live: querying entity-card-name immediately after the
        # response can still return the pre-filter card set.
        self.wait_for_network(timeout=5000)
        self.page.wait_for_timeout(300)
        logger.info("Tag filter applied: %r — URL: %s", tag_name, self.page.url)

    @action("Clear tag filter")
    def clear_tag_filter(self, timeout: int = 10000):
        """Click "Clear all" in the Tags filter panel to reset the filter.

        LOCATOR: "Clear all" (``Tooltip`` wrapping an ``IconButton`` in
        ``Categories.jsx``) carries a static ``tags-panel-clear-all`` testid
        (ELITEA-3752 rework) — it is only rendered while a tag filter is
        active.

        Waits for the grid-fetching endpoint to re-fire with the ``tags``
        param cleared before returning.

        Args:
            timeout: Maximum wait time in milliseconds for the grid response.
        """
        logger.info("Clearing tag filter")
        with self.page.expect_response(
            lambda r: "/elitea_core/skills/prompt_lib/" in r.url
            and r.request.method == "GET",
            timeout=timeout,
        ):
            self.tags_panel_clear_all.click()
        # See filter_by_tag() docstring — grid re-render lags the response.
        self.wait_for_network(timeout=5000)
        self.page.wait_for_timeout(300)
        logger.info("Tag filter cleared — URL: %s", self.page.url)

    @action("Check Tags filter panel empty state")
    def is_tags_panel_empty(self, timeout: int = 10000) -> bool:
        """Return True if the page-header Tags filter panel shows its empty state.

        LOCATOR: :attr:`tags_panel_empty_state` (``tags-panel-empty-state``,
        ``Categories.jsx``) — rendered instead of any ``tags-panel-chip-*``
        chip once the project has zero tags project-wide. Used as a second,
        independent signal (alongside the card-level chip check) that a
        removed tag is gone everywhere, not just off one card.

        Args:
            timeout: Maximum wait time in milliseconds for the empty-state
                message to render.

        Returns:
            True if the "No tags to display." message is visible.
        """
        try:
            self.tags_panel_empty_state.wait_for(state="visible", timeout=timeout)
            return True
        except PlaywrightTimeoutError:
            return False

    # ------------------------------------------------------------------
    # Import
    # ------------------------------------------------------------------

    @action("Upload skill file")
    def upload_skill_file(self, file_path: str):
        """Open Add -> Import from file and upload a file via the native file chooser.

        Unlike :meth:`import_skill`, this does NOT wait for the "Import
        parameters" dialog to appear — a file whose frontmatter is missing
        a required key (e.g. ``name``) is rejected client-side before that
        dialog ever renders (ELITEA-2438), so a caller that unconditionally
        waited on it would time out. Callers uploading a well-formed file
        should prefer :meth:`import_skill`, which builds on this method.

        Args:
            file_path: Absolute path to the ``.md`` file to upload.
        """
        logger.info("Uploading skill file (no dialog wait): %s", file_path)
        self.dismiss_announcement_dialog_if_present()
        self.skills_add_button.click()
        self.import_button.wait_for(state="visible", timeout=10000)
        with self.page.expect_file_chooser() as fc_info:
            self.import_button.click()
        file_chooser = fc_info.value
        file_chooser.set_files(file_path)

    @action("Import skill from file")
    def import_skill(self, file_path: str, timeout: int = 10000):
        """Import a skill from an exported ``.md`` file.

        Clicks the toolbar Import button, handles the native file chooser,
        and waits for the "Import parameters" dialog to render the parsed
        skill preview.  Does NOT click the dialog's Import (confirm) button
        — call :meth:`confirm_import` separately once the preview has been
        verified.

        Args:
            file_path: Absolute path to the ``.md`` file to upload.
            timeout: Maximum wait time in milliseconds for the dialog.
        """
        self.upload_skill_file(file_path)

        # Wait for the "Import parameters" dialog to render the parsed preview.
        dialog = Dialog.wait_for(self.page, timeout=timeout)
        dialog.get_by_text("Import parameters").wait_for(state="visible", timeout=timeout)
        logger.info("Import parameters dialog visible")

    def has_visible_dialog(self, timeout: int = 500) -> bool:
        """Return True if a MUI dialog (``[role="dialog"]``) is visible.

        Delegates to the shared ``components.mui.Dialog`` locator (used by
        this page's own :meth:`import_skill`) rather than introducing a new
        raw role selector — used to assert the ABSENCE of the "Import
        parameters" dialog after an invalid file upload (ELITEA-2438), where
        client-side validation rejects the file before that dialog ever
        renders.

        Args:
            timeout: Maximum wait time in milliseconds. Short by default —
                callers checking absence should already have waited for
                whatever positive signal (e.g. an error toast) proves the
                flow settled, so this is a fast confirmation, not a poll.
        """
        try:
            Dialog.wait_for(self.page, timeout=timeout)
            return True
        except PlaywrightTimeoutError:
            return False

    def get_toast_alert(self, severity: str):
        """Return the toast Alert locator scoped to a specific data-severity value.

        Testid identity (``toast-alert``) + a ``data-severity`` state filter
        — the compliant shape for a state-dependent assertion (state is
        never encoded in the testid itself). Mirrors
        ``ChatPage.get_toast_alert()``.

        Args:
            severity: e.g. "warning", "info", "error", "success".
        """
        return self.page.locator(self.TOAST_ALERT_SEVERITY.format(severity))

    def get_toast_text(self, severity: str, timeout: int = 10000) -> str:
        """Wait for a severity-scoped toast and return its message text.

        Args:
            severity: e.g. "warning", "info", "error", "success".
            timeout: Maximum wait time in milliseconds for the toast.
        """
        alert = self.get_toast_alert(severity)
        alert.wait_for(state="visible", timeout=timeout)
        message = alert.locator(self.TOAST_MESSAGE_SELECTOR)
        return (message.text_content() or "").strip()

    @action("Expand import preview details")
    def expand_import_preview_details(self, timeout: int = 10000):
        """Expand the "Show details" section of the Import parameters dialog.

        The dialog's entity card (``IWModalEntityCardWrapper``) renders its
        Description/Instructions preview fields collapsed by default
        (``defaultExpanded=false``) — the container is present in the DOM
        but has zero height until "Show details" is clicked, so preview
        text is not reliably readable before this call.

        Args:
            timeout: Maximum wait time in milliseconds for the button.
        """
        dialog = self.page.get_by_role("dialog")
        show_details_button = dialog.get_by_role("button", name="Show details")
        show_details_button.wait_for(state="visible", timeout=timeout)
        show_details_button.click()
        # Grid-template-rows CSS transition (0.4s) — wait for the
        # Instructions label to actually be visible rather than a fixed sleep.
        dialog.get_by_text("Instructions:").wait_for(state="visible", timeout=timeout)

    @action("Confirm import in dialog")
    def confirm_import(self, timeout: int = 15000):
        """Click the "Import parameters" dialog's Import (confirm) button.

        Scoped to the dialog because the toolbar Import button and the
        dialog's confirm button share the same accessible name ("Import").
        """
        logger.info("Confirming import")
        dialog = self.page.get_by_role("dialog")
        dialog.get_by_role("button", name="Import").click()
        self.page.wait_for_url("**/skills/all/**", timeout=timeout)
        self.wait_for_network(timeout=5000)
        logger.info("Import confirmed — URL: %s", self.page.url)
