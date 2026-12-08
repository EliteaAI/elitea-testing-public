"""UI Test for ELITEA-4922 — Skill ZIP package: import, export, re-import, invalid ZIP,
Save As Version and fork all keep the package files.

Spec: test-specs/skills/lcritical_skill-zip-package-import-export-reimport-save-as-version-fork_ELITEA-4922.md
"""

import logging
import re
import uuid
import zipfile
from pathlib import Path

import allure
import pytest
from api.client import SkillAPI
from config import settings
from pages.skill_detail_page import SkillDetailPage
from pages.skills_list_page import SkillsListPage
from playwright.sync_api import expect

logger = logging.getLogger("elitea.tests.skills")

pytestmark = [pytest.mark.ui, pytest.mark.skills, pytest.mark.regression]

UI_ELEMENT_TIMEOUT = 10_000
NAVIGATION_TIMEOUT = 15_000
IMPORT_TIMEOUT = 15_000

VERSION = "v2"
FILE_REFERENCE = "references/format.md"
FILE_SCRIPT = "scripts/count.py"
INSTRUCTIONS_MARKER = "Always answer PKG."
INVALID_ZIP_NAME = "regression-noskill.zip"
INVALID_ZIP_TOAST = (
    f"Not supported file [{INVALID_ZIP_NAME}]: A skill ZIP must hold exactly one SKILL.md, "
    "at the root or inside one top-level folder; found 0"
)


def _build_package_zip(directory: Path, skill_name: str) -> Path:
    """Package ZIP: <skill>/SKILL.md + references/format.md + scripts/count.py."""
    path = directory / f"{skill_name}.zip"
    skill_md = (
        f"---\nname: {skill_name}\ndescription: ZIP package regression skill (ELITEA-4922).\n---\n"
        f"{INSTRUCTIONS_MARKER}\n"
    )
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr(f"{skill_name}/SKILL.md", skill_md)
        zf.writestr(f"{skill_name}/{FILE_REFERENCE}", "# Format\nReference file.\n")
        zf.writestr(f"{skill_name}/{FILE_SCRIPT}", "print(len('abc'))\n")
    return path


def _build_invalid_zip(directory: Path) -> Path:
    """ZIP with no SKILL.md at all."""
    path = directory / INVALID_ZIP_NAME
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr(FILE_REFERENCE, "# Format\nReference file.\n")
    return path


def _skill_ids(skill_api) -> set:
    return {s["id"] for s in skill_api.list_skills().get("rows", [])}


@pytest.fixture
def created_skills(skill_api, _browser_cookies):
    """Collect (project_id, skill_id) pairs created by the test; delete them all at teardown."""
    created: list[tuple[int, int]] = []
    yield created
    for project_id, skill_id in created:
        try:
            api = SkillAPI(browser_cookies=_browser_cookies, project_id=str(project_id))
            try:
                api.delete_skill(skill_id)
            finally:
                api.close()
            logger.info("Cleanup: deleted skill id=%s in project %s", skill_id, project_id)
        except Exception as exc:
            logger.warning("Cleanup failed for skill id=%s project=%s (non-fatal): %s", skill_id, project_id, exc)


