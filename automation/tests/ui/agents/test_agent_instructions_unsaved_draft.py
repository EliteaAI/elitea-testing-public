"""UI Test for ELITEA-4742 — Switching Preview and Edit preserves unsaved agent changes
without auto-saving; unsaved-changes warning on reload and on VERSION switch.

Spec: test-specs/agents/lcritical_switching-preview-and-edit-preserves-unsaved-agent-changes_ELITEA-4742.md

Known defect #3198: Cancel in the VERSION-switch unsaved warning wipes the Instructions draft and
clears the dirty state. Step 7's "draft still in the editor" assertions are the CORRECT expected
behaviour, aggregated softly, so this test is RED by design until the product fix ships.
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

SECOND_VERSION = "regression-v2"
MARKER = "REGRESSION-MARKER"
APPENDED = f"\n\n## Added section {MARKER}\n- new bullet item"
INSTRUCTIONS_MD = """# Regression heading
## Rules
1. First rule
2. Second rule

- Bullet item
- **Bold item** with `inline code`"""


def _is_known_noise(msg) -> bool:
    text = msg.text
    url = (msg.location or {}).get("url", "")
    if "403" in text and "secrets/secrets/default" in (text + url):
        return True
    # STAGE2 intermittently rate-limits unrelated resource loads (HTTP 429): environmental.
    if text.startswith("Failed to load resource") and "status of 429" in text:
        return True
    return "Content Security Policy" in text or "Content-Security-Policy" in text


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


class TestAgentInstructionsUnsavedDraft:
    """ELITEA-4742: Preview/Edit keeps the unsaved draft, never auto-saves (critical)."""

    @pytest.mark.tms("ELITEA-4742")
    @allure.title("Agent Instructions: switching Preview and Edit preserves unsaved changes without auto-saving")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "agents/ELITEA-4742_switching-preview-and-edit-preserves-unsaved-agent-changes.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p0
    def test_switching_preview_and_edit_preserves_unsaved_changes(self, page, agent_api):
        form = AgentFormPage(page)
        detail = AgentDetailPage(page)

        name = f"autotest_instr_draft_{uuid.uuid4().hex[:6]}"
        agent_id = None
        console_errors = []
        mutations = []
        dialogs = []
        soft_failures = []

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
            with allure.step("Setup — agent with Instructions and a second version regression-v2; base open"):
                agent_id = agent_api.create_agent(name, "Regression agent for Instructions editor checks", INSTRUCTIONS_MD)[
                    "id"
                ]
                detail.navigate(agent_id)
                detail.dismiss_banner_if_present()
                assert detail.get_version_selector_value() == "base"
                detail.save_as_version(SECOND_VERSION, timeout=NAVIGATION_TIMEOUT)
                detail.select_version_by_name("base", timeout=UI_ELEMENT_TIMEOUT)
                assert detail.get_version_selector_value() == "base"
                _expect_save_discard(form, enabled=False)
                page.on("request", _on_request)

            with allure.step("Step 1 — Switch Instructions to Edit: raw Markdown shown in the editor"):
                form.click_edit_mode()
                _expect_mode(form, "edit")
                before = form.read_instructions_editor_text()
                assert "# Regression heading" in before

            with allure.step("Step 2 — Append the test text: added; Save and Discard enabled"):
                form.append_instructions(APPENDED)
                typed = form.read_instructions_editor_text()
                assert f"## Added section {MARKER}" in typed and "- new bullet item" in typed
                _expect_save_discard(form, enabled=True)

            with allure.step("Step 3 — Preview: heading and list item rendered; Save/Discard still enabled"):
                form.instructions_preview_mode_button.click()
                _expect_mode(form, "preview")
                preview = form.instructions_preview
                expect(form.instructions_preview_h2.within(preview)).to_contain_text(
                    ["Rules", f"Added section {MARKER}"], timeout=UI_ELEMENT_TIMEOUT
                )
                expect(form.instructions_preview_bullet_item.within(preview)).to_contain_text(
                    ["Bullet item", "Bold item", "new bullet item"], timeout=UI_ELEMENT_TIMEOUT
                )
                _expect_save_discard(form, enabled=True)

            with allure.step("Step 4 — Back to Edit: raw Markdown identical to what was typed"):
                form.instructions_edit_mode_button.click()
                _expect_mode(form, "edit")
                assert form.read_instructions_editor_text() == typed

            with allure.step("Step 5 — Preview <-> Edit 5 times: unchanged, nothing duplicated, no errors"):
                for _ in range(5):
                    form.instructions_preview_mode_button.click()
                    _expect_mode(form, "preview")
                    form.instructions_edit_mode_button.click()
                    _expect_mode(form, "edit")
                after = form.read_instructions_editor_text()
                assert after == typed, "Draft changed after repeated mode switches"
                assert after.count(MARKER) == 1, "Marker duplicated"
                assert not console_errors, f"Console errors: {console_errors!r}"

            with allure.step("Step 6 — Reload (F5): beforeunload warning; staying keeps the draft"):
                with page.expect_event("dialog", timeout=UI_ELEMENT_TIMEOUT):
                    page.evaluate("location.reload()")
                assert dialogs[0] == "beforeunload", f"Unexpected dialog type {dialogs[0]!r}"
                _expect_mode(form, "edit")
                assert form.read_instructions_editor_text() == typed, "Draft lost after staying on the page"
                _expect_save_discard(form, enabled=True)

            with allure.step("Step 7 — VERSION switch: warning appears; Cancel keeps base and the draft"):
                detail.pick_version_option(SECOND_VERSION)
                expect(detail.unsaved_modal).to_contain_text("There are unsaved changes", timeout=UI_ELEMENT_TIMEOUT)
                detail.unsaved_modal_cancel_button.click()
                expect(detail.unsaved_modal).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
                assert detail.get_version_selector_value() == "base"
                # Known defect: #3198 — Cancel wipes the draft and clears the dirty state.
                try:
                    expect(form.instructions_input).to_contain_text(MARKER, timeout=3000)
                except AssertionError as exc:
                    soft_failures.append(f"#3198 draft lost after Cancel: {str(exc).splitlines()[0]}")
                try:
                    _expect_save_discard(form, enabled=True)
                except AssertionError as exc:
                    soft_failures.append(f"#3198 dirty state cleared after Cancel: {str(exc).splitlines()[0]}")

            with allure.step("Step 8 — Select regression-v2, Leave; return to base: marker not saved"):
                detail.pick_version_option(SECOND_VERSION)
                # Known defect: #3198 — when Cancel cleared the dirty state (recorded above) the warning cannot
                # reappear; otherwise it MUST, and a missing warning is a real failure, not a skipped branch.
                if any("dirty state cleared" in f for f in soft_failures):
                    soft_failures.append("#3198 unsaved warning not shown on second version switch (dirty cleared)")
                else:
                    expect(detail.unsaved_modal).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
                    detail.unsaved_modal_leave_button.click()
                page.wait_for_function(
                    detail.VERSION_CONVERGED_JS, arg=SECOND_VERSION, timeout=NAVIGATION_TIMEOUT
                )
                expect(detail.unsaved_modal).to_have_count(0, timeout=UI_ELEMENT_TIMEOUT)
                detail.pick_version_option("base")
                page.wait_for_function(detail.VERSION_CONVERGED_JS, arg="base", timeout=NAVIGATION_TIMEOUT)
                form.click_edit_mode()
                assert MARKER not in form.read_instructions_editor_text(), "Draft was saved without clicking Save"
                assert MARKER not in json.dumps(agent_api.get_agent(agent_id)), "Backend holds the unsaved draft"
                assert not mutations, f"Nothing may be saved before the explicit Save, saw {mutations}"
                page.remove_listener("request", _on_request)

            with allure.step("Step 9 — Make the same edit again and Save: Save and Discard disabled"):
                form.append_instructions(APPENDED)
                _expect_save_discard(form, enabled=True)
                with page.expect_response(lambda r: r.request.method == "PUT" and "/application/" in r.url) as info:
                    form.click_save()
                assert info.value.status in (200, 201), f"Save returned {info.value.status}"
                _expect_save_discard(form, enabled=False)

            with allure.step("Step 10 — Reload: the change is shown in Preview and in Edit"):
                page.goto(page.url)
                form.name_input.wait_for(state="visible", timeout=NAVIGATION_TIMEOUT)
                _expect_mode(form, "preview")
                expect(form.instructions_preview_h2.within(form.instructions_preview)).to_contain_text(
                    ["Rules", f"Added section {MARKER}"], timeout=UI_ELEMENT_TIMEOUT
                )
                form.instructions_edit_mode_button.click()
                _expect_mode(form, "edit")
                assert form.read_instructions_editor_text().rstrip().endswith(
                    f"## Added section {MARKER}\n- new bullet item"
                )

            with allure.step("Known defect #3198 — report aggregated soft failures"):
                if soft_failures:
                    pytest.fail("Known defect #3198 (open): " + " | ".join(soft_failures), pytrace=False)
        finally:
            with allure.step("Cleanup — delete the created agent"):
                if agent_id:
                    try:
                        agent_api.delete_agent(agent_id)
                    except Exception as exc:
                        logger.warning("Cleanup failed for agent %s: %s", agent_id, exc)
