"""UI Test for ELITEA-2154 — Chat: pinning a folder keeps all of its conversations.

Spec: test-specs/chat-interface/l3_chat-pinned-folder-retains-conversations_ELITEA-2154.md

Seeds one folder with three conversations via API, records the rows, pins the folder via
dot-menu -> "Pin on top" and checks the full set (ids and names) is unchanged, also after reload.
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


def _row_ids(chat: ChatPage, folder_id) -> set[str]:
    return {
        el.get_attribute("data-testid") for el in chat.get_folder_conversation_items(folder_id).all()
    }


@allure.epic("Chat")
@allure.feature("Folders")
class TestChatPinnedFolderRetainsConversations:
    """ELITEA-2154 — pinning a folder does not add, drop or rename its conversations."""

    @pytest.mark.tms("ELITEA-2154")
    @allure.title("Pinning a folder keeps all of its conversations intact")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2154_chat-pinned-folder-retains-all-conversations-after-pinning.md",
        "onetest-ai Test Case link",
    )
    def test_pinned_folder_retains_conversations(self, page, conversation_api):
        chat = ChatPage(page)
        folder_id = None
        conv_ids: list = []
        ts = int(time.time())
        names = [f"autotest_2154_c{i}_{ts}" for i in range(3)]
        try:
            with allure.step("Setup — create a folder with three conversations via API"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                folder_id = chat.create_folder_via_api(f"autotest_2154_{ts}")
                for name in names:
                    cid = conversation_api.create_conversation(name)["id"]
                    conv_ids.append(cid)
                    chat.move_conversation_to_folder_via_api(cid, folder_id)
                page.reload()  # the sidebar only reflects API-side changes after a reload
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
            expected_rows = {f"chat-conversation-item-{c}" for c in conv_ids}
            folder = chat.get_folder_item(folder_id)

            with allure.step("Step 1 — Expand the folder and note its conversations"):
                expect(folder).to_be_visible(timeout=UI_TIMEOUT)
                if not chat.get_folder_conversation_items(folder_id, conv_ids[0]).is_visible():
                    chat.toggle_folder(folder_id)
                for cid in conv_ids:
                    expect(chat.get_folder_conversation_items(folder_id, cid)).to_have_count(1, timeout=UI_TIMEOUT)
                for name in names:
                    expect(folder).to_contain_text(name, timeout=UI_TIMEOUT)
                assert _row_ids(chat, folder_id) == expected_rows, "Seeded rows differ before pinning"
                expect(chat.get_folder_pin_button(folder_id)).to_have_count(0)

            with allure.step("Step 2 — Pin the folder via dot-menu -> 'Pin on top'"):
                chat.open_folder_menu(folder_id, timeout=UI_TIMEOUT)
                assert "Pin on top" in chat.get_folder_menu_labels()
                chat.folder_menu_pin_item.click()
                expect(chat.get_folder_pin_button(folder_id)).to_have_count(1, timeout=UI_TIMEOUT)
                expect(chat.get_toast_alert("error")).to_have_count(0)

            with allure.step("Step 3 — The pinned folder still shows all previous conversations"):
                if not chat.get_folder_conversation_items(folder_id, conv_ids[0]).is_visible():
                    chat.toggle_folder(folder_id)
                for cid in conv_ids:
                    expect(chat.get_folder_conversation_items(folder_id, cid)).to_have_count(1, timeout=UI_TIMEOUT)
                for name in names:
                    expect(folder).to_contain_text(name, timeout=UI_TIMEOUT)

            with allure.step("Step 4 — No conversation was lost or added (also after reload)"):
                assert _row_ids(chat, folder_id) == expected_rows, "Rows changed after pinning"
                page.reload()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                expect(chat.get_folder_item(folder_id)).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.get_folder_pin_button(folder_id)).to_have_count(1, timeout=UI_TIMEOUT)
                if not chat.get_folder_conversation_items(folder_id, conv_ids[0]).is_visible():
                    chat.toggle_folder(folder_id)
                for cid in conv_ids:
                    expect(chat.get_folder_conversation_items(folder_id, cid)).to_have_count(1, timeout=UI_TIMEOUT)
                assert _row_ids(chat, folder_id) == expected_rows, "Rows changed after reload"
        finally:
            for cid in conv_ids:
                try:
                    conversation_api.delete_conversation(cid)
                except Exception as exc:  # noqa: BLE001 - teardown must not mask the test result
                    logger.warning("Teardown: could not delete conversation %s: %s", cid, exc)
            if folder_id is not None:
                try:
                    chat.delete_folder_via_api(folder_id)
                except Exception as exc:  # noqa: BLE001
                    logger.warning("Teardown: could not delete folder %s: %s", folder_id, exc)
