"""UI Test for ELITEA-4894 — Skill Files tab: tree, viewers, menus, Instructions beside the file,
SKILL.md links and URL state after reload.

AFS: test-specs/skills/lcritical_skill-files-tab-tree-viewer-menus-instructions-panel-and-url-state_ELITEA-4894.md

Case-text drift (live product is the contract): skills are created per test (ZIP / .md import); two
Instructions lines highlight for guide.md (plain mention and markdown link); binary size is fixture-dependent
(asserted by prefix); the preview link drops `panel`.
"""

import base64
import logging
import re
import uuid
import zipfile
from pathlib import Path
from urllib.parse import parse_qs, urlparse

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

PNG_1X1 = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
)
GUIDE = "references/guide.md"
RUN = "scripts/run.py"
LOGO = "assets/logo.png"
README = "README.txt"
INSTRUCTIONS_BODY = (
    "# Files skill\nSee references/guide.md for details.\nRun scripts/run.py when needed.\n"
    "Open [the guide](references/guide.md).\n"
)


def _build_skill_zip(directory: Path, skill_name: str) -> Path:
    path = directory / f"{skill_name}.zip"
    skill_md = f"---\nname: {skill_name}\ndescription: Files tab skill (ELITEA-4894).\n---\n{INSTRUCTIONS_BODY}"
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr(f"{skill_name}/SKILL.md", skill_md)
        zf.writestr(f"{skill_name}/{GUIDE}", "# Guide\nGuide text.\n")
        zf.writestr(f"{skill_name}/{RUN}", "print('run')\n")
        zf.writestr(f"{skill_name}/{LOGO}", PNG_1X1)
        zf.writestr(f"{skill_name}/{README}", "Readme\n")
    return path


def _build_skill_md(directory: Path, skill_name: str) -> Path:
    path = directory / f"{skill_name}.md"
    path.write_text(f"---\nname: {skill_name}\ndescription: No files skill (ELITEA-4894).\n---\n# Empty\nBody.\n")
    return path


def _query(page) -> dict:
    return parse_qs(urlparse(page.url).query)


def _import(list_page, detail, path: Path) -> int:
    list_page.navigate()
    list_page.import_skill(str(path), timeout=IMPORT_TIMEOUT)
    list_page.confirm_import(timeout=NAVIGATION_TIMEOUT)
    skill_id = int(detail.get_skill_id())
    detail.dismiss_banner_if_present()
    return skill_id


