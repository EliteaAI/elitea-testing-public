"""UI Test for ELITEA-2163 — Chat: searching for a non-existent conversation shows the empty state.

Spec: test-specs/chat-interface/l2_chat-search-no-results-state_ELITEA-2163.md

One conversation is API-seeded so "no items displayed" proves the filter removed an existing row
rather than the account being empty. It is deleted in ``finally``. Live wording is "No chats found"
(case text says "No conversations found" — case-text drift, asserted per the live product).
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
SEARCH_QUERY = "xyznotexists"


class TestChatSearchNoResultsState:
    """ELITEA-2163: a non-matching search shows the empty state, no rows, no error (l2, medium)."""

    @pytest.mark.tms("ELITEA-2163")
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/chat/"
        "ELITEA-2163_chat-search-no-results-state.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p2
    def test_search_no_results_state(self, page, conversation_api):
        seed_name = f"AutomationSeed{uuid4().hex[:8]}"
        created_ids: list[str] = []
        console_errors: list[str] = []
        page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
        try:
            seed_id = str(conversation_api.create_conversation(seed_name)["id"])
            created_ids.append(seed_id)

            chat = ChatPage(page)
            chat.navigate_to_chat()
            chat.wait_for_page_load()
            chat.dismiss_platform_release_banner_if_present()
            expect(chat.get_conversation_item(seed_id)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
            url_before = page.url
            errors_before = len(console_errors)

            with allure.step("Step 1 — Click the magnifier icon; the search input opens"):
                chat.open_search_conversations_button(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.search_conversations_input).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 2 — Type 'xyznotexists'; the left panel shows the no-results empty state"):
                chat.type_conversation_search_query(SEARCH_QUERY, timeout=NETWORK_RESPONSE_TIMEOUT)
                chats_list = chat.sidebar_chats_list
                expect(chat.SEARCH_NO_RESULTS_TEXT.within(chats_list)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.SEARCH_NO_RESULTS_HINT.within(chats_list)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 3 — No conversation items are displayed"):
                expect(chat.get_conversation_item(seed_id)).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.get_conversation_item_rows()).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.get_folder_items()).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 4 — No error or crash: page stays stable"):
                expect(chat.search_conversations_input).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.search_conversations_clear_button).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.SEARCH_NO_RESULTS_TEXT.within(chats_list)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                assert page.url == url_before, f"URL changed during search: {url_before} -> {page.url}"
                new_errors = console_errors[errors_before:]
                assert not new_errors, f"Console errors during no-results search: {new_errors}"
        finally:
            for cid in created_ids:
                try:
                    conversation_api.delete_conversation(int(cid))
                except Exception as exc:  # noqa: BLE001
                    logger.warning("Cleanup failed for conversation %s: %s", cid, exc)
