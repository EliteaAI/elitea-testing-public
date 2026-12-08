"""UI Test for ELITEA-4893 — Skill page: Settings layout, Instructions preview/code with Copy, and the
Test column with Full screen.

AFS: test-specs/skills/lcritical_skill-page-settings-layout-instructions-code-copy-and-test-column_ELITEA-4893.md

Case-text drift (live product is the contract): the precondition skill is created per test (ZIP import,
Files - 1); the banner uses an em dash (asserted by prefix); after Discard only the saved text is asserted.
"""

import logging
import re
import uuid
import zipfile
from pathlib import Path

import allure
import pytest
from pages.skill_detail_page import SkillDetailPage
from pages.skills_list_page import SkillsListPage
from playwright.sync_api import expect

logger = logging.getLogger("elitea.tests.skills")

pytestmark = [pytest.mark.ui, pytest.mark.skills, pytest.mark.regression]

UI_ELEMENT_TIMEOUT = 10_000
NAVIGATION_TIMEOUT = 15_000
IMPORT_TIMEOUT = 15_000
AI_TIMEOUT = 90_000

MARKER = "LAYOUT-MARKER"
COPY_TOAST = "The instructions have been copied to the clipboard."


def _build_skill_zip(directory: Path, skill_name: str) -> Path:
    path = directory / f"{skill_name}.zip"
    skill_md = (
        f"---\nname: {skill_name}\ndescription: Layout skill (ELITEA-4893).\n---\n"
        "# Layout skill\nSee references/guide.md for details.\nReply with LAYOUT-OK.\n"
    )
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr(f"{skill_name}/SKILL.md", skill_md)
        zf.writestr(f"{skill_name}/references/guide.md", "# Guide\nLayout guide.\n")
    return path


