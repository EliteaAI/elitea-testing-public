"""UI Test for ELITEA-2120 / ELITEA-2134 — Chat: cancelling the inline folder creation discards the folder.

Spec: test-specs/chat-interface/l3_chat-folder-create-cancel-discards-folder_ELITEA-2120.md
      (+ lextend_ AFS for the data-only twin ELITEA-2134, typed name 'Cancelled Folder')

Seeds a baseline folder via API (so the list comparison is not empty-vs-empty), opens the inline
create-folder editor, types the case's folder name ('Temp Folder' / 'Cancelled Folder'), clicks the X
(cancel) and checks that the editor closes,
no folder write request fires and the folder list is unchanged (also after a reload).
"""

import logging
import time

import allure
import pytest
from pages.chat_page import ChatPage
from playwright.sync_api import expect

logger = logging.getLogger("elitea.tests.chat")

pytestmark = [pytest.mark.ui, pytest.mark.chat, pytest.mark.p3, pytest.mark.regression]

UI_TIMEOUT = 15_000


def _count_named(names: list[str], target: str) -> int:
    return sum(1 for n in names if target in n)


@allure.epic("Chat")
@allure.feature("Folders")
class TestChatFolderCreateCancelDiscardsFolder:
    """ELITEA-2120 / ELITEA-2134 — X during inline folder creation discards the new folder."""

    @allure.title("Folder creation cancelled with X: nothing is saved and the folder list is unchanged")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2120_chat-folder-name-edited-inline-during-creation-cancel-discards-folder.md",
        "onetest-ai Test Case link",
    )
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2134_chat-folder-creation-cancel-discards-new-folder.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.parametrize(
        ("case_id", "typed_name"),
        [
            pytest.param("2120", "Temp Folder", marks=pytest.mark.tms("ELITEA-2120"), id="ELITEA-2120"),
            pytest.param("2134", "Cancelled Folder", marks=pytest.mark.tms("ELITEA-2134"), id="ELITEA-2134"),
        ],
    )
    def test_folder_create_cancel_discards_folder(self, page, case_id, typed_name):
        chat = ChatPage(page)
        folder_id = None
        baseline_name = f"autotest_{case_id}_{int(time.time())}"
        try:
            with allure.step("Step 1 — Open Chats with a baseline folder and record the folder list"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                folder_id = chat.create_folder_via_api(baseline_name)
                page.reload()  # the sidebar only reflects an API-side create after a reload
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                items = chat.get_folder_items()
                expect(chat.get_folder_item(folder_id)).to_be_visible(timeout=UI_TIMEOUT)
                baseline_names = [t.strip() for t in items.all_inner_texts()]
                baseline_count = len(baseline_names)
                baseline_temp = _count_named(baseline_names, typed_name)
                assert baseline_count >= 1

            with allure.step("Step 2 — Click the create-folder icon: editable folder entry appears"):
                chat.click_create_folder_button()
                expect(chat.folder_name_input).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.folder_name_input).to_have_value("New folder")

            with allure.step(f"Step 3 — Type '{typed_name}': the name appears in the input"):
                chat.set_folder_name(typed_name)
                expect(chat.folder_name_input).to_have_value(typed_name, timeout=UI_TIMEOUT)

            with allure.step("Step 4 — Click the X (cancel) icon: the input closes without saving"):
                writes = chat.start_recording_write_requests()
                chat.folder_name_cancel_button.click()
                expect(chat.folder_name_input).to_have_count(0, timeout=UI_TIMEOUT)
                folder_writes = [w for w in writes if "/folder/" in w]
                assert not folder_writes, f"Folder writes after cancelling creation: {folder_writes}"

            with allure.step(f"Step 5 — No new '{typed_name}' appears in the folder list"):
                expect(items).to_have_count(baseline_count, timeout=UI_TIMEOUT)
                names = [t.strip() for t in items.all_inner_texts()]
                assert _count_named(names, typed_name) == baseline_temp, f"'{typed_name}' folder created: {names}"

            with allure.step("Step 6 — The folder list is unchanged, also after a reload (nothing persisted)"):
                assert names == baseline_names
                page.reload()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                expect(items).to_have_count(baseline_count, timeout=UI_TIMEOUT)
                assert [t.strip() for t in items.all_inner_texts()] == baseline_names
        finally:
            if folder_id is not None:
                try:
                    chat.delete_folder_via_api(folder_id)
                except Exception as exc:  # noqa: BLE001 - teardown must not mask the test result
                    logger.warning("Teardown: could not delete folder %s: %s", folder_id, exc)
