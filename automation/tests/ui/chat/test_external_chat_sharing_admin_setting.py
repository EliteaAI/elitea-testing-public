"""UI Test for ELITEA-5259 — External Chat Sharing admin setting controls Externally (owner half).

AFS: test-specs/chat-interface/l1_external-chat-sharing-admin-setting-owner-editor_ELITEA-5259.md

Scope: the owner/admin half of the case. The invited-Editor assertions (case steps 2 and 7, Editor part)
need a second Keycloak user that is an Editor of the Team chat; none is provisioned on the target env
(``TEST_USER_B_*`` unset), so they are NOT covered here (declared in the AFS Coverage Map and the Run Report).

The setting is platform-wide: the spec always restores it to enabled in ``finally`` and must run serially.
"""

import logging
import re
import time

import allure
import pytest
from api.client import ConversationAPI
from config import settings
from pages.admin_features_page import AdminFeaturesPage
from pages.chat_page import ChatPage
from pages.shared_chat_page import SharedChatPage
from playwright.sync_api import expect

logger = logging.getLogger(__name__)

pytestmark = [pytest.mark.ui, pytest.mark.chat, pytest.mark.p1, pytest.mark.regression]

UI_TIMEOUT = 15_000
AI_TIMEOUT = 90_000
MEMBER = ("sa", "Samvel Simonyan")
SEED_MESSAGE = "Reply with the single word OK."


def _open_share_modal(chat: ChatPage, conv_id: int) -> None:
    chat.open_conversation_context_menu(conv_id, timeout=UI_TIMEOUT)
    chat.get_conversation_menu_item("share").click()
    chat.share_modal.wait_for(state="visible", timeout=UI_TIMEOUT)


