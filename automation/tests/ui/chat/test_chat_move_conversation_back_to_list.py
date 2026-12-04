"""UI Test for ELITEA-2139 — Chat: move a conversation back to the list via Move to > Back to the list.

Spec: test-specs/chat-interface/l3_move-conversation-back-to-list_ELITEA-2139.md

Seeds a folder and a conversation through the API, moves the conversation into the folder through
the UI (setup, mirrors ELITEA-2135), then opens Move to again, picks "Back to the list" and checks
the conversation left the folder, landed in Today, the success toast and that the folder remains.

Case-text drift (live product is the contract): the toast text is not given in the case; live it is
"Chat moved to ungrouped area successfully". Submenu activation is click-based and flaky (#1117) —
ChatPage.click_move_to_and_wait_for_submenu retries the activation click only.
"""

import logging
import time

import allure
import pytest
from pages.chat_page import ChatPage
from playwright.sync_api import expect

logger = logging.getLogger("elitea.tests.chat")

pytestmark = [pytest.mark.ui, pytest.mark.chat, pytest.mark.p2, pytest.mark.regression]

UI_TIMEOUT = 15_000


@allure.epic("Chat")
@allure.feature("Folders")
class TestChatMoveConversationBackToList:
    """ELITEA-2139 — move a conversation out of a folder via Move to > Back to the list."""

    @pytest.mark.tms("ELITEA-2139")
    @allure.title("Move a conversation back to the list via the Move to submenu")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2139_chat-move-conversation-back-to-the-list-via-move-to-menu.md",
        "onetest-ai Test Case link",
    )
    def test_move_conversation_back_to_list(self, page, conversation_api):
        chat = ChatPage(page)
        folder_id = None
        conv_id = None
        ts = int(time.time())
        folder_name = f"autotest_2139_{ts}"
        try:
            with allure.step("Setup — seed a folder and a conversation, move the conversation into the folder"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                folder_id = chat.create_folder_via_api(folder_name)
                conv_id = conversation_api.create_conversation(f"autotest_2139_conv_{ts}")["id"]
                page.reload()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                expect(chat.get_folder_item(folder_id)).to_be_visible(timeout=UI_TIMEOUT)
                chat.open_conversation_context_menu(conv_id, timeout=UI_TIMEOUT)
                chat.click_move_to_and_wait_for_submenu(timeout=UI_TIMEOUT)
                chat.select_move_to_folder(folder_id, timeout=UI_TIMEOUT)
                expect(chat.toast_message.first).to_be_visible(timeout=UI_TIMEOUT)
                # The setup toast must detach, or its text would be read in Step 5.
                expect(chat.toast_message).to_have_count(0, timeout=UI_TIMEOUT)

            with allure.step("Step 1 — The folder is expanded and holds the conversation"):
                if not chat.is_folder_expanded(folder_id):
                    chat.expand_folder(folder_id, timeout=UI_TIMEOUT)
                expect(chat.get_folder_item(folder_id)).to_have_attribute(
                    "data-expanded", "true", timeout=UI_TIMEOUT
                )
                assert chat.is_conversation_in_folder(folder_id, conv_id, timeout=UI_TIMEOUT), (
                    f"Conversation {conv_id} should start inside folder {folder_id}"
                )

            with allure.step("Step 2 — Open the Move to submenu: Create folder, Back to the list, current folder"):
                chat.open_conversation_context_menu(conv_id, timeout=UI_TIMEOUT)
                chat.click_move_to_and_wait_for_submenu(timeout=UI_TIMEOUT)
                expect(chat.move_to_create_folder_menuitem).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.move_to_back_to_list_menuitem).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.get_move_to_folder_item(folder_id)).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 3 — Click Back to the list: the conversation leaves the folder"):
                chat.move_to_back_to_list_menuitem.click()
                assert chat.is_conversation_removed_from_folder(folder_id, conv_id, timeout=UI_TIMEOUT), (
                    "Conversation is still rendered inside the folder after Back to the list"
                )

            with allure.step("Step 4 — The conversation appears in the Today group"):
                assert chat.is_conversation_in_group(conv_id, "today", timeout=UI_TIMEOUT), (
                    "Conversation moved back to the list should render under the Today group"
                )

            with allure.step("Step 5 — The success toast confirms the move"):
                expect(chat.toast_message.first).to_have_text(
                    "Chat moved to ungrouped area successfully", timeout=UI_TIMEOUT
                )

            with allure.step("Step 6 — The (now empty) folder still exists"):
                expect(chat.get_folder_item(folder_id)).to_be_visible(timeout=UI_TIMEOUT)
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
