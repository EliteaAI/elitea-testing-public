"""UI Test for ELITEA-2119 — Chat: folder name edited inline during creation with a custom name.

Spec: test-specs/chat-interface/l3_chat-folder-name-edited-inline-custom-name_ELITEA-2119.md

Opens the inline create-folder editor, replaces the default name with 'My Sprint Folder', checks the
checkmark is active, clicks it and verifies the POST persisted the custom name, the editor closed and
the folder row shows the name as plain text (also after a reload). The created folder is deleted via API.
"""

import logging

import allure
import pytest
from pages.chat_page import ChatPage
from playwright.sync_api import expect

logger = logging.getLogger("elitea.tests.chat")

pytestmark = [pytest.mark.ui, pytest.mark.chat, pytest.mark.p3, pytest.mark.regression]

UI_TIMEOUT = 15_000
FOLDER_NAME = "My Sprint Folder"


def _count_named(items, target: str) -> int:
    return sum(1 for t in items.all_inner_texts() if target in t)


@allure.epic("Chat")
@allure.feature("Folders")
class TestChatFolderNameEditedInlineCustomName:
    """ELITEA-2119 — a custom name typed during inline creation is saved with the checkmark."""

    @allure.title("Folder created with a custom inline name is saved and shown as plain text")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.tms("ELITEA-2119")
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2119_chat-folder-name-edited-inline-during-creation-with-custom-name.md",
        "onetest-ai Test Case link",
    )
    def test_folder_created_with_custom_inline_name(self, page):
        chat = ChatPage(page)
        folder_id = None
        try:
            with allure.step("Step 1 — Open Chats and click the create-folder icon: editor opens with the default name"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                items = chat.get_folder_items()
                baseline = _count_named(items, FOLDER_NAME)
                chat.click_create_folder_button()
                expect(chat.folder_name_input).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.folder_name_input).to_have_value("New folder")

            with allure.step(f"Step 2 — Replace the default name with '{FOLDER_NAME}'"):
                chat.set_folder_name(FOLDER_NAME)
                expect(chat.folder_name_input).to_have_value(FOLDER_NAME, timeout=UI_TIMEOUT)

            with allure.step("Step 3 — The checkmark is active"):
                expect(chat.folder_name_confirm_button).to_have_attribute("data-disabled", "false", timeout=UI_TIMEOUT)

            with allure.step("Step 4 — Click the checkmark: the folder is saved with the custom name"):
                with page.expect_response(
                    lambda r: (
                        r.request.method == "POST"
                        and "/folder/prompt_lib/" in r.url
                        and not r.url.endswith("/")
                    ),
                    timeout=UI_TIMEOUT,
                ) as resp_info:
                    chat.folder_name_confirm_button.click()
                resp = resp_info.value
                body = resp.json()
                folder_id = body.get("id")
                assert resp.status == 201, f"Unexpected create status {resp.status}: {body}"
                assert body["name"] == FOLDER_NAME, f"Saved name is not the custom one: {body}"
                assert folder_id is not None

            with allure.step("Step 5 — The input closes and the name is shown as plain text in the folder list"):
                expect(chat.folder_name_input).to_have_count(0, timeout=UI_TIMEOUT)
                row = chat.get_folder_item(folder_id)
                expect(row).to_be_visible(timeout=UI_TIMEOUT)
                expect(row).to_contain_text(FOLDER_NAME)
                expect(row).to_have_attribute("data-expanded", "false")
                assert _count_named(items, FOLDER_NAME) == baseline + 1
                page.reload()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                expect(chat.get_folder_item(folder_id)).to_contain_text(FOLDER_NAME, timeout=UI_TIMEOUT)
        finally:
            if folder_id is not None:
                try:
                    chat.delete_folder_via_api(folder_id)
                except Exception as exc:  # noqa: BLE001 - teardown must not mask the test result
                    logger.warning("Teardown: could not delete folder %s: %s", folder_id, exc)
