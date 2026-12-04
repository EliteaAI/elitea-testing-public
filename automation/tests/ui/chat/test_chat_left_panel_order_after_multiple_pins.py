"""UI Test for ELITEA-2159 — Chat: left panel order verified after multiple pin actions.

Spec: test-specs/chat-interface/l3_chat-left-panel-order-after-multiple-pins_ELITEA-2159.md

Seeds two folders and two ungrouped conversations via API, then pins one folder AND one
conversation through the UI ("Pin on top"), and asserts the sidebar's vertical order:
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


def _panel_ys(chat: ChatPage, folder_pin, conv_pin, folder_plain, conv_plain) -> dict[str, float]:
    items = {
        "pinned_header": chat.get_conversation_group_header("pinned").first,
        "folder_pin": chat.get_folder_item(folder_pin),
        "conv_pin": chat.get_conversation_item(conv_pin),
        "folder_plain": chat.get_folder_item(folder_plain),
        "today_header": chat.get_conversation_group_header("today").first,
        "conv_plain": chat.get_conversation_item(conv_plain),
    }
    for loc in items.values():
        expect(loc).to_be_visible(timeout=UI_TIMEOUT)
    return {name: _y(loc) for name, loc in items.items()}


def _assert_panel_order(ys: dict[str, float]) -> None:
    order = list(ys)
    for upper, lower in zip(order, order[1:]):
        assert ys[upper] < ys[lower], f"{upper} must render above {lower}: {ys}"


def _assert_no_unpinned_above_pinned(ys: dict[str, float]) -> None:
    assert ys["folder_pin"] < ys["folder_plain"], f"Unpinned folder above pinned folder: {ys}"
    assert ys["conv_pin"] < ys["today_header"] < ys["conv_plain"], f"Unpinned conversation above pinned: {ys}"
    pinned_max = max(ys["folder_pin"], ys["conv_pin"])
    unpinned_min = min(ys["folder_plain"], ys["today_header"], ys["conv_plain"])
    assert pinned_max < unpinned_min, f"A pinned item sits below an unpinned one: {ys}"


def _assert_folders_before_pinned_conversations(ys: dict[str, float]) -> None:
    assert ys["folder_pin"] < ys["conv_pin"], f"Pinned conversation above pinned folder: {ys}"


@allure.epic("Chat")
@allure.feature("Pinning")
class TestChatLeftPanelOrderAfterMultiplePins:
    """ELITEA-2159 — panel order holds after pinning both a folder and a conversation."""

    @pytest.mark.tms("ELITEA-2159")
    @allure.title("Left panel order is correct after pinning a folder and a conversation")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2159_chat-left-panel-order-verified-after-multiple-pin-actions.md",
        "onetest-ai Test Case link",
    )
    def test_left_panel_order_after_multiple_pins(self, page, conversation_api):
        chat = ChatPage(page)
        folder_pin = folder_plain = conv_pin = conv_plain = None
        ts = int(time.time())
        try:
            with allure.step("Setup — seed two folders and two ungrouped conversations via API"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                folder_plain = chat.create_folder_via_api(f"autotest_2159_u_{ts}")
                folder_pin = chat.create_folder_via_api(f"autotest_2159_p_{ts}")
                conv_plain = conversation_api.create_conversation(f"autotest_2159_cu_{ts}")["id"]
                conv_pin = conversation_api.create_conversation(f"autotest_2159_cp_{ts}")["id"]
                page.reload()  # the sidebar only reflects API-side changes after a reload
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()

            with allure.step("Step 1 — Pin a folder via its menu 'Pin on top'"):
                expect(chat.get_folder_item(folder_pin)).to_be_visible(timeout=UI_TIMEOUT)
                chat.open_folder_menu(folder_pin, timeout=UI_TIMEOUT)
                assert "Pin on top" in chat.get_folder_menu_labels()
                chat.folder_menu_pin_item.click()
                expect(chat.get_folder_pin_button(folder_pin)).to_have_count(1, timeout=UI_TIMEOUT)
                expect(chat.get_folder_pin_button(folder_plain)).to_have_count(0)
                expect(chat.get_toast_alert("error")).to_have_count(0)

            with allure.step("Step 2 — Pin an ungrouped conversation via its 3-dot menu 'Pin on top'"):
                expect(chat.get_conversation_item(conv_pin)).to_be_visible(timeout=UI_TIMEOUT)
                chat.open_conversation_context_menu(conv_pin, timeout=UI_TIMEOUT)
                chat.click_conversation_menu_item("pin", timeout=UI_TIMEOUT)
                expect(chat.get_conversation_item(conv_pin)).to_have_attribute(
                    "data-pinned", "true", timeout=UI_TIMEOUT
                )
                expect(chat.get_pin_icon(conv_pin)).to_have_count(1, timeout=UI_TIMEOUT)
                expect(chat.get_conversation_item(conv_plain)).to_have_attribute(
                    "data-pinned", "false", timeout=UI_TIMEOUT
                )
                expect(chat.get_toast_alert("error")).to_have_count(0)

            with allure.step("Step 3 — Panel order: pinned folders, pinned conversations, unpinned folders, unpinned"):
                ys = _panel_ys(chat, folder_pin, conv_pin, folder_plain, conv_plain)
                _assert_panel_order(ys)

            with allure.step("Step 4 — No unpinned item appears above a pinned item of the same type"):
                _assert_no_unpinned_above_pinned(ys)

            with allure.step("Step 5 — No pinned conversation above pinned folders, also after a reload"):
                _assert_folders_before_pinned_conversations(ys)
                page.reload()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                ys = _panel_ys(chat, folder_pin, conv_pin, folder_plain, conv_plain)
                _assert_panel_order(ys)
                _assert_no_unpinned_above_pinned(ys)
                _assert_folders_before_pinned_conversations(ys)
                expect(chat.get_toast_alert("error")).to_have_count(0)
        finally:
            for cid in (conv_pin, conv_plain):
                if cid is not None:
                    try:
                        conversation_api.delete_conversation(cid)
                    except Exception as exc:  # noqa: BLE001 - teardown must not mask the test result
                        logger.warning("Teardown: could not delete conversation %s: %s", cid, exc)
            for fid in (folder_pin, folder_plain):
                if fid is not None:
                    try:
                        chat.delete_folder_via_api(fid)
                    except Exception as exc:  # noqa: BLE001
                        logger.warning("Teardown: could not delete folder %s: %s", fid, exc)
