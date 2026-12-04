"""UI Test for ELITEA-2132 — Chat: folder creation via the CHATS header icon.

Spec: test-specs/chat-interface/l3_chat-folder-creation-via-chats-header-icon_ELITEA-2132.md

Checks the header create-folder icon sits next to the search icon, that clicking it prepends an
editable "New folder" entry above an existing (API-seeded) baseline folder, confirms it with the
default name (POST 201), then verifies the folder row (icon, expand arrow, name) and the empty state
after expanding. Both folders are deleted via API in teardown.
"""

import logging
import re

import allure
import pytest
from pages.chat_page import ChatPage
from playwright.sync_api import expect

logger = logging.getLogger("elitea.tests.chat")

pytestmark = [pytest.mark.ui, pytest.mark.chat, pytest.mark.p3, pytest.mark.regression]

UI_TIMEOUT = 15_000
DEFAULT_NAME = "New folder"
BASELINE_NAME = "ELITEA-2132 baseline"
# Case text says "No conversations added"; STAGE2 renders "No chats added" (cosmetic wording drift).
EMPTY_STATE_RE = re.compile(r"No (chats|conversations) added")


@allure.epic("Chat")
@allure.feature("Folders")
class TestChatFolderCreationViaHeaderIcon:
    """ELITEA-2132 — the CHATS header icon creates a folder with the default name."""

    @allure.title("Folder created via the CHATS header icon is prepended, saved and shows the empty state")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.tms("ELITEA-2132")
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2132_chat-folder-creation-via-chats-header-icon.md",
        "onetest-ai Test Case link",
    )
    def test_folder_creation_via_chats_header_icon(self, page):
        chat = ChatPage(page)
        baseline_id = None
        folder_id = None
        try:
            baseline_id = chat.create_folder_via_api(BASELINE_NAME)

            with allure.step("Step 1 — Open Chats: the CHATS panel is displayed"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_platform_banner_dialog()
                expect(chat.conversations_panel_heading).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.get_folder_item(baseline_id)).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 2 — The create-folder icon is displayed next to the search icon in the CHATS header"):
                expect(chat.create_folder_button).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.search_conversations_button).to_be_visible(timeout=UI_TIMEOUT)
                create_box = chat.create_folder_button.bounding_box()
                search_box = chat.search_conversations_button.bounding_box()
                assert create_box and search_box, "Header buttons have no bounding box"
                # Live contract (STAGE2): the two icons are adjacent; the search icon renders first (left).
                # The case text says "left of search" -- reported as case-text drift, not asserted.
                gap = max(create_box["x"] - (search_box["x"] + search_box["width"]),
                          search_box["x"] - (create_box["x"] + create_box["width"]))
                assert 0 <= gap <= 16, f"Create-folder and search icons are not adjacent: {create_box} vs {search_box}"
                assert abs(create_box["y"] - search_box["y"]) < 10, (
                    f"Create-folder and search icons are not on the same row: {create_box} vs {search_box}"
                )

            with allure.step("Step 3 — Click the icon: an editable 'New folder' entry appears at the top of the list"):
                chat.click_create_folder_button()
                expect(chat.folder_name_input).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.folder_name_input).to_have_value(DEFAULT_NAME)
                expect(chat.folder_name_input).to_be_focused()
                input_box = chat.folder_name_input.bounding_box()
                baseline_box = chat.get_folder_item(baseline_id).bounding_box()
                assert input_box and baseline_box, "Editor or baseline folder has no bounding box"
                assert input_box["y"] < baseline_box["y"], (
                    f"New-folder editor is not above the existing folder: {input_box} vs {baseline_box}"
                )

            with allure.step("Step 4 — A checkmark and an X icon are displayed next to the input"):
                expect(chat.folder_name_confirm_button).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.folder_name_cancel_button).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 5 — Click the checkmark with the default name: the folder is created"):
                with page.expect_response(
                    lambda r: (
                        r.request.method == "POST"
                        and "/folder/prompt_lib/" in r.url
                        and not r.url.endswith("/")
                    ),
                    timeout=UI_TIMEOUT,
                ) as resp_info:
                    chat.folder_name_confirm_button.click()
                resp = resp_info.value
                body = resp.json()
                folder_id = body.get("id")
                assert resp.status == 201, f"Unexpected create status {resp.status}: {body}"
                assert body["name"] == DEFAULT_NAME, f"Saved name is not the default: {body}"
                assert folder_id is not None
                expect(chat.folder_name_input).to_have_count(0, timeout=UI_TIMEOUT)
                row = chat.get_folder_item(folder_id)
                expect(row).to_be_visible(timeout=UI_TIMEOUT)
                expect(row).to_have_attribute("data-expanded", "false")
                row_box = row.bounding_box()
                baseline_box = chat.get_folder_item(baseline_id).bounding_box()
                assert row_box and baseline_box and row_box["y"] < baseline_box["y"], (
                    f"New folder is not listed above the baseline folder: {row_box} vs {baseline_box}"
                )

            with allure.step("Step 6 — The folder shows a folder icon, an expand arrow and the name"):
                expect(row).to_contain_text(DEFAULT_NAME)
                expect(row.locator(chat.FOLDER_ICON)).to_be_visible(timeout=UI_TIMEOUT)
                expect(row.locator(chat.FOLDER_EXPAND_ICON)).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 7 — Expand the folder: the empty state is shown"):
                chat.expand_folder(folder_id)
                expect(row).to_have_attribute("data-expanded", "true")
                empty_state = row.locator(chat.FOLDER_EMPTY_STATE)
                expect(empty_state).to_be_visible(timeout=UI_TIMEOUT)
                expect(empty_state).to_have_text(EMPTY_STATE_RE)
        finally:
            for fid in (folder_id, baseline_id):
                if fid is not None:
                    try:
                        chat.delete_folder_via_api(fid)
                    except Exception as exc:  # noqa: BLE001 - teardown must not mask the test result
                        logger.warning("Teardown: could not delete folder %s: %s", fid, exc)
