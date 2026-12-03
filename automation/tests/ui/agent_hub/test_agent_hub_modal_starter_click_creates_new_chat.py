"""Catalog — click a conversation starter in the agent modal: chat opens with the starter pre-populated,
agent replies after Send, conversation auto-named (ELITEA-2093).

AFS: test-specs/chat-interface/l2_create-conversation-via-catalog-conversation-starter_ELITEA-2093.md

Case-text drift (live product is the contract, see AFS): the documentation agent / "Tell me about Elitea" do
not exist on the target env, so an agent with starters is resolved at run time and its FIRST starter text is
captured; section header reads "CHAT STARTERS" (#1042); starter count is agent-specific; the "Naming..."
placeholder is transient, only the final auto-generated title is asserted.
"""

import logging
import re

import allure
import pytest
from pages.agent_hub_page import AgentHubPage
from pages.chat_page import ChatPage
from playwright.sync_api import expect

logger = logging.getLogger(__name__)

pytestmark = [pytest.mark.ui, pytest.mark.chat, pytest.mark.p2, pytest.mark.regression]

UI_TIMEOUT = 15_000
AI_TIMEOUT = 90_000
# Preferred first; all had >=1 conversation starter on STAGE2 when analysed.
STARTER_AGENT_CANDIDATES = ["Code Review Assistant", "Business Analyst", "API Testing Buddy"]


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


@allure.epic("Chat")
@allure.feature("Catalog conversation starter")
class TestAgentHubModalStarterClick:
    """ELITEA-2093 — Catalog -> agent modal -> click a starter -> pre-populated chat -> send -> reply -> auto-name."""

    @pytest.mark.tms("ELITEA-2093")
    @allure.title(
        "Catalog: clicking a modal conversation starter opens a chat with it pre-populated; reply + auto-name"
    )
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2093_create-new-conversation-via-agent-hub-using-a-conversation-starter.md",
        "onetest-ai Test Case link",
    )
    def test_catalog_modal_starter_click_prepopulates_chat_reply_autoname(self, page, conversation_api):
        hub = AgentHubPage(page)
        chat = ChatPage(page)
        conv_id = None
        try:
            with allure.step("Step 1 — Navigate to Catalog from the left sidebar (Explore > Agents > Discover)"):
                chat.navigate_to_chat()
                chat.dismiss_platform_banner_dialog()
                chat.sidebar_explore_button.click()
                chat.sidebar_explore_agents_item.click()
                hub.agents_mode_discover.click()
                page.wait_for_url(re.compile(r"/agents/discover"), timeout=UI_TIMEOUT)
                hub.wait_for_any_agent_card(timeout=UI_TIMEOUT)

            with allure.step("Step 2 — Open the detail modal of an agent card that has conversation starters"):
                agent_name = None
                for candidate in STARTER_AGENT_CANDIDATES:
                    if hub.get_agent_card(candidate).count() == 0:
                        continue
                    hub.open_agent_by_name(candidate, timeout=UI_TIMEOUT)
                    expect(hub.modal_chat_starters_section).to_be_visible(timeout=UI_TIMEOUT)
                    page.wait_for_load_state("domcontentloaded")
                    try:
                        expect(hub.get_modal_starter_items().first).to_be_visible(timeout=5_000)
                    except AssertionError:
                        hub.close_modal()
                        continue
                    agent_name = candidate
                    break
                assert agent_name, f"None of {STARTER_AGENT_CANDIDATES} shows conversation starters in the Catalog"
                logger.info("ELITEA-2093 using starters agent: %s", agent_name)
                expect(hub.modal_agent_name).to_have_text(agent_name, timeout=UI_TIMEOUT)

            with allure.step("Step 3 — The starters section shows clickable starter buttons"):
                expect(hub.modal_chat_starters_section).to_be_visible(timeout=UI_TIMEOUT)
                modal_texts = [_norm(t) for t in hub.get_modal_starter_items().all_inner_texts()]
                assert len(modal_texts) >= 1, "At least one starter button expected"
                assert all(modal_texts), f"Every starter must have non-empty text, got {modal_texts}"
                starter_text = modal_texts[0]

            with allure.step("Step 4 — Click the first starter: modal closes, Chat opens with the agent pre-loaded"):
                hub.get_modal_starter_items().first.click()
                expect(hub.modal_dialog).to_have_count(0, timeout=UI_TIMEOUT)
                expect(page).to_have_url(re.compile(r"/chat(\?|$)"), timeout=UI_TIMEOUT)
                assert not re.search(r"/chat/\d+", page.url), f"Chat must be a new unsaved chat, got {page.url}"
                expect(chat.new_conversation_greeting).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 5 — The starter text is pre-populated in the message input"):
                expect(chat.message_input).not_to_have_value("", timeout=UI_TIMEOUT)
                assert _norm(chat.message_input.input_value()) == starter_text

            with allure.step("Step 6 — Agent name + version in the input bar; starters shown as suggestions"):
                expect(chat.switch_participant_button).to_contain_text(agent_name, timeout=UI_TIMEOUT)
                expect(chat.chat_version_selector_trigger).to_have_text(re.compile(r"v\d+", re.I), timeout=UI_TIMEOUT)
                expect(chat.get_chat_starter_tiles().first).to_be_visible(timeout=UI_TIMEOUT)
                tile_texts = [_norm(t) for t in chat.get_chat_starter_tiles().all_inner_texts()]
                assert len(tile_texts) == len(modal_texts), f"tiles {tile_texts} vs modal starters {modal_texts}"
                assert starter_text in tile_texts, f"{starter_text!r} not among tiles {tile_texts}"

            with allure.step("Step 7 — Click Send: message is sent and the agent responds"):
                expect(chat.send_button).to_be_enabled(timeout=UI_TIMEOUT)
                chat.send_button.click()
                expect(page).to_have_url(re.compile(r"/chat/\d+"), timeout=UI_TIMEOUT)
                conv_id = chat.get_current_conversation_id()
                assert conv_id, "Conversation id must be present in the URL after send"
                expect(chat.messages_container).to_have_count(2, timeout=AI_TIMEOUT)
                expect(chat.messages_container.first).to_contain_text(starter_text, timeout=UI_TIMEOUT)
                ai_message = chat.messages_container.last
                expect(ai_message).not_to_have_text(re.compile(r"^\s*$"), timeout=AI_TIMEOUT)
                expect(ai_message).to_contain_text(agent_name, timeout=AI_TIMEOUT)
                expect(chat.message_input).to_have_value("", timeout=UI_TIMEOUT)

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
