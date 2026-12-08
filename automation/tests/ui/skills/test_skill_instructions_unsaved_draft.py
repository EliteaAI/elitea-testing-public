"""UI Test for ELITEA-4746 — Switching Preview and Edit preserves unsaved skill changes
without auto-saving; unsaved-changes warning on reload and on VERSION switch.

Spec: test-specs/skills/lcritical_switching-preview-and-edit-preserves-unsaved-skill-changes_ELITEA-4746.md

Live contract (differs from the agent twin ELITEA-4742): Cancel in the skill VERSION-switch warning KEEPS the
draft, and after a version switch the saved skill reopens in Preview.
"""

import logging
import re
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

SECOND_VERSION = "regression-v2"
MARKER = "REGRESSION-MARKER"
APPENDED = f"\n\n## Added section {MARKER}\n- new bullet item"
BODY = "# Skill regression heading\n1. First step\n- **Bold item** with `inline code`"
COUNTER_RE = re.compile(r"(\d+) characters left")


def _is_known_noise(msg) -> bool:
    text = msg.text
    url = (msg.location or {}).get("url", "")
    if "403" in text and "secrets/secrets/default" in (text + url):
        return True
    # STAGE2 intermittently rate-limits unrelated resource loads (HTTP 429): environmental.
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


def _counter_value(form: SkillFormPage) -> int:
    expect(form.instructions_char_counter).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
    return int(COUNTER_RE.search(form.instructions_char_counter.inner_text()).group(1))


def _expect_save_discard(detail: SkillDetailPage, enabled: bool) -> None:
    check = expect(detail.save_button).to_be_enabled if enabled else expect(detail.save_button).to_be_disabled
    check(timeout=UI_ELEMENT_TIMEOUT)
    check = expect(detail.discard_button).to_be_enabled if enabled else expect(detail.discard_button).to_be_disabled
    check(timeout=UI_ELEMENT_TIMEOUT)


