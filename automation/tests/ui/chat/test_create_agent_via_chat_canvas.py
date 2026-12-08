"""UI Test for ELITEA-2166 — Chat: Private Project – Create New Conversation and Add Agent via
Create New Agent Canvas.

Spec: test-specs/chat-interface/l2_create-agent-via-chat-canvas_ELITEA-2166.md

Re-implemented on the ladder against the target env (STAGE2). Case-text drift (live product is the
contract): the plus menu lists six top-level items (set enumerated, not counted); the Agents
submenu opens on click; while the new agent's own canvas is open the composer chip already reads
the agent name. The agent reply is a HARD assertion (old #708 soft-assert retired — reply arrives).
"""

import logging
import re

import allure
import pytest
from config import settings
from pages.agent_canvas_page import AgentCanvasPage
from pages.agent_form_page import AgentFormPage
from pages.chat_page import ChatPage
from playwright.sync_api import expect

logger = logging.getLogger("elitea.tests.chat")

pytestmark = [pytest.mark.ui, pytest.mark.chat, pytest.mark.agents, pytest.mark.regression]

UI_ELEMENT_TIMEOUT = 10_000
NAVIGATION_TIMEOUT = 15_000
AI_RESPONSE_TIMEOUT = 30_000

AGENT_NAME = "echo"
AGENT_DESCRIPTION = "test agent"
AGENT_INSTRUCTIONS = "echo every user input"
TEST_MESSAGE = "hi"

EXPECTED_PLUS_MENU_TESTIDS = sorted(
    f"{k}-menuitem" for k in ("internal-tools", "agents", "pipelines", "skills", "toolkits", "mcps")
)


def _is_known_noise(msg) -> bool:
    """Env noise: secrets 403 probe and the CSP image error for the stage agent icon."""
    text = msg.text
    url = (msg.location or {}).get("url", "")
    if "403" in text and "secrets/secrets/default" in (text + url):
        return True
    return "Content Security Policy" in text or "Content-Security-Policy" in text


