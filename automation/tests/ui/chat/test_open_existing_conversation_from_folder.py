"""UI Test for ELITEA-2098 — Chat: open an existing conversation from a folder.

AFS: test-specs/chat-interface/l3_open-existing-conversation-from-folder_ELITEA-2098.md

Runs in the Team project (the USERS participants section renders only there). Seeds its own folder and two
conversations with history (created through the UI, moved into the folder via API), cleaned up in ``finally``.
Active highlight is asserted through ``data-active`` (the highlight itself is CSS background).
"""

import logging
import re
import time

import allure
import pytest
from config import settings
from pages.chat_page import ChatPage
from playwright.sync_api import expect

logger = logging.getLogger(__name__)

pytestmark = [pytest.mark.ui, pytest.mark.chat, pytest.mark.p2, pytest.mark.regression]

UI_TIMEOUT = 15_000
AI_TIMEOUT = 90_000
PROMPTS = {"one": "Reply with the word one.", "two": "Reply with the word two."}


@allure.epic("Chat")
@allure.feature("Folders")
class TestOpenExistingConversationFromFolder:
    """ELITEA-2098 — expand a folder, open its conversations, active highlight, switch."""

    @pytest.mark.tms("ELITEA-2098")
    @allure.title("Folder expands, its conversations open with history, active one is highlighted and switchable")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2098_open-existing-conversation-from-a-folder.md",
        "onetest-ai Test Case link",
    )
    def test_open_existing_conversation_from_folder(self, page):
        chat = ChatPage(page)
        pid = str(settings.users_team_project_id)
        folder_id = None
        conv_ids = []
        try:
            with allure.step("Setup — Team project: create a folder and two conversations with history inside it"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                chat.switch_project(pid)
                folder_id = chat.create_folder_via_api(f"autotest_2098_{int(time.time())}", project_id=pid)
                for prompt in PROMPTS.values():
                    chat.click_new_chat()
                    expect(chat.new_conversation_greeting).to_be_visible(timeout=UI_TIMEOUT)
                    chat.send_message(prompt)
                    page.wait_for_url(re.compile(r"/chat/\d+"), timeout=UI_TIMEOUT)
                    conv_ids.append(chat.get_current_conversation_id())
                    chat.wait_for_ai_response(initial_count=0, timeout=AI_TIMEOUT)
                for conv_id in conv_ids:
                    chat.move_conversation_to_folder_via_api(conv_id, folder_id, project_id=pid)
                conv1, conv2 = (str(c) for c in conv_ids)
                page.reload()  # the sidebar only reflects an API-side move after a reload
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()

            with allure.step("Step 1 — Locate the folder: it is shown with a folder icon"):
                folder = chat.get_folder_item(folder_id)
                expect(folder).to_be_visible(timeout=UI_TIMEOUT)
                expect(folder.locator(chat.FOLDER_ICON)).to_have_count(1)

            with allure.step("Step 2 — Expand the folder: all its conversations are listed"):
                chat.click_new_chat()  # no active conversation, so the folder is not auto-expanded
                expect(page).to_have_url(re.compile(r"/chat/?(\?.*)?$"), timeout=UI_TIMEOUT)
                if chat.is_folder_expanded(folder_id):
                    chat.toggle_folder(folder_id)
                expect(folder).to_have_attribute("data-expanded", "false", timeout=UI_TIMEOUT)
                chat.toggle_folder(folder_id)
                expect(folder).to_have_attribute("data-expanded", "true", timeout=UI_TIMEOUT)
                expect(chat.get_folder_conversation_items(folder_id)).to_have_count(2, timeout=UI_TIMEOUT)
                expect(chat.get_folder_conversation_items(folder_id, conv1)).to_be_visible()
                expect(chat.get_folder_conversation_items(folder_id, conv2)).to_be_visible()
                expect(folder.locator(chat.FOLDER_EMPTY_STATE)).to_have_count(0)

            with allure.step("Step 3 — Open the first conversation: its full message history is shown"):
                chat.click_folder_conversation(folder_id, conv1)
                expect(chat.messages_list).to_contain_text(PROMPTS["one"], timeout=UI_TIMEOUT)
                expect(chat.messages_container).to_have_count(2, timeout=UI_TIMEOUT)
                expect(chat.messages_list).not_to_contain_text(PROMPTS["two"])
                expect(page).to_have_url(re.compile(rf"/chat/{conv1}"), timeout=UI_TIMEOUT)

            with allure.step("Step 4 — The message input is active"):
                expect(chat.message_input).to_be_editable(timeout=UI_TIMEOUT)
                expect(chat.message_input).to_be_enabled()

            with allure.step("Step 5 — The model name is shown in the input bar"):
                expect(chat.model_selector_name.first).to_be_visible(timeout=UI_TIMEOUT)
                assert chat.get_selected_model_name(), "Model name should be non-empty"

            with allure.step("Step 6 — PARTICIPANTS: users badge shown; expanded panel lists the USERS section"):
                chat.dismiss_platform_banner_dialog()
                assert chat.is_participants_badge_visible(section="users", timeout=UI_TIMEOUT), (
                    "Users participants badge should be visible for a Team project conversation"
                )
                chat.expand_participants_panel_via_toggle(timeout=UI_TIMEOUT)
                # Live contract: the seeded conversation has no invitees, so the USERS section reads "Only You".
                expect(chat.users_access_card).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.users_access_label).to_have_text("Only You", timeout=UI_TIMEOUT)
                chat.collapse_participants_panel_via_toggle(timeout=UI_TIMEOUT)

            with allure.step("Step 7 — The open conversation is highlighted, the other is not"):
                expect(chat.get_folder_conversation_items(folder_id, conv1)).to_have_attribute(
                    "data-active", "true", timeout=UI_TIMEOUT)
                expect(chat.get_folder_conversation_items(folder_id, conv2)).to_have_attribute(
                    "data-active", "false", timeout=UI_TIMEOUT)

            with allure.step("Step 8 — Open the other conversation: window updates, highlight moves"):
                chat.click_folder_conversation(folder_id, conv2)
                expect(chat.messages_list).to_contain_text(PROMPTS["two"], timeout=UI_TIMEOUT)
                expect(chat.messages_list).not_to_contain_text(PROMPTS["one"])
                expect(chat.get_folder_conversation_items(folder_id, conv2)).to_have_attribute(
                    "data-active", "true", timeout=UI_TIMEOUT)
                expect(chat.get_folder_conversation_items(folder_id, conv1)).to_have_attribute(
                    "data-active", "false", timeout=UI_TIMEOUT)
                expect(page).to_have_url(re.compile(rf"/chat/{conv2}"), timeout=UI_TIMEOUT)
        finally:
            with allure.step("Cleanup — delete the conversations and the folder"):
                for conv_id in conv_ids:
                    try:
                        chat.delete_conversation_via_api(conv_id, project_id=pid)
                    except Exception as exc:
                        logger.warning("Cleanup: conversation %s delete failed: %s", conv_id, exc)
                if folder_id is not None:
                    try:
                        chat.delete_folder_via_api(folder_id, project_id=pid)
                    except Exception as exc:
                        logger.warning("Cleanup: folder %s delete failed: %s", folder_id, exc)