class TestSkillPageLayout:
    """ELITEA-4893 — split layout, code mode with Copy, Test column, Fullscreen, Discard (critical)."""

    @pytest.mark.tms("ELITEA-4893")
    @allure.title("Skill page: Settings layout, Instructions preview/code with Copy, Test column with Full screen")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "skills/ELITEA-4893_skill-page-settings-layout-instructions-code-mode-and-test-column.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p0
    def test_skill_page_layout(self, page, skill_api, tmp_path):
        skill_name = f"regression-skill-layout-{uuid.uuid4().hex[:6]}"
        skill_id = None
        package_zip = _build_skill_zip(tmp_path, skill_name)
        list_page = SkillsListPage(page)
        detail = SkillDetailPage(page)

        try:
            with allure.step("Precondition — import a skill ZIP with one bundled file (Files - 1)"):
                list_page.navigate()
                list_page.import_skill(str(package_zip), timeout=IMPORT_TIMEOUT)
                list_page.confirm_import(timeout=NAVIGATION_TIMEOUT)
                skill_id = int(detail.get_skill_id())
                detail.dismiss_banner_if_present()

            with allure.step(
                "Step 1 — Settings active, Files - N and Edit with AI, sections, Instructions right in preview"
            ):
                expect(detail.skill_view_settings_tab).to_have_attribute(
                    "aria-pressed", "true", timeout=NAVIGATION_TIMEOUT
                )
                expect(detail.skill_view_files_tab).to_have_text(re.compile(r"Files\s*[–-]\s*1"))
                expect(detail.edit_with_ai_button).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(detail.general_section).to_have_attribute("aria-expanded", "true", timeout=UI_ELEMENT_TIMEOUT)
                expect(detail.run_settings_header).to_have_attribute("aria-expanded", "false")
                expect(detail.information_header).to_have_attribute("aria-expanded", "false")
                expect(detail.instructions_pane).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                assert detail.is_left_of(detail.name_input, detail.instructions_pane), (
                    "Instructions pane must be to the right of the Settings fields"
                )
                expect(detail.instructions_preview_saved).to_be_visible()
                expect(detail.instructions_preview_mode_button).to_have_attribute("aria-pressed", "true")

            with allure.step("Step 2 — Header has Test, Preview and Edit toggles; no Copy, no full-screen button"):
                expect(detail.instructions_header).to_be_visible()
                expect(detail.test_skill_button).to_be_visible()
                expect(detail.instructions_preview_mode_button).to_be_visible()
                expect(detail.instructions_edit_mode_button).to_be_visible()
                expect(detail.instructions_copy_button).to_have_count(0)
                expect(detail.fullscreen_button).to_have_count(0)

            with allure.step(
                "Step 3 — Code mode: line numbers, frontmatter, Copy left of Test; marker enables Save/Discard"
            ):
                detail.instructions_edit_mode_button.click()
                expect(detail.instructions_edit_mode_button).to_have_attribute("aria-pressed", "true")
                expect(detail.instructions_line_numbers.within(detail.instructions_editor)).to_have_count(1)
                expect(detail.instructions_editor_content).to_contain_text("name:", timeout=UI_ELEMENT_TIMEOUT)
                assert detail.read_instructions_editor_text().lstrip().startswith("---"), "Frontmatter missing"
                expect(detail.instructions_copy_button).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                assert detail.is_left_of(detail.instructions_copy_button, detail.test_skill_button), (
                    "Copy must be left of Test"
                )
                expect(detail.save_button).to_be_disabled()
                detail.append_instructions(f"\n{MARKER}")
                expect(detail.save_button).to_be_enabled(timeout=UI_ELEMENT_TIMEOUT)
                expect(detail.discard_button).to_be_enabled(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 4 — Copy: toast and clipboard hold the whole source with the marker"):
                detail.instructions_copy_button.click()
                expect(detail.toast_message.last).to_have_text(COPY_TOAST, timeout=UI_ELEMENT_TIMEOUT)
                clipboard = page.evaluate("navigator.clipboard.readText()")
                assert f"name: {skill_name}" in clipboard, f"Clipboard lacks frontmatter: {clipboard!r}"
                assert "Reply with LAYOUT-OK." in clipboard, f"Clipboard lacks body: {clipboard!r}"
                assert clipboard.rstrip().endswith(MARKER), f"Clipboard must end with the marker: {clipboard[-80:]!r}"

            with allure.step("Step 5 — Marker in both modes; Copy hidden in preview"):
                detail.instructions_preview_mode_button.click()
                expect(detail.instructions_preview_saved).to_contain_text(MARKER, timeout=UI_ELEMENT_TIMEOUT)
                expect(detail.instructions_copy_button).to_have_count(0)
                detail.instructions_edit_mode_button.click()
                expect(detail.instructions_editor_content).to_contain_text(MARKER, timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 6 — Test opens the column with the unsaved banner; no run started"):
                detail.test_skill_button.click()
                expect(detail.test_panel_close_button).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(detail.test_panel_banner).to_contain_text("Testing unsaved changes")
                expect(detail.test_panel_message_items).to_have_count(0)

            with allure.step("Step 7 — Send hello: reply contains LAYOUT-OK"):
                detail.type_test_message("hello")
                expect(detail.test_panel_message_list).to_contain_text("LAYOUT-OK", timeout=AI_TIMEOUT)
                expect(detail.test_panel_message_items).to_have_count(2, timeout=AI_TIMEOUT)

            with allure.step("Step 8 — Fullscreen hides Settings and Instructions; exit restores them, marker kept"):
                detail.fullscreen_button.click()
                expect(detail.exit_fullscreen_button).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                for hidden in (detail.skill_view_settings_tab, detail.name_input, detail.instructions_pane,
                               detail.instructions_editor):
                    expect(hidden).to_be_hidden(timeout=UI_ELEMENT_TIMEOUT)
                expect(detail.test_panel_close_button).to_be_visible()
                detail.exit_fullscreen_button.click()
                for shown in (detail.skill_view_settings_tab, detail.name_input, detail.instructions_pane,
                              detail.instructions_editor):
                    expect(shown).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(detail.instructions_editor_content).to_contain_text(MARKER)

            with allure.step("Step 9 — Close and reopen Test keeps the chat; Discard restores the saved text"):
                detail.test_panel_close_button.click()
                expect(detail.test_panel_close_button).to_be_hidden(timeout=UI_ELEMENT_TIMEOUT)
                detail.test_skill_button.click()
                expect(detail.test_panel_close_button).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(detail.test_panel_message_items).to_have_count(2, timeout=UI_ELEMENT_TIMEOUT)
                expect(detail.test_panel_message_list).to_contain_text("LAYOUT-OK")
                detail.discard_button.click()
                expect(detail.unsaved_modal).to_contain_text(
                    "Are you sure you want to discard changes?", timeout=UI_ELEMENT_TIMEOUT
                )
                detail.discard_confirm_button.within(detail.unsaved_modal).click()
                expect(detail.unsaved_modal).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
                expect(detail.instructions_editor_content).not_to_contain_text(MARKER, timeout=UI_ELEMENT_TIMEOUT)
                expect(detail.save_button).to_be_disabled(timeout=UI_ELEMENT_TIMEOUT)
        finally:
            with allure.step("Cleanup — delete the imported skill"):
                if skill_id:
                    try:
                        skill_api.delete_skill(skill_id)
                    except Exception as exc:
                        logger.warning("Cleanup failed for skill %s: %s", skill_id, exc)