def _assert_files_kept(detail_page: SkillDetailPage):
    """The skill view shows 'Files – 2' and both package files in the Files tab."""
    expect(detail_page.skill_view_files_tab).to_have_text(re.compile(r"Files\s*[–-]\s*2"), timeout=NAVIGATION_TIMEOUT)
    detail_page.open_files_tab()
    expect(detail_page.skill_file_row(FILE_REFERENCE)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
    expect(detail_page.skill_file_row(FILE_SCRIPT)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)


class TestSkillZipPackage:
    """Skill ZIP package round trip, refusal, Save As Version and fork (ELITEA-4922)."""

    @pytest.mark.tms("ELITEA-4922")
    @allure.title("Skill ZIP package: import, export and re-import keep the files; invalid ZIP refused; "
                  "files kept on Save As Version and fork")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "skills/ELITEA-4922_skill-zip-package-import-export-reimport-invalid-zip-refused-files-kept-on-version-and-fork.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p0
    def test_skill_zip_package_round_trip(self, page, skill_api, created_skills, _browser_cookies, tmp_path):
        skill_name = f"pkg-{uuid.uuid4().hex[:8]}"
        target_project_id = int(settings.elitea_team_project_id)
        source_project_id = int(settings.elitea_project_id)
        assert target_project_id and target_project_id != source_project_id, (
            "A distinct fork target project (ELITEA_TEAM_PROJECT_ID) must be configured"
        )

        package_zip = _build_package_zip(tmp_path, skill_name)
        invalid_zip = _build_invalid_zip(tmp_path)
        export_dir = tmp_path / "export"
        export_dir.mkdir()

        list_page = SkillsListPage(page)
        detail_page = SkillDetailPage(page)

        with allure.step("Step 1 — Import from file: ZIP preview shows the skill and FILES (2)"):
            list_page.navigate()
            list_page.import_skill(str(package_zip), timeout=IMPORT_TIMEOUT)
            expect(list_page.import_preview_name).to_have_text(skill_name, timeout=UI_ELEMENT_TIMEOUT)
            expect(list_page.import_preview_type_version).to_have_text(
                "Type: Skill | Version: base", timeout=UI_ELEMENT_TIMEOUT
            )
            expect(list_page.import_dialog).to_contain_text("Files (2)", timeout=UI_ELEMENT_TIMEOUT)
            expect(list_page.import_preview_files).to_contain_text(FILE_REFERENCE)
            expect(list_page.import_preview_files).to_contain_text(FILE_SCRIPT)

        with allure.step("Step 2 — Click Import: skill opens with Files – 2 and 'References 1 · Scripts 1'"):
            list_page.confirm_import(timeout=NAVIGATION_TIMEOUT)
            first_id = int(detail_page.get_skill_id())
            created_skills.append((source_project_id, first_id))
            expect(detail_page.skill_view_files_tab).to_have_text(
                re.compile(r"Files\s*[–-]\s*2"), timeout=NAVIGATION_TIMEOUT
            )
            expect(detail_page.skill_files_card).to_contain_text("References 1 · Scripts 1", timeout=UI_ELEMENT_TIMEOUT)
            detail_page.open_files_tab()
            expect(detail_page.skill_file_row(FILE_REFERENCE)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
            expect(detail_page.skill_file_row(FILE_SCRIPT)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

        with allure.step("Step 3 — Import the invalid ZIP: refusal toast, no dialog, no skill created"):
            list_page.navigate()
            ids_before = _skill_ids(skill_api)
            list_page.upload_skill_file(str(invalid_zip))
            expect(list_page.import_success_toast_message).to_have_text(INVALID_ZIP_TOAST, timeout=UI_ELEMENT_TIMEOUT)
            assert not list_page.has_visible_dialog(), "No Import parameters dialog may open for an invalid ZIP"
            assert re.search(r"/skills/all/?(\?.*)?$", page.url), f"URL must stay on the skills list: {page.url}"
            assert _skill_ids(skill_api) == ids_before, "An invalid ZIP must not create any skill"

        with allure.step("Step 4 — Export the skill: <name>.zip holds SKILL.md and both files"):
            detail_page.navigate(first_id)
            detail_page.wait_for_page_load()
            download = detail_page.export_base_version_via_menu(timeout=UI_ELEMENT_TIMEOUT)
            assert download.suggested_filename == f"{skill_name}.zip", download.suggested_filename
            exported = export_dir / download.suggested_filename
            download.save_as(exported)
            with zipfile.ZipFile(exported) as zf:
                names = [n for n in zf.namelist() if not n.endswith("/")]
            prefixes = {n.split("/", 1)[0] for n in names}
            assert len(prefixes) == 1, f"Entries must sit under one top-level folder: {names}"
            stripped = sorted(n.split("/", 1)[1] for n in names)
            assert stripped == sorted(["SKILL.md", FILE_REFERENCE, FILE_SCRIPT]), names

        with allure.step("Step 5 — Re-import the exported ZIP: second skill with Files – 2 and same instructions"):
            list_page.navigate()
            list_page.import_skill(str(exported), timeout=IMPORT_TIMEOUT)
            expect(list_page.import_preview_name).to_have_text(skill_name, timeout=UI_ELEMENT_TIMEOUT)
            expect(list_page.import_dialog).to_contain_text("Files (2)", timeout=UI_ELEMENT_TIMEOUT)
            list_page.confirm_import(timeout=NAVIGATION_TIMEOUT)
            second_id = int(detail_page.get_skill_id())
            created_skills.append((source_project_id, second_id))
            assert second_id != first_id, "Re-import must create a new skill"
            expect(detail_page.instructions_preview_saved).to_contain_text(INSTRUCTIONS_MARKER, timeout=UI_ELEMENT_TIMEOUT)
            _assert_files_kept(detail_page)

        with allure.step("Step 6 — Save As Version v2 on the first skill: v2 opens with Files – 2"):
            detail_page.navigate(first_id)
            detail_page.wait_for_page_load()
            detail_page.save_as_version(VERSION, timeout=UI_ELEMENT_TIMEOUT)
            expect(detail_page.version_selector).to_contain_text(VERSION, timeout=UI_ELEMENT_TIMEOUT)
            _assert_files_kept(detail_page)

        with allure.step("Step 7 — Fork to the target project: fork opens there with Files – 2"):
            detail_page.open_fork_wizard(timeout=UI_ELEMENT_TIMEOUT)
            detail_page.select_fork_target_project(target_project_id, timeout=UI_ELEMENT_TIMEOUT)
            detail_page.confirm_fork(timeout=NAVIGATION_TIMEOUT)
            expect(detail_page.fork_complete_skills_list).to_contain_text(skill_name, timeout=UI_ELEMENT_TIMEOUT)
            fork_id = detail_page.confirm_fork_complete(timeout=NAVIGATION_TIMEOUT)
            created_skills.append((target_project_id, fork_id))
            assert fork_id != first_id, "Fork must be a new skill"
            target_api = SkillAPI(browser_cookies=_browser_cookies, project_id=str(target_project_id))
            try:
                forked = target_api.get_skill(fork_id)
            finally:
                target_api.close()
            assert forked["name"] == skill_name, f"Fork must exist in target project {target_project_id}: {forked}"
            assert fork_id not in _skill_ids(skill_api), "Fork must not land in the source project"
            expect(detail_page.skill_view_files_tab).to_have_text(
                re.compile(r"Files\s*[–-]\s*2"), timeout=NAVIGATION_TIMEOUT
            )
            detail_page.open_files_tab()
            expect(detail_page.skill_file_row(FILE_REFERENCE)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
            expect(detail_page.skill_file_row(FILE_SCRIPT)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
