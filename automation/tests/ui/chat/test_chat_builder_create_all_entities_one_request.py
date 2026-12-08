"""UI test — ELITEA-5210: one Elitea Builder chat request creates an agent, a pipeline,
a skill and the project context; four chips, each opens its entity, reply has no entity URL.

AFS: test-specs/chat-interface/l1_elitea-builder-create-all-entities-one-request-chips-result-format_ELITEA-5210.md

Case-text clarifications (AFS C1-C3): the message supplies every detail inline (the literal case
text makes the builder ask questions); the skill name is lowercase-hyphen; the "result format"
is asserted only on its stable parts (no URL/link, every entity named) - the reply is LLM text.

Usage:
    cd automation
    pytest tests/ui/chat/test_chat_builder_create_all_entities_one_request.py -v
"""

import logging
import re
import uuid

import allure
import pytest
from playwright.sync_api import expect

from pages.agent_canvas_page import AgentCanvasPage
from pages.chat_page import ChatPage
from pages.pipeline_canvas_page import PipelineCanvasPage
from pages.project_context_chat_canvas_page import ProjectContextChatCanvasPage
from pages.project_context_page import ProjectContextPage
from pages.skill_form_page import SkillFormPage

logger = logging.getLogger(__name__)

pytestmark = [
    pytest.mark.ui,
    pytest.mark.chat,
    pytest.mark.p0,
    pytest.mark.regression,
]

AI_RESPONSE_TIMEOUT = 120_000
UI_ELEMENT_TIMEOUT = 10_000
NAVIGATION_TIMEOUT = 15_000
PROJECT_CONTEXT_LABEL = "Project Context"
CONTEXT_TEXT = "Regression context text"
URL_PATTERN = re.compile(r"https?://|\]\(")


