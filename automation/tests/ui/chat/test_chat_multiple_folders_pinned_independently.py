"""UI Test for ELITEA-2161 — Chat: multiple folders can be pinned independently.

Spec: test-specs/chat-interface/l3_chat-multiple-folders-pinned-independently_ELITEA-2161.md

Seeds three folders via API (two to pin, one unpinned control), each pinned-candidate with two
conversations. Pins both via dot-menu -> "Pin on top" and checks both are pinned, sit under the
pinned group header above the unpinned folder, and keep their conversations (also after reload).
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


def _y(locator) -> float:
    box = locator.bounding_box()
    assert box is not None, "Element has no bounding box"
    return box["y"]


@allure.epic("Chat")
@allure.feature("Folders")
class TestChatMultipleFoldersPinnedIndependently:
    """ELITEA-2161 — two folders can both be pinned, both at the top, conversations intact."""

    @pytest.mark.tms("ELITEA-2161")
    @allure.title("Multiple folders can be pinned independently")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2161_chat-multiple-folders-can-be-pinned-independently.md",
        "onetest-ai Test Case link",
    )
    def test_multiple_folders_pinned_independently(self, page, conversation_api):
        chat = ChatPage(page)
        folder_ids: list = []
        conv_ids: dict = {}
        all_conv_ids: list = []
        ts = int(time.time())
        try:
            with allure.step("Setup — create two folders to pin, one unpinned control, via API"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                for i, label in enumerate(("f0", "f1", "u")):
                    fid = chat.create_folder_via_api(f"autotest_2161_{label}_{ts}")
                    folder_ids.append(fid)
                    conv_ids[fid] = []
                    for j in range(2):
                        cid = conversation_api.create_conversation(f"autotest_2161_{label}c{j}_{ts}")["id"]
                        all_conv_ids.append(cid)
                        conv_ids[fid].append(cid)
                        chat.move_conversation_to_folder_via_api(cid, fid)
                page.reload()  # the sidebar only reflects API-side changes after a reload
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
            f0, f1, unpinned = folder_ids
            for fid in folder_ids:
                expect(chat.get_folder_item(fid)).to_be_visible(timeout=UI_TIMEOUT)

            def pin(fid):
                chat.open_folder_menu(fid, timeout=UI_TIMEOUT)
                assert "Pin on top" in chat.get_folder_menu_labels()
                chat.folder_menu_pin_item.click()
                expect(chat.get_folder_pin_button(fid)).to_have_count(1, timeout=UI_TIMEOUT)

            def assert_order_and_rows():
                header = chat.get_conversation_group_header("pinned")
                expect(header).to_have_count(1, timeout=UI_TIMEOUT)
                for fid in (f0, f1, unpinned):
                    expect(chat.get_folder_item(fid)).to_be_visible(timeout=UI_TIMEOUT)
                y_header = _y(header)
                y_unpinned = _y(chat.get_folder_item(unpinned))
                for fid in (f0, f1):
                    y_f = _y(chat.get_folder_item(fid))
                    assert y_header < y_f < y_unpinned, (
                        f"Pinned folder {fid} not between pinned header ({y_header}) and unpinned folder ({y_unpinned})"
                    )
                expect(chat.get_folder_pin_button(unpinned)).to_have_count(0)

            with allure.step("Step 1 — Pin the first folder; it moves to the pinned section"):
                pin(f0)
                expect(chat.get_conversation_group_header("pinned")).to_have_count(1, timeout=UI_TIMEOUT)
                expect(chat.get_folder_pin_button(f1)).to_have_count(0)

            with allure.step("Step 2 — Pin the second folder; the first stays pinned"):
                pin(f1)
                expect(chat.get_folder_pin_button(f0)).to_have_count(1, timeout=UI_TIMEOUT)
                expect(chat.get_folder_pin_button(f1)).to_have_count(1, timeout=UI_TIMEOUT)
                expect(chat.get_toast_alert("error")).to_have_count(0)

            with allure.step("Step 3 — Both pinned folders are at the top above unpinned content"):
                assert_order_and_rows()

            with allure.step("Step 4 — Both folders retain their conversations (also after reload)"):
                def check_rows():
                    for fid in (f0, f1):
                        if not chat.get_folder_conversation_items(fid, conv_ids[fid][0]).is_visible():
                            chat.toggle_folder(fid)
                        for cid in conv_ids[fid]:
                            expect(chat.get_folder_conversation_items(fid, cid)).to_have_count(1, timeout=UI_TIMEOUT)

                check_rows()
                page.reload()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                for fid in (f0, f1):
                    expect(chat.get_folder_pin_button(fid)).to_have_count(1, timeout=UI_TIMEOUT)
                check_rows()
                assert_order_and_rows()
        finally:
            for cid in all_conv_ids:
                try:
                    conversation_api.delete_conversation(cid)
                except Exception as exc:  # noqa: BLE001 - teardown must not mask the test result
                    logger.warning("Teardown: could not delete conversation %s: %s", cid, exc)
            for fid in folder_ids:
                try:
                    chat.delete_folder_via_api(fid)
                except Exception as exc:  # noqa: BLE001
                    logger.warning("Teardown: could not delete folder %s: %s", fid, exc)