class TestSkillInstructionsUnsavedDraft:
    """ELITEA-4746: Preview/Edit keeps the unsaved draft, never auto-saves (critical)."""

    @pytest.mark.tms("ELITEA-4746")
    @allure.title("Skill Instructions: switching Preview and Edit preserves unsaved changes without auto-saving")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "skills/ELITEA-4746_switching-preview-and-edit-preserves-unsaved-skill-changes.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p0
    def test_switching_preview_and_edit_preserves_unsaved_changes(self, page, skill_api):
        detail = SkillDetailPage(page)
        form = SkillFormPage(page)

        name = f"autotest-instr-draft-{uuid.uuid4().hex[:6]}"
        skill_id = None
        console_errors = []
        mutations = []
        dialogs = []

        def _on_console(msg):
            if msg.type == "error" and not _is_known_noise(msg):
                console_errors.append(msg.text)

        def _on_request(req):
            if req.method in ("POST", "PUT", "PATCH", "DELETE") and "/api/" in req.url:
                mutations.append(f"{req.method} {req.url}")

        def _on_dialog(dialog):
            dialogs.append(dialog.type)
            dialog.dismiss()  # beforeunload: dismiss == stay on the page

        page.on("console", _on_console)
        page.on("dialog", _on_dialog)

        try:
            with allure.step("Setup — skill with Instructions and a second version regression-v2; base open"):
                skill_id = skill_api.create_skill(name, "Regression skill for Instructions editor checks", BODY)["id"]
                detail.navigate(skill_id)
                detail.dismiss_banner_if_present()
                detail.save_as_version(SECOND_VERSION, timeout=NAVIGATION_TIMEOUT)
                detail.switch_version("base", timeout=NAVIGATION_TIMEOUT)
                _expect_mode(form, "preview")
                expect(detail.save_button).to_be_disabled(timeout=UI_ELEMENT_TIMEOUT)
                expect(detail.discard_button).to_be_disabled(timeout=UI_ELEMENT_TIMEOUT)
                page.on("request", _on_request)

            with allure.step("Step 1 — Switch Instructions to Edit: frontmatter, raw body and counter shown"):
                form.instructions_edit_mode_button.click()
                _expect_mode(form, "edit")
                before = detail.read_instructions_editor_text()
                for key in ("name:", "description:", "metadata:"):
                    assert key in before, f"Frontmatter key {key!r} missing: {before!r}"
                assert "# Skill regression heading" in before
                counter_1 = _counter_value(form)

            with allure.step("Step 2 — Append the test text: added; Save and Discard enabled; counter down"):
                detail.append_instructions(APPENDED)
                typed = detail.read_instructions_editor_text()
                assert f"## Added section {MARKER}" in typed and "- new bullet item" in typed
                _expect_save_discard(detail, enabled=True)
                counter_2 = _counter_value(form)
                assert counter_2 < counter_1, f"Counter did not drop: {counter_1} -> {counter_2}"

            with allure.step("Step 3 — Preview: heading and list item rendered, no frontmatter; buttons enabled"):
                form.instructions_preview_mode_button.click()
                _expect_mode(form, "preview")
                preview = form.instructions_preview_saved
                expect(preview).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(form.preview_h2.within(preview)).to_contain_text(f"Added section {MARKER}")
                expect(form.preview_bullet_item.within(preview)).to_contain_text(
                    ["Bold item", "new bullet item"], timeout=UI_ELEMENT_TIMEOUT
                )
                expect(preview).not_to_contain_text("elitea-model")
                _expect_save_discard(detail, enabled=True)

            with allure.step("Step 4 — Back to Edit: raw Markdown and counter identical to after step 2"):
                form.instructions_edit_mode_button.click()
                _expect_mode(form, "edit")
                assert detail.read_instructions_editor_text() == typed
                assert _counter_value(form) == counter_2

            with allure.step("Step 5 — Preview <-> Edit 5 times: unchanged, nothing duplicated, no errors"):
                for _ in range(5):
                    form.instructions_preview_mode_button.click()
                    _expect_mode(form, "preview")
                    form.instructions_edit_mode_button.click()
                    _expect_mode(form, "edit")
                after = detail.read_instructions_editor_text()
                assert after == typed, "Draft changed after repeated mode switches"
                assert after.count(MARKER) == 1, "Marker duplicated"
                assert _counter_value(form) == counter_2
                assert not console_errors, f"Console errors: {console_errors!r}"

            with allure.step("Step 6 — Reload (F5): beforeunload warning; staying keeps the draft"):
                with page.expect_event("dialog", timeout=UI_ELEMENT_TIMEOUT):
                    page.evaluate("location.reload()")
                assert dialogs[0] == "beforeunload", f"Unexpected dialog type {dialogs[0]!r}"
                _expect_mode(form, "edit")
                assert detail.read_instructions_editor_text() == typed, "Draft lost after staying on the page"
                _expect_save_discard(detail, enabled=True)

            with allure.step("Step 7 — VERSION switch: warning appears; Cancel keeps base and the draft"):
                detail.pick_version_option(SECOND_VERSION)
                expect(detail.unsaved_modal).to_contain_text("There are unsaved changes", timeout=UI_ELEMENT_TIMEOUT)
                detail.unsaved_modal_cancel_button.click()
                expect(detail.unsaved_modal).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
                assert detail.get_version_selector_value() == "base"
                expect(form.instructions_editor_content).to_contain_text(MARKER, timeout=UI_ELEMENT_TIMEOUT)
                expect(detail.save_button).to_be_enabled(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 8 — Select regression-v2, Leave; return to base: marker not saved"):
                detail.pick_version_option(SECOND_VERSION)
                expect(detail.unsaved_modal).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                detail.unsaved_modal_leave_button.click()
                expect(detail.unsaved_modal).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
                expect(detail.version_selector).to_have_text(SECOND_VERSION, timeout=NAVIGATION_TIMEOUT)
                detail.switch_version("base", timeout=NAVIGATION_TIMEOUT)
                form.instructions_edit_mode_button.click()
                _expect_mode(form, "edit")
                assert MARKER not in detail.read_instructions_editor_text(), "Draft was saved without clicking Save"
                expect(detail.save_button).to_be_disabled(timeout=UI_ELEMENT_TIMEOUT)
                assert not mutations, f"Nothing may be saved before the explicit Save, saw {mutations}"
                page.remove_listener("request", _on_request)

            with allure.step("Step 9 — Make the same edit again and Save: Save and Discard disabled"):
                detail.append_instructions(APPENDED)
                _expect_save_discard(detail, enabled=True)
                with page.expect_response(
                    lambda r: r.request.method == "PUT" and "/elitea_core/skill/prompt_lib/" in r.url
                ) as info:
                    form.save_button.click()
                assert info.value.status in (200, 201), f"Save returned {info.value.status}"
                _expect_save_discard(detail, enabled=False)

            with allure.step("Step 10 — Reload: the change is shown in Preview and in Edit"):
                page.goto(page.url)
                form.name_input_field.wait_for(state="visible", timeout=NAVIGATION_TIMEOUT)
                _expect_mode(form, "preview")
                preview = form.instructions_preview_saved
                expect(form.preview_h2.within(preview)).to_contain_text(
                    f"Added section {MARKER}", timeout=UI_ELEMENT_TIMEOUT
                )
                expect(preview).not_to_contain_text("elitea-model")
                form.instructions_edit_mode_button.click()
                _expect_mode(form, "edit")
                text = detail.read_instructions_editor_text()
                assert text.lstrip().startswith("---") and "name:" in text, f"Frontmatter changed: {text!r}"
                assert text.rstrip().endswith(f"## Added section {MARKER}\n- new bullet item")
        finally:
            with allure.step("Cleanup — delete the created skill"):
                if skill_id:
                    try:
                        skill_api.delete_skill(skill_id)
                    except Exception as exc:
                        logger.warning("Cleanup failed for skill %s: %s", skill_id, exc)
