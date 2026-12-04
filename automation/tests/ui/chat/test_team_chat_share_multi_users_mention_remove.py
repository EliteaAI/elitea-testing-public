"""UI Test for ELITEA-2168 — Team chat: multi-select users in Share Chat, users dropdown, mentions, remove access.

AFS: test-specs/chat-interface/l1_team-chat-share-multi-users-mention-remove_ELITEA-2168.md

Case-text drift (live product is the contract): the case's "@Test Bot" does not exist, so a real participant is
mentioned; the case's user_1 / user_2 removal slots use any listed person. Notification delivery to recipients is
not assertable from the owner's single session. "No LLM response" is asserted as a +1 message delta.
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

pytestmark = [pytest.mark.ui, pytest.mark.chat, pytest.mark.p1, pytest.mark.regression]

UI_TIMEOUT = 15_000
AI_TIMEOUT = 90_000
USER_1 = ("sa", "Samvel Simonyan")
USER_2 = ("ad", "Aliaksandr Valadzko")
USER_3 = ("Hrach", "Hrach Sargsyan")
USER_4 = ("Levon", "Levon Dadayan")


@allure.epic("Chat")
@allure.feature("Team chat sharing")
class TestTeamChatShareMultiUsersMentionRemove:
    """ELITEA-2168 — multi-select users, users dropdown, @mentions, remove access via Share Chat."""

    @pytest.mark.tms("ELITEA-2168")
    @allure.title("Team chat: add several users, view users dropdown, mention users / Everyone, remove access")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2168_chat-team-project-add-multiple-users-mention-user-view-list-and-remove-users.md",
        "onetest-ai Test Case link",
    )
    def test_team_chat_share_multi_users_mention_remove(self, page, _browser_cookies):
        chat = ChatPage(page)
        conv_id = None
        conversation_api = ConversationAPI(
            browser_cookies=_browser_cookies, project_id=str(settings.elitea_team_project_id)
        )
        try:
            with allure.step("Step 1 — Persisted Team conversation: Users card shows 'Only You'"):
                chat.navigate_to_chat()
                chat.dismiss_platform_banner_dialog()
                chat.switch_project(str(settings.elitea_team_project_id))
                chat.click_new_chat()
                expect(chat.new_conversation_greeting).to_be_visible(timeout=UI_TIMEOUT)
                chat.send_message("Reply with the single word OK and do not ask any questions.", use_enter=True)
                expect(page).to_have_url(re.compile(r"/chat/\d+"), timeout=UI_TIMEOUT)
                conv_id = chat.get_current_conversation_id()
                chat.wait_for_generation_complete(timeout=AI_TIMEOUT)
                seed_count = chat.messages_container.count()
                chat.open_share_modal_from_users_card()
                expect(chat.users_access_card).to_contain_text("Only You", timeout=UI_TIMEOUT)

            with allure.step("Step 2 — Select four users, click the fourth again: '3 selected'"):
                chat.share_modal_select_users([USER_1, USER_2, USER_3, USER_4])
                chat.share_modal_toggle_user(*USER_4)
                expect(chat.share_selected_count).to_have_text("3 selected", timeout=UI_TIMEOUT)

            with allure.step("Step 3 — Add, Save: three users listed, 'Access updated', card '4 users'"):
                chat.share_add_button.click()
                expect(chat.share_access_row).to_have_count(4, timeout=UI_TIMEOUT)
                expect(chat.share_modal).to_contain_text("People with access – 4", timeout=UI_TIMEOUT)
                for _, name in (USER_1, USER_2, USER_3):
                    expect(chat.share_access_row.filter(has_text=name)).to_have_count(1, timeout=UI_TIMEOUT)
                expect(chat.share_access_row.filter(has_text=USER_4[1])).to_have_count(0)
                chat.share_save_button.click()
                expect(chat.toast_alert.filter(has_text="Access updated")).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.users_access_card).to_contain_text("4 users", timeout=UI_TIMEOUT)
                chat.share_close_button.click()
                chat.share_modal.wait_for(state="hidden", timeout=UI_TIMEOUT)

            with allure.step("Step 4 — Users dropdown: Everyone, own '(You)'/Owner row (not a user row), three people"):
                chat.collapse_participants_panel_via_toggle()
                chat.open_users_mention_dropdown()
                expect(chat.users_mention_everyone).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.users_mention_me).to_contain_text("(You)", timeout=UI_TIMEOUT)
                expect(chat.users_mention_owner_badge).to_have_text("Owner", timeout=UI_TIMEOUT)
                expect(chat.users_mention_user).to_have_count(3, timeout=UI_TIMEOUT)
                expect(chat.users_mention_user.filter(has_text="(You)")).to_have_count(0)
                # Order: Everyone, then own '(You)'/Owner row, then people (vertical position in the dropdown)
                y_everyone = chat.users_mention_everyone.bounding_box()["y"]
                y_me = chat.users_mention_me.bounding_box()["y"]
                y_people = [chat.users_mention_user.nth(i).bounding_box()["y"] for i in range(3)]
                assert y_everyone < y_me < min(y_people), (
                    f"Dropdown order must be Everyone < (You)/Owner < people; got y={y_everyone}, {y_me}, {y_people}"
                )
                for _, name in (USER_1, USER_2, USER_3):
                    expect(chat.users_mention_user.filter(has_text=name)).to_have_count(1)

            with allure.step("Step 5 — '@' popper lists participants; mention a user and send: +1 message, no reply"):
                page.keyboard.press("Escape")
                chat.users_mention_dropdown.wait_for(state="hidden", timeout=UI_TIMEOUT)
                chat.open_user_mention_popper()
                chat.message_input.press_sequentially("Samvel", delay=40)
                chat.select_user_mention(USER_1[1])
                expect(chat.message_input).to_contain_text("@Samvel Simonyan", timeout=UI_TIMEOUT)
                chat.type_and_send_in_composer("hi")
                expect(chat.messages_container).to_have_count(seed_count + 1, timeout=UI_TIMEOUT)
                assert chat.get_user_message_texts()[-1].strip() == "@Samvel Simonyan hi"

            with allure.step("Step 6 — Hover a person row in the dropdown: no button / delete control"):
                chat.open_users_mention_dropdown()
                row = chat.users_mention_user.first
                row.hover()
                expect(chat.users_mention_name.within(row)).to_have_count(1)
                expect(chat.users_mention_row_button.within(row)).to_have_count(0)
                page.keyboard.press("Escape")

            with allure.step("Step 7 — Remove a user via x and Save: count -1, absent from the dropdown"):
                chat.expand_participants_panel_via_toggle()
                chat.open_share_modal_from_users_card()
                chat.share_modal_remove_user(USER_3[1])
                expect(chat.share_access_row).to_have_count(3, timeout=UI_TIMEOUT)
                expect(chat.share_modal).to_contain_text("People with access – 3", timeout=UI_TIMEOUT)
                chat.share_save_button.click()
                expect(chat.toast_alert.filter(has_text="Access updated")).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.users_access_card).to_contain_text("3 users", timeout=UI_TIMEOUT)
                chat.share_close_button.click()
                chat.share_modal.wait_for(state="hidden", timeout=UI_TIMEOUT)
                chat.collapse_participants_panel_via_toggle()
                chat.open_users_mention_dropdown()
                expect(chat.users_mention_user).to_have_count(2, timeout=UI_TIMEOUT)
                expect(chat.users_mention_user.filter(has_text=USER_3[1])).to_have_count(0)
                page.keyboard.press("Escape")

            with allure.step("Step 8 — Remove another user, Cancel, Leave: access kept"):
                chat.expand_participants_panel_via_toggle()
                chat.open_share_modal_from_users_card()
                chat.share_modal_remove_user(USER_1[1])
                expect(chat.share_access_row).to_have_count(2, timeout=UI_TIMEOUT)
                chat.share_cancel_button.click()
                expect(chat.unsaved_changes_dialog.filter(has_text="unsaved changes")).to_be_visible(timeout=UI_TIMEOUT)
                chat.unsaved_changes_leave_button.click()
                chat.unsaved_changes_leave_button.wait_for(state="hidden", timeout=UI_TIMEOUT)
                chat.share_modal.wait_for(state="hidden", timeout=UI_TIMEOUT)
                expect(chat.users_access_card).to_contain_text("3 users", timeout=UI_TIMEOUT)

            with allure.step("Step 9 — Click Everyone in the users dropdown: '@Everyone ' in the composer"):
                chat.collapse_participants_panel_via_toggle()
                chat.open_users_mention_dropdown()
                chat.users_mention_everyone.click()
                chat.users_mention_dropdown.wait_for(state="hidden", timeout=UI_TIMEOUT)
                expect(chat.message_input).to_contain_text("@Everyone", timeout=UI_TIMEOUT)
                assert chat.get_composer_text().strip() == "@Everyone"

            with allure.step("Step 10 — Send '@Everyone hi': +1 message, no assistant reply"):
                chat.type_and_send_in_composer("hi")
                expect(chat.messages_container).to_have_count(seed_count + 2, timeout=UI_TIMEOUT)
                assert chat.get_user_message_texts()[-1].strip() == "@Everyone hi"
        finally:
            with allure.step("Cleanup — delete the created conversation"):
                try:
                    conv_id = conv_id or chat.get_current_conversation_id()
                    if conv_id:
                        conversation_api.delete_conversation(conv_id)
                except Exception as exc:
                    logger.warning("Conversation cleanup failed: %s", exc)
