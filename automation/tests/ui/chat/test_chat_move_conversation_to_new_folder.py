"""UI Test for ELITEA-2137 — Chat: move a conversation to a NEW folder via the "Move to" submenu.

Spec: test-specs/chat-interface/l3_move-conversation-to-new-folder_ELITEA-2137.md

Seeds a conversation through the API, opens its 3-dot menu -> Move to -> Create folder, checks the
inline editor (default name, confirm/cancel icons), confirms with the default name, and verifies the
"moved" toast, that the conversation left the Today group and that it renders inside the new folder.

Case-text drift (live product is the contract; see AFS § Re-verification): the toast text embeds
quote marks around the folder name; the new folder is already expanded after the move. The folder id
is captured from the POST response — the default name "New folder" is not unique. The submenu
activation gesture is flaky (#1117) — ChatPage.click_move_to_and_wait_for_submenu retries the
activation click only; the submenu contents are still asserted.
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
DEFAULT_FOLDER_NAME = "New folder"


@allure.epic("Chat")
@allure.feature("Folders")
class TestChatMoveConversationToNewFolder:
    """ELITEA-2137 — move a conversation into a newly created folder via Move to."""

    @pytest.mark.tms("ELITEA-2137")
    @allure.title("Move a conversation to a new folder via the Move to submenu")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2137_chat-move-conversation-to-a-new-folder-via-move-to-menu.md",
        "onetest-ai Test Case link",
    )
    def test_move_conversation_to_new_folder(self, page, conversation_api):
        chat = ChatPage(page)
        folder_id = None
        conv_id = None
        created = {}
        ts = int(time.time())

        def _capture(response):
            req = response.request
            if req.method == "POST" and "folder/prompt_lib" in response.url and response.ok:
                try:
                    created["id"] = response.json()["id"]
                except Exception:  # noqa: BLE001 — non-JSON POST (e.g. socket.io) is irrelevant
                    pass

        try:
            with allure.step("Setup — create a conversation via API"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                conv_id = conversation_api.create_conversation(f"autotest_2137_conv_{ts}")["id"]
                page.reload()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                assert chat.is_conversation_in_group(conv_id, "today", timeout=UI_TIMEOUT), (
                    "Seeded conversation should start in the Today group"
                )

            with allure.step("Step 1 — Open the conversation's Move to submenu"):
                chat.open_move_to_submenu(conv_id, timeout=UI_TIMEOUT)
                expect(chat.move_to_create_folder_menuitem).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.move_to_back_to_list_menuitem).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 2 — Click Create folder: inline editor appears focused with the default name"):
                page.on("response", _capture)
                chat.select_move_to_create_folder(timeout=UI_TIMEOUT)
                expect(chat.folder_name_input).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.folder_name_input).to_be_focused(timeout=UI_TIMEOUT)
                expect(chat.folder_name_input).to_have_value(DEFAULT_FOLDER_NAME)

            with allure.step("Step 3 — Checkmark and X icons are visible"):
                expect(chat.folder_name_confirm_button).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.folder_name_cancel_button).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 4 — Confirm with the default name: the moved toast appears"):
                chat.folder_name_confirm_button.click()
                expect(chat.toast_message.first).to_have_text(
                    f'Chat moved to "{DEFAULT_FOLDER_NAME}" folder successfully', timeout=UI_TIMEOUT
                )
                page.remove_listener("response", _capture)
                folder_id = created.get("id")
                assert folder_id is not None, "New folder id was not captured from the create-folder POST"

            with allure.step("Step 5 — The conversation is no longer in the Today group"):
                # The sidebar refetches after the move; poll until the item leaves the Today group.
                deadline = time.monotonic() + 15
                still_in_today = True
                while still_in_today and time.monotonic() < deadline:
                    still_in_today = chat.is_conversation_in_group(conv_id, "today", timeout=500)
                assert not still_in_today, "Moved conversation is still rendered under the Today group"

            with allure.step("Step 6 — The new folder holds the conversation"):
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
                folder_id = folder_id if folder_id is not None else created.get("id")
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
