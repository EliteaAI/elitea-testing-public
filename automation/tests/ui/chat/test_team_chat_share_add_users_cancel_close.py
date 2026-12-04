"""UI Test for ELITEA-2167 — Team project: add users via Share Chat; Cancel / x discard unsaved additions.

AFS: test-specs/chat-interface/l1_team-chat-share-add-users-cancel-close_ELITEA-2167.md

Case-text drift (live product is the contract): on a blank, unsent chat there is no Users card / Share icon
and the plus menu still lists "Invite Users"; both flip once the conversation is persisted. The spec therefore
sends a seed message first and runs the case's steps 2..7 afterwards. After Save the modal stays open (nothing pending) and is closed with x; on reopen the saved users are listed
(AFS Finding 2 did not reproduce), so the reopened count is not asserted.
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
SA_USER = ("sa", "Samvel Simonyan")
AD_USER = ("ad", "Aliaksandr Valadzko")
THIRD_USER = ("sa", "Hrach Sargsyan")
FOURTH_USER = ("Levon", "Levon Dadayan")


@allure.epic("Chat")
@allure.feature("Team chat sharing")
class TestTeamChatShareAddUsersCancelClose:
    """ELITEA-2167 — add users via the Users card Share icon; Save persists, Cancel / x + Leave discard."""

    @pytest.mark.tms("ELITEA-2167")
    @allure.title("Team project: users added via Share Chat are saved; Cancel and x discard pending additions")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2167_chat-team-project-create-new-conversation-and-add-users-via-invite-users.md",
        "onetest-ai Test Case link",
    )
    def test_team_chat_share_add_users_cancel_close(self, page, _browser_cookies):
        chat = ChatPage(page)
        conv_id = None
        conversation_api = ConversationAPI(
            browser_cookies=_browser_cookies, project_id=str(settings.elitea_team_project_id)
        )
        try:
            with allure.step("Step 1 — New chat in the Team project: greeting and PARTICIPANTS panel; send seed message"):
                chat.navigate_to_chat()
                chat.dismiss_platform_banner_dialog()
                chat.switch_project(str(settings.elitea_team_project_id))
                chat.click_new_chat()
                expect(chat.new_conversation_greeting).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.participants_panel_toggle_button).to_be_visible(timeout=UI_TIMEOUT)
                chat.send_message("Reply with the single word OK and do not ask any questions.", use_enter=True)
                expect(page).to_have_url(re.compile(r"/chat/\d+"), timeout=UI_TIMEOUT)
                conv_id = chat.get_current_conversation_id()
                chat.wait_for_generation_complete(timeout=AI_TIMEOUT)

            with allure.step("Step 2 — Plus menu has no 'Invite Users' item"):
                chat.plus_menu_button.click()
                expect(chat.invite_users_menuitem).to_have_count(0, timeout=UI_TIMEOUT)
                page.keyboard.press("Escape")

            with allure.step("Step 3 — Users card Share icon opens Share Chat on the Team tab, 'People with access – 1'"):
                chat.open_share_modal_from_users_card()
                expect(chat.users_access_card).to_contain_text("Only You", timeout=UI_TIMEOUT)
                expect(chat.share_tab_team).to_have_attribute("aria-selected", "true", timeout=UI_TIMEOUT)
                expect(chat.share_modal).to_contain_text("People with access – 1", timeout=UI_TIMEOUT)
                expect(chat.share_access_row).to_have_count(1, timeout=UI_TIMEOUT)

            with allure.step("Step 4 — Add two users via 'sa' and 'ad': listed after the owner, count 3"):
                chat.share_modal_add_user(*SA_USER)
                expect(chat.share_modal).to_contain_text("People with access – 2", timeout=UI_TIMEOUT)
                chat.share_modal_add_user(*AD_USER)
                expect(chat.share_modal).to_contain_text("People with access – 3", timeout=UI_TIMEOUT)
                expect(chat.share_access_row).to_have_count(3, timeout=UI_TIMEOUT)
                expect(chat.share_access_row.filter(has_text=SA_USER[1])).to_have_count(1)
                expect(chat.share_access_row.filter(has_text=AD_USER[1])).to_have_count(1)

            with allure.step("Step 5 — Save: 'Access updated' toast, Users card shows '3 users'"):
                chat.share_save_button.click()
                expect(chat.toast_alert.filter(has_text="Access updated")).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.users_access_card).to_contain_text("3 users", timeout=UI_TIMEOUT)
                # Live contract: the modal stays open after Save (nothing pending) — x closes it without the warning.
                chat.share_close_button.click()
                chat.share_modal.wait_for(state="hidden", timeout=UI_TIMEOUT)
                expect(chat.unsaved_changes_dialog.filter(has_text="unsaved changes")).to_have_count(0)

            with allure.step("Step 6 — Add a third user, Cancel, Leave: modal closes, card still '3 users'"):
                chat.open_share_modal_from_users_card()
                chat.share_modal_add_user(*THIRD_USER)
                expect(chat.share_access_row.filter(has_text=THIRD_USER[1])).to_have_count(1, timeout=UI_TIMEOUT)
                chat.share_cancel_button.click()
                expect(chat.unsaved_changes_dialog.filter(has_text="unsaved changes")).to_be_visible(timeout=UI_TIMEOUT)
                chat.unsaved_changes_leave_button.click()
                chat.unsaved_changes_leave_button.wait_for(state="hidden", timeout=UI_TIMEOUT)
                chat.share_modal.wait_for(state="hidden", timeout=UI_TIMEOUT)
                expect(chat.users_access_card).to_contain_text("3 users", timeout=UI_TIMEOUT)

            with allure.step("Step 7 — Add a fourth user, click x, Leave: modal closes, card still '3 users'"):
                chat.open_share_modal_from_users_card()
                chat.share_modal_add_user(*FOURTH_USER)
                expect(chat.share_access_row.filter(has_text=FOURTH_USER[1])).to_have_count(1, timeout=UI_TIMEOUT)
                chat.share_close_button.click()
                expect(chat.unsaved_changes_dialog.filter(has_text="unsaved changes")).to_be_visible(timeout=UI_TIMEOUT)
                chat.unsaved_changes_leave_button.click()
                chat.unsaved_changes_leave_button.wait_for(state="hidden", timeout=UI_TIMEOUT)
                chat.share_modal.wait_for(state="hidden", timeout=UI_TIMEOUT)
                expect(chat.users_access_card).to_contain_text("3 users", timeout=UI_TIMEOUT)

            with allure.step("Step 8 — Send 'hi all': message sent and the LLM responds"):
                chat.message_input.click()
                chat.message_input.press_sequentially("hi all", delay=40)
                chat.message_input.press("Enter")
                expect(chat.messages_container).to_have_count(4, timeout=AI_TIMEOUT)
                expect(chat.messages_container.filter(has_text="hi all")).to_have_count(1, timeout=UI_TIMEOUT)
                chat.wait_for_generation_complete(timeout=AI_TIMEOUT)

            page.reload()
            chat.expand_sidebar_list()
            with allure.step("Step 9 — Conversation is listed under Today with the multi-person icon"):
                chat.collapse_participants_panel_via_toggle()
                expect(chat.users_access_collapsed_badge).to_have_text("3", timeout=UI_TIMEOUT)
                assert chat.is_conversation_in_group(conv_id, "today", timeout=UI_TIMEOUT)
                chat.wait_for_conversation_multi_user_icon(conv_id, True)
        finally:
            with allure.step("Cleanup — delete the created conversation"):
                try:
                    conv_id = conv_id or chat.get_current_conversation_id()
                    if conv_id:
                        conversation_api.delete_conversation(conv_id)
                except Exception as exc:
                    logger.warning("Conversation cleanup failed: %s", exc)
