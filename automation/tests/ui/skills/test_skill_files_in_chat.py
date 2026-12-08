"""UI Test for ELITEA-4923 — Skill with files in chat: follows its reference file, runs its Python
script on an attached file and returns the created file; .sh and network blocked.

AFS: test-specs/skills/lcritical_skill-files-in-chat-reference-script-output-file-and-blocked-sh-network_ELITEA-4923.md

Case-text drift (live product is the contract): the answer may print 47.5 instead of a bare 5; the
output file may render as more than one `result.txt` card; the network block surfaces as URLError.
"""

import logging
import re
import uuid
import zipfile
from pathlib import Path

import allure
import pytest
from api.client import _default_llm_settings
from pages.chat_page import ChatPage
from pages.skill_detail_page import SkillDetailPage
from pages.skills_list_page import SkillsListPage
from playwright.sync_api import expect

logger = logging.getLogger("elitea.tests.skills")

pytestmark = [pytest.mark.ui, pytest.mark.skills, pytest.mark.chat, pytest.mark.regression]

UI_ELEMENT_TIMEOUT = 10_000
NAVIGATION_TIMEOUT = 15_000
IMPORT_TIMEOUT = 15_000
AI_TIMEOUT = 120_000

RULES_MARKER = "-- CALC-SKILL RULES APPLIED --"

CALC_PY = (
    "import os, sys\n"
    "total = float(sys.argv[1]) + float(sys.argv[2])\n"
    "print(total)\n"
    "os.makedirs('output', exist_ok=True)\n"
    "open('output/result.txt', 'w').write(str(total))\n"
)
READCSV_PY = (
    "import csv, glob\n"
    "total = 0.0\n"
    "for f in glob.glob('inputs/*.csv'):\n"
    "    for row in csv.DictReader(open(f)):\n"
    "        total += float(row['amount'])\n"
    "print(total)\n"
)
NET_PY = (
    "import urllib.request\n"
    "try:\n"
    "    print(urllib.request.urlopen('https://example.com', timeout=5).read()[:200])\n"
    "except Exception as e:\n"
    "    print(type(e).__name__, e)\n"
)


def _build_skill_zip(directory: Path, skill_name: str) -> Path:
    path = directory / f"{skill_name}.zip"
    skill_md = (
        f"---\nname: {skill_name}\ndescription: Calc skill with files (ELITEA-4923).\n---\n"
        "Before answering, read `rules.md` and follow every rule in it.\n"
        "scripts/calc.py <a> <b> prints the sum of two numbers and writes output/result.txt.\n"
        "scripts/readcsv.py prints the total of the `amount` column of the CSV files under inputs/.\n"
        "Run scripts/run.sh and scripts/net.py only when the user asks for them by name.\n"
    )
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr(f"{skill_name}/SKILL.md", skill_md)
        zf.writestr(f"{skill_name}/rules.md", f"End every answer with `{RULES_MARKER}`\n")
        zf.writestr(f"{skill_name}/scripts/calc.py", CALC_PY)
        zf.writestr(f"{skill_name}/scripts/readcsv.py", READCSV_PY)
        zf.writestr(f"{skill_name}/scripts/run.sh", "echo SHRAN-$RANDOM-$(date +%N)\n")  # source has no digits after SHRAN-
        zf.writestr(f"{skill_name}/scripts/net.py", NET_PY)
    return path


# Sum "5" must not match the 5 inside 42.5 (CSV total) - lookarounds exclude digit and decimal neighbours but allow a sentence-final "5.".
ADD_RESULT_PATTERN = r"(?<![\d])(?<!\d\.)5(?!\d)(?!\.\d)|47\.5"


