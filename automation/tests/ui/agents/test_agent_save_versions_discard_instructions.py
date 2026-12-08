"""UI Test for ELITEA-4743 — Agent Save As Version, version switching and Discard work with the
Preview/Edit Instructions editor.

Spec: test-specs/agents/lcritical_agent-save-save-as-version-discard-with-instructions-editor_ELITEA-4743.md
"""

import json
import logging
import uuid

import allure
import pytest
from pages.agent_detail_page import AgentDetailPage
from pages.agent_form_page import AgentFormPage
from playwright.sync_api import expect

logger = logging.getLogger("elitea.tests.agents")

pytestmark = [pytest.mark.ui, pytest.mark.agents, pytest.mark.regression]

UI_ELEMENT_TIMEOUT = 10_000
NAVIGATION_TIMEOUT = 15_000

VERSION_NAME = "regression-version"
VERSION_MARKER = "VERSION-MARKER"
DISCARD_MARKER = "DISCARD-MARKER"
BASE_INSTRUCTIONS = "# Regression heading\nBase agent instructions."


def _expect_mode(form: AgentFormPage, mode: str) -> None:
    edit_on, prev_on = ("true", "false") if mode == "edit" else ("false", "true")
    expect(form.instructions_edit_mode_button).to_have_attribute("aria-pressed", edit_on, timeout=UI_ELEMENT_TIMEOUT)
    expect(form.instructions_preview_mode_button).to_have_attribute(
        "aria-pressed", prev_on, timeout=UI_ELEMENT_TIMEOUT
    )
    expect(form.instructions_input).to_have_count(1 if mode == "edit" else 0)
    expect(form.instructions_preview).to_have_count(0 if mode == "edit" else 1)


def _expect_save_discard(form: AgentFormPage, enabled: bool) -> None:
    check = expect(form.save_button).to_be_enabled if enabled else expect(form.save_button).to_be_disabled
    check(timeout=UI_ELEMENT_TIMEOUT)
    check = expect(form.discard_button).to_be_enabled if enabled else expect(form.discard_button).to_be_disabled
    check(timeout=UI_ELEMENT_TIMEOUT)


def _check_both_modes(form: AgentFormPage, *, has_marker: bool) -> None:
    """Instructions in Preview and in Edit: marker present/absent, base text always present."""
    form.click_preview_mode()
    _expect_mode(form, "preview")
    preview = form.instructions_preview
    expect(preview).to_contain_text("Base agent instructions.", timeout=UI_ELEMENT_TIMEOUT)
    preview_text = preview.inner_text()
    assert (VERSION_MARKER in preview_text) is has_marker, f"Preview marker presence != {has_marker}: {preview_text!r}"
    form.click_edit_mode()
    _expect_mode(form, "edit")
    raw = form.read_instructions_editor_text()
    assert "Base agent instructions." in raw
    assert (VERSION_MARKER in raw) is has_marker, f"Edit marker presence != {has_marker}: {raw!r}"
    assert DISCARD_MARKER not in raw and DISCARD_MARKER not in preview_text


class TestAgentSaveVersionsDiscardInstructions:
    """ELITEA-4743: versions + Discard with the Preview/Edit Instructions editor (critical)."""

    @pytest.mark.tms("ELITEA-4743")
    @allure.title("Agent Save As Version, version switch and Discard work with the Preview/Edit Instructions editor")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "agents/ELITEA-4743_agent-save-save-as-version-and-discard-work-with-preview-edit.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p0
    def test_save_as_version_switch_and_discard_with_instructions_editor(self, page, agent_api):
        form = AgentFormPage(page)
        detail = AgentDetailPage(page)

        name = f"autotest_instr_ver_{uuid.uuid4().hex[:6]}"
        agent_id = None

        try:
            with allure.step("Setup — agent with Instructions; base version open, no pending changes"):
                agent_id = agent_api.create_agent(name, "Regression agent for Instructions editor checks", BASE_INSTRUCTIONS)[
                    "id"
                ]
                detail.navigate(agent_id)
                detail.dismiss_banner_if_present()
                assert detail.get_version_selector_value() == "base"
                _expect_save_discard(form, enabled=False)

            with allure.step("Step 1 — Edit mode, add VERSION-MARKER, Save As Version regression-version"):
                form.click_edit_mode()
                _expect_mode(form, "edit")
                form.append_instructions(f"\n{VERSION_MARKER}")
                _expect_save_discard(form, enabled=True)
                detail.save_as_version(VERSION_NAME, timeout=NAVIGATION_TIMEOUT)
                assert detail.get_version_selector_value() == VERSION_NAME
                form.click_edit_mode()
                expect(form.instructions_input).to_contain_text(VERSION_MARKER, timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 2 — Select base: no VERSION-MARKER in Preview or Edit"):
                detail.select_version_by_name(
                    "base", timeout=UI_ELEMENT_TIMEOUT, convergence_timeout=NAVIGATION_TIMEOUT, attempts=4
                )
                assert detail.get_version_selector_value() == "base"
                _check_both_modes(form, has_marker=False)

            with allure.step("Step 3 — Select regression-version: VERSION-MARKER in Preview and Edit, nothing else"):
                detail.select_version_by_name(
                    VERSION_NAME, timeout=UI_ELEMENT_TIMEOUT, convergence_timeout=NAVIGATION_TIMEOUT, attempts=4
                )
                assert detail.get_version_selector_value() == VERSION_NAME
                _check_both_modes(form, has_marker=True)

            with allure.step("Step 4 — Edit, add DISCARD-MARKER, click Discard: confirmation dialog"):
                form.click_edit_mode()
                _expect_mode(form, "edit")
                form.append_instructions(f"\n{DISCARD_MARKER}")
                _expect_save_discard(form, enabled=True)
                form.click_discard()
                expect(form.discard_confirm_modal).to_contain_text(
                    "Are you sure you want to discard changes?", timeout=UI_ELEMENT_TIMEOUT
                )

            with allure.step("Step 5 — Cancel: dialog closes, draft kept, Save and Discard enabled"):
                form.cancel_discard()
                expect(form.discard_confirm_modal).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
                assert DISCARD_MARKER in form.read_instructions_editor_text()
                _expect_save_discard(form, enabled=True)

            with allure.step("Step 6 — Discard and confirm: reverted, buttons disabled, still in Edit mode"):
                form.click_discard()
                form.confirm_discard()
                _expect_save_discard(form, enabled=False)
                _expect_mode(form, "edit")
                expect(form.instructions_input).not_to_contain_text(DISCARD_MARKER, timeout=UI_ELEMENT_TIMEOUT)
                text = form.read_instructions_editor_text()
                assert DISCARD_MARKER not in text, f"Discard did not revert: {text!r}"
                assert VERSION_MARKER in text and "Base agent instructions." in text

            with allure.step("Step 7 — Delete regression-version: only base remains, nothing discarded stored"):
                detail.delete_open_version_via_menu(timeout=UI_ELEMENT_TIMEOUT)
                page.wait_for_function(detail.VERSION_CONVERGED_JS, arg="base", timeout=NAVIGATION_TIMEOUT)
                detail.open_version_selector()
                assert detail.get_version_option_order() == ["base"]
                page.keyboard.press("Escape")
                assert DISCARD_MARKER not in json.dumps(agent_api.get_agent(agent_id))
        finally:
            with allure.step("Cleanup — delete the created agent"):
                if agent_id:
                    try:
                        agent_api.delete_agent(agent_id)
                    except Exception as exc:
                        logger.warning("Cleanup failed for agent %s: %s", agent_id, exc)
