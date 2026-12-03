"""UI Test for ELITEA-2117 — Chat: deleting the last remaining conversation in a project.

Deleting the only conversation empties the sidebar list, shows the new-chat welcome state
(logo + greeting), keeps the composer enabled, resets the URL to ``/chat`` and keeps the
New chat button available.

Spec: test-specs/chat-interface/l2_delete-last-remaining-conversation-empty-state_ELITEA-2117.md

Case-text drift (live product is the contract; see AFS § Clarifications): modal title is
"Delete confirmation" and body "Are you sure to delete the {name} chat? It can't be restored."
(tracked as #695); an API-created conversation has no messages, so "messages displayed" is
asserted as the active/highlighted state; a SUCCESS toast is shown by design, so only
error-severity toasts are asserted absent.

DESTRUCTIVE SETUP: purges every conversation of the test user's private project — run serially
(never under xdist alongside other chat tests). Pre-existing conversations are not restored.
"""

import logging
import re
import time

import allure
import pytest
from pages.chat_page import ChatPage
from playwright.sync_api import expect

logger = logging.getLogger("elitea.tests.chat")

pytestmark = [pytest.mark.ui, pytest.mark.chat, pytest.mark.regression]

UI_ELEMENT_TIMEOUT = 10_000


def _is_known_secrets_403(msg) -> bool:
    """Filter the environment-wide ``secrets`` 403 console noise (unrelated to delete)."""
    text = msg.text
    location_url = (msg.location or {}).get("url", "")
    return "403" in text and "secrets/secrets/default" in (text + location_url)


def _purge_conversations(conversation_api) -> None:
    """Delete every conversation of the private project (API pages by 10, so loop until empty)."""
    for _ in range(20):
        rows = conversation_api.list_conversations().get("rows", [])
        if not rows:
            return
        for row in rows:
            conversation_api.delete_conversation(row["id"])
    raise AssertionError("Could not empty the private project's conversation list")


class TestDeleteLastConversationEmptyState:
    """ELITEA-2117: Chat – Deletion of the Last Remaining Conversation in a Project (l2, high)."""

    @pytest.mark.tms("ELITEA-2117")
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2117_chat-deletion-of-the-last-remaining-conversation-in-a-project.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p2
    def test_delete_last_conversation_shows_empty_state(self, page, conversation_api):
        """Delete the only conversation; list empties, welcome state shows, New chat stays available."""
        chat = ChatPage(page)
        conv_id = None
        console_messages = []

        def _on_console(msg):
            if msg.type == "error" and not _is_known_secrets_403(msg):
                console_messages.append(msg)

        page.on("console", _on_console)

        try:
            with allure.step("Setup — purge the private project's conversations and create exactly one via API"):
                _purge_conversations(conversation_api)
                name = f"autotest_2117_{int(time.time())}"
                conv_id = conversation_api.create_conversation(name)["id"]
                assert conversation_api.list_conversations()["total"] == 1, "Precondition: exactly one conversation"

            with allure.step("Step 1 — Open Chats; exactly one conversation is listed"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                item = chat.get_conversation_item(conv_id)
                expect(item).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.get_conversation_item_rows()).to_have_count(1, timeout=UI_ELEMENT_TIMEOUT)
                delete_requests = chat.start_recording_delete_requests()

            with allure.step("Step 2 — Open the conversation; it is highlighted and the URL references it"):
                item.click()
                expect(item).to_have_attribute("data-active", "true", timeout=UI_ELEMENT_TIMEOUT)
                expect(page).to_have_url(re.compile(rf"/chat/{conv_id}(\?|$)"), timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 3 — Hover, open the 3-dot menu, click Delete; the confirmation modal appears"):
                chat.open_conversation_context_menu(conv_id, timeout=UI_ELEMENT_TIMEOUT)
                chat.click_conversation_menu_item("delete", timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.delete_confirm_dialog).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.delete_confirm_title).to_have_text("Delete confirmation")

            with allure.step("Step 4 — Modal body names the conversation and says it can't be restored"):
                expect(chat.delete_confirm_message).to_have_text(
                    f"Are you sure to delete the {name} chat? It can't be restored."
                )

            with allure.step("Step 5 — Click Delete; the modal closes and the server deletes the conversation"):
                chat.delete_confirm_button.click()
                expect(chat.delete_confirm_dialog).to_be_hidden(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.get_conversation_item(conv_id)).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
                assert any(
                    "/conversation/prompt_lib/" in u and u.rstrip("/").endswith(f"/{conv_id}")
                    for u in delete_requests
                ), f"Expected a DELETE for conversation {conv_id}, saw {delete_requests}"

            with allure.step("Step 6 — The left panel is empty: no conversations and no date groups"):
                expect(chat.get_conversation_item_rows()).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
                expect(page.locator(chat.CONVERSATION_GROUP_HEADER_PREFIX)).to_have_count(
                    0, timeout=UI_ELEMENT_TIMEOUT
                )
                assert conversation_api.list_conversations()["total"] == 0, "Server must report zero conversations"

            with allure.step("Step 7 — The main panel shows the welcome state with logo and greeting"):
                expect(chat.new_conversation_greeting).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.new_conversation_greeting).to_contain_text("What can I do for you today?")
                logo = chat.NEW_CONVERSATION_GREETING_LOGO.within(chat.new_conversation_greeting)
                expect(logo).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 8 — The message input is visible and active"):
                expect(chat.message_input).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.message_input).to_be_enabled(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 9 — No error toast and no console errors (a success toast is by design)"):
                expect(page.locator(chat.TOAST_ALERT_SEVERITY.format("error"))).to_have_count(0)
                assert not console_messages, f"Console errors: {[m.text for m in console_messages]!r}"

            with allure.step("Step 10 — The URL no longer references the deleted conversation"):
                expect(page).to_have_url(re.compile(r"/chat/?(\?.*)?$"), timeout=UI_ELEMENT_TIMEOUT)
                assert str(conv_id) not in page.url, f"URL still references {conv_id}: {page.url}"

            with allure.step("Step 11 — The New chat button remains available"):
                expect(chat.new_chat_button).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.new_chat_button).to_be_enabled(timeout=UI_ELEMENT_TIMEOUT)
        finally:
            if conv_id:
                try:
                    conversation_api.delete_conversation(conv_id)
                except Exception as exc:  # normally already deleted by the test (404)
                    logger.info("Cleanup delete of conversation %s skipped: %s", conv_id, exc)
