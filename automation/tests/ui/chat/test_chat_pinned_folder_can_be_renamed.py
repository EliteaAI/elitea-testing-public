"""UI Test for ELITEA-2130 — Chat: a pinned folder can be renamed and stays pinned.

Spec: test-specs/chat-interface/l2_chat-pinned-folder-can-be-renamed_ELITEA-2130.md

Seeds a dedicated folder via API and pins it via API, renames it through the dot-menu -> Rename
inline editor (the case text says "Edit"), and checks the new name shows, the pin icon is retained
(also after a reload), the menu still offers Unpin and no error alert appears.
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
NEW_NAME = "Pinned Renamed Folder"


@allure.epic("Chat")
@allure.feature("Folders")
class TestChatPinnedFolderCanBeRenamed:
    """ELITEA-2130 — renaming a pinned folder keeps its pinned state."""

    @pytest.mark.tms("ELITEA-2130")
    @allure.title("Pinned folder can be renamed via the dot-menu and retains its pin icon")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2130_chat-pinned-folder-can-be-renamed.md",
        "onetest-ai Test Case link",
    )
    def test_pinned_folder_can_be_renamed(self, page):
        chat = ChatPage(page)
        folder_id = None
        name = f"autotest_2130_{int(time.time())}"
        try:
            with allure.step("Setup — create a dedicated folder, pin it via API, reload the chat page"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                folder_id = chat.create_folder_via_api(name)
                chat.pin_folder_via_api(folder_id)
                page.reload()  # the sidebar only reflects API-side changes after a reload
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()

            with allure.step("Step 1 — Pinned folder is listed with its pin icon visible"):
                expect(chat.get_folder_item(folder_id)).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.get_folder_pin_button(folder_id)).to_have_count(1, timeout=UI_TIMEOUT)
                expect(chat.get_folder_pin_button(folder_id)).to_be_visible()

            with allure.step("Step 2 — Open the folder dot-menu: New chat, Rename, Unpin, Delete are offered"):
                chat.open_folder_menu(folder_id, timeout=UI_TIMEOUT)
                labels = chat.get_folder_menu_labels()
                assert labels == ["New chat", "Rename", "Unpin", "Delete"], f"Unexpected folder menu: {labels}"

            with allure.step("Step 3 — Click Rename, replace the name: new name is in the input"):
                chat.folder_menu_rename_item.click()
                chat.folder_name_input.wait_for(state="visible", timeout=UI_TIMEOUT)
                chat.set_folder_name(NEW_NAME)
                expect(chat.folder_name_input).to_have_value(NEW_NAME, timeout=UI_TIMEOUT)
                expect(chat.folder_name_confirm_button).to_have_attribute("data-disabled", "false", timeout=UI_TIMEOUT)

            with allure.step("Step 4 — Click the checkmark: editor closes and the new name is displayed"):
                chat.folder_name_confirm_button.click()
                expect(chat.folder_name_input).to_have_count(0, timeout=UI_TIMEOUT)
                expect(chat.get_folder_item(folder_id)).to_contain_text(NEW_NAME, timeout=UI_TIMEOUT)

            with allure.step("Step 5 — The folder keeps its pin icon, also after a reload"):
                expect(chat.get_folder_pin_button(folder_id)).to_have_count(1, timeout=UI_TIMEOUT)
                page.reload()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                expect(chat.get_folder_item(folder_id)).to_contain_text(NEW_NAME, timeout=UI_TIMEOUT)
                expect(chat.get_folder_pin_button(folder_id)).to_have_count(1, timeout=UI_TIMEOUT)
                chat.open_folder_menu(folder_id, timeout=UI_TIMEOUT)
                assert "Unpin" in chat.get_folder_menu_labels()
                page.keyboard.press("Escape")

            with allure.step("Step 6 — No error message is shown"):
                expect(chat.get_toast_alert("error")).to_have_count(0)
        finally:
            if folder_id is not None:
                try:
                    chat.delete_folder_via_api(folder_id)
                except Exception as exc:  # noqa: BLE001 - teardown must not mask the test result
                    logger.warning("Teardown: could not delete folder %s: %s", folder_id, exc)
