"""Agents Discover — filter agents by single category (ELITEA-2352).

Verifies that opening the filter rail via the search-bar filter icon on the
Agents Discover page (`/agents/discover`) and clicking a single category chip
selects that chip, filters the content area to that category's agents only,
and shows the matching content-list section title — with zero console errors.

Spec: test-specs/agent-hub/l3_agent-hub-filter-by-single-category_ELITEA-2352.md

Reuses `AgentHubPage` for navigation/heading, `open_filter_rail` (search-bar
filter icon) and the category filter-rail chip helpers.

Case-text drift (CLARIFICATION, filed — not a defect,
EliteaAI/elitea-testing-public#1212): case text claims a "reload category
items" icon appears next to the filtered section title; re-verified live on DEV
(2026-12-23) and in the frontend source — no such icon exists. Asserts the
title text only.

Chip selection state is read from `data-selected="true"/"false"` on each
category filter-rail chip — Playwright's accessibility-tree `[active]` marker
reflects DOM focus, not the app's selection state, so it cannot be used.
"""

import logging

import allure
import pytest
from pages.agent_hub_page import AgentHubPage
from playwright.sync_api import Page

logger = logging.getLogger("elitea.tests.agents")

pytestmark = [pytest.mark.ui, pytest.mark.agents, pytest.mark.regression, pytest.mark.p2, pytest.mark.new_verified]

UI_ELEMENT_TIMEOUT = 10_000

FILTER_CATEGORY = "Business Analyst"
EXPECTED_CATEGORY_HEADING = "Business Analyst"
EXPECTED_AGENT_NAMES = {
    "AB test",  # added to the category on DEV (re-verified live 2026-12-23): 5 cards
    "Elitea Feature Story Generator",
    "User Story Creator",
    "AI Platform Design Advisor",
    "Business Analyst",
}


class TestAgentHubFilterSingleCategory:
    """ELITEA-2352: Agents Discover — filter agents by single category (l3, medium)."""

    @pytest.mark.tms("ELITEA-2352")
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "agent_hub/ELITEA-2352_agent-hub-filter-agents-by-single-category.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p2
    def test_agent_hub_filter_by_single_category(self, page: Page):
        """Clicking a single category filter-rail chip selects that chip and
        filters the Agents Discover content to that category's agents only."""
        agent_hub = AgentHubPage(page)

        console_capture = agent_hub.capture_console_errors()

        try:
            with allure.step("Step 1 — Hover Explore in the sidebar and open Agents (Yours / Discover tabs)"):
                agent_hub.navigate()
                assert agent_hub.page_heading.is_visible(), "Agents page heading should be visible"
                assert agent_hub.mode_project_tab.is_visible(), "'Yours' tab should be visible on the Agents page"
                assert agent_hub.discover_tab.is_visible(), "'Discover' tab should be visible on the Agents page"

            with allure.step("Step 2 — Click the Discover tab (search bar and filter icon are shown)"):
                agent_hub.expect_discover_tab_active(timeout=UI_ELEMENT_TIMEOUT)
                assert agent_hub.search_input.is_visible(), "Search bar should be visible on Agents Discover"
                assert agent_hub.filters_button.is_visible(), "Filter icon should be visible in the search bar"

            with allure.step(
                f"Step 3 — Click the filter icon in the search bar, then select category {FILTER_CATEGORY!r}"
            ):
                agent_hub.open_filter_rail(timeout=UI_ELEMENT_TIMEOUT)
                agent_hub.click_category_filter_chip(FILTER_CATEGORY, timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 4 — Verify the selected category is highlighted/active"):
                assert agent_hub.is_category_filter_chip_selected(FILTER_CATEGORY, timeout=UI_ELEMENT_TIMEOUT), (
                    f"{FILTER_CATEGORY!r} chip should be marked selected (data-selected='true') after click"
                )

            with allure.step(f"Step 5 — Verify only {FILTER_CATEGORY!r} agents are displayed"):
                # Condition wait: the section renders after the filter request resolves.
                agent_hub.is_category_section_visible("business-analyst", timeout=UI_ELEMENT_TIMEOUT)
                visible_headings = agent_hub.get_visible_category_heading_texts()
                assert visible_headings == [EXPECTED_CATEGORY_HEADING], (
                    "Expected exactly one content-list category section "
                    f"({EXPECTED_CATEGORY_HEADING!r}) after filtering, got: {visible_headings!r}"
                )

                for agent_name in EXPECTED_AGENT_NAMES:
                    assert agent_hub.get_agent_card(agent_name).is_visible(), (
                        f"Expected agent card {agent_name!r} to be visible under the "
                        f"{FILTER_CATEGORY!r} filter"
                    )

            with allure.step(
                f"Step 6 — Verify the section title {EXPECTED_CATEGORY_HEADING!r} appears above the results"
            ):
                assert agent_hub.is_category_section_visible("business-analyst", timeout=UI_ELEMENT_TIMEOUT), (
                    f"{EXPECTED_CATEGORY_HEADING!r} content-list title should be visible above the results"
                )
                # Case text also claims a "reload category items" icon next to the title — re-verified absent
                # on DEV 2026-12-23 and in the frontend source (CLARIFICATION #1212); not asserted here
                # (reverse-masking guard).

            with allure.step("Step 7 — Verify zero console errors during the filter interaction"):
                # Known defect: #3269 (DEV: googletagmanager gtag.js blocked by CSP script-src) — stays red
                # (sanctioned RED, deterministic); assertions strict, errors not filtered.
                assert not console_capture, (
                    f"Unexpected console errors: {[m.text for m in console_capture]!r}"
                )
        finally:
            console_capture.stop()
