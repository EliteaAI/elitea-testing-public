"""UI Test for ELITEA-4965 — Compare skill versions: Files step (chips, summary, Only changed, file cards).

AFS: test-specs/skills/lcritical_compare-versions-files-step-chips-summary-only-changed-and-file-cards_ELITEA-4965.md

Case-text drift (live product is the contract): fixture is smaller than the case Test Data (1 changed text file,
summary `1 changed · 1 new · 1 removed · 1 replaced`); v2 is mutated through the skill-files REST API (fixture
only); the file path is not a column caption, the selected tree row carries it.
"""

import base64
import json
import logging
import re
import uuid
import zipfile
from pathlib import Path

import allure
import pytest
from config import settings
from pages.skill_compare_versions_page import SkillCompareVersionsPage
from pages.skill_detail_page import SkillDetailPage
from pages.skills_list_page import SkillsListPage
from playwright.sync_api import expect

logger = logging.getLogger("elitea.tests.skills")

pytestmark = [pytest.mark.ui, pytest.mark.skills, pytest.mark.regression]

UI_ELEMENT_TIMEOUT = 10_000
NAVIGATION_TIMEOUT = 15_000
IMPORT_TIMEOUT = 15_000

PNG_A = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
)
PNG_B = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGM4IScHAAK2AQU0pnWqAAAAAElFTkSuQmCC")
GUIDE = "references/guide.md"
UNCHANGED = "references/unchanged.md"
NEW_ONLY = "scripts/new-only.sh"
OLD_ONLY = "assets/old-only.txt"
LOGO = "assets/logo.png"
SAME = "assets/same.png"
SUMMARY = re.compile(r"1 changed\s*·\s*1 new\s*·\s*1 removed\s*·\s*1 replaced")


def _build_zip(directory: Path, name: str) -> Path:
    path = directory / f"{name}.zip"
    skill_md = f"---\nname: {name}\ndescription: Compare files skill (ELITEA-4965).\n---\n# Compare\nBody.\n"
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr(f"{name}/SKILL.md", skill_md)
        zf.writestr(f"{name}/{GUIDE}", "# Guide\nalpha beta gamma\n")
        zf.writestr(f"{name}/{UNCHANGED}", "# Unchanged\nsame\n")
        zf.writestr(f"{name}/{OLD_ONLY}", "old only\n")
        zf.writestr(f"{name}/{LOGO}", PNG_A)
        zf.writestr(f"{name}/{SAME}", PNG_A)
    return path


def _build_md(directory: Path, name: str) -> Path:
    path = directory / f"{name}.md"
    path.write_text(f"---\nname: {name}\ndescription: No files skill (ELITEA-4965).\n---\n# Empty\nBody.\n")
    return path


def _import(list_page, detail, path: Path) -> int:
    list_page.navigate()
    list_page.import_skill(str(path), timeout=IMPORT_TIMEOUT)
    list_page.confirm_import(timeout=NAVIGATION_TIMEOUT)
    skill_id = int(detail.get_skill_id())
    detail.dismiss_banner_if_present()
    return skill_id


def _mutate_v2(page, skill_id: int) -> None:
    """Fixture only: change v2's files through the skill-files REST API (browser cookie auth)."""
    api = settings.elitea_api_base.rstrip("/")
    project = settings.elitea_project_id
    skill = page.context.request.get(f"{api}/elitea_core/skill/prompt_lib/{project}/{skill_id}")
    assert skill.ok, f"GET skill failed: {skill.status}"
    versions = {v["name"]: v["id"] for v in json.loads(skill.text())["versions"]}
    assert "v2" in versions, f"v2 missing: {versions}"
    base = f"{api}/elitea_core/skill_file/prompt_lib/{project}/{skill_id}/{versions['v2']}"

    def put(path: str, mime: str, data: bytes):
        r = page.context.request.put(
            f"{base}/{path}", multipart={"file": {"name": path.split("/")[-1], "mimeType": mime, "buffer": data}}
        )
        assert r.ok, f"PUT {path} failed: {r.status} {r.text()[:200]}"

    put(GUIDE, "text/markdown", b"# Guide\nalpha delta gamma\n")
    put(NEW_ONLY, "text/x-shellscript", b"echo hi\n")
    put(LOGO, "image/png", PNG_B)
    r = page.context.request.delete(f"{base}/{OLD_ONLY}")
    assert r.ok, f"DELETE {OLD_ONLY} failed: {r.status}"


