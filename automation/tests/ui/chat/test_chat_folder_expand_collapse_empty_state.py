"""UI Test for ELITEA-2148 — Chat: folder lists conversations when expanded, shows empty state when empty.

Spec: test-specs/chat-interface/l3_chat-folder-expand-collapse-and-empty-state_ELITEA-2148.md

Seeds one folder holding a conversation and one empty folder through the API. A populated folder is
already expanded on load, so the test asserts that state, collapses it (children stay DOM-mounted
under MUI Collapse, so visibility is asserted, never count 0), then expands the empty folder and
checks its empty-state text.

Case-text drift (live product is the contract): the empty-state text is "No chats added" live, the
case says "No conversations added"; the title mentions a count, but no count is rendered anywhere.
"""

import logging
import re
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
class TestChatFolderExpandCollapseEmptyState:
    """ELITEA-2148 — folder expand/collapse of conversations and empty state."""

    @pytest.mark.tms("ELITEA-2148")
    @allure.title("Folder lists conversations when expanded, hides them collapsed, shows empty state when empty")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2148_chat-folder-displays-conversation-count-or-empty-state.md",
        "onetest-ai Test Case link",
    )
    def test_folder_expand_collapse_and_empty_state(self, page, conversation_api):
        chat = ChatPage(page)
        full_folder = None
        empty_folder = None
        conv_id = None
        ts = int(time.time())
        try:
            with allure.step("Setup — seed a folder with a conversation and an empty folder via API"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                full_folder = chat.create_folder_via_api(f"autotest_2148_full_{ts}")
                empty_folder = chat.create_folder_via_api(f"autotest_2148_empty_{ts}")
                conv_id = conversation_api.create_conversation(f"autotest_2148_conv_{ts}")["id"]
                chat.move_conversation_to_folder_via_api(conv_id, full_folder)
                page.reload()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                expect(chat.get_folder_item(full_folder)).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.get_folder_item(empty_folder)).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 1 — Folder with conversations is expanded and lists its conversation"):
                row = chat.get_folder_item(full_folder)
                if row.get_attribute("data-expanded") != "true":
                    chat.toggle_folder(full_folder)
                expect(row).to_have_attribute("data-expanded", "true", timeout=UI_TIMEOUT)
                expect(chat.get_folder_conversation_item(full_folder, conv_id)).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 2 — Click the folder again: it collapses and the conversation is hidden"):
                chat.toggle_folder(full_folder)
                expect(row).to_have_attribute("data-expanded", "false", timeout=UI_TIMEOUT)
                expect(chat.get_folder_conversation_item(full_folder, conv_id)).not_to_be_visible(
                    timeout=UI_TIMEOUT
                )

            with allure.step("Step 3 — Expand the empty folder: the empty-state text is shown"):
                empty_row = chat.get_folder_item(empty_folder)
                expect(empty_row).to_have_attribute("data-expanded", "false", timeout=UI_TIMEOUT)
                expect(chat.get_folder_empty_state(empty_folder)).not_to_be_visible(timeout=UI_TIMEOUT)
                chat.toggle_folder(empty_folder)
                expect(empty_row).to_have_attribute("data-expanded", "true", timeout=UI_TIMEOUT)
                empty_state = chat.get_folder_empty_state(empty_folder)
                expect(empty_state).to_be_visible(timeout=UI_TIMEOUT)
                expect(empty_state).to_have_text(re.compile(r"No (chats|conversations) added"), timeout=UI_TIMEOUT)
        finally:
            with allure.step("Cleanup — delete the folders and the conversation"):
                for fid in (full_folder, empty_folder):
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
