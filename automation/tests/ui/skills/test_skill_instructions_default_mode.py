"""UI Test for ELITEA-4745 — Skill Instructions default mode: new unsaved skill opens in Edit,
saved skill opens in Preview.

Spec: test-specs/skills/lcritical_skill-instructions-default-mode-new-edit-saved-preview_ELITEA-4745.md

Case-text drift (live product is the contract): right after Save the page is already in Preview, so
the saved name/description frontmatter values are asserted by toggling Edit on the saved skill.
"""

import logging
import re

import allure
import pytest
from pages.skill_detail_page import SkillDetailPage
from pages.skill_form_page import SkillFormPage
from pages.skills_list_page import SkillsListPage
from playwright.sync_api import expect

logger = logging.getLogger("elitea.tests.skills")

pytestmark = [pytest.mark.ui, pytest.mark.skills, pytest.mark.regression]

UI_ELEMENT_TIMEOUT = 10_000
NAVIGATION_TIMEOUT = 15_000

SKILL_NAME = "regression-new-skill"
OTHER_NAME = "regression-other-skill"
SKILL_DESCRIPTION = "Regression skill for Instructions default mode"
BODY = "# Skill regression heading\n1. First step\n- **Bold item** with `inline code`"
FRONTMATTER_KEYS = ("name:", "description:", "metadata:", "elitea-model:")
COUNTER_RE = re.compile(r"(\d+) characters left")


def _is_known_noise(msg) -> bool:
    text = msg.text
    url = (msg.location or {}).get("url", "")
    if "403" in text and "secrets/secrets/default" in (text + url):
        return True
    # STAGE2 intermittently rate-limits unrelated resource loads (HTTP 429): environmental, not an editor error.
    if text.startswith("Failed to load resource") and "status of 429" in text:
        return True
    # Generic infra noise on socket.io (AFS step 9)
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


def _expect_rendered_body(form: SkillFormPage, container) -> None:
    expect(container).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
    expect(form.preview_h1.within(container)).to_have_text("Skill regression heading")
    expect(form.preview_ordered_item.within(container)).to_have_text("First step")
    expect(form.preview_bullet_item.within(container)).to_have_count(1)
    expect(form.preview_bold.within(container)).to_have_text("Bold item")
    expect(form.preview_inline_code.within(container)).to_have_text("inline code")
    expect(container).not_to_contain_text("elitea-model")


def _delete_by_name(skill_api, name: str) -> None:
    for item in skill_api.list_skills().get("rows", []):
        if item.get("name") == name:
            skill_api.delete_skill(item["id"])


def _names(skill_api) -> list[str]:
    return [i.get("name") for i in skill_api.list_skills().get("rows", [])]


