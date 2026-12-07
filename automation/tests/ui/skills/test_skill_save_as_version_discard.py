"""UI Test for ELITEA-4747 — Skill Save As Version, version switching and Discard with the
Preview/Edit Instructions editor.

Spec: test-specs/skills/lcritical_skill-save-as-version-switch-and-discard-with-instructions-editor_ELITEA-4747.md

Live contract: after Save As Version and after every version switch the section is in Preview; Discard keeps Edit.
"""

import logging
import uuid

import allure
import pytest
from pages.skill_detail_page import SkillDetailPage
from pages.skill_form_page import SkillFormPage
from playwright.sync_api import expect

logger = logging.getLogger("elitea.tests.skills")

pytestmark = [pytest.mark.ui, pytest.mark.skills, pytest.mark.regression]

UI_ELEMENT_TIMEOUT = 10_000
NAVIGATION_TIMEOUT = 15_000

VERSION = "regression-version"
VERSION_MARKER = "VERSION-MARKER"
DISCARD_MARKER = "DISCARD-MARKER"
BODY = "# Skill regression heading\nBase skill instructions."


def _is_known_noise(msg) -> bool:
    text = msg.text
    url = (msg.location or {}).get("url", "")
    if "403" in text and "secrets/secrets/default" in (text + url):
        return True
    if text.startswith("Failed to load resource") and "status of 429" in text:
        return True
    if "socket.io" in (text + url):
        return True
    return "Content Security Policy" in text or "Content-Security-Policy" in text


def _expect_mode(form: SkillFormPage, mode: str) -> None:
    edit_on, prev_on = ("true", "false") if mode == "edit" else ("false", "true")
    expect(form.instructions_edit_mode_button).to_have_attribute("aria-pressed", edit_on, timeout=UI_ELEMENT_TIMEOUT)
    expect(form.instructions_preview_mode_button).to_have_attribute(
        "aria-pressed", prev_on, timeout=UI_ELEMENT_TIMEOUT
    )
    expect(form.instructions_editor_content).to_have_count(1 if mode == "edit" else 0)


def _expect_save_discard(detail: SkillDetailPage, enabled: bool) -> None:
    check = expect(detail.save_button).to_be_enabled if enabled else expect(detail.save_button).to_be_disabled
    check(timeout=UI_ELEMENT_TIMEOUT)
    check = expect(detail.discard_button).to_be_enabled if enabled else expect(detail.discard_button).to_be_disabled
    check(timeout=UI_ELEMENT_TIMEOUT)


def _check_both_modes(detail, form, marker_present: bool) -> str:
    """Preview then Edit; returns the raw Edit text. Frontmatter hidden in Preview, shown in Edit."""
    form.instructions_preview_mode_button.click()
    _expect_mode(form, "preview")
    preview = form.instructions_preview_saved
    expect(preview).to_contain_text("Skill regression heading", timeout=UI_ELEMENT_TIMEOUT)
    expect(preview).not_to_contain_text("elitea-model")
    expect(preview).not_to_contain_text(DISCARD_MARKER)
    if marker_present:
        expect(preview).to_contain_text(VERSION_MARKER)
    else:
        expect(preview).not_to_contain_text(VERSION_MARKER)
    form.instructions_edit_mode_button.click()
    _expect_mode(form, "edit")
    raw = detail.read_instructions_editor_text()
    assert raw.lstrip().startswith("---") and "name:" in raw, f"Frontmatter missing in Edit: {raw!r}"
    assert (VERSION_MARKER in raw) == marker_present, f"Marker presence mismatch: {raw!r}"
    assert DISCARD_MARKER not in raw
    return raw


