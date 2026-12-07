"""UI Test for ELITEA-2090 — Private project: +Chat opens a blank conversation, the default LLM is
pre-selected, and the first message auto-names the conversation.

AFS: test-specs/chat-interface/l2_create-new-conversation-private-project-chat-default-llm_ELITEA-2090.md

Case-text drift (live product is the contract): the case's "GPT-5.2" is illustrative, the default LLM is
env/project specific, so only a non-empty name that stays stable is asserted. The "Naming..." placeholder
lasts ~100ms-2s and is never hard-asserted; the title is a truncation of the first message, so no exact text.
"""

import logging
import re

import allure
import pytest
from pages.chat_page import ChatPage
from playwright.sync_api import expect

logger = logging.getLogger(__name__)

pytestmark = [pytest.mark.ui, pytest.mark.chat, pytest.mark.p2, pytest.mark.regression]

UI_TIMEOUT = 15_000
AI_TIMEOUT = 90_000
MESSAGE = "Generate test cases for login functionality"


@allure.epic("Chat")
@allure.feature("New conversation")
class TestPrivateProjectNewConversationDefaultLlm:
    """ELITEA-2090 — +Chat in Private project, default LLM, first message auto-names the conversation."""

    @pytest.mark.tms("ELITEA-2090")
    @allure.title("Private project: +Chat opens a blank chat with the default LLM; first message auto-names it")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2090_create-new-conversation-from-private-project-via-chat-with-default-llm.md",
        "onetest-ai Test Case link",
    )
    def test_private_project_new_chat_default_llm_auto_named(self, page, conversation_api):
        chat = ChatPage(page)
        conv_id = None
        try:
            with allure.step("Step 1 — Open Chats in the Private project"):
                chat.navigate_to_chat()
                chat.dismiss_platform_banner_dialog()
                expect(chat.project_selector_trigger).to_contain_text("Private", timeout=UI_TIMEOUT)
                expect(chat.new_chat_button).to_be_enabled(timeout=UI_TIMEOUT)

            with allure.step("Step 2 — Click +Chat: blank conversation with greeting, +Chat becomes inactive"):
                chat.click_new_chat()
                expect(chat.new_conversation_greeting).to_be_visible(timeout=UI_TIMEOUT)
                expect(page).to_have_url(re.compile(r"/chat/?(\?.*)?$"), timeout=UI_TIMEOUT)
                expect(chat.new_chat_button).to_be_disabled(timeout=UI_TIMEOUT)

            with allure.step("Step 3 — Type the first message"):
                chat.message_input.click()
                chat.message_input.fill(MESSAGE)
                expect(chat.message_input).to_have_value(MESSAGE)
                expect(chat.send_button).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 4 — The default LLM is pre-selected in the model selector"):
                expect(chat.model_selector_name.first).not_to_have_text(re.compile(r"^\s*$"), timeout=UI_TIMEOUT)
                default_model = chat.get_selected_model_name()
                assert default_model, "Default LLM name must be non-empty"

            with allure.step("Step 5 — Click Send: conversation appears under Today"):
                expect(chat.send_button).to_be_enabled(timeout=UI_TIMEOUT)
                chat.send_button.click()
                expect(page).to_have_url(re.compile(r"/chat/\d+"), timeout=UI_TIMEOUT)
                conv_id = chat.get_current_conversation_id()
                assert conv_id, "Conversation id must be present in the URL after send"
                assert chat.is_conversation_group_visible("today", timeout=UI_TIMEOUT)
                expect(chat.get_conversation_item(conv_id)).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 6 — Naming resolves, +Chat re-enabled, AI answers with the default LLM"):
                chat.wait_for_naming_label_to_resolve(timeout=30_000)
                row = chat.get_conversation_item(conv_id)
                expect(row).not_to_have_text(re.compile(r"^\s*$"), timeout=30_000)
                expect(row).not_to_contain_text("Naming", timeout=30_000)
                expect(row).not_to_contain_text("New Chat", timeout=30_000)
                expect(chat.new_chat_button).to_be_enabled(timeout=UI_TIMEOUT)
                expect(chat.messages_container).to_have_count(2, timeout=AI_TIMEOUT)
                ai_message = chat.messages_container.last
                expect(ai_message).not_to_have_text(re.compile(r"^\s*$"), timeout=AI_TIMEOUT)
                # The responding model's name is rendered inside the AI message (trace/footer).
                expect(ai_message).to_contain_text(default_model, timeout=AI_TIMEOUT)
                assert chat.get_selected_model_name() == default_model
        finally:
            with allure.step("Cleanup — delete the created conversation"):
                conv_id = conv_id or chat.get_current_conversation_id()
                if conv_id:
                    try:
                        conversation_api.delete_conversation(conv_id)
                    except Exception as exc:
                        logger.warning("Conversation cleanup failed: %s", exc)
