"""UI Test for ELITEA-2150 — Chat: unpin a pinned conversation.

Spec: test-specs/chat-interface/l3_chat-unpin-pinned-conversation_ELITEA-2150.md

Seeds a conversation (plus an unpinned sibling) via API, pins it through the UI, then unpins it
through the same 3-dot menu item (label toggles "Pin on top" -> "Unpin") and asserts it leaves the
pinned section, loses its pin icon, returns to the "Today" group and stays that way after a reload.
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


def _assert_unpinned_in_today(chat: ChatPage, conv_id: str):
    item = chat.get_conversation_item(conv_id)
    expect(item).to_have_attribute("data-pinned", "false", timeout=UI_TIMEOUT)
    expect(chat.get_pin_icon(conv_id)).to_have_count(0, timeout=UI_TIMEOUT)
    expect(chat.get_conversation_group_header("pinned")).to_have_count(0, timeout=UI_TIMEOUT)
    assert chat.is_conversation_in_group(conv_id, "today", timeout=UI_TIMEOUT), (
        f"Conversation {conv_id} must render under the 'Today' group after unpin"
    )


@allure.epic("Chat")
@allure.feature("Pinning")
class TestChatUnpinPinnedConversation:
    """ELITEA-2150 — unpin returns a pinned conversation to its date group."""

    @pytest.mark.tms("ELITEA-2150")
    @allure.title("Unpinning a pinned conversation removes the pin and returns it to the Today group")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2150_chat-unpin-a-pinned-conversation.md",
        "onetest-ai Test Case link",
    )
    def test_unpin_pinned_conversation(self, page, conversation_api):
        chat = ChatPage(page)
        conv_id = None
        sibling_id = None
        ts = int(time.time())
        try:
            with allure.step("Setup — seed a conversation + unpinned sibling via API and pin the target via UI"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                sibling_id = conversation_api.create_conversation(f"autotest_2150_sib_{ts}")["id"]
                conv_id = conversation_api.create_conversation(f"autotest_2150_{ts}")["id"]
                page.reload()  # the sidebar only reflects API-side changes after a reload
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                expect(chat.get_conversation_item(conv_id)).to_be_visible(timeout=UI_TIMEOUT)
                chat.open_conversation_context_menu(conv_id, timeout=UI_TIMEOUT)
                chat.click_conversation_menu_item("pin", timeout=UI_TIMEOUT)
                expect(chat.get_conversation_item(conv_id)).to_have_attribute(
                    "data-pinned", "true", timeout=UI_TIMEOUT
                )
                expect(chat.get_pin_icon(conv_id)).to_have_count(1, timeout=UI_TIMEOUT)
                expect(chat.get_conversation_group_header("pinned").first).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 1 — Open the 3-dot menu of the pinned conversation and click 'Unpin'"):
                chat.open_conversation_context_menu(conv_id, timeout=UI_TIMEOUT)
                pin_item = chat.get_conversation_menu_item("pin")
                expect(pin_item).to_contain_text("Unpin", timeout=UI_TIMEOUT)
                chat.click_conversation_menu_item("pin", timeout=UI_TIMEOUT)
                expect(chat.get_conversation_item(conv_id)).to_have_attribute(
                    "data-pinned", "false", timeout=UI_TIMEOUT
                )
                expect(chat.get_conversation_group_header("pinned")).to_have_count(0, timeout=UI_TIMEOUT)
                expect(chat.get_toast_alert("error")).to_have_count(0)

            with allure.step("Step 2 — The pin icon is no longer displayed"):
                expect(chat.get_pin_icon(conv_id)).to_have_count(0, timeout=UI_TIMEOUT)

            with allure.step("Step 3 — The conversation reappears in its date group (Today), also after reload"):
                assert chat.is_conversation_in_group(conv_id, "today", timeout=UI_TIMEOUT), (
                    f"Conversation {conv_id} must render under the 'Today' group after unpin"
                )
                page.reload()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                expect(chat.get_conversation_item(conv_id)).to_be_visible(timeout=UI_TIMEOUT)
                _assert_unpinned_in_today(chat, conv_id)
                chat.open_conversation_context_menu(conv_id, timeout=UI_TIMEOUT)
                expect(chat.get_conversation_menu_item("pin")).to_contain_text("Pin on top", timeout=UI_TIMEOUT)
                page.keyboard.press("Escape")
                expect(chat.get_toast_alert("error")).to_have_count(0)
        finally:
            for cid in (conv_id, sibling_id):
                if cid is not None:
                    try:
                        conversation_api.delete_conversation(cid)
                    except Exception as exc:  # noqa: BLE001 - teardown must not mask the test result
                        logger.warning("Teardown: could not delete conversation %s: %s", cid, exc)
