"""UI Test for ELITEA-2153 — Chat: unpin a pinned folder via the dot-menu "Unpin" option.

Spec: test-specs/chat-interface/l3_chat-unpin-pinned-folder_ELITEA-2153.md

Seeds two dedicated folders (target created first, filler second so it sorts first) and one
conversation inside the target via API, pins the target via API, then unpins it through
dot-menu -> "Unpin" and checks the pin icon disappears, the folder drops below the filler
(the only observable of "back in the unpinned section"), its conversation is intact, and the
state persists after a reload.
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


def _folder_order(chat: ChatPage) -> list[str]:
    return [el.get_attribute("data-testid") for el in chat.get_folder_items().all()]


@allure.epic("Chat")
@allure.feature("Folders")
class TestChatUnpinPinnedFolder:
    """ELITEA-2153 — unpinning a folder returns it to the unpinned section, conversations intact."""

    @pytest.mark.tms("ELITEA-2153")
    @allure.title("Folder unpinned via 'Unpin' loses the pin icon, drops to the unpinned section, keeps conversations")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2153_chat-unpin-a-pinned-folder.md",
        "onetest-ai Test Case link",
    )
    def test_unpin_pinned_folder(self, page, conversation_api):
        chat = ChatPage(page)
        target_id = None
        filler_id = None
        conv_id = None
        ts = int(time.time())
        try:
            with allure.step("Setup — create target + filler folders, one conversation in target, pin target via API"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                target_id = chat.create_folder_via_api(f"autotest_2153_{ts}")
                filler_id = chat.create_folder_via_api(f"autotest_2153b_{ts}")
                conv_id = conversation_api.create_conversation(f"autotest_2153_c_{ts}")["id"]
                chat.move_conversation_to_folder_via_api(conv_id, target_id)
                chat.pin_folder_via_api(target_id)
                page.reload()  # the sidebar only reflects API-side changes after a reload
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
            target_tid = f"chat-folder-item-{target_id}"
            filler_tid = f"chat-folder-item-{filler_id}"

            with allure.step("Step 1 — Open the pinned folder's dot-menu and click 'Unpin'"):
                expect(chat.get_folder_item(target_id)).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.get_folder_pin_button(target_id)).to_have_count(1, timeout=UI_TIMEOUT)
                before = _folder_order(chat)
                assert target_tid in before and filler_tid in before, f"Seeded folders missing: {before}"
                assert before.index(target_tid) < before.index(filler_tid), f"Pinned target must lead: {before}"
                chat.open_folder_menu(target_id, timeout=UI_TIMEOUT)
                assert "Unpin" in chat.get_folder_menu_labels()
                chat.folder_menu_unpin_item.click()
                expect(chat.get_folder_pin_button(target_id)).to_have_count(0, timeout=UI_TIMEOUT)
                expect(chat.get_toast_alert("error")).to_have_count(0)

            with allure.step("Step 2 — The pin icon is no longer displayed on the folder"):
                expect(chat.get_folder_item(target_id)).to_be_visible()
                expect(chat.get_folder_pin_button(target_id)).to_have_count(0)

            with allure.step("Step 3 — The folder reappears in the unpinned section (below the newer filler)"):
                # the list re-sorts after the PATCH: condition wait on the DOM order, no sleep
                page.wait_for_function(
                    """([t, f, sel]) => {
                        const ids = [...document.querySelectorAll(sel)]
                            .map(e => e.getAttribute('data-testid'));
                        return ids.indexOf(t) !== -1 && ids.indexOf(t) > ids.indexOf(f);
                    }""",
                    arg=[target_tid, filler_tid, chat.FOLDER_ITEMS],
                    timeout=UI_TIMEOUT,
                )

            with allure.step("Step 4 — The folder retains its conversation (and state persists after reload)"):
                if not chat.get_folder_conversation_items(target_id, conv_id).is_visible():
                    chat.toggle_folder(target_id)
                expect(chat.get_folder_conversation_items(target_id, conv_id)).to_be_visible(timeout=UI_TIMEOUT)
                page.reload()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                expect(chat.get_folder_item(target_id)).to_be_visible(timeout=UI_TIMEOUT)
                after = _folder_order(chat)
                assert after.index(target_tid) > after.index(filler_tid), f"Still above filler: {after}"
                expect(chat.get_folder_pin_button(target_id)).to_have_count(0)
                if not chat.get_folder_conversation_items(target_id, conv_id).is_visible():
                    chat.toggle_folder(target_id)
                expect(chat.get_folder_conversation_items(target_id, conv_id)).to_be_visible(timeout=UI_TIMEOUT)
                chat.open_folder_menu(target_id, timeout=UI_TIMEOUT)
                labels = chat.get_folder_menu_labels()
                assert "Pin on top" in labels and "Unpin" not in labels, f"Menu did not flip to Pin on top: {labels}"
                page.keyboard.press("Escape")
        finally:
            if conv_id is not None:
                try:
                    conversation_api.delete_conversation(conv_id)
                except Exception as exc:  # noqa: BLE001 - teardown must not mask the test result
                    logger.warning("Teardown: could not delete conversation %s: %s", conv_id, exc)
            for fid in (target_id, filler_id):
                if fid is not None:
                    try:
                        chat.delete_folder_via_api(fid)
                    except Exception as exc:  # noqa: BLE001
                        logger.warning("Teardown: could not delete folder %s: %s", fid, exc)
