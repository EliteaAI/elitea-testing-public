"""Agents Discover — start conversation creates a new chat and redirects to the
Chat page, with the welcome message displayed (ELITEA-2360).

Follows the case's 7 steps: Explore > Agents, Discover tab, open the FIRST
agent card found (no agent name is hard-coded), click the start-chat button,
then verify the new conversation, the redirect to Chat and the welcome greeting.

Spec: test-specs/agent-hub/l2_agent-hub-start-conversation-creates-new-chat-and-redirects_ELITEA-2360.md

Reuses ``AgentHubPage`` (``wait_for_first_agent_card`` / ``open_first_agent`` /
``click_start_chat``) and ``ChatPage.new_conversation_greeting`` as-is.

Case-text drift (CLARIFICATION, already tracked, not re-filed —
EliteaAI/elitea-testing-public#1042): case text "Start conversation" -> live
product reads "Start Chat". Asserted against the live copy.

Known defect EliteaAI/elitea-testing-public#1043 — the agent-preview modal's
"Start Chat" button reads async-fetched agent details; an early click silently
no-ops. ``AgentHubPage.click_start_chat()`` owns the synchronization wait (test
synchronization for an unobservable async gap, not defect masking).
"""

import re

import allure
import pytest
from api import ConversationAPI
from pages.agent_hub_page import AgentHubPage
from pages.chat_page import ChatPage
from playwright.sync_api import Page

pytestmark = [pytest.mark.ui, pytest.mark.chat, pytest.mark.p2, pytest.mark.regression, pytest.mark.new_verified]

UI_ELEMENT_TIMEOUT = 10_000
NAVIGATION_TIMEOUT = 15_000


class TestAgentHubStartConversationCreatesNewChat:
    """ELITEA-2360: Agents Discover — start conversation creates new chat and redirects (l2, medium)."""

    @allure.issue(
        "https://github.com/EliteaAI/elitea-testing-public/issues/3197",
        "Known defect — default icons blocked by CSP on STAGE2 (console errors)",
    )
    @allure.issue(
        "https://github.com/EliteaAI/elitea-testing-public/issues/3269",
        "Known defect — Google Tag Manager gtag.js blocked by CSP script-src on DEV (console errors)",
    )
    @pytest.mark.tms("ELITEA-2360")
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "agent_hub/ELITEA-2360_agent-hub-start-conversation-creates-new-chat-and-redirects.md",
        "onetest-ai Test Case link",
    )
    def test_agent_hub_start_conversation_creates_new_chat(self, page: Page, _browser_cookies):
        """Starting a conversation from an agent's detail modal creates a
        new chat and redirects the user to the Chat interface with the
        blank-conversation welcome message displayed."""
        agent_hub = AgentHubPage(page)
        chat = ChatPage(page)
        conversation_api = ConversationAPI(browser_cookies=_browser_cookies)
        conv_id: int | None = None

        console_errors = agent_hub.capture_console_errors()
        failed_responses: list[int] = []
        soft_failures: list[str] = []
        page.on("response", lambda resp: failed_responses.append(resp.status) if resp.status >= 400 else None)

        try:
            with allure.step("Step 1 — Hover over Explore in the left sidebar and select Agents"):
                agent_hub.navigate()
                assert agent_hub.page_heading.is_visible(), "Agents page header should be visible"
                assert agent_hub.mode_project_tab.is_visible(), "'Yours' tab should be visible on the Agents page"
                assert agent_hub.discover_tab.is_visible(), "'Discover' tab should be visible on the Agents page"

            with allure.step("Step 2 — Click the Discover tab"):
                agent_hub.expect_discover_tab_active(timeout=UI_ELEMENT_TIMEOUT)
                assert agent_hub.search_input.is_visible(), "Search bar should be visible on Agents Discover"
                assert agent_hub.filters_button.is_visible(), "Filter icon should be visible in the search bar"

            with allure.step("Step 3 — Open the first agent card found to open the detail modal"):
                # Condition wait that survives an empty list caused by a 429 on the list fetch (FIX #2743).
                agent_hub.wait_for_first_agent_card(timeout=NAVIGATION_TIMEOUT)
                # open_first_agent() waits on the agent-details GET response (known defect #1043 race class).
                agent_hub.open_first_agent(timeout=NAVIGATION_TIMEOUT)
                assert (agent_hub.modal_agent_name.text_content() or "").strip(), (
                    "Preview modal should show a non-empty agent name"
                )
                # Known defect: #2537 — recorded here, asserted strictly in the side-channel step below.
                if console_errors:
                    soft_failures.append(f"Unexpected console errors while opening the modal: {console_errors}")

            with allure.step(
                'Step 4 — Click "Start conversation" (live copy: "Start Chat" — drift, '
                "tracked EliteaAI/elitea-testing-public#1042)"
            ):
                agent_hub.click_start_chat(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 5 — Verify a new chat conversation is created"):
                # The SPA opens a blank new conversation: it navigates to /chat?create=1 and settles on /chat.
                page.wait_for_url(re.compile(r"/chat(\?create=1)?$|/chat/\d+"), timeout=NAVIGATION_TIMEOUT)
                assert "/chat" in page.url, f"A new chat should be opened, got: {page.url}"

            with allure.step("Step 6 — Verify the user is redirected to the Chat interface"):
                assert "/agents/discover" not in page.url, f"User should have left Agents Discover, got: {page.url}"
                chat.wait_for_page_load()
                # Known defect: #2537 (icon 404s) — recorded here, asserted strictly in the side-channel step.
                if failed_responses:
                    soft_failures.append(f"4xx/5xx responses by the redirect: {failed_responses}")

            with allure.step(
                'Step 7 — Verify the chat welcome message "Hello, [username]! What can I do for you today?" '
                "is displayed"
            ):
                chat.new_conversation_greeting.wait_for(state="visible", timeout=UI_ELEMENT_TIMEOUT)
                greeting_text = chat.new_conversation_greeting.text_content() or ""
                assert "Hello" in greeting_text, f"Expected greeting to contain 'Hello', got: {greeting_text!r}"
                assert "What can I do for you today" in greeting_text, (
                    f"Expected greeting to contain 'What can I do for you today', got: {greeting_text!r}"
                )
                # Known defect: #2537 — recorded here, asserted strictly in the side-channel step below.
                if console_errors:
                    soft_failures.append(f"Unexpected console errors on the Chat page: {console_errors}")

            with allure.step("Side-channel check — zero console errors, zero 4xx/5xx across the whole flow"):
                # Known defect: #3197 (STAGE2) / #3269 (DEV gtag.js CSP) — stays red (sanctioned RED);
                # assertions strict, errors not filtered.
                assert not console_errors, f"Unexpected console errors: {console_errors} (earlier: {soft_failures})"
                assert not failed_responses, f"Unexpected 4xx/5xx responses: {failed_responses}"
        finally:
            console_errors.stop()
            # A conversation may not have been created yet if the flow failed before
            # navigation; only attempt cleanup once a conversation id is on the URL.
            match = re.search(r"/chat/(\d+)", page.url)
            if match:
                conv_id = int(match.group(1))
            if conv_id:
                try:
                    conversation_api.delete_conversation(conv_id)
                except Exception:
                    pass
