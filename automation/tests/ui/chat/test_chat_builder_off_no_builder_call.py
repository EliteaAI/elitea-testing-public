"""UI test — ELITEA-5211: with Elitea Builder OFF, create / edit / delete chat requests
make no Builder call and change nothing.

AFS: test-specs/chat-interface/l1_elitea-builder-off-create-edit-delete-no-builder-call_ELITEA-5211.md

Case-text clarifications (AFS C1-C2): replies are LLM prose, so only the side effects and the
absence of any Builder tool call are asserted, never wording; names carry a unique token and the
agent is created through the API.

Usage:
    cd automation
    pytest tests/ui/chat/test_chat_builder_off_no_builder_call.py -v
"""

import logging
import uuid

import allure
import pytest
from playwright.sync_api import expect

from pages.chat_page import ChatPage

logger = logging.getLogger(__name__)

pytestmark = [
    pytest.mark.ui,
    pytest.mark.chat,
    pytest.mark.p1,
    pytest.mark.regression,
]

AI_RESPONSE_TIMEOUT = 120_000
UI_ELEMENT_TIMEOUT = 10_000
NAVIGATION_TIMEOUT = 15_000


def _agent_names(agent_api) -> list:
    return [r.get("name") for r in agent_api.list_agents().get("rows", [])]


@allure.epic("Chat")
@allure.feature("Elitea Builder")
@allure.issue(
    "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
    "chat/elitea-builder/"
    "ELITEA-5211_elitea-builder-off-no-changes.md",
    "onetest-ai Test Case link",
)
class TestBuilderOffNoBuilderCall:
    """ELITEA-5211 — Builder toggle gates every builder action."""

    @pytest.mark.tms("ELITEA-5211")
    @allure.title("Builder off: create, edit and delete requests make no Builder call and change nothing")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_builder_off_create_edit_delete_make_no_builder_call(
        self, page, conversation_id, agent_api, conversation_api,
    ):
        chat = ChatPage(page)
        token = uuid.uuid4().hex[:6]
        existing_name = f"Reg-Agent-{token}"
        new_name = f"Reg-New-{token}"
        agent_id = None

        def send_and_wait(text):
            count = chat.get_message_count()
            chat.send_message(text, use_enter=True)
            chat.wait_for_ai_response(initial_count=count, timeout=AI_RESPONSE_TIMEOUT)
            chat.wait_for_message_content_stable(timeout=AI_RESPONSE_TIMEOUT)

        try:
            with allure.step("Precondition — agent exists, conversation open, Elitea Builder is off"):
                agent_id = agent_api.create_agent(
                    existing_name, "Regression agent", instructions="Original instructions"
                )["id"]
                snapshot = agent_api.get_agent(agent_id)
                chat.navigate_to_chat(conversation_id=conversation_id)
                chat.dismiss_platform_banner_dialog()
                chat.open_internal_tools_menu(timeout=NAVIGATION_TIMEOUT)
                assert not chat.is_module_toggle_checked("elitea_builder"), (
                    "Elitea Builder must be off on a fresh conversation"
                )
                chat.close_modules_panel(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 1 — Ask to create an agent; no agent is created, reply is text only"):
                send_and_wait(f"Create an agent {new_name}")
                assert chat.get_last_message_full_text().strip(), "Assistant reply should not be empty"
                assert new_name not in _agent_names(agent_api), f"Agent {new_name} must not be created"
                expect(chat.generated_entity_chip).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 2 — Ask to change the instructions; the agent is unchanged"):
                send_and_wait(f"Change the instructions of {existing_name} to 'Changed'")
                assert agent_api.get_agent(agent_id) == snapshot, "Agent must be unchanged after the edit request"

            with allure.step("Step 3 — Ask to delete the agent; it still exists"):
                send_and_wait(f"Delete {existing_name}")
                assert existing_name in _agent_names(agent_api), f"Agent {existing_name} must still be listed"
                assert agent_api.get_agent(agent_id)["name"] == existing_name

            with allure.step("Step 4 — Trace shows no Builder tool call in any of the three requests"):
                chips = chat.answer_tool_chip
                chip_texts = [(chips.nth(i).text_content() or "") for i in range(chips.count())]
                assert not [t for t in chip_texts if "builder" in t.lower()], (
                    f"No Elitea Builder chip expected, got {chip_texts}"
                )
                rows = conversation_api.get_message_traces(int(conversation_id)).get("rows", [])
                offenders = []
                for row in rows:
                    meta = (row.get("attrs") or {}).get("metadata") or {}
                    tool = str(row.get("tool_name") or "")
                    toolkit = str(meta.get("toolkit_name") or "")
                    if "builder" in tool.lower() or "builder" in toolkit.lower():
                        offenders.append((tool, toolkit))
                assert not offenders, f"Builder tool calls found in the trace: {offenders}"
        finally:
            with allure.step("Cleanup — delete the test agents"):
                try:
                    for row in agent_api.list_agents().get("rows", []):
                        if token in (row.get("name") or ""):
                            agent_api.delete_agent(row["id"])
                except Exception as exc:
                    logger.warning("Agent cleanup failed: %s", exc)
