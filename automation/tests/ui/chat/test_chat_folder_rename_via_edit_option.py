"""UI Test for ELITEA-2121 — Chat: rename a folder via the dot-menu Rename option.

Spec: test-specs/chat-interface/l2_chat-folder-rename-via-edit-option_ELITEA-2121.md

Seeds a dedicated unpinned folder via API, opens its dot-menu (case text "Edit" is "Rename" live),
types ``New folder_edited``, confirms with the checkmark and checks the new name shows (also after a
reload), a single folder PUT was issued and no error alert appears.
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
NEW_NAME = "New folder_edited"


@allure.epic("Chat")
@allure.feature("Folders")
class TestChatFolderRenameViaEditOption:
    """ELITEA-2121 — renaming an unpinned folder through the dot-menu."""

    @pytest.mark.tms("ELITEA-2121")
    @allure.title("Folder can be renamed via the dot-menu Rename option")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2121_chat-folder-rename-via-edit-option-in-context-menu.md",
        "onetest-ai Test Case link",
    )
    def test_folder_rename_via_edit_option(self, page):
        chat = ChatPage(page)
        folder_id = None
        name = f"autotest_2121_{int(time.time())}"
        try:
            with allure.step("Setup — create a dedicated folder via API, reload the chat page"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                folder_id = chat.create_folder_via_api(name)
                page.reload()  # the sidebar only reflects API-side changes after a reload
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                expect(chat.get_folder_item(folder_id)).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 1 — Hover the folder: the three-dot button appears"):
                chat.open_folder_menu(folder_id, timeout=UI_TIMEOUT)

            with allure.step("Step 2 — Context menu offers New chat, Rename, Pin on top, Delete"):
                labels = chat.get_folder_menu_labels()
                assert labels == ["New chat", "Rename", "Pin on top", "Delete"], f"Unexpected folder menu: {labels}"

            with allure.step("Step 3 — Click Rename: name is editable with checkmark and X"):
                chat.folder_menu_rename_item.click()
                expect(chat.folder_name_input).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.folder_name_confirm_button).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.folder_name_cancel_button).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 4 — Clear the name and type the new one: it appears in the input"):
                chat.set_folder_name(NEW_NAME)
                expect(chat.folder_name_input).to_have_value(NEW_NAME, timeout=UI_TIMEOUT)
                expect(chat.folder_name_confirm_button).to_have_attribute("data-disabled", "false", timeout=UI_TIMEOUT)

            with allure.step("Step 5 — Click the checkmark: folder is renamed and listed under the new name"):
                with page.expect_response(
                    lambda r: (
                        r.request.method == "PUT"
                        and "/folder/prompt_lib/" in r.url
                        and r.url.endswith(f"/{folder_id}")
                    ),
                    timeout=UI_TIMEOUT,
                ) as put_info:
                    chat.folder_name_confirm_button.click()
                assert put_info.value.ok, f"Folder rename PUT failed: {put_info.value.status}"
                expect(chat.folder_name_input).to_have_count(0, timeout=UI_TIMEOUT)
                expect(chat.get_folder_item(folder_id)).to_contain_text(NEW_NAME, timeout=UI_TIMEOUT)
                page.reload()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                expect(chat.get_folder_item(folder_id)).to_contain_text(NEW_NAME, timeout=UI_TIMEOUT)

            with allure.step("Step 6 — No error message is shown"):
                expect(chat.get_toast_alert("error")).to_have_count(0)
        finally:
            if folder_id is not None:
                try:
                    chat.delete_folder_via_api(folder_id)
                except Exception as exc:  # noqa: BLE001 - teardown must not mask the test result
                    logger.warning("Teardown: could not delete folder %s: %s", folder_id, exc)