@allure.epic("Chat")
@allure.feature("External chat sharing")
class TestExternalChatSharingAdminSetting:
    """ELITEA-5259 — the admin 'Enable External Chat Sharing' switch hides/restores Externally (owner view)."""

    @pytest.mark.tms("ELITEA-5259")
    @allure.title("Admin setting off hides Externally in Team and Private chats, keeps Team sharing and old links")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/share-chat/ELITEA-5259_chat-external-chat-sharing-admin-setting-controls-externally-for-owner-and-invited-editor.md",
        "onetest-ai Test Case link",
    )
    def test_external_chat_sharing_admin_setting(self, page, browser, _browser_cookies):
        chat = ChatPage(page)
        admin_page = page.context.new_page()
        admin = AdminFeaturesPage(admin_page)
        team_id = str(settings.elitea_team_project_id)
        private_id = str(settings.elitea_project_id)
        team_api = ConversationAPI(browser_cookies=_browser_cookies, project_id=team_id)
        private_api = ConversationAPI(browser_cookies=_browser_cookies, project_id=private_id)
        team_conv = None
        private_conv = None
        try:
            with allure.step("Step 1 — Admin > Features > Chat Sharing: external chat sharing is enabled"):
                admin.open_chat_sharing()
                expect(admin.external_sharing_checkbox).to_be_checked(timeout=UI_TIMEOUT)

            with allure.step("Seed — Team chat C1 with a message, Private chat C2"):
                private_conv = private_api.create_conversation(f"autotest_5259_private_{int(time.time())}")["id"]
                chat.navigate_to_chat()
                chat.dismiss_platform_banner_dialog()
                chat.switch_project(team_id)
                chat.click_new_chat()
                expect(chat.new_conversation_greeting).to_be_visible(timeout=UI_TIMEOUT)
                chat.send_message(SEED_MESSAGE, use_enter=True)
                expect(page).to_have_url(re.compile(r"/chat/\d+"), timeout=AI_TIMEOUT)
                team_conv = chat.get_current_conversation_id()
                chat.wait_for_generation_complete(timeout=AI_TIMEOUT)
                assert team_conv, "Team chat C1 was not persisted"

            with allure.step("Step 2 — Owner opens Share > Externally on C1 and creates link L1"):
                _open_share_modal(chat, team_conv)
                expect(chat.share_tab_externally).to_be_visible(timeout=UI_TIMEOUT)
                chat.share_tab_externally.click()
                with page.expect_response(
                    lambda r: "shared_chat_links" in r.url and r.request.method == "POST", timeout=UI_TIMEOUT
                ) as resp_info:
                    expect(chat.share_generate_link_button).to_be_enabled(timeout=UI_TIMEOUT)
                    chat.share_generate_link_button.click()
                token = resp_info.value.json()["token"]
                expect(chat.share_tab_externally_count).to_have_text("1", timeout=UI_TIMEOUT)
                chat.share_close_button.click()
                chat.share_modal.wait_for(state="hidden", timeout=UI_TIMEOUT)

            with allure.step("Step 3 — Admin disables the setting and saves"):
                admin.set_external_sharing(False)
                expect(admin.external_sharing_checkbox).not_to_be_checked(timeout=UI_TIMEOUT)

            with allure.step("Step 4 — Owner: Share on C1 has no Externally tab; adding a Team member still saves"):
                page.goto(f"{settings.app_base_url}/chat/{team_conv}", wait_until="domcontentloaded")
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                _open_share_modal(chat, team_conv)
                expect(chat.share_search_input).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.share_tab_externally).to_have_count(0)
                expect(chat.share_tab_team).to_have_count(0)
                chat.share_modal_add_user(*MEMBER)
                chat.share_save_button.click()
                expect(chat.toast_alert.filter(has_text="Access updated")).to_be_visible(timeout=UI_TIMEOUT)
                chat.share_close_button.click()
                chat.share_modal.wait_for(state="hidden", timeout=UI_TIMEOUT)

            with allure.step("Step 5 — Owner: the Private chat C2 actions menu has no Share item"):
                chat.switch_project(private_id)
                chat.open_conversation_context_menu(private_conv, timeout=UI_TIMEOUT)
                expect(chat.get_conversation_menu_item("rename")).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.get_conversation_menu_item("share")).to_have_count(0)
                page.keyboard.press("Escape")

            with allure.step("Step 6 — L1 still opens read-only for a not-logged-in visitor"):
                anon_ctx = browser.new_context()
                try:
                    anon_page = anon_ctx.new_page()
                    shared = SharedChatPage(anon_page)
                    shared.open(token)
                    expect(shared.readonly_header).to_be_visible(timeout=UI_TIMEOUT)
                    expect(shared.MESSAGE_TEXT.within(anon_page, SEED_MESSAGE)).to_be_visible(timeout=UI_TIMEOUT)
                finally:
                    anon_ctx.close()

            with allure.step("Step 7 — Admin re-enables the setting: Externally is back on C1, Share is back on C2"):
                admin.set_external_sharing(True)
                expect(admin.external_sharing_checkbox).to_be_checked(timeout=UI_TIMEOUT)
                page.goto(f"{settings.app_base_url}/chat", wait_until="domcontentloaded")
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                chat.open_conversation_context_menu(private_conv, timeout=UI_TIMEOUT)
                expect(chat.get_conversation_menu_item("share")).to_be_visible(timeout=UI_TIMEOUT)
                page.keyboard.press("Escape")
                chat.switch_project(team_id)
                _open_share_modal(chat, team_conv)
                expect(chat.share_tab_externally).to_be_visible(timeout=UI_TIMEOUT)
        finally:
            with allure.step("Cleanup — restore the setting to enabled, delete C1 and C2"):
                try:
                    admin.open_chat_sharing()
                    admin.set_external_sharing(True)
                except Exception as exc:
                    logger.error("FAILED to restore external chat sharing setting: %s", exc)
                for api, cid in ((team_api, team_conv), (private_api, private_conv)):
                    if cid:
                        try:
                            api.delete_conversation(cid)
                        except Exception as exc:
                            logger.warning("Conversation cleanup failed: %s", exc)