class TestSkillCompareFilesStep:
    """ELITEA-4965 — Compare versions Files step (critical)."""

    @pytest.mark.tms("ELITEA-4965")
    @allure.title("Compare versions Files step: chips, summary, Only changed, file cards; hidden without files")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "skills/ELITEA-4965_compare-skill-versions-files-step-chips-summary-only-changed-and-cards.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p0
    def test_compare_versions_files_step(self, page, skill_api, tmp_path):
        suffix = uuid.uuid4().hex[:6]
        name_a = f"regression-compare-files-{suffix}"
        name_b = f"regression-compare-nofiles-{suffix}"
        zip_a = _build_zip(tmp_path, name_a)
        md_b = _build_md(tmp_path, name_b)
        list_page = SkillsListPage(page)
        detail = SkillDetailPage(page)
        compare = SkillCompareVersionsPage(page)
        ids = []

        try:
            with allure.step(
                "Precondition — Skill A (files, versions base + v2 with differences) and Skill B (no files)"
            ):
                id_b = _import(list_page, detail, md_b)
                ids.append(id_b)
                id_a = _import(list_page, detail, zip_a)
                ids.append(id_a)
                for skill_id in (id_b, id_a):
                    # fresh navigation drops the stale 'Skill imported' toast before the version toast is read
                    detail.navigate(skill_id)
                    detail.wait_for_page_load()
                    detail.dismiss_banner_if_present()
                    detail.save_as_version("v2", timeout=UI_ELEMENT_TIMEOUT)
                _mutate_v2(page, id_a)
                detail.navigate(id_a)
                detail.wait_for_page_load()
                detail.dismiss_banner_if_present()

            with allure.step("Step 1 — Open Compare versions (base vs v2): step 1 of 3 bars, Select versions + Next"):
                compare.open_compare(detail)
                expect(compare.step_instructions).to_have_attribute("aria-current", "step")
                expect(compare.step_instructions).to_have_attribute("aria-label", "Step 1: Instructions")
                expect(compare.step_files).to_have_attribute("aria-label", "Step 2: Files")
                expect(compare.step_run_settings).to_have_attribute("aria-label", "Step 3: Run settings")
                expect(compare.select_versions_button).to_be_visible()
                expect(compare.button("Next")).to_be_visible()

            with allure.step("Step 2 — Next opens Files: Only changed ON, summary per fixture"):
                compare.button("Next").click()
                expect(compare.files_step).to_be_visible(timeout=NAVIGATION_TIMEOUT)
                expect(compare.only_changed_switch).to_be_checked()
                expect(compare.files_summary).to_have_text(SUMMARY, timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 3 — Chips per file; unchanged files are not listed"):
                for path, status in ((GUIDE, "changed"), (NEW_ONLY, "new"), (OLD_ONLY, "removed"), (LOGO, "replaced")):
                    expect(compare.chip(path, status)).to_have_text(status.capitalize(), timeout=UI_ELEMENT_TIMEOUT)
                expect(compare.row(UNCHANGED)).to_have_count(0)
                expect(compare.row(SAME)).to_have_count(0)

            with allure.step("Step 4 — guide.md: both sides show the text, differing words highlighted"):
                compare.row(GUIDE).click()
                expect(compare.side("text", "left")).to_contain_text("alpha beta gamma", timeout=UI_ELEMENT_TIMEOUT)
                expect(compare.side("text", "right")).to_contain_text("alpha delta gamma")
                left_hl = compare.DIFFERING.within(compare.FILE_HIGHLIGHTS.within(compare.side("text", "left")))
                right_hl = compare.DIFFERING.within(compare.FILE_HIGHLIGHTS.within(compare.side("text", "right")))
                expect(left_hl).to_have_text("beta")
                expect(right_hl).to_have_text("delta")

            with allure.step("Step 5 — new-only.sh: BASE side shows only 'Not in base'"):
                compare.row(NEW_ONLY).click()
                expect(compare.side("absent", "left")).to_have_text("Not in base", timeout=UI_ELEMENT_TIMEOUT)
                expect(compare.side("text", "right")).to_contain_text("echo hi")

            with allure.step("Step 6 — logo.png: card with name, size and Download per side; no text field"):
                compare.row(LOGO).click()
                for side in ("left", "right"):
                    card = compare.side("card", side)
                    expect(card).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                    expect(card).to_contain_text("logo.png")
                    expect(card).to_contain_text(re.compile(r"\d+\s*Bytes"))
                    expect(compare.side("download", side)).to_be_visible()
                    expect(compare.side("text", side)).to_have_count(0)

            with allure.step("Step 7 — Only changed OFF: unchanged files appear without a chip; summary unchanged"):
                compare.only_changed_switch.uncheck()
                expect(compare.row(UNCHANGED)).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(compare.row(SAME)).to_be_visible()
                for path in (UNCHANGED, SAME):
                    expect(compare.FILE_STATUS.within(compare.row(path), "changed")).to_have_count(0)
                expect(compare.files_summary).to_have_text(SUMMARY)

            with allure.step("Step 8 — Next opens Run settings with Previous and Finish"):
                compare.button("Next").click()
                expect(compare.step_run_settings).to_have_attribute("aria-current", "step", timeout=UI_ELEMENT_TIMEOUT)
                expect(compare.button("Previous")).to_be_visible()
                expect(compare.button("Finish")).to_be_visible()

            with allure.step("Step 9 — Finish closes the dialog; no-files skill has two steps and no Files step"):
                compare.button("Finish").click()
                expect(compare.compare_dialog).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
                detail.navigate(id_b)
                detail.wait_for_page_load()
                detail.dismiss_banner_if_present()
                compare.open_compare(detail)
                expect(compare.step_instructions).to_have_attribute("aria-label", "Step 1: Instructions")
                expect(compare.step_run_settings).to_have_attribute("aria-label", "Step 2: Run settings")
                expect(compare.step_files).to_have_count(0)
                compare.button("Next").click()
                expect(compare.step_run_settings).to_have_attribute("aria-current", "step", timeout=UI_ELEMENT_TIMEOUT)
                expect(compare.files_step).to_have_count(0)
                expect(compare.select_versions_button).to_be_visible()
                expect(compare.button("Previous")).to_be_visible()
                expect(compare.button("Finish")).to_be_visible()
        finally:
            for skill_id in ids:
                try:
                    skill_api.delete_skill(skill_id)
                except Exception as exc:  # noqa: BLE001
                    logger.error("Cleanup of skill %s failed: %s", skill_id, exc)
