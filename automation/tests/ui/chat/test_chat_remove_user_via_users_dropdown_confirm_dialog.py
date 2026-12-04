"""UI Test for ELITEA-2170 — Team project: remove a user via the USERS dropdown and the "Remove user?" dialog.

AFS: test-specs/chat-interface/l1_team-chat-remove-user-via-users-dropdown-confirm-dialog_ELITEA-2170.md

Case-text drift (live product is the contract): the avatar group / trash control exists only while the chat is
UNSENT (nothing is persisted, so no cleanup); the dialog says "from chat", not "from conversation"; the dropdown
is opened by hovering the avatar group to reveal its badge button.
"""

import allure
import pytest
from components.mui import Dialog
from config import settings
from pages.chat_page import ChatPage
from playwright.sync_api import expect

pytestmark = [pytest.mark.ui, pytest.mark.chat, pytest.mark.p1, pytest.mark.regression]

UI_TIMEOUT = 15_000
USER_1 = ("Hrach", "Hrach Sargsyan")
USER_2 = ("Levon", "Levon Dadayan")


@allure.epic("Chat")
@allure.feature("Team chat participants")
class TestRemoveUserViaUsersDropdown:
    """ELITEA-2170 — remove an invited user through the trash icon and confirm dialog."""

    @pytest.mark.tms("ELITEA-2170")
    @allure.title("Team project: a user is removed from an unsent chat via the USERS dropdown confirm dialog")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2170_chat-team-project-remove-user-from-conversation-via-confirm-dialog.md",
        "onetest-ai Test Case link",
    )
    def test_remove_user_via_users_dropdown_confirm_dialog(self, page):
        chat = ChatPage(page)

        with allure.step("Precondition — new unsent team chat with two invited users"):
            chat.navigate_to_chat()
            chat.dismiss_platform_banner_dialog()
            chat.switch_project(str(settings.elitea_team_project_id))
            chat.start_new_chat(timeout=UI_TIMEOUT)
            chat.invite_users_via_share_modal([USER_1[0], USER_2[0]])
            chat.expand_participants_panel_via_toggle()
            expect(chat.participants_users_avatar).to_have_count(2, timeout=UI_TIMEOUT)

        with allure.step("Step 1 — Open the USERS dropdown: both participants plus 'All users'"):
            popper = chat.open_unsent_users_participants_popper()
            expect(popper).to_contain_text(USER_1[1], timeout=UI_TIMEOUT)
            expect(popper).to_contain_text(USER_2[1])
            expect(chat.participants_all_users_button).to_be_visible()

        with allure.step("Step 2 — Hover user_1's row: trash icon 'Remove user' is visible"):
            remove_btn = chat.hover_remove_user_button(USER_1[1])
            expect(remove_btn).to_be_visible()
            expect(remove_btn).to_have_attribute("aria-label", "Remove user")

        with allure.step("Step 3 — Click the trash icon: 'Remove user?' modal appears"):
            dialog = chat.open_remove_user_dialog_by_name(USER_1[1])
            expect(dialog).to_be_visible()
            expect(dialog).to_contain_text("Remove user?")

        with allure.step("Step 4 — Modal body names the user"):
            expect(dialog).to_contain_text(f"Are you sure to remove the {USER_1[1]} user from chat?")

        with allure.step("Step 5 — Click Remove: modal closes, user_1 gone from dropdown and PARTICIPANTS"):
            Dialog.click_button(dialog, "Remove")
            expect(chat.page.locator('[role="dialog"]')).to_have_count(0, timeout=UI_TIMEOUT)
            chat.page.mouse.move(0, 0)
            expect(chat.participants_popper).not_to_contain_text(USER_1[1], timeout=UI_TIMEOUT)
            expect(chat.participants_popper).to_contain_text(USER_2[1])
            expect(chat.participants_users_avatar).to_have_count(1, timeout=UI_TIMEOUT)
