"""UI Test for ELITEA-2095 — Chat: open an existing conversation from the Today section.

AFS: test-specs/chat-interface/l3_open-existing-conversation-today-section_ELITEA-2095.md

Runs in the Team project (the USERS participants section renders only there). Seeds two conversations with history
through the UI (never API-create + first UI send — defect #691) and deletes them in ``finally``.
Live drift vs case text: Context Budget is a composer ring opening a popover; PARTICIPANTS has no avatar, a USERS card.
"""

import logging
import re

import allure
import pytest
from config import settings
from pages.chat_page import ChatPage
from playwright.sync_api import expect

logger = logging.getLogger(__name__)

pytestmark = [pytest.mark.ui, pytest.mark.chat, pytest.mark.p3, pytest.mark.regression]

UI_TIMEOUT = 15_000
AI_TIMEOUT = 90_000
FIRST_PROMPTS = ["Reply with the word one.", "Now reply with the word two."]
SECOND_PROMPT = "Reply with the word three."


@allure.epic("Chat")
@allure.feature("Conversation list")
class TestOpenExistingConversationTodaySection:
    """ELITEA-2095 — open a conversation from the Today group: history, scroll, input, model, budget, participants."""

    @pytest.mark.tms("ELITEA-2095")
    @allure.title("Conversation opened from Today shows history, scroll, active input, model, Context Budget, participant")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2095_open-existing-conversation-from-today-section.md",
        "onetest-ai Test Case link",
    )
    def test_open_existing_conversation_today_section(self, page):
        chat = ChatPage(page)
        pid = str(settings.users_team_project_id)
        conv_ids = []
        try:
            with allure.step("Setup — Team project: create two conversations via the UI, the first with two exchanges"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                chat.switch_project(pid)
                for prompts in (FIRST_PROMPTS, [SECOND_PROMPT]):
                    chat.click_new_chat()
                    expect(chat.new_conversation_greeting).to_be_visible(timeout=UI_TIMEOUT)
                    chat.send_message(prompts[0])
                    page.wait_for_url(re.compile(r"/chat/\d+"), timeout=UI_TIMEOUT)
                    conv_ids.append(chat.get_current_conversation_id())
                    chat.wait_for_ai_response(initial_count=0, timeout=AI_TIMEOUT)
                    for n, prompt in enumerate(prompts[1:], start=1):
                        chat.send_message(prompt)
                        expect(chat.messages_container).to_have_count(2 * (n + 1), timeout=AI_TIMEOUT)
                        chat.wait_for_ai_response(initial_count=2 * n, timeout=AI_TIMEOUT)
                first_id, other_id = (str(c) for c in conv_ids)

            with allure.step("Step 1 — Chats page of the Team project is displayed"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                chat.switch_project(pid)
                assert chat.get_selected_project_text(), "Project selector should show the Team project"
                expect(page).to_have_url(re.compile(r"/chat"), timeout=UI_TIMEOUT)

            with allure.step("Step 2 — Today section is visible, expanded and lists the seeded conversations"):
                assert chat.is_conversation_group_visible("today", timeout=UI_TIMEOUT)
                expect(chat.get_conversation_group_toggle("today")).to_have_attribute(
                    "aria-expanded", "true", timeout=UI_TIMEOUT)
                assert chat.is_conversation_in_group(first_id, "today", timeout=UI_TIMEOUT)
                assert chat.is_conversation_in_group(other_id, "today", timeout=UI_TIMEOUT)

            with allure.step("Step 3 — Open a Today conversation from another one: full history is displayed"):
                chat.click_conversation_in_group(other_id, "today", timeout=UI_TIMEOUT)
                expect(page).to_have_url(re.compile(rf"/chat/{other_id}"), timeout=UI_TIMEOUT)
                expect(chat.messages_list).to_contain_text(SECOND_PROMPT, timeout=UI_TIMEOUT)
                chat.click_conversation_in_group(first_id, "today", timeout=UI_TIMEOUT)
                expect(page).to_have_url(re.compile(rf"/chat/{first_id}"), timeout=UI_TIMEOUT)
                expect(chat.messages_container).to_have_count(4, timeout=UI_TIMEOUT)
                expect(chat.messages_list).to_contain_text(FIRST_PROMPTS[0], timeout=UI_TIMEOUT)
                expect(chat.messages_list).to_contain_text(FIRST_PROMPTS[1], timeout=UI_TIMEOUT)
                expect(chat.messages_list).not_to_contain_text(SECOND_PROMPT)
                text = chat.messages_list.inner_text()
                assert text.index(FIRST_PROMPTS[0]) < text.index(FIRST_PROMPTS[1]), "History should be in order"

            with allure.step("Step 4 — Message history is scrollable"):
                expect(chat.chat_messages_scroll_container).to_be_visible(timeout=UI_TIMEOUT)
                assert chat.is_messages_scrollable(), "Message history should overflow its container"
                before, after = chat.scroll_messages_container(delta_y=-300)
                if before == after:  # already at the top: scroll the other way
                    before, after = chat.scroll_messages_container(delta_y=300)
                assert before != after, f"scrollTop should change on scroll ({before} -> {after})"

            with allure.step("Step 5 — The message input is active"):
                expect(chat.message_input).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.message_input).to_be_enabled()
                expect(chat.message_input).to_be_editable()

            with allure.step("Step 6 — The model name is shown in the input bar"):
                expect(chat.model_selector_name.first).to_be_visible(timeout=UI_TIMEOUT)
                assert chat.get_selected_model_name(), "Model name should be non-empty"

            with allure.step("Step 7 — Context Budget ring opens a popover with Messages and Summaries counters"):
                expect(chat.context_budget_ring).to_be_visible(timeout=UI_TIMEOUT)
                chat.context_budget_ring.click()
                expect(chat.context_budget_popover).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.context_budget_tokens_display.first).to_contain_text(
                    re.compile(r"\d[\d\s  ]*of\s+[\d\s  ]+tokens"), timeout=UI_TIMEOUT)
                expect(chat.context_budget_messages_count).to_have_text(re.compile(r"^\s*[1-9]\d*\s*$"))
                assert int(chat.get_context_budget_messages_count().strip()) >= 4
                expect(chat.context_budget_summaries_count).to_have_text("0")
                page.keyboard.press("Escape")
                expect(chat.context_budget_popover).to_have_count(0, timeout=UI_TIMEOUT)

            with allure.step("Step 8 — PARTICIPANTS panel shows the owner-only USERS card"):
                assert chat.is_participants_badge_visible(section="users", timeout=UI_TIMEOUT)
                chat.expand_participants_panel_via_toggle(timeout=UI_TIMEOUT)
                expect(chat.users_access_card).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.users_access_label).to_have_text("Only You", timeout=UI_TIMEOUT)
        finally:
            with allure.step("Cleanup — delete the seeded conversations"):
                for conv_id in conv_ids:
                    try:
                        chat.delete_conversation_via_api(conv_id, project_id=pid)
                    except Exception as exc:
                        logger.warning("Cleanup: conversation %s delete failed: %s", conv_id, exc)
