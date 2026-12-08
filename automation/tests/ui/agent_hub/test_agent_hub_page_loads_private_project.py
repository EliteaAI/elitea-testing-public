"""Agents Discover — page loads successfully for Private project (ELITEA-2350).

Verifies Explore > Agents > Discover loads cleanly for a user in the "Private"
project context: "Agents" header with Yours/Discover tabs, the search bar with
its filter icon, the category rail (opened via the filter icon), and agent
cards in the main content area, with zero console errors.

Spec: test-specs/agent-hub/l2_agent-hub-page-loads-private-project_ELITEA-2350.md
(see its "Adjustment" section — the old /elitea-catalog page no longer exists).
"""

import logging

import allure
import pytest
from pages.agent_hub_page import AgentHubPage
from playwright.sync_api import Page, expect

logger = logging.getLogger("elitea.tests.agents")

pytestmark = [pytest.mark.ui, pytest.mark.agents, pytest.mark.regression, pytest.mark.p1, pytest.mark.new_verified]

UI_ELEMENT_TIMEOUT = 10_000

EXPECTED_PAGE_TITLE = "Agents: discover - Private"
EXPECTED_PAGE_HEADING = "Agents"
EXPECTED_SEARCH_PLACEHOLDER = "Search agents"

FEATURED_CATEGORY_LABELS = ["Trending", "My Liked", "New"]
# Categories named by the case. The rail is data-driven (admin categories), so a total is never pinned.
OTHER_CATEGORY_LABELS = [
    "Business Analyst",
    "DevOps",
    "Development",
    "Elitea",
    "Epam",
    "Knowledge & Documentation",
    "Project Management",
    "Quality Assurance",
    "Other",
]


class TestAgentHubPageLoadsPrivateProject:
    """ELITEA-2350: Catalog — page loads successfully for Private project (l2, high)."""

    @pytest.mark.tms("ELITEA-2350")
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "agent_hub/ELITEA-2350_agent-hub-page-loads-successfully-for-private-project.md",
        "onetest-ai Test Case link",
    )
    @allure.issue(
        "https://github.com/EliteaAI/elitea-testing-public/issues/3197",
        "Known defect: CSP default-icon image errors",
    )
    @pytest.mark.p1
    def test_agent_hub_page_loads_private_project(self, page: Page):
        """Catalog page loads without error for a Private-project
        user: heading, search bar, full category filter rail, and agent
        cards are all visible, with zero console errors."""
        agent_hub = AgentHubPage(page)

        console_capture = agent_hub.capture_console_errors()

        try:
            with allure.step("Step 1 — Hover over Explore in the left sidebar, select Agents, click Discover"):
                agent_hub.navigate()
                assert page.url.rstrip("/").endswith("/agents/discover"), (
                    f"Expected the Agents Discover URL, got: {page.url!r}"
                )
                assert page.title() == EXPECTED_PAGE_TITLE, (
                    f"Expected page title {EXPECTED_PAGE_TITLE!r}, got: {page.title()!r}"
                )
                # Project context: the tab title names the project (the collapsed sidebar selector shows only "P").

            with allure.step("Step 2 — Verify the 'Agents' header with the Yours / Discover tabs"):
                expect(agent_hub.page_heading).to_have_text(EXPECTED_PAGE_HEADING)
                expect(agent_hub.mode_project_tab).to_be_visible()
                expect(agent_hub.discover_tab).to_be_visible()
                agent_hub.expect_discover_tab_active()

            with allure.step("Step 3 — Verify the search bar and its filter icon are visible"):
                expect(agent_hub.search_input).to_be_visible()
                expect(agent_hub.search_input).to_have_attribute("placeholder", EXPECTED_SEARCH_PLACEHOLDER)
                expect(agent_hub.filters_button).to_be_visible()

            with allure.step("Step 4 — Click the filter icon and verify the category filters are displayed"):
                agent_hub.open_filter_rail(timeout=UI_ELEMENT_TIMEOUT)
                for label in FEATURED_CATEGORY_LABELS + OTHER_CATEGORY_LABELS:
                    expect(agent_hub.get_category_filter_chip(label)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 5 — Verify agent cards are displayed in sections in the main content area"):
                assert agent_hub.is_category_section_visible("trending", timeout=UI_ELEMENT_TIMEOUT), (
                    "'Trending' section heading should be visible"
                )
                card_count = agent_hub.get_agent_card_count()
                assert card_count >= 1, f"Expected at least 1 agent card, got {card_count}"

            with allure.step("Step 6 — Verify zero console errors during the whole page load"):
                # Known defect: #3197 (CSP image errors on load) — stays red (sanctioned RED); assertions strict.
                assert not console_capture, (
                    f"Unexpected console errors: {[m.text for m in console_capture]!r}"
                )
        finally:
            console_capture.stop()
