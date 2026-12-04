"""UI Test for ELITEA-2174 — Team project: mention two users by clicking their names in the USERS dropdown.

AFS: test-specs/chat-interface/l2_mention-two-users-via-users-dropdown-click_ELITEA-2174.md

Case-text drift (live product is the contract): the card reads "N users" (count includes the owner); the
"Whole Team (N)" variant does not exist for a privately shared chat. Notification delivery to the mentioned
users is not observable from a single session.
"""

import logging
import re

import allure
import pytest
from api.client import ConversationAPI
from config import settings
from pages.chat_page import ChatPage
from playwright.sync_api import expect

logger = logging.getLogger(__name__)

pytestmark = [pytest.mark.ui, pytest.mark.chat, pytest.mark.p2, pytest.mark.regression]

UI_TIMEOUT = 15_000
AI_TIMEOUT = 90_000
USER_1 = ("Hrach", "Hrach Sargsyan")
USER_2 = ("Levon", "Levon Dadayan")


@allure.epic("Chat")
@allure.feature("Team chat user mentions")
class TestMentionTwoUsersViaDropdown:
    """ELITEA-2174 — click two names in the USERS dropdown, both @mentions land in the composer and send."""

    @pytest.mark.tms("ELITEA-2174")
    @allure.title("Team project: two users mentioned by clicking their names in the users dropdown are sent")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2174_chat-team-project-mention-two-users-by-clicking-their-names.md",
        "onetest-ai Test Case link",
    )
    def test_mention_two_users_via_users_dropdown(self, page, _browser_cookies):
        chat = ChatPage(page)
        conv_id = None
        # Conversation lives in the Team project, so the cleanup client must be scoped to it.
        conversation_api = ConversationAPI(
            browser_cookies=_browser_cookies, project_id=str(settings.elitea_team_project_id)
        )
        mention_1, mention_2 = f"@{USER_1[1]}", f"@{USER_2[1]}"
        try:
            with allure.step("Precondition — existing team chat with two invited users and one seed exchange"):
                chat.navigate_to_chat()
                chat.dismiss_platform_banner_dialog()
                chat.switch_project(str(settings.elitea_team_project_id))
                chat.click_new_chat()
                expect(chat.new_conversation_greeting).to_be_visible(timeout=UI_TIMEOUT)
                expect(page).to_have_url(re.compile(r"/chat/?(\?.*)?$"), timeout=UI_TIMEOUT)
                expect(chat.message_input).to_be_visible(timeout=UI_TIMEOUT)
                chat.invite_users_via_share_modal([USER_1[0], USER_2[0]])
                chat.send_message("Reply with the single word OK and do not ask any questions.", use_enter=True)
                expect(chat.messages_container).to_have_count(2, timeout=AI_TIMEOUT)
                expect(page).to_have_url(re.compile(r"/chat/\d+"), timeout=UI_TIMEOUT)
                conv_id = chat.get_current_conversation_id()
                chat.wait_for_generation_complete(timeout=AI_TIMEOUT)
                expect(chat.users_access_collapsed_badge).to_have_text("3", timeout=UI_TIMEOUT)

            with allure.step("Step 1 — Open the users dropdown and click user_1: @user_1 is inserted"):
                chat.open_users_mention_dropdown()
                expect(chat.users_mention_user.filter(has_text=USER_1[1])).to_have_count(1)
                expect(chat.users_mention_user.filter(has_text=USER_2[1])).to_have_count(1)
                chat.click_users_mention_user(USER_1[0])
                expect(chat.users_mention_dropdown).to_be_hidden()
                expect(chat.message_input).to_have_text(f"{mention_1} ", timeout=UI_TIMEOUT)

            with allure.step("Step 2 — Reopen the dropdown and click user_2: @user_2 is appended"):
                chat.open_users_mention_dropdown()
                chat.click_users_mention_user(USER_2[0])
                expect(chat.message_input).to_have_text(f"{mention_1} {mention_2} ", timeout=UI_TIMEOUT)

            with allure.step("Step 3 — Type 'hi' and send: message posted, composer cleared, no LLM response"):
                chat.message_input.click()
                chat.message_input.press("End")
                chat.message_input.press_sequentially("hi", delay=40)
                full = f"{mention_1} {mention_2} hi"
                expect(chat.message_input).to_have_text(full, timeout=UI_TIMEOUT)
                chat.message_input.press("Enter")
                expect(chat.messages_container).to_have_count(3, timeout=UI_TIMEOUT)
                expect(chat.messages_container.last).to_contain_text(full, timeout=UI_TIMEOUT)
                expect(chat.message_input).to_have_text("", timeout=UI_TIMEOUT)
                # No assistant reply: the count must stay at 3 (a reply would add a 4th item).
                with pytest.raises(AssertionError):
                    expect(chat.messages_container).to_have_count(4, timeout=10_000)
        finally:
            with allure.step("Cleanup — delete the created conversation"):
                try:
                    conv_id = conv_id or chat.get_current_conversation_id()
                    if conv_id:
                        conversation_api.delete_conversation(conv_id)
                except Exception as exc:
                    logger.warning("Conversation cleanup failed: %s", exc)
