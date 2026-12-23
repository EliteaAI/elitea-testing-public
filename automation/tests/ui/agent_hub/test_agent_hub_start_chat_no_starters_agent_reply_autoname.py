"""Agents Discover — Start Chat with an agent that has no conversation starters: agent pre-loaded in the
composer, agent replies, conversation auto-named (ELITEA-2092).

AFS: test-specs/agent-hub/l3_agent-hub-start-chat-no-starters-agent-preloaded-reply-autoname_ELITEA-2092.md

Case-text drift (live product is the contract, see AFS Clarifications): "Start conversation" -> "Start Chat"
(#1042); starters copy "No predefined chat starters"; "Business Analyst" (case data) is preferred and a
no-starters fallback is resolved at run time; the "x" in the agent chip is not rendered (name + version asserted);
the "Naming..." placeholder is too transient, only the final auto-generated title is asserted.
"""

import logging
import re

import allure
import pytest
from pages.agent_hub_page import AgentHubPage
from pages.chat_page import ChatPage
from playwright.sync_api import expect

logger = logging.getLogger(__name__)

pytestmark = [pytest.mark.ui, pytest.mark.chat, pytest.mark.p3, pytest.mark.regression]

UI_TIMEOUT = 15_000
AI_TIMEOUT = 90_000
MESSAGE = "hi"
# Preferred first ("Business Analyst" is the case's own data: 0 starters on DEV); later names are run-time
# fallbacks that had zero conversation starters on DEV / STAGE2 when analysed.
NO_STARTERS_CANDIDATES = ["Business Analyst", "Reflexion", "AB test", "User Story Creator", "Prompt creator engineer"]


@allure.epic("Chat")
@allure.feature("Agents Discover start chat")
class TestAgentHubStartChatNoStartersAgent:
    """ELITEA-2092 — Agents Discover -> agent with no starters -> Start Chat -> reply -> auto-name."""

    @pytest.mark.tms("ELITEA-2092")
    @allure.title("Agents Discover: Start Chat with a no-starters agent preloads it, replies, auto-names the chat")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2092_create-new-conversation-via-agent-hub-start-conversation-no-conversation-starters.md",
        "onetest-ai Test Case link",
    )
    def test_start_chat_no_starters_agent_preloaded_reply_autoname(self, page, conversation_api):
        hub = AgentHubPage(page)
        chat = ChatPage(page)
        conv_id = None
        try:
            with allure.step("Step 1 — Hover over Explore in the left sidebar and select Agents"):
                chat.navigate_to_chat()
                chat.dismiss_platform_banner_dialog()
                chat.sidebar_explore_button.click()
                chat.sidebar_explore_agents_item.click()
                expect(page).to_have_url(re.compile(r"/agents/"), timeout=UI_TIMEOUT)
                expect(hub.agents_mode_discover).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 2 — Click the Discover tab: agent cards are listed"):
                hub.agents_mode_discover.click()
                page.wait_for_url(re.compile(r"/agents/discover"), timeout=UI_TIMEOUT)
                hub.wait_for_any_agent_card(timeout=UI_TIMEOUT)

            with allure.step("Step 3 — Click an agent card with no conversation starters: the detail modal opens"):
                agent_name = None
                for candidate in NO_STARTERS_CANDIDATES:
                    if hub.get_agent_card(candidate).count() == 0:
                        continue
                    hub.open_agent_by_name(candidate, timeout=UI_TIMEOUT)
                    expect(hub.modal_chat_starters_section).to_be_visible(timeout=UI_TIMEOUT)
                    # The card filter is a substring match: only accept the card whose modal name is EXACTLY ours.
                    opened_name = (hub.modal_agent_name.inner_text() or "").strip()
                    if opened_name == candidate and hub.get_modal_starter_items().count() == 0:
                        agent_name = candidate
                        break
                    hub.close_modal()
                assert agent_name, f"None of {NO_STARTERS_CANDIDATES} is a visible no-starters agent on Agents Discover"
                logger.info("ELITEA-2092 using no-starters agent: %s", agent_name)
                expect(hub.modal_agent_name).to_have_text(agent_name, timeout=UI_TIMEOUT)

            with allure.step("Step 4 — The CHAT STARTERS section shows the no-starters message, no starter buttons"):
                expect(hub.modal_chat_starters_section).to_contain_text(
                    "No predefined chat starters", timeout=UI_TIMEOUT
                )
                assert hub.get_modal_starter_items().count() == 0, "No starter buttons expected for this agent"

            with allure.step('Step 5 — Click "Start Chat": modal closes, Chat opens with the agent pre-loaded'):
                hub.click_start_chat(timeout=UI_TIMEOUT)
                expect(hub.modal_dialog).to_have_count(0, timeout=UI_TIMEOUT)
                expect(page).to_have_url(re.compile(r"/chat(\?|$|/)"), timeout=UI_TIMEOUT)
                expect(chat.new_conversation_greeting).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 6 — The input bar chip shows the agent name and its version"):
                expect(chat.switch_participant_button).to_contain_text(agent_name, timeout=UI_TIMEOUT)
                expect(chat.chat_version_selector_trigger).to_have_text(re.compile(r"v\d+"), timeout=UI_TIMEOUT)

            with allure.step('Step 7 — Send "hi": the agent replies and is named as the respondent'):
                chat.message_input.click()
                chat.message_input.fill(MESSAGE)
                expect(chat.send_button).to_be_enabled(timeout=UI_TIMEOUT)
                chat.send_button.click()
                expect(page).to_have_url(re.compile(r"/chat/\d+"), timeout=UI_TIMEOUT)
                conv_id = chat.get_current_conversation_id()
                assert conv_id, "Conversation id must be present in the URL after send"
                expect(chat.messages_container).to_have_count(2, timeout=AI_TIMEOUT)
                ai_message = chat.messages_container.last
                expect(ai_message).not_to_have_text(re.compile(r"^\s*$"), timeout=AI_TIMEOUT)
                expect(ai_message).to_contain_text(agent_name, timeout=AI_TIMEOUT)

            with allure.step("Step 8 — The conversation appears under Today and is auto-named"):
                row = chat.get_conversation_item(conv_id)
                if row.count() == 0:
                    chat.sidebar_toggle.click()  # sidebar can be collapsed inside a conversation
                expect(row).to_be_visible(timeout=UI_TIMEOUT)
                assert chat.is_conversation_group_visible("today", timeout=UI_TIMEOUT)
                chat.wait_for_naming_label_to_resolve(timeout=30_000)
                expect(row).not_to_have_text(re.compile(r"^\s*$"), timeout=30_000)
                expect(row).not_to_contain_text("Naming", timeout=30_000)
                expect(row).not_to_contain_text("New Chat", timeout=30_000)
        finally:
            with allure.step("Cleanup — delete the created conversation"):
                conv_id = conv_id or chat.get_current_conversation_id()
                if conv_id:
                    try:
                        conversation_api.delete_conversation(conv_id)
                    except Exception as exc:
                        logger.warning("Conversation cleanup failed: %s", exc)
