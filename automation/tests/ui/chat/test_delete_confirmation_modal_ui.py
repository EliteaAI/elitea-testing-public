"""UI Test for ELITEA-2116 — Chat: Delete Confirmation Modal UI Validation.

Verifies the conversation delete-confirmation modal's UI (dimming backdrop,
title, body, Cancel/Delete button styling and order) and that dismissing it
via Escape or an outside click closes it without deleting the conversation.

Spec: test-specs/chat-interface/l3_delete-confirmation-modal-ui-validation_ELITEA-2116.md

Case-text drift (live product is the contract; see AFS § Clarifications):
title is "Delete confirmation" and body is "Are you sure to delete the {name}
chat? It can't be restored." (tracked as #695); Cancel is the secondary
(translucent) variant, not outlined. Known unrelated defect #694 (dialog
aria-labelledby dangling) is why handles are testids, not role+name.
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


class TestDeleteConfirmationModalUI:
    """ELITEA-2116: Chat – Delete Confirmation Modal UI Validation (l3, medium)."""

    @pytest.mark.tms("ELITEA-2116")
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2116_chat-delete-confirmation-modal-ui-validation.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p3
    def test_delete_confirmation_modal_ui_and_dismissal(self, page, conversation_api):
        """Validate delete modal UI, then dismiss via Escape and outside click without deleting."""
        chat = ChatPage(page)
        conv_id = None
        console_messages = []

        def _on_console(msg):
            if msg.type == "error" and not _is_known_secrets_403(msg):
                console_messages.append(msg)

        page.on("console", _on_console)

        def open_delete_modal():
            chat.open_conversation_context_menu(conv_id, timeout=UI_ELEMENT_TIMEOUT)
            chat.click_conversation_menu_item("delete", timeout=UI_ELEMENT_TIMEOUT)
            expect(chat.delete_confirm_dialog).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

        try:
            with allure.step("Setup — create a conversation via API and open the chat page"):
                name = f"autotest_2116_{int(time.time())}"
                conv_id = conversation_api.create_conversation(name)["id"]
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.get_conversation_item(conv_id).wait_for(state="visible", timeout=UI_ELEMENT_TIMEOUT)
                delete_requests = chat.start_recording_delete_requests()

            with allure.step("Step 1 — Open the Delete modal; background is dimmed by a backdrop overlay"):
                open_delete_modal()
                backdrop = chat.DELETE_CONFIRM_BACKDROP.within(chat.delete_confirm_dialog)
                expect(backdrop).to_have_count(1, timeout=UI_ELEMENT_TIMEOUT)
                expect(backdrop).to_have_css("background-color", "rgba(0, 0, 0, 0.5)")
                viewport = page.viewport_size
                box = backdrop.bounding_box()
                covers = (
                    box is not None
                    and box["width"] >= viewport["width"] - 1
                    and box["height"] >= viewport["height"] - 1
                )
                assert covers, f"Backdrop should cover the full viewport {viewport}, got {box}"

            with allure.step("Step 2 — Modal title is 'Delete confirmation' (case text is stale)"):
                expect(chat.delete_confirm_title).to_have_text("Delete confirmation")

            with allure.step("Step 3 — Modal body names the conversation and says it can't be restored"):
                expect(chat.delete_confirm_message).to_have_text(
                    f"Are you sure to delete the {name} chat? It can't be restored."
                )

            with allure.step("Step 4 — Cancel is the secondary (non-red) variant, left of Delete"):
                expect(chat.delete_confirm_cancel_button).to_have_text("Cancel")
                expect(chat.delete_confirm_cancel_button).to_have_class(re.compile(r"MuiButton-eliteaSecondary"))
                expect(chat.delete_confirm_cancel_button).to_have_css("background-color", "rgba(255, 255, 255, 0.1)")

            with allure.step("Step 5 — Delete is the red destructive variant, right of Cancel"):
                expect(chat.delete_confirm_button).to_have_text("Delete")
                expect(chat.delete_confirm_button).to_have_class(re.compile(r"MuiButton-eliteaAlarm"))
                expect(chat.delete_confirm_button).to_have_css("background-color", "rgb(215, 22, 22)")
                cancel_box = chat.delete_confirm_cancel_button.bounding_box()
                delete_box = chat.delete_confirm_button.bounding_box()
                assert cancel_box and delete_box and cancel_box["x"] < delete_box["x"], (
                    f"Cancel should be left of Delete — cancel={cancel_box}, delete={delete_box}"
                )

            with allure.step("Step 6 — Escape closes the modal without deleting"):
                page.keyboard.press("Escape")
                expect(chat.delete_confirm_dialog).to_be_hidden(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.get_conversation_item(conv_id)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 6b — Re-open the modal; clicking outside it (on the backdrop) closes it"):
                open_delete_modal()
                page.mouse.click(5, 5)
                expect(chat.delete_confirm_dialog).to_be_hidden(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 7 — Conversation remains in the list and via API; no DELETE was issued"):
                expect(chat.get_conversation_item(conv_id)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                assert not delete_requests, f"Dismissing the modal must not issue DELETE: {delete_requests}"
                assert conversation_api.get_conversation(conv_id), "Conversation should still exist via API"

            with allure.step("Side-channel — no unexpected console errors"):
                assert not console_messages, f"Console errors: {[m.text for m in console_messages]!r}"
        finally:
            if conv_id:
                try:
                    conversation_api.delete_conversation(conv_id)
                except Exception as exc:
                    logger.warning("Failed to delete conversation %s: %s", conv_id, exc)