class TestSkillInstructionsDefaultMode:
    """ELITEA-4745: Skill Instructions default mode (critical)."""

    @pytest.mark.tms("ELITEA-4745")
    @allure.title("Skill Instructions: new unsaved skill opens in Edit, saved skill opens in Preview")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "skills/ELITEA-4745_skill-instructions-default-mode-new-unsaved-skill-edit-saved-skill-preview.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p0
    @pytest.mark.flaky(reruns=2, reruns_delay=10)
    def test_instructions_default_mode_new_edit_saved_preview(self, page, skill_api):
        form = SkillFormPage(page)
        detail = SkillDetailPage(page)
        skills_list = SkillsListPage(page)
        console_errors = []
        mutations = []

        def _on_console(msg):
            if msg.type == "error" and not _is_known_noise(msg):
                console_errors.append(msg.text)

        def _on_request(req):
            if req.method in ("POST", "PUT", "PATCH", "DELETE") and "/api/" in req.url:
                mutations.append(f"{req.method} {req.url}")

        page.on("console", _on_console)
        created = False

        try:
            with allure.step("Setup — clear leftovers, a second saved skill exists"):
                _delete_by_name(skill_api, SKILL_NAME)
                _delete_by_name(skill_api, OTHER_NAME)
                skill_api.create_skill(OTHER_NAME, "Other skill for ELITEA-4745", "Reply ok.")

            with allure.step("Step 1 — Open the create skill form"):
                skills_list.navigate_to_create()
                form.wait_for_form_load()
                form.dismiss_banner_if_present()
                expect(form.instructions_editor_content).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 2 — Without any click: Edit active, frontmatter + counter visible"):
                _expect_mode(form, "edit")
                expect(form.instructions_preview_create).to_have_count(0)
                editor_text = form.instructions_editor_content.inner_text()
                for key in FRONTMATTER_KEYS:
                    assert key in editor_text, f"Frontmatter key {key!r} missing: {editor_text!r}"
                assert re.search(r"elitea-model:\s*\S+", editor_text), f"elitea-model has no value: {editor_text!r}"
                assert _counter_value(form) == 50000

            with allure.step("Step 3 — Type the body below the frontmatter (no mode change)"):
                form.instructions_editor_content.click()
                page.keyboard.press("Control+End")
                page.keyboard.insert_text(BODY)
                _expect_mode(form, "edit")
                expect(form.instructions_editor_content).to_contain_text("Skill regression heading")
                expect(form.instructions_editor_content).to_contain_text("inline code")
                typed_text = form.instructions_editor_content.inner_text()
                counter_3 = _counter_value(form)
                assert counter_3 < 50000, f"Counter did not drop: {counter_3}"

            with allure.step("Step 4 — Switch to Preview: rendered body, no frontmatter, nothing saved"):
                page.on("request", _on_request)
                form.instructions_preview_mode_button.click()
                _expect_mode(form, "preview")
                _expect_rendered_body(form, form.instructions_preview_create)
                expect(form.instructions_char_counter).to_have_count(0)
                assert not mutations, f"Switching mode must not save anything, saw {mutations}"
                assert SKILL_NAME not in _names(skill_api)

            with allure.step("Step 5 — Back to Edit: same text, same counter"):
                form.instructions_edit_mode_button.click()
                _expect_mode(form, "edit")
                assert form.instructions_editor_content.inner_text() == typed_text
                assert _counter_value(form) == counter_3

            with allure.step("Step 6 — Fill Name/Description, Save: created (201), saved skill in Preview"):
                form.name_input_field.fill(SKILL_NAME)
                form.description_input_field.fill(SKILL_DESCRIPTION)
                _payload, status = form.save_and_wait_for_navigation_capturing_payload()
                created = True
                page.remove_listener("request", _on_request)
                assert status == 201, f"Skill create POST returned {status}"
                skill_id = re.search(r"/skills/all/(\d+)", page.url).group(1)
                _expect_mode(form, "preview")
                expect(form.instructions_preview_saved).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                expect(form.instructions_preview_saved).not_to_contain_text("elitea-model")
                # Frontmatter shows the saved values once Edit is toggled on the saved skill
                form.instructions_edit_mode_button.click()
                _expect_mode(form, "edit")
                expect(form.instructions_editor_content).to_contain_text(f"name: {SKILL_NAME}")
                expect(form.instructions_editor_content).to_contain_text(f"description: {SKILL_DESCRIPTION}")

            with allure.step("Step 7 — Reload: saved skill opens in Preview, body rendered, frontmatter hidden"):
                page.reload()
                form.name_input_field.wait_for(state="visible", timeout=NAVIGATION_TIMEOUT)
                _expect_mode(form, "preview")
                _expect_rendered_body(form, form.instructions_preview_saved)

            with allure.step("Step 8 — Open the other skill, then go back: Preview is active"):
                skills_list.navigate()
                skills_list.click_skill_card(OTHER_NAME)
                form.name_input_field.wait_for(state="visible", timeout=NAVIGATION_TIMEOUT)
                expect(form.name_input_field).to_have_value(OTHER_NAME, timeout=UI_ELEMENT_TIMEOUT)
                skills_list.navigate()
                skills_list.click_skill_card(SKILL_NAME)
                form.name_input_field.wait_for(state="visible", timeout=NAVIGATION_TIMEOUT)
                expect(form.name_input_field).to_have_value(SKILL_NAME, timeout=UI_ELEMENT_TIMEOUT)
                _expect_mode(form, "preview")
                assert skill_id in page.url

            with allure.step("Step 9 — No console errors from the Instructions editor / Markdown render"):
                assert not console_errors, f"Console errors: {console_errors!r}"

            with allure.step("Step 10 — Delete the skill via the menu: gone from the list"):
                detail.delete_skill_via_menu(SKILL_NAME)
                created = False
                assert SKILL_NAME not in _names(skill_api)
        finally:
            with allure.step("Cleanup — delete leftovers"):
                for name in (SKILL_NAME, OTHER_NAME):
                    try:
                        _delete_by_name(skill_api, name)
                    except Exception as exc:
                        logger.warning("Cleanup failed for %s: %s", name, exc)
