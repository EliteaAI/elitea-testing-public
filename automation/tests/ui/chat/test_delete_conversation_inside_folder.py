"""UI Test for ELITEA-2115 — Chat: deleting a conversation inside a folder.

Spec: test-specs/chat-interface/l2_delete-conversation-inside-folder_ELITEA-2115.md

Seeds a folder and two API-created conversations moved into it (private project), deletes them one by
one through the in-folder 3-dot menu and checks the folder survives (also after reload), shows the
remaining item, then its empty state.

Case-text drift (live product is the contract; see AFS § Clarifications): modal title is
"Delete confirmation" (tracked as #695); the folder row has no numeric count, so "updated count" is
asserted as the remaining item count / the "No chats added" empty state; a success toast is by design.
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
class TestDeleteConversationInsideFolder:
    """ELITEA-2115 — delete a conversation inside a folder; the folder remains."""

    @pytest.mark.tms("ELITEA-2115")
    @allure.title("Deleting conversations inside a folder removes them, keeps the folder, then shows its empty state")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2115_chat-conversation-deletion-conversation-inside-a-folder.md",
        "onetest-ai Test Case link",
    )
    def test_delete_conversation_inside_folder(self, page, conversation_api):
        chat = ChatPage(page)
        folder_id = None
        conv_ids = []
        ts = int(time.time())
        names = [f"autotest_2115_c{i}_{ts}" for i in (1, 2)]
        try:
            with allure.step("Setup — create a folder and two conversations moved into it via API"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                folder_id = chat.create_folder_via_api(f"autotest_2115_{ts}")
                for name in names:
                    conv_ids.append(conversation_api.create_conversation(name)["id"])
                for conv_id in conv_ids:
                    chat.move_conversation_to_folder_via_api(conv_id, folder_id)
                page.reload()  # the sidebar only reflects an API-side move after a reload
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
            conv1, conv2 = conv_ids

            with allure.step("Step 1 — Expand the folder: both conversations are visible inside it"):
                folder = chat.get_folder_item(folder_id)
                expect(folder).to_be_visible(timeout=UI_TIMEOUT)
                if folder.get_attribute("data-expanded") != "true":
                    chat.toggle_folder(folder_id)
                expect(folder).to_have_attribute("data-expanded", "true", timeout=UI_TIMEOUT)
                expect(chat.get_folder_conversation_items(folder_id)).to_have_count(2, timeout=UI_TIMEOUT)
                expect(chat.get_folder_conversation_items(folder_id, conv1)).to_be_visible()
                expect(chat.get_folder_conversation_items(folder_id, conv2)).to_be_visible()

            with allure.step("Step 2 — Hover a conversation in the folder and open its 3-dot menu: Delete is offered"):
                chat.open_conversation_context_menu(conv1, timeout=UI_TIMEOUT)
                expect(chat.get_conversation_menu_item("delete")).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 3 — Click Delete: the confirmation modal names the conversation"):
                chat.click_conversation_menu_item("delete", timeout=UI_TIMEOUT)
                expect(chat.delete_confirm_dialog).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.delete_confirm_message).to_contain_text(names[0])

            with allure.step("Step 4 — Confirm: the modal closes and the conversation is removed from the folder"):
                delete_requests = chat.start_recording_delete_requests()
                chat.delete_confirm_button.click()
                expect(chat.delete_confirm_dialog).to_be_hidden(timeout=UI_TIMEOUT)
                expect(chat.get_folder_conversation_items(folder_id, conv1)).to_have_count(0, timeout=UI_TIMEOUT)
                assert any(
                    "/conversation/prompt_lib/" in u and u.rstrip("/").endswith(f"/{conv1}")
                    for u in delete_requests
                ), f"Expected a DELETE for conversation {conv1}, saw {delete_requests}"
                expect(chat.toast_message.first).to_contain_text(names[0], timeout=UI_TIMEOUT)

            with allure.step("Step 5 — The folder still exists, expanded, and persists after reload"):
                expect(chat.get_folder_item(folder_id)).to_have_count(1, timeout=UI_TIMEOUT)
                expect(chat.get_folder_item(folder_id)).to_be_visible()
                page.reload()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                expect(chat.get_folder_item(folder_id)).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 6a — One conversation left: the folder lists it and has no empty state"):
                if chat.get_folder_item(folder_id).get_attribute("data-expanded") != "true":
                    chat.toggle_folder(folder_id)
                expect(chat.get_folder_conversation_items(folder_id)).to_have_count(1, timeout=UI_TIMEOUT)
                expect(chat.get_folder_conversation_items(folder_id, conv2)).to_be_visible()
                expect(chat.get_folder_item(folder_id).locator(chat.FOLDER_EMPTY_STATE)).to_have_count(0)

            with allure.step("Step 6b — Delete the last conversation: the folder remains and shows its empty state"):
                chat.open_conversation_context_menu(conv2, timeout=UI_TIMEOUT)
                chat.click_conversation_menu_item("delete", timeout=UI_TIMEOUT)
                expect(chat.delete_confirm_dialog).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.delete_confirm_message).to_contain_text(names[1])
                chat.delete_confirm_button.click()
                expect(chat.delete_confirm_dialog).to_be_hidden(timeout=UI_TIMEOUT)
                expect(chat.get_folder_conversation_items(folder_id)).to_have_count(0, timeout=UI_TIMEOUT)
                expect(chat.get_folder_item(folder_id)).to_be_visible()
                empty = chat.get_folder_item(folder_id).locator(chat.FOLDER_EMPTY_STATE)
                expect(empty).to_be_visible(timeout=UI_TIMEOUT)
                assert "No chats added" in chat.get_folder_empty_state_text(folder_id)
                expect(page).to_have_url(re.compile(r"/chat/?(\?.*)?$"), timeout=UI_TIMEOUT)
                expect(page.locator(chat.TOAST_ALERT_SEVERITY.format("error"))).to_have_count(0)
        finally:
            with allure.step("Cleanup — delete the conversations and the folder"):
                for conv_id in conv_ids:
                    try:
                        chat.delete_conversation_via_api(conv_id)
                    except Exception as exc:  # already deleted by the test (404)
                        logger.info("Cleanup: conversation %s delete skipped: %s", conv_id, exc)
                if folder_id is not None:
                    try:
                        chat.delete_folder_via_api(folder_id)
                    except Exception as exc:
                        logger.warning("Cleanup: folder %s delete failed: %s", folder_id, exc)
