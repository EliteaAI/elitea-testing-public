"""Agents Discover — open agent detail modal (ELITEA-2356).

Verifies that clicking an agent card on Agents Discover opens the agent preview
modal as an overlay, and that the modal displays: agent icon, agent name, owner
name, liked status (heart icon + count), the overflow menu (contains the
copy-link "Share" action), a close ("x") button, the agent's description, the
CHAT STARTERS section, the Welcome Message section, and a "Start Chat" button
in the fixed footer — with zero console errors and zero 4xx/5xx network
responses. Read-only: this test never clicks like, the overflow menu, close,
or Start Chat — see AFS § Cleanup ("None").

Spec: test-specs/agent-hub/l3_agent-hub-open-agent-detail-modal_ELITEA-2356.md

Follows the case steps 1:1: sidebar Explore > Agents (Yours / Discover tabs),
Discover tab (search bar + filter icon), then the FIRST visible agent card
(case step 3 says "any agent card" — no agent name is hard-coded, so the
assertions below hold for any agent). Reuses `AgentHubPage.navigate`,
`wait_for_first_agent_card` and `open_first_agent` (which waits on the modal's
own agent-details fetch).

Case-text drifts (CLARIFICATION, not defects):
- "CONVERSATION STARTERS" / "Start conversation" -> live product reads "CHAT
  STARTERS" / "Start Chat" (tracked, EliteaAI/elitea-testing-public#1042).
  Asserted against the live copy, not the case's literal text. The case's
  "WELCOME MESSAGE" is rendered "Welcome Message" (casing only).
- "copy link icon" -> live product has an overflow ("...") menu button whose
  "Share" item performs the copy action; there is no standalone copy-link
  icon (EliteaAI/elitea-testing-public#1218). Asserts the overflow menu
  button's visibility only — opening it is a sibling case (ELITEA-2359).
"""

import logging

import allure
import pytest
from pages.agent_hub_page import AgentHubPage
from playwright.sync_api import Page, expect

logger = logging.getLogger("elitea.tests.agents")

pytestmark = [pytest.mark.ui, pytest.mark.agents, pytest.mark.regression, pytest.mark.p2, pytest.mark.new_verified]

UI_ELEMENT_TIMEOUT = 10_000
NAVIGATION_TIMEOUT = 15_000

EXPECTED_CHAT_STARTERS_HEADER = "CHAT STARTERS"
EXPECTED_WELCOME_MESSAGE_HEADER = "Welcome Message"
EXPECTED_START_CHAT_TEXT = "Start Chat"


