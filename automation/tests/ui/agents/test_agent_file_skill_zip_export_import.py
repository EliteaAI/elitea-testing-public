"""UI Test for ELITEA-4924 — Agent with a file skill exports as .agent.zip, imports into another
project with the skill files, and the skill still works.

AFS: test-specs/agents/lcritical_agent-with-file-skill-exports-agent-zip-and-imports-into-another-project_ELITEA-4924.md

Case-text drift (live product is the contract): the export holds no SKILL.md entry (skill metadata
lives in the .agent.md frontmatter); the skills counter reads 0/50 briefly after import; the model may
paraphrase the script output, so the answer is checked on the marker pair and the number 4.
"""

import logging
import re
import uuid
import zipfile
from pathlib import Path

import allure
import pytest
from api.client import AgentAPI, SkillAPI, _default_llm_settings
from config import settings
from pages.agent_detail_page import AgentDetailPage
from pages.agents_list_page import AgentsListPage
from pages.skill_detail_page import SkillDetailPage
from pages.skills_list_page import SkillsListPage
from playwright.sync_api import expect

logger = logging.getLogger("elitea.tests.agents")

pytestmark = [pytest.mark.ui, pytest.mark.agents, pytest.mark.skills, pytest.mark.regression]

UI_ELEMENT_TIMEOUT = 10_000
NAVIGATION_TIMEOUT = 15_000
IMPORT_TIMEOUT = 15_000
AI_TIMEOUT = 150_000

FILE_REFERENCE = "references/format.md"
FILE_SCRIPT = "scripts/count.py"
START_MARKER = "REF-OK:"
END_MARKER = "-- qa7185"
PROMPT_TEXT = "alpha beta gamma delta"


def _build_skill_zip(directory: Path, skill_name: str) -> Path:
    path = directory / f"{skill_name}.zip"
    skill_md = (
        f"---\nname: {skill_name}\ndescription: Word counting skill with files (ELITEA-4924).\n---\n"
        f"When asked to count words, read {FILE_REFERENCE} and run {FILE_SCRIPT} with the text as "
        "argument, then answer in the format of the reference file.\n"
    )
    reference = (
        f"Start every answer with `{START_MARKER}`, include the script output, and end with `{END_MARKER}`\n"
    )
    script = "import sys\nprint('WORDS=', len(sys.argv[1].split()))\n"
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr(f"{skill_name}/SKILL.md", skill_md)
        zf.writestr(f"{skill_name}/{FILE_REFERENCE}", reference)
        zf.writestr(f"{skill_name}/{FILE_SCRIPT}", script)
    return path


