"""UI Test for ELITEA-2135 — Chat: move a conversation to an existing folder via the "Move to" submenu.

Spec: test-specs/chat-interface/l3_move-conversation-to-existing-folder_ELITEA-2135.md

Seeds a folder and a conversation through the API, opens the conversation's 3-dot menu, opens the
"Move to" submenu, picks the folder and checks the success toast, that the conversation left the
Today group and that it now renders inside the (expanded) folder.

Case-text drift (live product is the contract; see AFS § Re-verification): the menu item the case
calls "Edit" is "Rename" live; the toast text embeds quote marks around the folder name; the
target folder is already expanded after the move. The submenu activation gesture is flaky
(#1117) — ChatPage.click_move_to_and_wait_for_submenu retries the activation click only; the
submenu contents are still asserted in full.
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
EXPECTED_MENU_ITEM_KEYS = ("rename", "move-to", "playback", "export", "pin", "delete")


@allure.epic("Chat")
@allure.feature("Folders")
class TestChatMoveConversationToExistingFolder:
    """ELITEA-2135 — move a conversation into an existing folder via Move to."""

    @pytest.mark.tms("ELITEA-2135")
    @allure.title("Move a conversation to an existing folder via the Move to submenu")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2135_chat-move-conversation-to-existing-folder-via-move-to-menu.md",
        "onetest-ai Test Case link",
    )
    def test_move_conversation_to_existing_folder(self, page, conversation_api):
        chat = ChatPage(page)
        folder_id = None
        conv_id = None
        ts = int(time.time())
        folder_name = f"autotest_2135_{ts}"
        try:
            with allure.step("Setup — create a folder and a conversation via API"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                folder_id = chat.create_folder_via_api(folder_name)
                conv_id = conversation_api.create_conversation(f"autotest_2135_conv_{ts}")["id"]
                page.reload()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                expect(chat.get_folder_item(folder_id)).to_be_visible(timeout=UI_TIMEOUT)
                assert chat.is_conversation_in_group(conv_id, "today", timeout=UI_TIMEOUT), (
                    "Seeded conversation should start in the Today group"
                )

            with allure.step("Step 1 — Open the conversation's 3-dot menu: the expected items are offered"):
                chat.open_conversation_context_menu(conv_id, timeout=UI_TIMEOUT)
                for key in EXPECTED_MENU_ITEM_KEYS:
                    expect(chat.get_conversation_menu_item(key)).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 2 — Open the Move to submenu: Create folder, Back to the list, the folder"):
                chat.click_move_to_and_wait_for_submenu(timeout=UI_TIMEOUT)
                expect(chat.move_to_create_folder_menuitem).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.move_to_back_to_list_menuitem).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.get_move_to_folder_item(folder_id)).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.get_move_to_folder_item(folder_id)).to_contain_text(folder_name)

            with allure.step("Step 3 — Pick the existing folder: the success toast names it"):
                chat.select_move_to_folder(folder_id, timeout=UI_TIMEOUT)
                expect(chat.toast_message.first).to_have_text(
                    f'Chat moved to "{folder_name}" folder successfully', timeout=UI_TIMEOUT
                )

            with allure.step("Step 4 — The conversation is no longer in the Today group"):
                assert not chat.is_conversation_in_group(conv_id, "today", timeout=3000), (
                    "Moved conversation is still rendered under the Today group"
                )

            with allure.step("Step 5 — The target folder holds the conversation"):
                if not chat.is_folder_expanded(folder_id):
                    chat.expand_folder(folder_id, timeout=UI_TIMEOUT)
                expect(chat.get_folder_item(folder_id)).to_have_attribute(
                    "data-expanded", "true", timeout=UI_TIMEOUT
                )
                assert chat.is_conversation_in_folder(folder_id, conv_id, timeout=UI_TIMEOUT), (
                    f"Conversation {conv_id} not found inside folder {folder_id}"
                )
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