class TestCreateAgentViaChatCanvas:
    """ELITEA-2166: create an agent via the in-chat canvas and chat with it (l2, high)."""

    @pytest.mark.tms("ELITEA-2166")
    @allure.title("Create new conversation and add an agent via the Create New Agent canvas")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "chat/ELITEA-2166_chat-private-project-create-new-conversation-and-add-agent-via-create-new-agent-canvas.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p2
    def test_create_new_conversation_and_add_agent_via_canvas(self, page, conversation_api, agent_api):
        chat = ChatPage(page)
        agent_canvas = AgentCanvasPage(page)
        agent_form = AgentFormPage(page)

        agent_id = None
        conversation_id = None
        console_errors = []

        def _on_console(msg):
            if msg.type == "error" and not _is_known_noise(msg):
                console_errors.append(msg.text)

        page.on("console", _on_console)

        try:
            with allure.step("Setup — open chat in the Private project"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_banner_if_present()
                chat.switch_project(str(settings.elitea_project_id), timeout=NAVIGATION_TIMEOUT)

            with allure.step("Step 1 — + Chat opens a blank conversation; plus menu has no Invite Users"):
                chat.click_create_conversation(timeout=NAVIGATION_TIMEOUT)
                expect(chat.message_input).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                assert chat.get_message_count() == 0, "A new conversation should have no messages"
                assert not chat.is_participants_badge_visible(timeout=1000, section="agents"), (
                    "Participants (agents) badge should not render in a blank conversation"
                )
                chat.plus_menu_button.click()
                expect(chat.agents_menuitem).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                assert chat.get_open_plus_menu_item_testids() == EXPECTED_PLUS_MENU_TESTIDS
                expect(chat.invite_users_menuitem).to_have_count(0)
                chat.close_plus_menu_popper_on_blank_chat()

            with allure.step("Step 2 — + > Agents > Create Agent opens the 'Create New Agent' canvas"):
                chat.open_create_new_agent_canvas(timeout=NAVIGATION_TIMEOUT)
                agent_canvas.wait_for_open(timeout=UI_ELEMENT_TIMEOUT)
                expect(agent_canvas.title).to_have_text("Create New Agent", timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 3 — All 5 sections visible; GENERAL has Name, Description, Tags"):
                for key in agent_canvas.SECTION_KEYS:
                    expect(agent_canvas.get_section_header(key)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(agent_form.name_input).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(agent_form.description_input).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(agent_canvas.tags_field).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 4 — Save is disabled while mandatory fields are empty"):
                expect(agent_form.save_button).to_be_disabled(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 5 — Fill Name, Description, Instructions"):
                agent_form.fill_form(
                    name=AGENT_NAME, description=AGENT_DESCRIPTION, instructions=AGENT_INSTRUCTIONS
                )
                assert agent_form.get_name() == AGENT_NAME
                assert agent_form.get_description() == AGENT_DESCRIPTION
                assert agent_form.get_instructions().strip() == AGENT_INSTRUCTIONS

            with allure.step("Step 6 — Save becomes enabled"):
                expect(agent_form.save_button).to_be_enabled(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 7 — Save: POST 201; canvas shows 'echo' / 'base'"):
                with page.expect_response(
                    lambda r: r.request.method == "POST" and "/applications/prompt_lib/" in r.url
                ) as resp_info:
                    agent_form.save_button.click()
                created = resp_info.value
                assert created.status == 201, f"Agent create POST returned {created.status}"
                agent_id = created.json().get("id")
                assert agent_id, "No agent id in creation response"
                expect(agent_canvas.title).to_have_text(AGENT_NAME, timeout=UI_ELEMENT_TIMEOUT)
                expect(agent_canvas.subtitle).to_have_text("base", timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 8 — PARTICIPANTS lists 'echo' under AGENTS"):
                popper = chat.open_participants_popover(timeout=UI_ELEMENT_TIMEOUT, section="agents")
                expect(popper).to_contain_text("AGENTS", ignore_case=True, timeout=UI_ELEMENT_TIMEOUT)
                expect(popper).to_contain_text(AGENT_NAME, timeout=UI_ELEMENT_TIMEOUT)
                chat.dismiss_participants_popover()

            with allure.step("Step 9 — Close canvas; composer shows 'echo' / 'base'"):
                agent_canvas.close(timeout=UI_ELEMENT_TIMEOUT)
                expect(agent_canvas.title).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.message_input).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.switch_participant_button).to_contain_text(AGENT_NAME, timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.chat_version_selector_trigger).to_have_text("base", timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 10 — Send 'hi'; agent replies; no new console errors"):
                baseline = len(console_errors)
                initial_count = chat.get_message_count()
                chat.send_message(TEST_MESSAGE)
                expect(chat.messages_container.filter(has_text=TEST_MESSAGE)).not_to_have_count(
                    0, timeout=UI_ELEMENT_TIMEOUT
                )
                try:
                    page.wait_for_url(re.compile(r"/chat/\d+"), timeout=UI_ELEMENT_TIMEOUT)
                except Exception:
                    logger.warning("Conversation URL never resolved to /chat/{id}: %s", page.url)
                match = re.search(r"/chat/(\d+)", page.url)
                if match:
                    conversation_id = int(match.group(1))
                expect(chat.messages_container).to_have_count(initial_count + 2, timeout=AI_RESPONSE_TIMEOUT)
                chat.wait_for_message_content_stable(stable_duration_ms=2000, timeout=AI_RESPONSE_TIMEOUT)
                expect(chat.messages_container.last).to_contain_text(TEST_MESSAGE, timeout=UI_ELEMENT_TIMEOUT)
                assert not console_errors[baseline:], f"New console errors: {console_errors[baseline:]!r}"
        finally:
            with allure.step("Cleanup — delete the created agent and conversation"):
                if agent_id:
                    try:
                        agent_api.delete_agent(agent_id)
                    except Exception as exc:
                        logger.warning("Cleanup failed for agent %s: %s", agent_id, exc)
                if conversation_id:
                    try:
                        conversation_api.delete_conversation(conversation_id)
                    except Exception as exc:
                        logger.warning("Cleanup failed for conversation %s: %s", conversation_id, exc)