class TestAgentHubOpenAgentDetailModal:
    """ELITEA-2356: Agents Discover — open agent detail modal (l3, medium)."""

    @pytest.mark.tms("ELITEA-2356")
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "agent_hub/ELITEA-2356_agent-hub-open-agent-detail-modal.md",
        "onetest-ai Test Case link",
    )
    @allure.issue(
        "https://github.com/EliteaAI/elitea-testing-public/issues/2537",
        "Known defect — application_icon 404s (the default-icon CSP violation seen earlier is gone on DEV "
        "as of 2026-11-10) (console errors)",
    )
    @allure.issue(
        "https://github.com/EliteaAI/elitea-testing-public/issues/3197",
        "Known defect — default icons blocked by CSP on STAGE2 (console errors)",
    )
    @allure.issue(
        "https://github.com/EliteaAI/elitea-testing-public/issues/3269",
        "Known defect — Google Tag Manager gtag.js blocked by CSP script-src on DEV (console errors)",
    )
    @pytest.mark.p2
    def test_agent_hub_open_agent_detail_modal(self, page: Page):
        """Clicking an agent card on Agents Discover opens the preview modal as
        an overlay, displaying icon, name, owner, liked status, overflow menu,
        close button, description, CHAT STARTERS section, Welcome Message
        section, and the Start Chat button — read-only, zero console errors,
        zero 4xx/5xx."""
        agent_hub = AgentHubPage(page)

        # Registered before navigation so console errors / failed network
        # responses from every step are captured — zero console errors,
        # zero 4xx/5xx across the whole open-modal interaction.
        console_errors = agent_hub.capture_console_errors()
        failed_responses: list[int] = []
        page.on("response", lambda resp: failed_responses.append(resp.status) if resp.status >= 400 else None)

        with allure.step("Step 1 — Hover over Explore in the sidebar and select Agents (Yours / Discover tabs)"):
            agent_hub.navigate()
            assert agent_hub.page_heading.is_visible(), "Agents page header should be visible"
            assert agent_hub.mode_project_tab.is_visible(), "'Yours' tab should be visible on the Agents page"
            assert agent_hub.discover_tab.is_visible(), "'Discover' tab should be visible on the Agents page"

        with allure.step("Step 2 — Click the Discover tab (search bar and filter icon are shown)"):
            agent_hub.expect_discover_tab_active(timeout=UI_ELEMENT_TIMEOUT)
            assert agent_hub.search_input.is_visible(), "Search bar should be visible on Agents Discover"
            assert agent_hub.filters_button.is_visible(), "Filter icon should be visible in the search bar"

        with allure.step("Step 3 — Click on any (first visible) agent card"):
            # Agent list loads asynchronously; wait for the card (reloading on an empty list).
            agent_hub.wait_for_first_agent_card(timeout=NAVIGATION_TIMEOUT)
            # open_first_agent() waits on the agent-details GET response — the deterministic
            # ready-signal for the modal's content (a bare visibility wait risks defect #1043's race class).
            agent_hub.open_first_agent(timeout=NAVIGATION_TIMEOUT)

        with allure.step("Step 4 — Verify the agent detail modal opens as an overlay"):
            expect(agent_hub.modal_dialog).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

        with allure.step(
            "Step 5 — Verify the modal displays agent icon, agent name, owner name, "
            "liked status, overflow (copy-link) menu, close button, and description"
        ):
            assert agent_hub.modal_agent_icon.is_visible(timeout=UI_ELEMENT_TIMEOUT), (
                "Agent icon should be visible in the preview modal"
            )
            expect(agent_hub.modal_agent_name).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
            agent_name = (agent_hub.modal_agent_name.text_content() or "").strip()
            assert agent_name, "Agent name should be non-empty in the preview modal"

            owner_name = (agent_hub.modal_owner_name.text_content() or "").strip()
            assert owner_name, "Owner name should be non-empty in the preview modal"

            # Liked status: heart icon + count; the like button exposes data-liked="true"/"false"
            # (Like.jsx derives it from the testId) — the value depends on the first agent / user.
            assert agent_hub.get_modal_liked_state() in ("true", "false"), (
                "Modal like button should expose a liked state (data-liked='true'/'false')"
            )

            # Case-text drift: no standalone "copy link icon" — the live control is the overflow ("...")
            # menu button, whose "Share" item copies the link (CLARIFICATION, #1218). Visibility only;
            # opening the menu belongs to sibling ELITEA-2359.
            assert agent_hub.modal_menu_button.is_visible(timeout=UI_ELEMENT_TIMEOUT), (
                "Overflow menu button (contains the copy-link/Share action) should be visible"
            )

            assert agent_hub.modal_close_button.is_visible(timeout=UI_ELEMENT_TIMEOUT), (
                "Close ('x') button should be visible in the preview modal header"
            )

            description = (agent_hub.modal_description.text_content() or "").strip()
            assert description, "Agent description should be non-empty in the preview modal"

        with allure.step('Step 6 — Verify the modal shows the "CHAT STARTERS" section'):
            # Case text says "CONVERSATION STARTERS" — live product reads "CHAT STARTERS"
            # (CLARIFICATION, #1042). Asserted against the live copy. Section body (starter items vs
            # empty-state text) depends on the agent, so only the section and its header are asserted.
            assert agent_hub.modal_chat_starters_section.is_visible(timeout=UI_ELEMENT_TIMEOUT), (
                "CHAT STARTERS section should be visible in the preview modal"
            )
            starters_text = agent_hub.modal_chat_starters_section.text_content() or ""
            assert EXPECTED_CHAT_STARTERS_HEADER in starters_text, (
                f"Expected {EXPECTED_CHAT_STARTERS_HEADER!r} header text, got: {starters_text!r}"
            )

        with allure.step('Step 7 — Verify the modal shows the "Welcome Message" section'):
            # Case text says "WELCOME MESSAGE" — live header is "Welcome Message" (casing drift only).
            assert agent_hub.modal_welcome_message_section.is_visible(timeout=UI_ELEMENT_TIMEOUT), (
                "Welcome Message section should be visible in the preview modal"
            )
            welcome_text = agent_hub.modal_welcome_message_section.text_content() or ""
            assert EXPECTED_WELCOME_MESSAGE_HEADER in welcome_text, (
                f"Expected {EXPECTED_WELCOME_MESSAGE_HEADER!r} header text, got: {welcome_text!r}"
            )

        with allure.step('Step 8 — Verify the "Start Chat" button is visible at the bottom of the modal'):
            # Case text says "Start conversation" — live product reads "Start Chat" (CLARIFICATION, #1042).
            # Not clicked: starting a conversation is sibling ELITEA-2360 (and would risk defect #1043).
            assert agent_hub.modal_start_chat_button.is_visible(timeout=UI_ELEMENT_TIMEOUT), (
                "'Start Chat' button should be visible in the modal footer"
            )
            start_text = (agent_hub.modal_start_chat_button.text_content() or "").strip()
            assert EXPECTED_START_CHAT_TEXT in start_text, (
                f"Expected {EXPECTED_START_CHAT_TEXT!r} button text, got: {start_text!r}"
            )

        with allure.step("Side-channel check — zero console errors, zero 4xx/5xx"):
            # Known defects: #2537, #3197, #3269 (DEV: googletagmanager gtag.js blocked by CSP script-src)
            # — stays red (sanctioned RED); assertions strict, errors not filtered.
            assert not console_errors, f"Unexpected console errors: {console_errors}"
            assert not failed_responses, f"Unexpected 4xx/5xx responses: {failed_responses}"
            console_errors.stop()
