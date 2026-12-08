"""UI Test for ELITEA-2142 — Chat: drag a conversation from a date group onto a folder.

Spec: test-specs/chat-interface/l3_drag-drop-conversation-to-folder_ELITEA-2142.md

Seeds a folder and a conversation through the API, drags the conversation onto the folder with
real mouse events (dnd-kit) and checks it left the Today group, the folder auto-expanded and holds
it, and that the move persists across a reload.

Case-text drift (live product is the contract; see AFS step 6): a single-conversation drag-drop
shows NO success toast (the toast only fires for multi-item drags), so persistence after reload is
the proof of success. The drop-target highlight (step 3) has no stable handle and is not asserted.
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
class TestChatDragDropConversationToFolder:
    """ELITEA-2142 — drag and drop a conversation onto a folder."""

    @pytest.mark.tms("ELITEA-2142")
    @allure.title("Drag and drop a conversation onto a folder moves it into the folder")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2142_chat-drag-and-drop-conversation-to-a-folder.md",
        "onetest-ai Test Case link",
    )
    def test_drag_drop_conversation_to_folder(self, page, conversation_api):
        chat = ChatPage(page)
        folder_id = None
        conv_id = None
        ts = int(time.time())
        folder_name = f"autotest_2142_{ts}"
        try:
            with allure.step("Setup — create a folder and a conversation via API"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                folder_id = chat.create_folder_via_api(folder_name)
                conv_id = conversation_api.create_conversation(f"autotest_2142_conv_{ts}")["id"]
                page.reload()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()

            with allure.step("Step 1 — The conversation is in the Today group and the folder exists (collapsed)"):
                expect(chat.get_folder_item(folder_id)).to_be_visible(timeout=UI_TIMEOUT)
                assert chat.is_conversation_in_group(conv_id, "today", timeout=UI_TIMEOUT), (
                    "Seeded conversation should start in the Today group"
                )
                expect(chat.get_folder_item(folder_id)).to_have_attribute("data-expanded", "false")

            with allure.step("Steps 2-4 — Press, drag onto the folder and drop: the conversation leaves Today"):
                chat.drag_conversation_to_folder(conv_id, folder_id, timeout=UI_TIMEOUT)
                expect(chat.get_folder_item(folder_id)).to_have_attribute(
                    "data-expanded", "true", timeout=UI_TIMEOUT
                )
                assert not chat.is_conversation_in_group(conv_id, "today", timeout=3000), (
                    "Dropped conversation is still rendered under the Today group"
                )

            with allure.step("Step 5 — The folder holds the conversation, and it persists after reload"):
                assert chat.is_conversation_in_folder(folder_id, conv_id, timeout=UI_TIMEOUT), (
                    f"Conversation {conv_id} not found inside folder {folder_id}"
                )
                page.reload()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                expect(chat.get_folder_item(folder_id)).to_be_visible(timeout=UI_TIMEOUT)
                if not chat.is_folder_expanded(folder_id):
                    chat.expand_folder(folder_id, timeout=UI_TIMEOUT)
                assert chat.is_conversation_in_folder(folder_id, conv_id, timeout=UI_TIMEOUT), (
                    "Conversation is no longer in the folder after reload"
                )
                assert not chat.is_conversation_in_group(conv_id, "today", timeout=3000), (
                    "Conversation reappeared under Today after reload"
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