@allure.epic("Chat")
@allure.feature("Elitea Builder")
@allure.issue(
    "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
    "chat/elitea-builder/"
    "ELITEA-5210_elitea-builder-create-all-entities.md",
    "onetest-ai Test Case link",
)
class TestBuilderCreateAllEntities:
    """ELITEA-5210 — all four entities from a single chat request."""

    @pytest.mark.tms("ELITEA-5210")
    @allure.title("One chat request creates agent, pipeline, skill and project context with chips")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_one_request_creates_all_four_entities(
        self, page, conversation_id, agent_api, pipeline_api, skill_api, project_context_api, clean_project_context,
    ):
        chat = ChatPage(page)
        token = uuid.uuid4().hex[:6]
        agent_name = f"Reg-Agent-{token}"
        pipeline_name = f"Reg-Pipeline-{token}"
        skill_name = f"reg-skill-{token}"
        names = [agent_name, pipeline_name, skill_name, PROJECT_CONTEXT_LABEL]
        message = (
            f"Create an agent {agent_name} with instructions 'Answer briefly', a pipeline {pipeline_name} "
            f"with a minimal single-node YAML, a skill {skill_name} with description 'Regression skill' "
            f"and instructions 'Reply briefly', and set the project context to the text '{CONTEXT_TEXT}'. "
            "All details are given, do not ask questions."
        )

        try:
            with allure.step("Precondition — open the conversation, enable Elitea Builder"):
                chat.navigate_to_chat(conversation_id=conversation_id)
                chat.dismiss_platform_banner_dialog()
                chat.open_internal_tools_menu(timeout=NAVIGATION_TIMEOUT)
                chat.ensure_module_toggle_checked("elitea_builder", timeout=UI_ELEMENT_TIMEOUT)
                assert chat.is_module_toggle_checked("elitea_builder"), "Elitea Builder toggle should be on"
                chat.close_modules_panel(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 1 — Send ONE message; all four entities exist in the project"):
                initial_count = chat.get_message_count()
                chat.send_message(message, use_enter=True)
                chat.wait_for_ai_response(initial_count=initial_count, timeout=AI_RESPONSE_TIMEOUT)
                chat.wait_for_message_content_stable(timeout=AI_RESPONSE_TIMEOUT)
                evidence = chat.get_tool_chip_and_message_text()
                assert "ask_user" not in evidence, (
                    f"Fully specified request must not trigger a clarifying question: {evidence[:500]!r}"
                )
                assert agent_name in [r.get("name") for r in agent_api.list_agents().get("rows", [])], (
                    f"Agent {agent_name} not created"
                )
                assert pipeline_name in [r.get("name") for r in pipeline_api.list_pipelines().get("rows", [])], (
                    f"Pipeline {pipeline_name} not created"
                )
                assert skill_name in [r.get("name") for r in skill_api.list_skills().get("rows", [])], (
                    f"Skill {skill_name} not created"
                )
                ctx = project_context_api.get_project_context().json()
                assert ctx.get("content") == CONTEXT_TEXT, f"Project context content wrong: {ctx}"
                assert ctx.get("enabled") is True, f"Project context should be enabled: {ctx}"

            with allure.step("Step 2 — Exactly one chip per entity; each Open entity opens its canvas"):
                chat.generated_entity_chip.first.wait_for(state="visible", timeout=UI_ELEMENT_TIMEOUT)
                labels = chat.get_generated_entity_chip_labels()
                # Live: chip order follows the builder's apply order, which varies run to run (AFS listed a fixed order).
                assert sorted(labels) == sorted(names), f"Expected exactly chips {names}, got {labels}"

                # Live: while a canvas is open, another chip's "Open entity" does not switch the active
                # canvas tab, so each chip is exercised from a freshly reloaded conversation (chips persist).
                def open_fresh(label):
                    page.reload()
                    chat.dismiss_platform_banner_dialog()
                    chat.generated_entity_chip.first.wait_for(state="visible", timeout=NAVIGATION_TIMEOUT)
                    chat.open_generated_entity_chip(entity_label=label, timeout=UI_ELEMENT_TIMEOUT)

                open_fresh(agent_name)
                agent_canvas = AgentCanvasPage(page)
                agent_canvas.wait_for_open(timeout=NAVIGATION_TIMEOUT)
                expect(agent_canvas.title).to_contain_text(agent_name, timeout=UI_ELEMENT_TIMEOUT)

                open_fresh(pipeline_name)
                PipelineCanvasPage(page).wait_for_open(timeout=NAVIGATION_TIMEOUT)

                open_fresh(skill_name)
                expect(SkillFormPage(page).name_input_field).to_have_value(skill_name, timeout=NAVIGATION_TIMEOUT)

                open_fresh(PROJECT_CONTEXT_LABEL)
                ProjectContextChatCanvasPage(page).wait_for_open(timeout=NAVIGATION_TIMEOUT)
                expect(ProjectContextPage(page).editor_content).to_contain_text(CONTEXT_TEXT, timeout=UI_ELEMENT_TIMEOUT)
                assert f"/chat/{conversation_id}" in page.url, f"Opening a chip must not navigate away: {page.url}"

            with allure.step("Step 3 — Final reply names every entity, carries no URL or link"):
                reply = chat.get_last_message_full_text()
                assert not URL_PATTERN.search(reply), f"Reply must contain no entity URL/markdown link: {reply!r}"
                assert chat.count_links_in_last_message() == 0, "Reply must contain no anchor element"
                for name in (agent_name, pipeline_name, skill_name):
                    assert name in reply, f"Reply should mention {name!r}, got: {reply!r}"
                assert "project context" in reply.lower(), f"Reply should mention the project context: {reply!r}"

            with allure.step("Step 4 — Delete via chip (skill), remaining entities cleaned up"):
                chat.delete_generated_entity_chip(skill_name, timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.generated_entity_chip.filter(has_text=skill_name)).to_have_count(
                    0, timeout=UI_ELEMENT_TIMEOUT
                )
        finally:
            with allure.step("Cleanup — API-delete any leftover entities"):
                for lister, deleter in (
                    (agent_api.list_agents, agent_api.delete_agent),
                    (pipeline_api.list_pipelines, pipeline_api.delete_pipeline),
                    (skill_api.list_skills, skill_api.delete_skill),
                ):
                    try:
                        for row in lister().get("rows", []):
                            if token in (row.get("name") or ""):
                                deleter(row["id"])
                    except Exception as exc:
                        logger.warning("Entity cleanup failed: %s", exc)
                try:
                    project_context_api.delete_project_context()
                except Exception as exc:
                    logger.warning("Project context cleanup failed: %s", exc)
