"""UI Test for ELITEA-2099 — Chat: rename a conversation via the 3-dot menu's Rename (Edit) option.

Spec: test-specs/chat-interface/l3_rename-conversation-via-menu-edit_ELITEA-2099.md

Case text calls the menu option "Edit"; the live label is "Rename" (case-text
drift, asserted live). The conversation is API-seeded because a clean account
has none; it is deleted in ``finally``.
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
NEW_NAME = "HI Chat_edited"
# Case lists these six; the live menu also renders Share (and make-public for public chats).
EXPECTED_MENU_KEYS = ("rename", "move-to", "playback", "export", "pin", "delete")


def _is_known_secrets_403(msg) -> bool:
    """Filter the environment-wide ``secrets`` 403 console noise (unrelated to rename)."""
    text = msg.text
    location_url = (msg.location or {}).get("url", "")
    return "403" in text and "secrets/secrets/default" in (text + location_url)


class TestRenameConversationViaMenu:
    """ELITEA-2099: Chat – Conversation Rename – Basic Rename via Edit Option (l3, medium)."""

    @pytest.mark.tms("ELITEA-2099")
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/chat/"
        "ELITEA-2099_chat-conversation-rename-basic-rename-via-edit-option.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p2
    def test_rename_conversation_via_menu_edit(self, page, conversation_api):
        """Rename a conversation through the inline editor and verify it persists."""
        chat = ChatPage(page)
        conv_id = None
        console_errors = []

        def _on_console(msg):
            if msg.type == "error" and not _is_known_secrets_403(msg):
                console_errors.append(msg)

        page.on("console", _on_console)

        try:
            with allure.step("Setup — seed a conversation via API"):
                original_name = f"ELITEA-2099 rename {int(time.time())}"
                conv_id = conversation_api.create_conversation(original_name)["id"]

            with allure.step("Step 1 — Navigate to Chats; conversation list shows the seeded item"):
                chat.navigate_to_chat()
                item = chat.get_conversation_item(conv_id)
                expect(item).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 2 — Hover the conversation; the 3-dot icon appears"):
                chat.hover_conversation_item(conv_id, timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.get_conversation_menu_button(conv_id)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 3 — Click the 3-dot icon; the context menu lists the case's options"):
                chat.open_conversation_context_menu(conv_id, timeout=UI_ELEMENT_TIMEOUT)
                for key in EXPECTED_MENU_KEYS:
                    expect(chat.get_conversation_menu_item(key)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.get_conversation_menu_item("rename")).to_have_text("Rename")

            with allure.step("Step 4 — Click Rename; inline input appears pre-filled with the current name"):
                chat.click_conversation_menu_item("rename", timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.conversation_name_input).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.conversation_name_input).to_have_value(original_name)

            with allure.step("Step 5 — Check (save) and X (cancel) icons are visible"):
                expect(chat.conversation_name_confirm_button).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.get_conversation_name_cancel_button()).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 6 — Clear the name and type the new one"):
                chat.conversation_name_input.fill(NEW_NAME)
                expect(chat.conversation_name_input).to_have_value(NEW_NAME)

            with allure.step("Step 7 — Click the check icon; editor closes and the list shows the new name"):
                with page.expect_response(
                    lambda r: r.request.method == "PUT" and "/conversation/prompt_lib/" in r.url
                    and r.url.rstrip("/").endswith(f"/{conv_id}"),
                    timeout=UI_ELEMENT_TIMEOUT,
                ) as put_info:
                    chat.conversation_name_confirm_button.click()
                assert put_info.value.status == 200, f"Rename PUT returned {put_info.value.status}"
                expect(chat.conversation_name_input).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.get_conversation_item(conv_id)).to_have_text(NEW_NAME, timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 8 — No error toast and no error console output during the flow"):
                expect(chat.get_toast_alert("error")).to_have_count(0)
                assert not console_errors, f"Unexpected console errors: {[m.text for m in console_errors]!r}"

            with allure.step("Step 9 — Navigate away and back; the name persists in the UI and the backend"):
                chat.navigate("/agents/all")
                chat.navigate_to_chat()
                expect(chat.get_conversation_item(conv_id)).to_have_text(NEW_NAME, timeout=UI_ELEMENT_TIMEOUT)
                assert conversation_api.get_conversation(conv_id)["name"] == NEW_NAME
        finally:
            if conv_id:
                try:
                    conversation_api.delete_conversation(conv_id)
                except Exception as exc:
                    logger.warning("Failed to delete conversation %s: %s", conv_id, exc)