class TestSkillFilesTab:
    """ELITEA-4894 — Files tab basics (critical)."""

    @pytest.mark.tms("ELITEA-4894")
    @allure.title("Skill Files tab: tree, viewers, menus, Instructions beside the file, links, URL state")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "skills/ELITEA-4894_skill-files-tab-tree-viewer-links-and-url-state.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p0
    def test_skill_files_tab(self, page, skill_api, tmp_path):
        suffix = uuid.uuid4().hex[:6]
        name_a = f"regression-skill-files-{suffix}"
        name_b = f"regression-skill-nofiles-{suffix}"
        zip_a = _build_skill_zip(tmp_path, name_a)
        md_b = _build_skill_md(tmp_path, name_b)
        list_page = SkillsListPage(page)
        detail = SkillDetailPage(page)
        ids = []

        try:
            with allure.step("Precondition — import Skill A (4 package files) and Skill B (no files)"):
                id_b = _import(list_page, detail, md_b)
                ids.append(id_b)
                id_a = _import(list_page, detail, zip_a)
                ids.append(id_a)

            with allure.step("Step 1 — Files card shows counts and Open Files"):
                expect(detail.skill_files_bar).to_be_visible(timeout=NAVIGATION_TIMEOUT)
                expect(detail.skill_files_bar).to_have_text(
                    re.compile(r"Files:\s*Assets 1\s*·\s*References 1\s*·\s*Scripts 1\s*·\s*Other 1"),
                    timeout=NAVIGATION_TIMEOUT,
                )
                expect(detail.skill_files_bar_action).to_have_text("Open Files")

            with allure.step("Step 2 — Open Files: Files - 4 active, folders listed before README.txt"):
                detail.skill_files_bar_action.click()
                expect(detail.skill_view_files_tab).to_have_attribute(
                    "aria-pressed", "true", timeout=UI_ELEMENT_TIMEOUT
                )
                expect(detail.skill_view_files_tab).to_have_text(re.compile(r"Files\s*[–-]\s*4"))
                assert _query(page).get("view") == ["files"], f"URL lacks view=files: {page.url}"
                expect(detail.skill_file_tree).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(detail.skill_file_row(README)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                assert detail.file_tree_row_paths() == [
                    "assets/", LOGO, "references/", GUIDE, "scripts/", RUN, README,
                ], f"Tree order wrong: {detail.file_tree_row_paths()}"
                for folder in ("assets/", "references/", "scripts/"):
                    expect(detail.skill_file_row(folder)).to_have_attribute("aria-expanded", "true")

            with allure.step("Step 3 — guide.md opens read-only with line numbers; logo.png shows the binary notice"):
                detail.skill_file_row(GUIDE).click()
                expect(detail.skill_file_header).to_contain_text("guide.md", timeout=UI_ELEMENT_TIMEOUT)
                expect(detail.skill_open_instructions).to_be_visible()
                expect(detail.test_skill_button).to_be_visible()
                assert _query(page).get("file") == [GUIDE], f"URL lacks file=guide: {page.url}"
                expect(detail.instructions_line_numbers.within(detail.skill_file_editor)).to_have_count(1)
                expect(detail.FILE_CODE_CONTENT.within(detail.skill_file_editor)).to_have_attribute(
                    "aria-readonly", "true"
                )
                detail.skill_file_row(LOGO).click()
                expect(detail.skill_file_binary).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(detail.skill_file_binary).to_contain_text("logo.png")
                expect(detail.skill_file_binary).to_contain_text("Binary file")
                expect(detail.skill_file_binary).to_contain_text("The agent can pass it to a script, not read it.")
                expect(detail.skill_file_binary).to_contain_text("Download")
                expect(detail.skill_file_editor).to_have_count(0)

            with allure.step("Step 4 — file and folder menus list their items; no action run"):
                detail.open_file_menu(LOGO)
                for key, text in (("rename", "Rename"), ("replace", "Replace with upload…"),
                                  ("download", "Download"), ("copyPath", "Copy path"), ("delete", "Delete")):
                    expect(detail.file_menu_item(key)).to_have_text(text, timeout=UI_ELEMENT_TIMEOUT)
                page.keyboard.press("Escape")
                expect(detail.file_menu_item("rename")).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
                detail.open_file_menu("assets/")
                for key, text in (("renameFolder", "Rename folder"), ("uploadHere", "Upload here"),
                                  ("deleteFolder", "Delete folder")):
                    expect(detail.file_menu_item(key)).to_have_text(text, timeout=UI_ELEMENT_TIMEOUT)
                page.keyboard.press("Escape")
                expect(detail.file_menu_item("renameFolder")).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 5 — Instructions beside guide.md with Copy, X and highlighted mention lines"):
                detail.skill_file_row(GUIDE).click()
                expect(detail.skill_open_instructions).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                detail.skill_open_instructions.click()
                expect(detail.instructions_pane).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(detail.skill_file_header).to_be_visible()
                assert _query(page).get("panel") == ["instructions"], f"URL lacks panel: {page.url}"
                expect(detail.instructions_header).to_contain_text("Instructions (SKILL.md)")
                expect(detail.instructions_copy_button).to_be_visible()
                expect(detail.skill_instructions_close).to_be_visible()
                expect(detail.instructions_editor_content).to_contain_text("Files skill", timeout=UI_ELEMENT_TIMEOUT)
                detail.wait_instructions_decorated(GUIDE, timeout=UI_ELEMENT_TIMEOUT)
                mentions = detail.MENTION_LINE.within(detail.instructions_pane)
                expect(mentions.filter(has_text="See references/guide.md for details.")).to_have_count(
                    1, timeout=UI_ELEMENT_TIMEOUT
                )
                expect(mentions.filter(has_text="Open [the guide](references/guide.md).")).to_have_count(1)
                expect(mentions.filter(has_text="Run scripts/run.py")).to_have_count(0)

            with allure.step("Step 6 — Ctrl-click scripts/run.py opens run.py and moves the highlight"):
                detail.FILE_LINK.within(detail.instructions_pane).filter(has_text=RUN).click(modifiers=["Control"])
                expect(detail.skill_file_header).to_contain_text("run.py", timeout=UI_ELEMENT_TIMEOUT)
                expect(detail.skill_open_instructions).to_have_count(0)
                assert _query(page).get("file") == [RUN], f"URL lacks file=run.py: {page.url}"
                detail.wait_instructions_decorated(RUN, timeout=UI_ELEMENT_TIMEOUT)
                mentions = detail.MENTION_LINE.within(detail.instructions_pane)
                expect(mentions.filter(has_text="Run scripts/run.py when needed.")).to_have_count(
                    1, timeout=UI_ELEMENT_TIMEOUT
                )
                expect(mentions.filter(has_text="See references/guide.md")).to_have_count(0)
                expect(mentions.filter(has_text="Open [the guide]")).to_have_count(0)

            with allure.step("Step 7 — Reload restores view, file and panel from the URL"):
                page.reload()
                detail.dismiss_banner_if_present()
                expect(detail.skill_view_files_tab).to_have_attribute(
                    "aria-pressed", "true", timeout=NAVIGATION_TIMEOUT
                )
                query = _query(page)
                assert query.get("view") == ["files"], f"view lost: {page.url}"
                assert query.get("file") == [RUN], f"file lost: {page.url}"
                assert query.get("panel") == ["instructions"], f"panel lost: {page.url}"
                assert "file=scripts%2Frun.py" in page.url, f"file must stay encoded: {page.url}"
                expect(detail.skill_file_header).to_contain_text("run.py", timeout=UI_ELEMENT_TIMEOUT)
                expect(detail.instructions_pane).to_have_count(1)

            with allure.step("Step 8 — Settings preview link opens the Files tab with guide.md"):
                detail.skill_view_settings_tab.click()
                expect(detail.skill_view_settings_tab).to_have_attribute(
                    "aria-pressed", "true", timeout=UI_ELEMENT_TIMEOUT
                )
                detail.instructions_preview_mode_button.click()
                expect(detail.instructions_preview_saved).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                detail.instructions_preview_link.within(detail.instructions_preview_saved, "the guide").click()
                expect(detail.skill_view_files_tab).to_have_attribute(
                    "aria-pressed", "true", timeout=UI_ELEMENT_TIMEOUT
                )
                expect(detail.skill_file_header).to_contain_text("guide.md", timeout=UI_ELEMENT_TIMEOUT)
                query = _query(page)
                assert query.get("file") == [GUIDE] and query.get("view") == ["files"], f"URL wrong: {page.url}"

            with allure.step("Step 9 — Skill B: Files - 0 opens the empty state with Upload files"):
                page.goto(f"{page.url.split('/skills/')[0]}/skills/all/{id_b}")
                detail.dismiss_banner_if_present()
                expect(detail.skill_view_files_tab).to_have_text(
                    re.compile(r"Files\s*[–-]\s*0"), timeout=NAVIGATION_TIMEOUT
                )
                detail.skill_view_files_tab.click()
                assert _query(page).get("view") == ["files"], f"URL lacks view=files: {page.url}"
                expect(detail.skill_files_empty).to_contain_text("No files yet", timeout=UI_ELEMENT_TIMEOUT)
                expect(detail.skill_files_empty).to_contain_text(
                    "References, templates and scripts the agent reads when it needs them."
                )
                expect(detail.skill_files_upload).to_have_text("Upload files")
        finally:
            with allure.step("Cleanup — delete both imported skills"):
                for sid in ids:
                    try:
                        skill_api.delete_skill(sid)
                    except Exception as exc:
                        logger.warning("Cleanup failed for skill %s: %s", sid, exc)
