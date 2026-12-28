"""ELITEA-2366: Agents Discover — Trending category displays agents.

Verifies that opening the filter rail via the search-bar filter icon on the
Agents Discover page (`/agents/discover`) and clicking the "Trending" chip
selects it and shows the "Trending (count)" section with agents under it.

Spec: test-specs/agent-hub/lextend_agent-hub-trending-category-displays-agents_ELITEA-2366.md

Case-text drift (CLARIFICATION, EliteaAI/elitea-testing-public#1212): the case
text claims a "reload the category items" control next to the section title;
re-verified live on DEV (2026-12-28) — no such control exists. Asserts the
title text and count only (reverse-masking guard).

Chip selection state is read from `data-selected` on the chip.
"""

import re

import allure
import pytest
from pages.agent_hub_page import AgentHubPage
from playwright.sync_api import Page

UI_ELEMENT_TIMEOUT = 10_000
COUNT_RE = re.compile(r"^\((\d+)\)$")


@pytest.mark.regression
@pytest.mark.agents
@pytest.mark.p2
class TestAgentHubTrendingCategory:
    """ELITEA-2366: Agents Discover — Trending category displays agents."""

    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "agent_hub/ELITEA-2366_agent-hub-trending-category-displays-agents.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.tms("ELITEA-2366")
    def test_agent_hub_trending_category_displays_agents(self, page: Page):
        """Selecting Trending in the filter rail shows the 'Trending (count)' section with agents."""
        agent_hub = AgentHubPage(page)

        with allure.step("Step 1 — Hover Explore in the sidebar and open Agents (Yours / Discover tabs)"):
            agent_hub.navigate()
            assert agent_hub.page_heading.is_visible(), "Agents page heading should be visible"
            assert agent_hub.mode_project_tab.is_visible(), "'Yours' tab should be visible on the Agents page"
            assert agent_hub.discover_tab.is_visible(), "'Discover' tab should be visible on the Agents page"

        with allure.step("Step 2 — Click the Discover tab (search bar and filter icon are shown)"):
            agent_hub.expect_discover_tab_active(timeout=UI_ELEMENT_TIMEOUT)
            assert agent_hub.search_input.is_visible(), "Search bar should be visible on Agents Discover"
            assert agent_hub.filters_button.is_visible(), "Filter icon should be visible in the search bar"

        with allure.step("Step 3 — Click the filter icon in the search bar, then select category 'Trending'"):
            agent_hub.open_filter_rail(timeout=UI_ELEMENT_TIMEOUT)
            agent_hub.click_category_filter_chip("Trending", timeout=UI_ELEMENT_TIMEOUT)

        with allure.step("Step 4 — Verify the selected category is highlighted/active"):
            assert agent_hub.is_category_filter_chip_selected("Trending", timeout=UI_ELEMENT_TIMEOUT), (
                "'Trending' chip should be marked selected (data-selected='true') after click"
            )

        with allure.step("Step 5 — Verify agents are displayed under the Trending section"):
            # Condition wait: the section renders after the filter request resolves.
            assert agent_hub.is_category_section_visible("trending", timeout=UI_ELEMENT_TIMEOUT), (
                "Trending section should be rendered after selecting the chip"
            )
            agent_count = agent_hub.get_agent_card_count()
            assert agent_count >= 1, f"Expected at least 1 agent card under Trending, found {agent_count}"

        with allure.step("Step 6 — Verify the section title 'Trending (count)' appears above the results"):
            headings = agent_hub.get_visible_category_heading_texts()
            assert "Trending" in headings, f"'Trending' heading not among visible headings: {headings!r}"
            count_text = agent_hub.get_category_heading_count_text("trending", timeout=UI_ELEMENT_TIMEOUT)
            match = COUNT_RE.match(count_text)
            assert match, f"Expected the Trending title count in the form '(N)', got {count_text!r}"
            assert int(match.group(1)) >= 1, f"Trending count should be >= 1, got {count_text!r}"
            # Case text also claims a "reload the category items" control next to the title — absent in the
            # product (CLARIFICATION #1212); not asserted (reverse-masking guard).