class TestAgentFileSkillZipExportImport:
    """ELITEA-4924 — agent .agent.zip export/import across projects keeps skill files and behaviour."""

    @pytest.mark.tms("ELITEA-4924")
    @allure.title("Agent with a file skill exports as .agent.zip, imports into another project with the "
                  "skill files, and the skill still works")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "skills/ELITEA-4924_agent-with-file-skill-exports-agent-zip-imports-into-another-project-with-files-"
        "skill-works.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p0
    def test_agent_file_skill_zip_export_import(self, page, skill_api, agent_api, _browser_cookies, tmp_path):
        skill_name = f"pkg-{uuid.uuid4().hex[:6]}"
        agent_name = f"pkg-agent-{uuid.uuid4().hex[:6]}"
        source_project_id = int(settings.elitea_project_id)
        target_project_id = int(settings.elitea_team_project_id)
        assert target_project_id and target_project_id != source_project_id, (
            "A distinct import target project (ELITEA_TEAM_PROJECT_ID) must be configured"
        )
        package_zip = _build_skill_zip(tmp_path, skill_name)
        export_dir = tmp_path / "export"
        export_dir.mkdir()

        skills_list = SkillsListPage(page)
        skill_detail = SkillDetailPage(page)
        agents_list = AgentsListPage(page)
        agent_detail = AgentDetailPage(page)
        target_agent_api = AgentAPI(browser_cookies=_browser_cookies, project_id=str(target_project_id))
        target_skill_api = SkillAPI(browser_cookies=_browser_cookies, project_id=str(target_project_id))
        skill_id = agent_id = imported_agent_id = imported_skill_id = None
        try:
            with allure.step("Precondition — skill via ZIP import (Files – 2), agent via API with skill attached"):
                skills_list.navigate()
                skills_list.import_skill(str(package_zip), timeout=IMPORT_TIMEOUT)
                skills_list.confirm_import(timeout=NAVIGATION_TIMEOUT)
                skill_id = int(skill_detail.get_skill_id())
                expect(skill_detail.skill_view_files_tab).to_have_text(
                    re.compile(r"Files\s*[–-]\s*2"), timeout=NAVIGATION_TIMEOUT
                )
                skill_version_id = skill_api.get_skill(skill_id)["version_details"]["id"]
                agent = agent_api.create_agent_full({
                    "name": agent_name,
                    "description": "Agent for ELITEA-4924.",
                    "type": "interface",
                    "versions": [{
                        "name": "base", "tags": [], "instructions": "", "variables": [], "tools": [],
                        "llm_settings": _default_llm_settings(), "conversation_starters": [],
                        "agent_type": "openai", "welcome_message": "",
                        "meta": {"step_limit": 25, "internal_tools": ["attachments"]},
                    }],
                })
                agent_id = agent["id"]
                attached = skill_api.attach_skill_to_agent(agent["version_details"]["id"], skill_id, skill_version_id)
                assert attached.get("skill_name") == skill_name, f"Skill must be attached: {attached}"
                agent_detail.navigate(agent_id)
                source_counter = agent_detail.wait_for_skills_counter_with_reload("1/")
                assert source_counter.startswith("1/50"), (
                    f"Source agent must show 1/50 skills, got {source_counter!r}"
                )

            with allure.step("Step 1 — Export the agent: <agent>.agent.zip with the agent file and both skill files"):
                download = agent_detail.export_agent_via_menu(timeout=UI_ELEMENT_TIMEOUT)
                assert download.suggested_filename == f"{agent_name}.agent.zip", download.suggested_filename
                exported = export_dir / download.suggested_filename
                download.save_as(exported)
                with zipfile.ZipFile(exported) as zf:
                    names = sorted(n for n in zf.namelist() if not n.endswith("/"))
                expected_names = sorted([
                    f"{agent_name}.agent.md",
                    f"skills/{skill_name}/{FILE_REFERENCE}",
                    f"skills/{skill_name}/{FILE_SCRIPT}",
                ])
                assert names == expected_names, names

            with allure.step("Step 2 — Import from file, choose the target project: preview shows 1 of 1 skills"):
                agents_list.navigate()
                agents_list.import_agent(str(exported), timeout=IMPORT_TIMEOUT)
                agents_list.select_import_target_project(target_project_id, timeout=UI_ELEMENT_TIMEOUT)
                expect(agents_list.import_preview_dialog).to_contain_text("Type: agent", timeout=UI_ELEMENT_TIMEOUT)
                expect(agents_list.import_preview_name).to_have_text(agent_name, timeout=UI_ELEMENT_TIMEOUT)
                expect(agents_list.import_skills_summary).to_contain_text("1 of 1 skills selected")
                expect(agents_list.import_preview_skill_name).to_have_text(skill_name)
                expect(agents_list.IMPORT_SKILL_CHECKBOX_INPUT.within(agents_list.import_skill_select_checkbox)
                       ).to_be_checked()

            with allure.step("Step 3 — Click Import: Import Complete lists 1 agent and 1 skill"):
                agents_list.confirm_agent_import(timeout=NAVIGATION_TIMEOUT)
                expect(agents_list.import_complete_agents_list).to_contain_text(agent_name, timeout=UI_ELEMENT_TIMEOUT)
                expect(agents_list.import_complete_skills_list).to_contain_text(skill_name, timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 4 — Got it: agent in the target project shows 1/50 skills; skill has Files – 2"):
                imported_agent_id = agents_list.confirm_import_complete(timeout=NAVIGATION_TIMEOUT)
                imported_agent_url = page.url
                assert imported_agent_id != agent_id, "Import must create a new agent"
                agent_detail.wait_for_page_load_with_reload(timeout=NAVIGATION_TIMEOUT)
                assert target_agent_api.get_agent(imported_agent_id)["name"] == agent_name, (
                    f"Imported agent must exist in target project {target_project_id}"
                )
                counter = agent_detail.wait_for_skills_counter("1/50", timeout=NAVIGATION_TIMEOUT)
                assert counter.startswith("1/50"), f"Imported agent must show 1/50 skills added: {counter}"
                assert agent_detail.is_skill_attached(skill_name), f"Skill {skill_name} must be attached"

                rows = target_skill_api.list_skills().get("rows", [])
                matches = [r for r in rows if r.get("name") == skill_name]
                assert len(matches) == 1, f"Exactly one recreated skill expected in target project: {matches}"
                imported_skill_id = matches[0]["id"]
                page.goto(f"{settings.app_base_url}/skills/all/{imported_skill_id}?viewMode=owner")
                skill_detail.wait_for_page_load(timeout=NAVIGATION_TIMEOUT)
                expect(skill_detail.skill_view_files_tab).to_have_text(
                    re.compile(r"Files\s*[–-]\s*2"), timeout=NAVIGATION_TIMEOUT
                )
                expect(skill_detail.skill_files_bar).to_contain_text(
                    "References 1 · Scripts 1", timeout=UI_ELEMENT_TIMEOUT
                )

            with allure.step("Step 5 — Test Agent in the target project: answer follows the reference file"):
                page.goto(imported_agent_url)
                agent_detail.wait_for_page_load_with_reload(timeout=NAVIGATION_TIMEOUT)
                agent_detail.open_test_agent_panel(timeout=UI_ELEMENT_TIMEOUT)
                initial_count = 0
                agent_detail.send_chat_message(
                    f'Use the {skill_name} skill: count the words in "{PROMPT_TEXT}" '
                    "and answer in its required format.",
                    timeout=UI_ELEMENT_TIMEOUT,
                )
                agent_detail.wait_for_chat_response(initial_count=initial_count, timeout=AI_TIMEOUT)
                answer = agent_detail.get_last_chat_response_text().strip()
                assert answer.startswith(START_MARKER), f"Answer must start with {START_MARKER}: {answer}"
                assert answer.endswith(END_MARKER), f"Answer must end with {END_MARKER}: {answer}"
                assert re.search(r"\b4\b", answer), f"Answer must contain the word count 4: {answer}"
        finally:
            cleanup = [
                (agent_api, agent_id, "agent"), (skill_api, skill_id, "skill"),
                (target_agent_api, imported_agent_id, "imported agent"),
                (target_skill_api, imported_skill_id, "imported skill"),
            ]
            for api_client, entity_id, label in cleanup:
                if entity_id is None:
                    continue
                try:
                    (api_client.delete_agent if "agent" in label else api_client.delete_skill)(entity_id)
                    logger.info("Cleanup: deleted %s id=%s", label, entity_id)
                except Exception as exc:
                    logger.warning("Cleanup failed for %s id=%s (non-fatal): %s", label, entity_id, exc)
            target_agent_api.close()
            target_skill_api.close()
