"""UI Test for ELITEA-2164 — Chat: clearing the search with the X icon restores the default view.

Spec: test-specs/chat-interface/l2_chat-search-clear-x-restores-default-view_ELITEA-2164.md

Two conversations are API-seeded (a match for "un" and a non-match) so that "filter applied" and
"filter removed" are observable regardless of what else the shared account holds. Both are
deleted in ``finally``.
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
SEARCH_QUERY = "un"


class TestChatSearchClearXRestoresDefaultView:
    """ELITEA-2164: X icon closes the search and restores the full conversation list (l2, medium)."""

    @pytest.mark.tms("ELITEA-2164")
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/chat/"
        "ELITEA-2164_chat-search-cleared-by-clicking-x-icon-restores-default-view.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p2
    def test_search_cleared_by_x_icon_restores_default_view(self, page, conversation_api):
        match_name = f"AutomationUnique{uuid4().hex[:8]}"
        # Hex digits only -> cannot contain "un"
        nonmatch_name = f"Zq{uuid4().hex[:8]}"
        created_ids: list[str] = []
        try:
            match_id = str(conversation_api.create_conversation(match_name)["id"])
            created_ids.append(match_id)
            nonmatch_id = str(conversation_api.create_conversation(nonmatch_name)["id"])
            created_ids.append(nonmatch_id)
            logger.info("Seeded match=%s nonmatch=%s", match_id, nonmatch_id)

            chat = ChatPage(page)
            chat.navigate_to_chat()
            chat.wait_for_page_load()
            chat.dismiss_platform_release_banner_if_present()
            # Both seeded rows present => the list has settled; capture the folder baseline now.
            expect(chat.get_conversation_item(match_id)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
            expect(chat.get_conversation_item(nonmatch_id)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
            folder_baseline = chat.get_folder_items().count()
            logger.info("Folder rows before search: %d", folder_baseline)

            with allure.step("Step 1 — Open search, type 'un'; only the matching conversation is listed"):
                chat.open_search_conversations_button(timeout=UI_ELEMENT_TIMEOUT)
                chat.type_conversation_search_query(SEARCH_QUERY, timeout=NETWORK_RESPONSE_TIMEOUT)
                expect(chat.get_conversation_item(match_id)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.get_conversation_item(nonmatch_id)).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 2 — Click the X icon; search field closes and is removed"):
                chat.search_conversations_clear_button.click()
                expect(chat.search_conversations_input).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.search_conversations_clear_button).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 3 — Default view restored: both conversations and the folder rows are back"):
                expect(chat.get_conversation_item(match_id)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.get_conversation_item(nonmatch_id)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.get_folder_items()).to_have_count(folder_baseline, timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 4 — No filter applied: non-matching conversation stays visible"):
                expect(chat.get_conversation_item(nonmatch_id)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 5 — Magnifier icon visible again in the CHATS header"):
                expect(chat.search_conversations_button).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
        finally:
            for cid in created_ids:
                try:
                    conversation_api.delete_conversation(int(cid))
                except Exception as exc:  # noqa: BLE001
                    logger.warning("Cleanup failed for conversation %s: %s", cid, exc)
