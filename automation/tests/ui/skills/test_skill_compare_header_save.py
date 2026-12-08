"""UI Test for ELITEA-4966 — Compare skill versions: header Save, blank-Instructions guard, discard warning.

AFS: test-specs/skills/lcritical_compare-versions-header-save-instructions-and-file-edits-blank-guard-discard-warning_ELITEA-4966.md

Case-text drift (live product is the contract): per-test skill with IDENTICAL base/v2 (so `Only changed` is
switched OFF to list guide.md); cleanup deletes the skill instead of removing the markers.
"""

import logging
import re
import uuid

import allure
import pytest
from pages.skill_compare_versions_page import SkillCompareVersionsPage
from pages.skill_detail_page import SkillDetailPage
from pages.skills_list_page import SkillsListPage
from playwright.sync_api import expect

from tests.ui.skills.test_skill_compare_files_step import GUIDE, _build_zip, _import

logger = logging.getLogger("elitea.tests.skills")

pytestmark = [pytest.mark.ui, pytest.mark.skills, pytest.mark.regression]

UI_ELEMENT_TIMEOUT = 10_000
NAVIGATION_TIMEOUT = 15_000
INSTR = " REG-INSTR"
FILE = " REG-FILE"


class TestSkillCompareHeaderSave:
    """ELITEA-4966 — Compare versions header Save (critical)."""

    @pytest.mark.tms("ELITEA-4966")
    @allure.title("Compare versions: header Save stores Instructions + file edits to one version; blank/discard guards")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "skills/ELITEA-4966_compare-skill-versions-header-save-stores-instructions-and-file-edit.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p0
    def test_compare_versions_header_save(self, page, skill_api, tmp_path):
        name = f"regression-compare-save-{uuid.uuid4().hex[:6]}"
        zip_path = _build_zip(tmp_path, name)
        list_page = SkillsListPage(page)
        detail = SkillDetailPage(page)
        compare = SkillCompareVersionsPage(page)
        skill_id = None

        try:
            with allure.step("Precondition — skill with identical versions base and v2 (guide.md present)"):
                skill_id = _import(list_page, detail, zip_path)
                detail.navigate(skill_id)
                detail.wait_for_page_load()
                detail.dismiss_banner_if_present()
                detail.save_as_version("v2", timeout=UI_ELEMENT_TIMEOUT)
                detail.navigate(skill_id)
                detail.wait_for_page_load()
                detail.dismiss_banner_if_present()

            with allure.step("Step 1 — Compare: each header has one Save, both disabled"):
                compare.open_compare(detail)
                expect(compare.header_save_left).to_have_text("Save")
                expect(compare.header_save_right).to_have_text("Save")
                expect(compare.header_save_left).to_be_disabled()
                expect(compare.header_save_right).to_be_disabled()
                expect(compare.instruction_editors).to_have_count(2)

            with allure.step("Step 2 — Append REG-INSTR to V2 Instructions: V2 Save enabled, BASE Save disabled"):
                compare.append_instructions("right", INSTR)
                expect(compare.instruction_editor("right")).to_contain_text(INSTR.strip())
                expect(compare.header_save_right).to_be_enabled(timeout=UI_ELEMENT_TIMEOUT)
                expect(compare.header_save_left).to_be_disabled()

            with allure.step("Step 3 — Files step: append REG-FILE to guide.md in V2; V2 Save still enabled"):
                compare.button("Next").click()
                expect(compare.files_step).to_be_visible(timeout=NAVIGATION_TIMEOUT)
                compare.only_changed_switch.uncheck()
                compare.row(GUIDE).click()
                expect(compare.FILE_FIELD.within(compare.side("text", "right"))).to_have_value(
                    re.compile("alpha beta gamma"), timeout=UI_ELEMENT_TIMEOUT
                )
                compare.append_file_text("right", FILE)
                expect(compare.FILE_FIELD.within(compare.side("text", "right"))).to_have_value(
                    re.compile("REG-FILE")
                )
                expect(compare.header_save_right).to_be_enabled()
                expect(compare.header_save_left).to_be_disabled()

            with allure.step("Step 4 — Save V2: toast, V2 Save disabled, edits kept"):
                compare.header_save_right.click()
                expect(detail.version_toast_message).to_have_text(
                    'Version "v2" has been updated.', timeout=NAVIGATION_TIMEOUT
                )
                expect(compare.header_save_right).to_be_disabled(timeout=UI_ELEMENT_TIMEOUT)
                expect(compare.FILE_FIELD.within(compare.side("text", "right"))).to_have_value(re.compile("REG-FILE"))

            with allure.step("Step 5 — Previous, clear BASE Instructions: BASE Save disabled with tooltip"):
                compare.button("Previous").click()
                expect(compare.instruction_editor("right")).to_contain_text("REG-INSTR", timeout=UI_ELEMENT_TIMEOUT)
                compare.clear_instructions("left")
                expect(compare.header_save_left).to_be_disabled()
                compare.hover_save("left")
                expect(compare.save_tooltip).to_have_text("Instructions cannot be empty.", timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 6 — Select versions: discard warning appears"):
                compare.select_versions_button.click()
                expect(compare.discard_title).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(page.get_by_text("You have unsaved changes in the compared versions")).to_be_visible()
                expect(compare.discard_keep_button).to_be_visible()

            with allure.step("Step 7 — Discard and continue, Compare again: BASE shows saved text, not blank"):
                compare.discard_confirm_button.click()
                compare.button("Compare").click()
                expect(compare.step_instructions).to_be_visible(timeout=NAVIGATION_TIMEOUT)
                expect(compare.instruction_editor("left")).to_contain_text("Body.", timeout=UI_ELEMENT_TIMEOUT)
                expect(compare.instruction_editor("left")).not_to_contain_text("REG-")
                expect(compare.instruction_editor("right")).to_contain_text("REG-INSTR")
                expect(compare.header_save_left).to_be_disabled()
                expect(compare.header_save_right).to_be_disabled()

            with allure.step("Step 8 — Close modal; v2 on the page holds REG-INSTR and REG-FILE"):
                page.keyboard.press("Escape")
                expect(compare.compare_dialog).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
                detail.navigate(skill_id)
                detail.wait_for_page_load()
                detail.pick_version_option("v2")
                expect(detail.instructions_pane).to_contain_text("REG-INSTR", timeout=NAVIGATION_TIMEOUT)
                detail.open_files_tab()
                detail.skill_file_row(GUIDE).click()
                expect(detail.skill_file_editor).to_contain_text("REG-FILE", timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 9 — base on the page holds neither marker"):
                detail.pick_version_option("base")
                expect(detail.instructions_pane).to_contain_text("Body.", timeout=NAVIGATION_TIMEOUT)
                expect(detail.instructions_pane).not_to_contain_text("REG-INSTR")
                detail.open_files_tab()
                detail.skill_file_row(GUIDE).click()
                expect(detail.skill_file_editor).to_contain_text("alpha beta gamma", timeout=UI_ELEMENT_TIMEOUT)
                expect(detail.skill_file_editor).not_to_contain_text("REG-FILE")
        finally:
            if skill_id is not None:
                try:
                    skill_api.delete_skill(skill_id)
                except Exception as exc:  # noqa: BLE001
                    logger.error("Cleanup of skill %s failed: %s", skill_id, exc)
