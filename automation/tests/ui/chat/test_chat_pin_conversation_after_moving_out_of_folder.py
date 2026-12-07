"""UI Test for ELITEA-2158 — Chat: pin a conversation after moving it out of a folder.

Spec: test-specs/chat-interface/l3_chat-pin-conversation-inside-folder-by-moving-out_ELITEA-2158.md

Seeds a folder holding one conversation through the API. Inside the folder "Pin on top" is
disabled (aria-disabled on the MUI menu item); after Move to > Back to the list the item is
enabled and pinning moves the conversation to the pinned group with a pin icon.
"""

import logging
import time

import allure
import pytest
from pages.chat_page import ChatPage
from playwright.sync_api import expect

logger = logging.getLogger("elitea.tests.chat")

pytestmark = [pytest.mark.ui, pytest.mark.chat, pytest.mark.p3, pytest.mark.regression]

UI_TIMEOUT = 15_000


@allure.epic("Chat")
@allure.feature("Folders")
class TestChatPinConversationAfterMovingOutOfFolder:
    """ELITEA-2158 — Pin on top is disabled in a folder, enabled after moving out, and then works."""

    @pytest.mark.tms("ELITEA-2158")
    @allure.title("Pin a conversation after moving it out of a folder")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2158_chat-pin-conversation-inside-folder-by-moving-it-out-first.md",
        "onetest-ai Test Case link",
    )
    def test_pin_conversation_after_moving_out_of_folder(self, page, conversation_api):
        chat = ChatPage(page)
        folder_id = None
        conv_id = None
        ts = int(time.time())
        try:
            with allure.step("Setup — seed a folder with one conversation via the API"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                folder_id = chat.create_folder_via_api(f"autotest_2158_{ts}")
                conv_id = conversation_api.create_conversation(f"autotest_2158_c_{ts}")["id"]
                chat.move_conversation_to_folder_via_api(conv_id, folder_id)
                page.reload()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                expect(chat.get_folder_item(folder_id)).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 1 — Inside the expanded folder, Pin on top is disabled"):
                if not chat.is_folder_expanded(folder_id):
                    chat.expand_folder(folder_id, timeout=UI_TIMEOUT)
                assert chat.is_conversation_in_folder(folder_id, conv_id, timeout=UI_TIMEOUT), (
                    f"Conversation {conv_id} should start inside folder {folder_id}"
                )
                chat.open_conversation_context_menu(conv_id, timeout=UI_TIMEOUT)
                pin = chat.get_conversation_menu_item("pin")
                expect(pin).to_be_visible(timeout=UI_TIMEOUT)
                expect(pin).to_have_text("Pin on top", timeout=UI_TIMEOUT)
                expect(pin).to_have_attribute("aria-disabled", "true", timeout=UI_TIMEOUT)
                expect(chat.get_conversation_menu_item("move-to")).not_to_have_attribute(
                    "aria-disabled", "true", timeout=UI_TIMEOUT
                )

            with allure.step("Step 2 — Move to > Back to the list: the conversation lands in Today"):
                chat.click_move_to_and_wait_for_submenu(timeout=UI_TIMEOUT)
                chat.move_to_back_to_list_menuitem.click()
                assert chat.is_conversation_removed_from_folder(folder_id, conv_id, timeout=UI_TIMEOUT), (
                    "Conversation is still rendered inside the folder after Back to the list"
                )
                assert chat.is_conversation_in_group(conv_id, "today", timeout=UI_TIMEOUT), (
                    "Conversation moved back to the list should render under the Today group"
                )
                expect(chat.toast_message).to_have_count(0, timeout=UI_TIMEOUT)

            with allure.step("Step 3 — The context menu of the Today conversation opens"):
                chat.open_conversation_context_menu(conv_id, timeout=UI_TIMEOUT)
                pin = chat.get_conversation_menu_item("pin")
                expect(pin).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 4 — Pin on top is now enabled"):
                expect(pin).not_to_have_attribute("aria-disabled", "true", timeout=UI_TIMEOUT)
                expect(pin).to_be_enabled(timeout=UI_TIMEOUT)

            with allure.step("Step 5 — Click Pin on top: the conversation moves to the pinned group with a pin icon"):
                chat.click_conversation_menu_item("pin")
                assert chat.is_conversation_pinned(conv_id, timeout=UI_TIMEOUT), (
                    "Conversation should carry data-pinned=true after Pin on top"
                )
                expect(chat.get_pin_icon(conv_id)).to_have_count(1, timeout=UI_TIMEOUT)
                assert chat.is_conversation_in_group(conv_id, "pinned", timeout=UI_TIMEOUT), (
                    "Pinned conversation should render under the pinned group"
                )
                assert not chat.is_conversation_in_group(conv_id, "today", timeout=3_000), (
                    "Pinned conversation must leave the Today group"
                )
                page.reload()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                assert chat.is_conversation_pinned(conv_id, timeout=UI_TIMEOUT), "Pin did not persist after reload"
                assert chat.is_conversation_in_group(conv_id, "pinned", timeout=UI_TIMEOUT)
                expect(chat.get_folder_item(folder_id)).to_have_count(1, timeout=UI_TIMEOUT)
        finally:
            with allure.step("Cleanup — delete the folder and the conversation"):
                if folder_id is not None:
                    try:
                        chat.delete_folder_via_api(folder_id)
                    except Exception as exc:
                        logger.warning("Cleanup: folder %s delete failed: %s", folder_id, exc)
                if conv_id is not None:
                    try:
                        chat.delete_conversation_via_api(conv_id)
                    except Exception as exc:
                        logger.warning("Cleanup: conversation %s delete failed: %s", conv_id, exc)
