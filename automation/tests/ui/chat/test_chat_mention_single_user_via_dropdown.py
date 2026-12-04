"""UI Test for ELITEA-2173 — Team project: mention a single user by clicking the name in the USERS dropdown.

AFS: test-specs/chat-interface/l2_mention-single-user-via-users-dropdown-click_ELITEA-2173.md

Case-text drift (live product is the contract): the card reads "N users" (count includes the owner); the
"Whole Team (N)" variant does not exist for a privately shared chat; the mention in the composer is plain
text (no chip element), so "highlighted" is not assertable. Notification delivery to the mentioned user is
not observable from a single session.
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


@allure.epic("Chat")
@allure.feature("Team chat user mentions")
class TestMentionSingleUserViaDropdown:
    """ELITEA-2173 — click one name in the USERS dropdown, the @mention lands in the composer and sends."""

    @pytest.mark.tms("ELITEA-2173")
    @allure.title("Team project: a user mentioned by clicking the name in the users dropdown is sent")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2173_chat-team-project-mention-single-user-by-clicking-name-in-participants-dropdown.md",
        "onetest-ai Test Case link",
    )
    def test_mention_single_user_via_users_dropdown(self, page, _browser_cookies):
        chat = ChatPage(page)
        conv_id = None
        conversation_api = ConversationAPI(
            browser_cookies=_browser_cookies, project_id=str(settings.elitea_team_project_id)
        )
        mention = f"@{USER_1[1]}"
        try:
            with allure.step("Precondition — existing team chat with one invited user and one seed exchange"):
                chat.navigate_to_chat()
                chat.dismiss_platform_banner_dialog()
                chat.switch_project(str(settings.elitea_team_project_id))
                chat.click_new_chat()
                expect(chat.new_conversation_greeting).to_be_visible(timeout=UI_TIMEOUT)
                expect(page).to_have_url(re.compile(r"/chat/?(\?.*)?$"), timeout=UI_TIMEOUT)
                expect(chat.message_input).to_be_visible(timeout=UI_TIMEOUT)
                chat.invite_users_via_share_modal([USER_1[0]])
                chat.send_message("Reply with the single word OK and do not ask any questions.", use_enter=True)
                expect(chat.messages_container).to_have_count(2, timeout=AI_TIMEOUT)
                expect(page).to_have_url(re.compile(r"/chat/\d+"), timeout=UI_TIMEOUT)
                conv_id = chat.get_current_conversation_id()
                chat.wait_for_generation_complete(timeout=AI_TIMEOUT)
                expect(chat.users_access_collapsed_badge).to_have_text("2", timeout=UI_TIMEOUT)

            with allure.step("Step 1 — Open the users dropdown: it lists the people with access"):
                chat.open_users_mention_dropdown()
                expect(chat.users_mention_dropdown).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.users_mention_user.filter(has_text=USER_1[1])).to_have_count(1)

            with allure.step("Step 2 — Click user_1's name: @user_1 is inserted into the message input"):
                chat.click_users_mention_user(USER_1[0])
                expect(chat.users_mention_dropdown).to_be_hidden()
                expect(chat.message_input).to_have_text(f"{mention} ", timeout=UI_TIMEOUT)

            with allure.step("Step 3 — Mention is plain composer text (no chip element to assert highlight on)"):
                # Case-text drift: "highlighted" has no assertable element; the text assertion in Step 2
                # is the stable handle. Re-assert the text is still intact after focusing the composer.
                chat.message_input.click()
                expect(chat.message_input).to_have_text(f"{mention} ", timeout=UI_TIMEOUT)

            with allure.step("Step 4 — Type 'hi' and send: message posted, composer cleared, no LLM response"):
                chat.message_input.press("End")
                chat.message_input.press_sequentially("hi", delay=40)
                full = f"{mention} hi"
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
