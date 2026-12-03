"""UI Test for ELITEA-2091 — Team project: new conversation with file attachments (picker + drop) and a
non-default LLM, auto-named after the first message.

AFS: test-specs/chat-interface/l2_team-project-new-chat-attach-files-change-llm-auto-name_ELITEA-2091.md

Case-text drift (live product is the contract): the plus menu shows no "10 left" counter on this build (so the
counter decrement is not asserted) and lists a Skills item the case omits; the 10-file limit is covered by
ELITEA-2197. The "checkmark" is the option's aria-selected state; "Naming..." is too brief to hard-assert.
"""

import logging
import re

import allure
import pytest
from config import settings
from pages.chat_page import ChatPage
from playwright.sync_api import expect

logger = logging.getLogger(__name__)

pytestmark = [pytest.mark.ui, pytest.mark.chat, pytest.mark.p2, pytest.mark.regression]

UI_TIMEOUT = 15_000
AI_TIMEOUT = 90_000
MESSAGE = "Please review the attached documents"


@allure.epic("Chat")
@allure.feature("Attachments and model selection")
class TestTeamProjectAttachFilesChangeLlm:
    """ELITEA-2091 — attach via picker and drop, switch LLM, send, conversation auto-named."""

    @pytest.mark.tms("ELITEA-2091")
    @allure.title(
        "Team project: new chat with picker + dropped attachments and a non-default LLM is sent and auto-named"
    )
    @allure.severity(allure.severity_level.NORMAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2091_create-new-conversation-from-team-project-with-file-attachments-and-changing-llm.md",
        "onetest-ai Test Case link",
    )
    def test_team_project_new_chat_attachments_llm_change_auto_named(
        self, page, conversation_api, tmp_path
    ):
        chat = ChatPage(page)
        files = []
        for name in ("doc_1.txt", "doc_2.txt"):
            path = tmp_path / name
            path.write_text(f"content of {name}")
            files.append(path)
        dropped_name = "doc_3.txt"
        all_names = ["doc_1.txt", "doc_2.txt", dropped_name]
        conv_id = None
        team_id = str(settings.elitea_team_project_id)
        try:
            with allure.step("Step 1 — Switch to the Team project and open a new blank conversation"):
                chat.navigate_to_chat()
                chat.dismiss_platform_banner_dialog()
                chat.switch_project(team_id)
                chat.click_new_chat()
                expect(chat.new_conversation_greeting).to_be_visible(timeout=UI_TIMEOUT)
                expect(chat.message_input).to_be_visible(timeout=UI_TIMEOUT)
                expect(page).to_have_url(re.compile(r"/chat/?(\?.*)?$"), timeout=UI_TIMEOUT)

            with allure.step(
                "Step 2 — Click + : dropdown lists Attach Files, Modules, Agents, Pipelines, Toolkits, MCPs, "
                "Invite Users"
            ):
                chat.plus_menu_button.click()
                for item in (
                    chat.attach_files_button, chat.internal_tools_menuitem, chat.agents_menuitem,
                    chat.pipelines_menuitem, chat.toolkits_menuitem, chat.mcps_menuitem,
                    chat.invite_users_menuitem,
                ):
                    expect(item).to_be_visible(timeout=UI_TIMEOUT)

            with allure.step("Step 3 — Click Attach Files: the file picker opens"):
                with page.expect_file_chooser(timeout=UI_TIMEOUT) as fc_info:
                    chat.attach_files_button.click()
                chooser = fc_info.value

            with allure.step("Step 4 — Select two files in the picker: both are listed as attachment chips"):
                chooser.set_files([str(f) for f in files])
                chat.wait_for_attachment_chip_count(2, timeout=UI_TIMEOUT)
                assert chat.get_visible_attachment_names() == all_names[:2]

            with allure.step(
                "Step 5 — Drag and drop a further file onto the composer: it renders like the picked ones"
            ):
                chat.drop_files_on_composer([(dropped_name, "dropped content")])
                chat.wait_for_attachment_chip_count(3, timeout=UI_TIMEOUT)
                assert chat.get_visible_attachment_names() == all_names

            with allure.step("Step 6 — Open the LLM selector: a list of options opens"):
                initial_name = chat.get_selected_model_name()
                chat.open_model_selector_listbox()
                options = chat.get_model_option_states()
                assert len(options) >= 2, f"Expected several models, got {options}"
                assert sum(1 for _, _, sel in options if sel) == 1, f"Exactly one selected expected: {options}"

            with allure.step("Step 7 — Select a different LLM: it is shown as selected (aria-selected)"):
                # "Auto" is a router (the footer shows whichever model it picked), so choose a concrete model.
                target_testid, target_name, _ = next(o for o in options if not o[2] and o[1] != "Auto")
                chat.click_model_option(target_testid)
                assert chat.get_selected_model_name() == target_name != initial_name
                chat.open_model_selector_listbox()
                states = {tid: sel for tid, _, sel in chat.get_model_option_states()}
                assert states[target_testid] is True
                assert sum(states.values()) == 1, f"Only the chosen option may be selected: {states}"
                page.keyboard.press("Escape")
                chat.wait_for_model_listbox_closed(timeout=UI_TIMEOUT)

            with allure.step("Step 8 — Type the first message in the input"):
                chat.message_input.fill(MESSAGE)
                expect(chat.message_input).to_have_value(MESSAGE)

            with allure.step("Step 9 — Click Send: message and all files appear in the thread, AI answers"):
                expect(chat.send_button).to_be_enabled(timeout=UI_TIMEOUT)
                chat.send_button.click()
                expect(chat.messages_container).to_have_count(2, timeout=UI_TIMEOUT)
                user_msg = chat.messages_container.first
                expect(user_msg).to_contain_text(MESSAGE, timeout=UI_TIMEOUT)
                expect(chat.chat_artifact_file_card).to_have_count(len(all_names), timeout=UI_TIMEOUT)
                for name in all_names:
                    expect(chat.chat_artifact_file_card.filter(has_text=name)).to_have_count(1)
                expect(page).to_have_url(re.compile(r"/chat/\d+"), timeout=UI_TIMEOUT)
                conv_id = chat.get_current_conversation_id()
                # The agent may end its turn on an ask_user card, so wait for the AI message to start
                # and carry the chosen model's name instead of a "fully complete" body.
                ai_message = chat.messages_container.last
                expect(ai_message).to_contain_text(target_name, timeout=AI_TIMEOUT)
                assert chat.get_selected_model_name() == target_name

            with allure.step("Step 10 — Conversation appears under Today and is auto-named (not Naming / New Chat)"):
                assert conv_id, "Conversation id must be present in the URL"
                chat.wait_for_naming_label_to_resolve(timeout=30_000)
                assert chat.is_conversation_group_visible("today", timeout=UI_TIMEOUT)
                row = chat.get_conversation_item(conv_id)
                expect(row).to_be_visible(timeout=UI_TIMEOUT)
                expect(row).not_to_have_text(re.compile(r"^\s*$"), timeout=30_000)
                expect(row).not_to_contain_text("Naming", timeout=30_000)
                expect(row).not_to_contain_text("New Chat", timeout=30_000)
        finally:
            with allure.step("Cleanup — delete the created conversation"):
                conv_id = conv_id or chat.get_current_conversation_id()
                if conv_id:
                    try:
                        conversation_api.delete_conversation(conv_id)
                    except Exception as exc:
                        logger.warning("Conversation cleanup failed: %s", exc)