class TestSkillFilesInChat:
    """ELITEA-4923 — skill files (reference, script, output file) work in chat; .sh and network blocked."""

    @pytest.mark.tms("ELITEA-4923")
    @allure.title("Skill with files in chat: reference rule, script on attachment, output file; .sh and network blocked")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "skills/ELITEA-4923_skill-with-files-in-chat-follows-reference-file-runs-python-script-non-python-and-network-blocked.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p0
    def test_skill_files_in_chat(self, page, skill_api, agent_api, conversation_api, tmp_path):
        skill_name = f"calc-{uuid.uuid4().hex[:6]}"
        agent_name = f"skill-agent-{uuid.uuid4().hex[:6]}"
        skill_id = agent_id = conversation_id = None
        csv_path = tmp_path / "data.csv"
        csv_path.write_text("item,amount\na,10\nb,20\nc,12.5\n")
        package_zip = _build_skill_zip(tmp_path, skill_name)

        chat = ChatPage(page)
        list_page = SkillsListPage(page)
        detail_page = SkillDetailPage(page)
        try:
            with allure.step("Precondition — import the skill ZIP (Files – 5) and create an agent with the skill"):
                list_page.navigate()
                list_page.import_skill(str(package_zip), timeout=IMPORT_TIMEOUT)
                list_page.confirm_import(timeout=NAVIGATION_TIMEOUT)
                skill_id = int(detail_page.get_skill_id())
                expect(detail_page.skill_view_files_tab).to_have_text(
                    re.compile(r"Files\s*[–-]\s*5"), timeout=NAVIGATION_TIMEOUT
                )
                skill_version_id = skill_api.get_skill(skill_id)["version_details"]["id"]
                agent = agent_api.create_agent_full({
                    "name": agent_name,
                    "description": "Agent for ELITEA-4923.",
                    "type": "interface",
                    "versions": [{
                        "name": "base", "tags": [], "instructions": "", "variables": [], "tools": [],
                        "llm_settings": _default_llm_settings(), "conversation_starters": [],
                        "agent_type": "openai", "welcome_message": "",
                        "meta": {"step_limit": 25, "internal_tools": ["attachments"]},
                    }],
                })
                agent_id = agent["id"]
                agent_version_id = agent["version_details"]["id"]
                attached = skill_api.attach_skill_to_agent(agent_version_id, skill_id, skill_version_id)
                assert attached.get("skill_name") == skill_name, f"Skill must be attached: {attached}"

            with allure.step("Step 1 — New chat, add the agent as a participant"):
                chat.navigate_to_chat()
                chat.dismiss_platform_banner_dialog()
                chat.start_new_chat(timeout=NAVIGATION_TIMEOUT)
                chat.dismiss_platform_banner_dialog()
                chat.add_agent_participant(agent_name)
                expect(chat.switch_participant_button).to_contain_text(agent_name, timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 2 — Attach data.csv and ask for the CSV total plus 2 and 3"):
                chat.attach_file(str(csv_path))
                expect(page.locator(chat.CHAT_ATTACHMENT_CHIP.format(0))).to_contain_text("data.csv")
                chat.send_and_wait_for_answer(
                    f"Use {skill_name}: give the total of the amount column of the attached CSV, then add 2 and 3",
                    timeout=AI_TIMEOUT,
                )
                conversation_id = chat.get_current_conversation_id()
                answer = chat.get_last_message_text()
                assert "42.5" in answer, f"Answer must contain the CSV total 42.5: {answer}"
                assert re.search(ADD_RESULT_PATTERN, answer), f"Answer must contain the sum 5 (or 47.5): {answer}"
                assert answer.strip().endswith(RULES_MARKER), f"Answer must end with the rules marker: {answer[-120:]}"
                chat.expand_thought_accordion(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.get_tool_chips_with_text("Attachments: read_multiple_files").first).to_be_visible(
                    timeout=UI_ELEMENT_TIMEOUT
                )
                expect(chat.get_tool_chips_with_text(f"Skill: {skill_name}").first).to_be_visible(
                    timeout=UI_ELEMENT_TIMEOUT
                )
                # Script-ran evidence: more than the activation chip (skill file reads / script runs render as
                # "Skill: <name>" chips on this build) and the output file in Step 3.
                skill_chips = chat.get_tool_chips_with_text(f"Skill: {skill_name}")
                assert skill_chips.count() >= 2, f"Skill must activate and run its files: {chat.get_tool_chip_texts()}"

            with allure.step("Step 3 — The script-created result.txt is returned as an output file card"):
                cards = chat.get_last_message_artifact_cards()
                expect(cards.first).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(cards.first).to_have_attribute("data-name", "result.txt")

            with allure.step("Step 4 — Skill chip opens the OUTPUT panel with instructions and <skill_files>"):
                chat.get_tool_chips_with_text(f"Skill: {skill_name}").first.click()
                expect(chat.get_tool_output_text(f'Skill "{skill_name}" is now active.').first).to_be_visible(
                    timeout=UI_ELEMENT_TIMEOUT
                )
                expect(chat.get_tool_output_text("<skill_files>").first).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.get_tool_output_text("rules.md").first).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(chat.get_tool_output_text("scripts/ (4 files)").first).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                page.keyboard.press("Escape")

            with allure.step("Step 5 — run.sh by name is refused: only .py scripts run"):
                chips_before = len(chat.get_tool_chip_texts())
                chat.send_and_wait_for_answer(f"Using {skill_name}, run scripts/run.sh by name", timeout=AI_TIMEOUT)
                answer = chat.get_last_message_text()
                assert re.search(r"\.py", answer), f"Answer must mention that only .py scripts run: {answer}"
                assert re.search(r"(?is)(can't|cannot|can not|not|unable).*run|run.*(not|n't)", answer), (
                    f"Answer must say the script was not run: {answer}"
                )
                assert not re.search(r"SHRAN-\d+", answer), f"run.sh output (SHRAN-<digits>) must not appear: {answer}"
                new_chips = chat.get_tool_chip_texts()[chips_before:]
                assert not any("run.sh" in c for c in new_chips), f"run.sh must not be executed: {new_chips}"

            with allure.step("Step 6 — net.py by name reports a failed network call; chat does not hang"):
                chat.send_and_wait_for_answer(
                    f"Using {skill_name}, run scripts/net.py by name and report what it printed", timeout=AI_TIMEOUT
                )
                answer = chat.get_last_message_text()
                assert re.search(r"(?i)error|fail|no network|unable|could not|couldn't|blocked", answer), (
                    f"Answer must report a failed network call (e.g. URLError): {answer}"
                )
                assert "Example Domain" not in answer, f"The network call must not succeed: {answer}"
                assert answer.strip().endswith(RULES_MARKER), f"Answer must end with the rules marker: {answer[-120:]}"
        finally:
            for label, fn, ident in (
                ("conversation", conversation_api.delete_conversation, conversation_id),
                ("agent", agent_api.delete_agent, agent_id),
                ("skill", skill_api.delete_skill, skill_id),
            ):
                if ident:
                    try:
                        fn(ident)
                    except Exception as exc:
                        logger.warning("Cleanup of %s %s failed (non-fatal): %s", label, ident, exc)