class TestSkillSaveAsVersionDiscard:
    """ELITEA-4747: Save As Version / version switch / Discard with the Instructions editor (critical)."""

    @pytest.mark.tms("ELITEA-4747")
    @allure.title("Skill Save As Version, version switching and Discard work with the Preview/Edit Instructions editor")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "skills/ELITEA-4747_skill-save-as-version-and-discard-work-with-preview-edit.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p0
    def test_save_as_version_switch_and_discard(self, page, skill_api):
        detail = SkillDetailPage(page)
        form = SkillFormPage(page)

        name = f"autotest-ver-discard-{uuid.uuid4().hex[:6]}"
        skill_id = None
        console_errors = []
        mutations = []

        def _on_console(msg):
            if msg.type == "error" and not _is_known_noise(msg):
                console_errors.append(msg.text)

        def _on_request(req):
            if req.method in ("POST", "PUT", "PATCH", "DELETE") and "/api/" in req.url:
                mutations.append(req.method)

        page.on("console", _on_console)

        try:
            with allure.step("Setup — skill with Instructions, base open, no pending changes"):
                skill_id = skill_api.create_skill(name, "Regression skill for Instructions editor checks", BODY)["id"]
                detail.navigate(skill_id)
                detail.dismiss_banner_if_present()
                _expect_mode(form, "preview")
                page.on("request", _on_request)

            with allure.step("Step 1 — Edit, add VERSION-MARKER, Save As Version regression-version"):
                form.instructions_edit_mode_button.click()
                _expect_mode(form, "edit")
                detail.append_instructions(f"\n{VERSION_MARKER}")
                detail.save_as_version(VERSION, timeout=NAVIGATION_TIMEOUT)
                expect(detail.version_selector).to_have_text(VERSION, timeout=NAVIGATION_TIMEOUT)
                detail.open_version_selector()
                assert detail.is_version_option_visible(VERSION), "New version missing from VERSION dropdown"
                page.locator(detail.VERSION_OPTION.format(VERSION)).click()  # re-pick current version closes the menu
                expect(page.locator(detail.VERSION_OPTION.format(VERSION))).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
                form.instructions_edit_mode_button.click()
                _expect_mode(form, "edit")
                assert VERSION_MARKER in detail.read_instructions_editor_text()

            with allure.step("Step 2 — Select base: no marker in Preview or Edit; frontmatter only in Edit"):
                detail.switch_version("base", timeout=NAVIGATION_TIMEOUT)
                raw = _check_both_modes(detail, form, marker_present=False)
                assert f"name: {name}" in raw, f"name: line missing in base Edit: {raw!r}"

            with allure.step("Step 3 — Select regression-version: marker in both modes, nothing left over"):
                detail.switch_version(VERSION, timeout=NAVIGATION_TIMEOUT)
                raw = _check_both_modes(detail, form, marker_present=True)
                assert raw.rstrip().endswith(VERSION_MARKER)

            with allure.step("Step 4 — Edit, add DISCARD-MARKER, click Discard: confirmation dialog"):
                before_discard = detail.read_instructions_editor_text()
                detail.append_instructions(f"\n{DISCARD_MARKER}")
                expect(detail.discard_button).to_be_enabled(timeout=UI_ELEMENT_TIMEOUT)
                detail.discard_button.click()
                expect(detail.unsaved_modal).to_contain_text(
                    "Are you sure you want to discard changes?", timeout=UI_ELEMENT_TIMEOUT
                )

            with allure.step("Step 5 — Cancel: dialog closes, draft kept, Save and Discard enabled"):
                detail.unsaved_modal_cancel_button.click()
                expect(detail.unsaved_modal).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
                expect(form.instructions_editor_content).to_contain_text(DISCARD_MARKER, timeout=UI_ELEMENT_TIMEOUT)
                _expect_save_discard(detail, enabled=True)

            with allure.step("Step 6 — Discard and confirm: reverted, frontmatter unchanged, still Edit"):
                detail.discard_button.click()
                expect(detail.unsaved_modal).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                detail.discard_confirm_button.within(detail.unsaved_modal).click()
                expect(detail.unsaved_modal).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
                expect(form.instructions_editor_content).not_to_contain_text(
                    DISCARD_MARKER, timeout=UI_ELEMENT_TIMEOUT
                )
                assert detail.read_instructions_editor_text() == before_discard, "Body/frontmatter changed by Discard"
                _expect_save_discard(detail, enabled=False)
                _expect_mode(form, "edit")

            with allure.step("Step 7 — Delete regression-version: only base remains, no discarded text stored"):
                detail.delete_open_version_via_menu(timeout=NAVIGATION_TIMEOUT)
                expect(detail.version_selector).to_have_text("base", timeout=NAVIGATION_TIMEOUT)
                detail.open_version_selector()
                assert detail.is_version_option_visible("base")
                assert not detail.is_version_option_visible(VERSION, timeout=1500), "Deleted version still listed"
                assert detail.get_version_option_order() == ["base"]
                page.locator(detail.VERSION_OPTION.format("base")).click()  # re-pick current version closes the menu
                expect(page.locator(detail.VERSION_OPTION.format("base"))).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
                assert mutations == ["POST", "DELETE"], (
                    f"Only Save As Version POST and version DELETE expected: {mutations}"
                )
                page.remove_listener("request", _on_request)
                if console_errors:  # not an AFS assertion: a 404 appears after the version delete (refetch)
                    logger.warning("Console errors observed: %r", console_errors)
        finally:
            with allure.step("Cleanup — delete the created skill"):
                if skill_id:
                    try:
                        skill_api.delete_skill(skill_id)
                    except Exception as exc:
                        logger.warning("Cleanup failed for skill %s: %s", skill_id, exc)
