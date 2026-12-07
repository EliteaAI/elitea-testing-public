"""UI Test for ELITEA-2162 — Chat: search icon, partial/full filtering, open result, Modules panel toggles.

Spec: test-specs/chat-interface/l2_chat-search-open-partial-results-modules-panel_ELITEA-2162.md

The Modules toggle set differs per env (STAGE2 renders 9, DEV another set), so
toggles are enumerated at runtime rather than via ``ChatPage.MODULE_TOGGLE_ORDER``.
The conversation is API-seeded with a unique name and deleted in ``finally``.
"""

import logging
from uuid import uuid4

import allure
import pytest
from pages.chat_page import ChatPage
from playwright.sync_api import expect

logger = logging.getLogger("elitea.tests.chat")

pytestmark = [pytest.mark.ui, pytest.mark.chat, pytest.mark.regression]

UI_ELEMENT_TIMEOUT = 10_000
NETWORK_RESPONSE_TIMEOUT = 10_000
CORE_TOGGLES = {"image_generation", "data_analysis", "planner", "pyodide", "swarm", "lazy_tools_mode", "ask_user"}
TOAST_TEXT = "Modules configuration updated"


class TestChatSearchOpenResultModulesPanel:
    """ELITEA-2162: search filters, opens result, Modules panel toggles (l2, high)."""

    @pytest.mark.tms("ELITEA-2162")
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/chat/"
        "ELITEA-2162_chat-search-icon-opens-search-input-and-returns-partial-results-then-access-modules.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p1
    def test_search_partial_full_open_result_and_modules_toggles(self, page, conversation_api):
        conv_name = f"AutomationUnique{uuid4().hex[:8]}"
        conv_id = str(conversation_api.create_conversation(conv_name)["id"])
        logger.info("Created conversation %s (%s)", conv_id, conv_name)
        try:
            chat = ChatPage(page)

            with allure.step("Step 1 — Navigate to Chats; search icon visible"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_release_banner_if_present()
                expect(chat.search_conversations_button).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 2 — Click search icon; input focused, clear (X) icon visible"):
                chat.open_search_conversations_button(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.search_conversations_input).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.search_conversations_input).to_be_focused(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.search_conversations_clear_button).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 3 — Type partial query 'un'; created conversation listed"):
                chat.type_conversation_search_query("un", timeout=NETWORK_RESPONSE_TIMEOUT)
                expect(chat.get_conversation_item(conv_id)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 4 — Type full name; only the created conversation remains"):
                chat.type_conversation_search_query(conv_name, timeout=NETWORK_RESPONSE_TIMEOUT)
                expect(chat.get_conversation_item_rows()).to_have_count(1, timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.get_conversation_item(conv_id)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 5 — Click the result; conversation opens, URL updates, search input remains"):
                chat.click_conversation_item(conv_id, timeout=UI_ELEMENT_TIMEOUT)
                chat.wait_for_conversation_url(conv_id, timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.search_conversations_input).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 6 — Click + ; six menu items present; click Modules; toggles shown"):
                chat.plus_menu_button.wait_for(state="visible", timeout=UI_ELEMENT_TIMEOUT)
                chat.plus_menu_button.click()
                for item in (
                    chat.attach_files_button,
                    chat.internal_tools_menuitem,
                    chat.agents_menuitem,
                    chat.pipelines_menuitem,
                    chat.toolkits_menuitem,
                    chat.mcps_menuitem,
                ):
                    expect(item).to_have_count(1, timeout=UI_ELEMENT_TIMEOUT)
                    expect(item).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                chat.internal_tools_menuitem.click()
                expect(chat.get_module_toggle_switches().first).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                keys = chat.get_rendered_module_toggle_keys()
                logger.info("Rendered module toggles: %s", keys)
                missing = CORE_TOGGLES - set(keys)
                assert not missing, f"Core module toggles missing from the panel: {sorted(missing)}; rendered={keys}"

            with allure.step("Step 7 — Toggle Image creation on then off; state flips, success toast each time"):
                self._toggle_round_trip(chat, "image_generation")

            with allure.step("Step 8 — Toggle every other rendered module; state flips, success toast, no error"):
                for key in keys:
                    if key != "image_generation":
                        self._toggle_round_trip(chat, key)

            with allure.step("Step 9 — Close Modules panel; main conversation view restored"):
                chat.close_modules_panel(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.get_module_toggle_switches()).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.message_input).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.message_input).to_be_enabled(timeout=UI_ELEMENT_TIMEOUT)
        finally:
            try:
                conversation_api.delete_conversation(int(conv_id))
            except Exception as exc:  # noqa: BLE001
                logger.warning("Cleanup failed for conversation %s: %s", conv_id, exc)

    @staticmethod
    def _toggle_round_trip(chat: ChatPage, key: str) -> None:
        initial = chat.is_module_toggle_checked(key)
        for expected in (not initial, initial):
            # click_module_toggle waits on the (strict) toast locator: a lingering toast from the
            # previous toggle makes it resolve to 2 elements — let the old one dismiss first.
            expect(chat.toast_message).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
            chat.click_module_toggle(key, timeout=NETWORK_RESPONSE_TIMEOUT)
            assert chat.is_module_toggle_checked(key) == expected, f"{key} toggle should be {expected} after click"
            expect(chat.toast_message).to_have_text(TOAST_TEXT, timeout=UI_ELEMENT_TIMEOUT)
            expect(chat.get_toast_alert("error")).to_have_count(0)
