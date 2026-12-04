"""UI Test for ELITEA-2151 — Chat: pinned items render above unpinned folders and conversations.

Spec: test-specs/chat-interface/l3_chat-pinned-order-above-unpinned_ELITEA-2151.md

Seeds a pinned + an unpinned folder and two ungrouped conversations via API, pins one
conversation through the UI ("Pin on top"), then asserts the sidebar's vertical order:
pinned header -> pinned folder -> pinned conversation -> unpinned folder -> Today header ->
unpinned conversation. The order is re-asserted after a reload (server-persisted).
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
    """Top Y of a (visible) sidebar element."""
    box = locator.bounding_box()
    assert box is not None, "element has no bounding box (not rendered)"
    return box["y"]


def _assert_four_tier_order(chat: ChatPage, folder_pinned, conv_pinned, folder_unpinned, conv_unpinned):
    pinned_header = chat.get_conversation_group_header("pinned")
    today_header = chat.get_conversation_group_header("today")
    items = {
        "pinned_header": pinned_header.first,
        "folder_pinned": chat.get_folder_item(folder_pinned),
        "conv_pinned": chat.get_conversation_item(conv_pinned),
        "folder_unpinned": chat.get_folder_item(folder_unpinned),
        "today_header": today_header.first,
        "conv_unpinned": chat.get_conversation_item(conv_unpinned),
    }
    for loc in items.values():
        expect(loc).to_be_visible(timeout=UI_TIMEOUT)
    ys = {name: _y(loc) for name, loc in items.items()}
    order = list(items)
    for upper, lower in zip(order, order[1:]):
        assert ys[upper] < ys[lower], f"{upper} must render above {lower}: {ys}"
    pinned_max = max(ys["folder_pinned"], ys["conv_pinned"])
    unpinned_min = min(ys["folder_unpinned"], ys["today_header"], ys["conv_unpinned"])
    assert pinned_max < unpinned_min, f"A pinned item sits below an unpinned one: {ys}"


@allure.epic("Chat")
@allure.feature("Pinning")
class TestChatPinnedOrderAboveUnpinned:
    """ELITEA-2151 — pinned folders > pinned conversations > unpinned folders > unpinned conversations."""

    @pytest.mark.tms("ELITEA-2151")
    @allure.title("Sidebar orders pinned folders, pinned conversations, unpinned folders, unpinned conversations")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2151_chat-pinned-conversation-appears-above-unpinned-folders-and-conversations.md",
        "onetest-ai Test Case link",
    )
    def test_pinned_order_above_unpinned(self, page, conversation_api):
        chat = ChatPage(page)
        folder_pinned = None
        folder_unpinned = None
        conv_pinned = None
        conv_unpinned = None
        ts = int(time.time())
        try:
            with allure.step("Setup — seed pinned/unpinned folders and two ungrouped conversations via API"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                folder_unpinned = chat.create_folder_via_api(f"autotest_2151_u_{ts}")
                folder_pinned = chat.create_folder_via_api(f"autotest_2151_p_{ts}")
                chat.pin_folder_via_api(folder_pinned)
                conv_unpinned = conversation_api.create_conversation(f"autotest_2151_cu_{ts}")["id"]
                conv_pinned = conversation_api.create_conversation(f"autotest_2151_cp_{ts}")["id"]
                page.reload()  # the sidebar only reflects API-side changes after a reload
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()

            with allure.step("Step 1 — Pin the conversation via its 3-dot menu 'Pin on top'"):
                expect(chat.get_conversation_item(conv_pinned)).to_be_visible(timeout=UI_TIMEOUT)
                chat.open_conversation_context_menu(conv_pinned, timeout=UI_TIMEOUT)
                chat.click_conversation_menu_item("pin", timeout=UI_TIMEOUT)
                expect(chat.get_conversation_item(conv_pinned)).to_have_attribute(
                    "data-pinned", "true", timeout=UI_TIMEOUT
                )
                expect(chat.get_pin_icon(conv_pinned)).to_have_count(1, timeout=UI_TIMEOUT)
                expect(chat.get_toast_alert("error")).to_have_count(0)

            with allure.step("Step 2 — Order is pinned folder, pinned conversation, unpinned folder, Today, unpinned conv"):
                _assert_four_tier_order(chat, folder_pinned, conv_pinned, folder_unpinned, conv_unpinned)

            with allure.step("Step 3 — No pinned item below any unpinned item, also after a reload"):
                page.reload()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                _assert_four_tier_order(chat, folder_pinned, conv_pinned, folder_unpinned, conv_unpinned)
                expect(chat.get_toast_alert("error")).to_have_count(0)
        finally:
            for cid in (conv_pinned, conv_unpinned):
                if cid is not None:
                    try:
                        conversation_api.delete_conversation(cid)
                    except Exception as exc:  # noqa: BLE001 - teardown must not mask the test result
                        logger.warning("Teardown: could not delete conversation %s: %s", cid, exc)
            for fid in (folder_pinned, folder_unpinned):
                if fid is not None:
                    try:
                        chat.delete_folder_via_api(fid)
                    except Exception as exc:  # noqa: BLE001
                        logger.warning("Teardown: could not delete folder %s: %s", fid, exc)
