"""UI Test for ELITEA-2102 — Chat: rename a conversation with exactly 50 characters (boundary).

Spec: test-specs/chat-interface/l3_rename-conversation-50-char-boundary_ELITEA-2102.md

Case text calls the menu option "Edit"; the live label is "Rename" (case-text
drift). The conversation is API-seeded and deleted in ``finally``.
"""

import logging
import time

import allure
import pytest
from pages.chat_page import ChatPage
from playwright.sync_api import expect

logger = logging.getLogger("elitea.tests.chat")

pytestmark = [pytest.mark.ui, pytest.mark.chat, pytest.mark.regression]

UI_ELEMENT_TIMEOUT = 10_000
NAME_50 = "A" * 50


class TestRenameConversation50Chars:
    """ELITEA-2102: Chat – Conversation Rename – Save with 50 Characters (Boundary) (l3, medium)."""

    @pytest.mark.tms("ELITEA-2102")
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/chat/"
        "ELITEA-2102_chat-conversation-rename-save-with-50-characters-boundary.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p2
    def test_rename_conversation_with_50_characters(self, page, conversation_api):
        """A 50-character name is accepted by the inline editor, saved and persisted."""
        chat = ChatPage(page)
        conv_id = None

        try:
            with allure.step("Setup — seed a conversation via API"):
                conv_id = conversation_api.create_conversation(f"ELITEA-2102 seed {int(time.time())}")["id"]

            with allure.step("Step 1 — Open the row's 3-dot menu and click Rename; the inline input appears"):
                chat.navigate_to_chat()
                expect(chat.get_conversation_item(conv_id)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                chat.hover_conversation_item(conv_id, timeout=UI_ELEMENT_TIMEOUT)
                chat.open_conversation_context_menu(conv_id, timeout=UI_ELEMENT_TIMEOUT)
                chat.click_conversation_menu_item("rename", timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.conversation_name_input).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 2 — Type exactly 50 characters; all 50 are accepted"):
                chat.conversation_name_input.fill(NAME_50)
                expect(chat.conversation_name_input).to_have_value(NAME_50)
                assert len(chat.conversation_name_input.input_value()) == 50

            with allure.step("Step 3 — Click the check icon; PUT 200, editor closes, row shows the 50-char name"):
                with page.expect_response(
                    lambda r: r.request.method == "PUT" and "/conversation/prompt_lib/" in r.url
                    and r.url.rstrip("/").endswith(f"/{conv_id}"),
                    timeout=UI_ELEMENT_TIMEOUT,
                ) as put_info:
                    chat.conversation_name_confirm_button.click()
                assert put_info.value.status == 200, f"Rename PUT returned {put_info.value.status}"
                expect(chat.conversation_name_input).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.get_conversation_item(conv_id)).to_have_text(NAME_50, timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 4 — No error toast; the backend persisted the 50-char name"):
                expect(chat.get_toast_alert("error")).to_have_count(0)
                assert conversation_api.get_conversation(conv_id)["name"] == NAME_50
        finally:
            if conv_id:
                try:
                    conversation_api.delete_conversation(conv_id)
                except Exception as exc:
                    logger.warning("Failed to delete conversation %s: %s", conv_id, exc)
