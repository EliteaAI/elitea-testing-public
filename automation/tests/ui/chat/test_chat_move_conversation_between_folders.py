"""UI Test for ELITEA-2141 — Chat: move a conversation from one folder to another via Move to.

Spec: test-specs/chat-interface/l3_move-conversation-between-two-folders_ELITEA-2141.md

Seeds two folders and a conversation through the API, moves the conversation into the source folder
through the UI (setup), then opens Move to again and picks the target folder.

Case-text drift (live product is the contract): the toast text carries quotes around the folder name
("Chat moved to "<name>" folder successfully"); submenu activation is click-based and flaky (#1117) —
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
class TestChatMoveConversationBetweenFolders:
    """ELITEA-2141 — move a conversation from folder A to folder B via Move to."""

    @pytest.mark.tms("ELITEA-2141")
    @allure.title("Move a conversation between two folders via the Move to submenu")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2141_chat-move-conversation-between-two-folders-via-move-to-menu.md",
        "onetest-ai Test Case link",
    )
    def test_move_conversation_between_folders(self, page, conversation_api):
        chat = ChatPage(page)
        src_id = None
        tgt_id = None
        conv_id = None
        ts = int(time.time())
        tgt_name = f"autotest_2141_tgt_{ts}"
        try:
            with allure.step("Setup — seed two folders and a conversation, move the conversation into the source"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                src_id = chat.create_folder_via_api(f"autotest_2141_src_{ts}")
                tgt_id = chat.create_folder_via_api(tgt_name)
                conv_id = conversation_api.create_conversation(f"autotest_2141_conv_{ts}")["id"]
                page.reload()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                expect(chat.get_folder_item(src_id)).to_be_visible(timeout=UI_TIMEOUT)
                chat.open_conversation_context_menu(conv_id, timeout=UI_TIMEOUT)
                chat.click_move_to_and_wait_for_submenu(timeout=UI_TIMEOUT)
                chat.select_move_to_folder(src_id, timeout=UI_TIMEOUT)
                # Wait for the toast to mount first: count 0 right after the click passes vacuously.
                expect(chat.toast_message.first).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.toast_message).to_have_count(0, timeout=UI_TIMEOUT)

            with allure.step("Step 1 — The source folder is expanded and holds the conversation"):
                if not chat.is_folder_expanded(src_id):
                    chat.expand_folder(src_id, timeout=UI_TIMEOUT)
                expect(chat.get_folder_item(src_id)).to_have_attribute("data-expanded", "true", timeout=UI_TIMEOUT)
                assert chat.is_conversation_in_folder(src_id, conv_id, timeout=UI_TIMEOUT), (
                    f"Conversation {conv_id} should start inside folder {src_id}"
                )

            with allure.step("Step 2 — Move to submenu offers the target folder and disables the current one"):
                chat.open_conversation_context_menu(conv_id, timeout=UI_TIMEOUT)
                chat.click_move_to_and_wait_for_submenu(timeout=UI_TIMEOUT)
                expect(chat.move_to_create_folder_menuitem).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.move_to_back_to_list_menuitem).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.get_move_to_folder_item(tgt_id)).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.get_move_to_folder_item(tgt_id)).not_to_have_attribute(
                    "aria-disabled", "true", timeout=UI_TIMEOUT
                )
                expect(chat.get_move_to_folder_item(src_id)).to_have_attribute(
                    "aria-disabled", "true", timeout=UI_TIMEOUT
                )

            with allure.step("Step 3 — Select the target folder: success toast names it"):
                chat.select_move_to_folder(tgt_id, timeout=UI_TIMEOUT)
                expect(chat.toast_message.first).to_have_text(
                    f'Chat moved to "{tgt_name}" folder successfully', timeout=UI_TIMEOUT
                )

            with allure.step("Step 4 — The conversation is no longer in the source folder"):
                assert chat.is_conversation_removed_from_folder(src_id, conv_id, timeout=UI_TIMEOUT), (
                    "Conversation is still rendered inside the source folder after the move"
                )

            with allure.step("Step 5 — The target folder is expanded and holds the conversation"):
                if not chat.is_folder_expanded(tgt_id):
                    chat.expand_folder(tgt_id, timeout=UI_TIMEOUT)
                expect(chat.get_folder_item(tgt_id)).to_have_attribute("data-expanded", "true", timeout=UI_TIMEOUT)
                assert chat.is_conversation_in_folder(tgt_id, conv_id, timeout=UI_TIMEOUT), (
                    "Conversation should be inside the target folder after the move"
                )
        finally:
            with allure.step("Cleanup — delete both folders and the conversation"):
                for fid in (src_id, tgt_id):
                    if fid is not None:
                        try:
                            chat.delete_folder_via_api(fid)
                        except Exception as exc:
                            logger.warning("Cleanup: folder %s delete failed: %s", fid, exc)
                if conv_id is not None:
                    try:
                        chat.delete_conversation_via_api(conv_id)
                    except Exception as exc:
                        logger.warning("Cleanup: conversation %s delete failed: %s", conv_id, exc)
