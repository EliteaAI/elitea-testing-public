"""UI Test for ELITEA-2131 — Chat: folder rename with no changes keeps the checkmark inactive.

Spec: test-specs/chat-interface/l2_chat-folder-rename-no-change-checkmark-inactive_ELITEA-2131.md

Seeds a dedicated folder via API, opens its inline rename editor (dot-menu -> Rename; the case text says
"Edit"), and checks that with no change the checkmark is inactive (data-disabled), clicking it sends no
write request and keeps the editor open, cancel closes the editor and the folder name is unchanged.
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
class TestChatFolderRenameNoChangeCheckmarkInactive:
    """ELITEA-2131 — unchanged folder name leaves the rename checkmark inactive."""

    @pytest.mark.tms("ELITEA-2131")
    @allure.title("Folder rename with no changes: checkmark inactive, click is a no-op, cancel keeps the name")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2131_chat-folder-rename-no-changes-made-checkmark-inactive.md",
        "onetest-ai Test Case link",
    )
    def test_folder_rename_no_change_checkmark_inactive(self, page):
        chat = ChatPage(page)
        folder_id = None
        name = f"autotest_2131_{int(time.time())}"
        try:
            with allure.step("Setup — create a dedicated folder via API and load the chat page"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                folder_id = chat.create_folder_via_api(name)
                page.reload()  # the sidebar only reflects an API-side create after a reload
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                expect(chat.get_folder_item(folder_id)).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 1 — Hover the folder, open its 3-dot menu, click Rename: editor shows the current name"):
                chat.open_folder_rename_editor(folder_id, timeout=UI_TIMEOUT)
                expect(chat.folder_name_input).to_have_value(name, timeout=UI_TIMEOUT)

            with allure.step("Step 2 — Make no changes: the name is unchanged"):
                expect(chat.folder_name_input).to_have_value(name)

            with allure.step("Step 3 — The checkmark is inactive"):
                expect(chat.folder_name_confirm_button).to_have_attribute("data-disabled", "true", timeout=UI_TIMEOUT)
                assert not chat.is_folder_name_confirm_enabled()

            with allure.step("Step 4 — Click the checkmark: no effect, no write request, editor stays open"):
                writes = chat.start_recording_write_requests()
                chat.folder_name_confirm_button.click(force=True)
                expect(chat.folder_name_input).to_be_visible()
                expect(chat.folder_name_input).to_have_value(name)
                expect(chat.folder_name_confirm_button).to_have_attribute("data-disabled", "true")
                folder_writes = [w for w in writes if "/folder/" in w]
                assert not folder_writes, f"Unexpected folder write requests after clicking inactive checkmark: {folder_writes}"

            with allure.step("Step 5 — Click the X icon: edit mode closes"):
                chat.folder_name_cancel_button.click()
                expect(chat.folder_name_input).to_have_count(0, timeout=UI_TIMEOUT)

            with allure.step("Step 6 — The folder name is unchanged in the folder list"):
                expect(chat.get_folder_item(folder_id)).to_contain_text(name, timeout=UI_TIMEOUT)
        finally:
            if folder_id is not None:
                try:
                    chat.delete_folder_via_api(folder_id)
                except Exception as exc:  # noqa: BLE001 - teardown must not mask the test result
                    logger.warning("Teardown: could not delete folder %s: %s", folder_id, exc)
