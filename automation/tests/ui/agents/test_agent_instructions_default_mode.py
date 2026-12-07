"""UI Test for ELITEA-4741 — Agent Instructions default mode: new unsaved agent opens in Edit,
saved agent opens in Preview.

Spec: test-specs/agents/lcritical_agent-instructions-default-mode-new-edit-saved-preview_ELITEA-4741.md

Case-text drift (live product is the contract): the Chat canvas opens Instructions in EDIT while
the agent is still unsaved and flips to PREVIEW only after Save (case Step 10 says Preview on
open). Asserted as observed; clarification raised in the AFS.
"""

import logging
import uuid

import allure
import pytest
from pages.agent_canvas_page import AgentCanvasPage
from pages.agent_form_page import AgentFormPage
from pages.agents_list_page import AgentsListPage
from pages.chat_page import ChatPage
from playwright.sync_api import expect

logger = logging.getLogger("elitea.tests.agents")

pytestmark = [pytest.mark.ui, pytest.mark.agents, pytest.mark.regression]

UI_ELEMENT_TIMEOUT = 10_000
NAVIGATION_TIMEOUT = 15_000

AGENT_DESCRIPTION = "Regression agent for Instructions default mode"
INSTRUCTIONS_MD = """# Regression heading
## Rules
1. First rule
2. Second rule

- Bullet item
- **Bold item** with `inline code`

```text
fenced code line
```

[ELITEA](https://elitea.ai)

| Col A | Col B |
|-------|-------|
| a1    | b1    |"""


def _is_known_noise(msg) -> bool:
    text = msg.text
    url = (msg.location or {}).get("url", "")
    if "403" in text and "secrets/secrets/default" in (text + url):
        return True
    # STAGE2 intermittently rate-limits (HTTP 429) unrelated resource loads; the browser logs them as
    # "Failed to load resource: the server responded with a status of 429 ()". Environmental throttling,
    # not an Instructions-editor / Markdown-render error. Narrow on purpose: every other console error fails.
    if text.startswith("Failed to load resource") and "status of 429" in text:
        return True
    return "Content Security Policy" in text or "Content-Security-Policy" in text


def _expect_rendered_markdown(form: AgentFormPage) -> None:
    preview = form.instructions_preview
    expect(preview).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)
    expect(form.instructions_preview_h1.within(preview)).to_have_text("Regression heading")
    expect(form.instructions_preview_h2.within(preview)).to_have_text("Rules")
    expect(form.instructions_preview_ordered_item.within(preview)).to_have_text(["First rule", "Second rule"])
    expect(form.instructions_preview_bullet_item.within(preview)).to_have_count(2)
    expect(form.instructions_preview_bold.within(preview)).to_have_text("Bold item")
    expect(form.instructions_preview_inline_code.within(preview)).to_have_text("inline code")
    expect(form.instructions_preview_code_block.within(preview)).to_contain_text("fenced code line")
    expect(form.instructions_preview_link.within(preview)).to_have_attribute("href", "https://elitea.ai")
    expect(form.instructions_preview_table_header.within(preview)).to_have_text(["Col A", "Col B"])
    expect(form.instructions_preview_table_cell.within(preview)).to_have_text(["a1", "b1"])
    expect(preview).not_to_contain_text("```")
    expect(preview).not_to_contain_text("## ")


def _expect_mode(form: AgentFormPage, mode: str) -> None:
    edit, preview = form.instructions_edit_mode_button, form.instructions_preview_mode_button
    edit_on, prev_on = ("true", "false") if mode == "edit" else ("false", "true")
    expect(edit).to_have_attribute("aria-pressed", edit_on, timeout=UI_ELEMENT_TIMEOUT)
    expect(preview).to_have_attribute("aria-pressed", prev_on, timeout=UI_ELEMENT_TIMEOUT)
    expect(form.instructions_input).to_have_count(1 if mode == "edit" else 0)
    expect(form.instructions_preview).to_have_count(0 if mode == "edit" else 1)


class TestAgentInstructionsDefaultMode:
    """ELITEA-4741: Instructions default mode (critical)."""

    @pytest.mark.tms("ELITEA-4741")
    @allure.title("Agent Instructions: new unsaved agent opens in Edit, saved agent opens in Preview")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
        "agents/ELITEA-4741_new-unsaved-agent-instructions-open-in-edit-mode-by-default.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p0
    def test_instructions_default_mode_new_edit_saved_preview(self, page, agent_api, context):
        form = AgentFormPage(page)
        agents_list = AgentsListPage(page)
        canvas = AgentCanvasPage(page)
        chat = ChatPage(page)

        suffix = uuid.uuid4().hex[:6]
        name = f"autotest_instr_mode_{suffix}"
        other_name = f"autotest_instr_other_{suffix}"
        agent_id = None
        canvas_agent_id = None
        other_id = None
        console_errors = []
        mutations = []

        def _on_console(msg):
            if msg.type == "error" and not _is_known_noise(msg):
                console_errors.append(msg.text)

        def _on_request(req):
            if req.method in ("POST", "PUT", "PATCH", "DELETE") and "/api/" in req.url:
                mutations.append(f"{req.method} {req.url}")

        page.on("console", _on_console)

        try:
            with allure.step("Setup — a second saved agent exists"):
                other_id = agent_api.create_agent(other_name, "Other agent for ELITEA-4741")["id"]

            with allure.step("Step 1 — Open Agents and click + Agent: the new agent form opens"):
                agents_list.navigate()
                agents_list.click_create_agent()
                form.wait_for_form_load()
                form.dismiss_banner_if_present()
                expect(form.name_input).to_be_visible(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step("Step 2 — Without any click: Edit is active (aria-pressed), Preview is not"):
                _expect_mode(form, "edit")

            with allure.step("Step 3 — Type Markdown straight into the editor (no mode change needed)"):
                form.fill_instructions_markdown(INSTRUCTIONS_MD)
                _expect_mode(form, "edit")
                assert form.read_instructions_editor_text() == INSTRUCTIONS_MD

            with allure.step("Step 4 — Switch to Preview: rendered Markdown, nothing saved"):
                page.on("request", _on_request)
                form.instructions_preview_mode_button.click()
                _expect_mode(form, "preview")
                _expect_rendered_markdown(form)
                assert not mutations, f"Switching mode must not save anything, saw {mutations}"
                assert not agent_api_has_agent(agent_api, name), "Unsaved agent appeared in the Agents list"

            with allure.step("Step 5 — Back to Edit: raw Markdown exactly as typed"):
                form.instructions_edit_mode_button.click()
                _expect_mode(form, "edit")
                assert form.read_instructions_editor_text() == INSTRUCTIONS_MD

            with allure.step("Step 6 — Enter Name and Description, Save: agent created (201)"):
                form.name_input.fill(name)
                form.description_input.fill(AGENT_DESCRIPTION)
                with page.expect_response(
                    lambda r: r.request.method == "POST" and "/applications/prompt_lib/" in r.url
                ) as resp_info:
                    form.save_button.click()
                created = resp_info.value
                assert created.status == 201, f"Agent create POST returned {created.status}"
                agent_id = created.json().get("id")
                assert agent_id, "No agent id in creation response"
                page.remove_listener("request", _on_request)

            with allure.step("Step 7 — Reload: saved agent opens in Preview, rendered as in Step 4"):
                page.wait_for_url(f"**/agents/all/{agent_id}**", timeout=NAVIGATION_TIMEOUT)
                page.reload()
                form.name_input.wait_for(state="visible", timeout=NAVIGATION_TIMEOUT)
                _expect_mode(form, "preview")
                _expect_rendered_markdown(form)

            with allure.step("Step 8 — Click the rendered link: opens a new tab, section stays in Preview"):
                with context.expect_page() as new_page_info:
                    form.instructions_preview_link.within(form.instructions_preview).click()
                popup = new_page_info.value
                popup.close()
                _expect_mode(form, "preview")
                _expect_rendered_markdown(form)

            with allure.step("Step 9 — Open the second agent, then go back: Preview is active"):
                agents_list.navigate()
                agents_list.search_and_wait_for_results(other_name)
                agents_list.select_agent(other_name)
                form.name_input.wait_for(state="visible", timeout=NAVIGATION_TIMEOUT)
                expect(form.name_input).to_have_value(other_name, timeout=UI_ELEMENT_TIMEOUT)
                page.go_back()
                agents_list.wait_for_page_load()
                agents_list.search_and_wait_for_results(name)
                agents_list.select_agent(name)
                form.name_input.wait_for(state="visible", timeout=NAVIGATION_TIMEOUT)
                expect(form.name_input).to_have_value(name, timeout=UI_ELEMENT_TIMEOUT)
                _expect_mode(form, "preview")

            with allure.step("Step 10 — Chat canvas: Edit while unsaved (live contract), Preview after Save"):
                chat.navigate_to_chat()
                chat.wait_for_page_load()
                chat.dismiss_banner_if_present()
                chat.click_create_conversation(timeout=NAVIGATION_TIMEOUT)
                chat.open_create_new_agent_canvas(timeout=NAVIGATION_TIMEOUT)
                canvas.wait_for_open(timeout=UI_ELEMENT_TIMEOUT)
                _expect_mode(form, "edit")
                canvas_name = f"autotest_instr_canvas_{suffix}"
                form.name_input.fill(canvas_name)
                form.description_input.fill(AGENT_DESCRIPTION)
                form.fill_instructions_markdown(INSTRUCTIONS_MD)
                with page.expect_response(
                    lambda r: r.request.method == "POST" and "/applications/prompt_lib/" in r.url
                ) as resp_info:
                    form.save_button.click()
                created = resp_info.value
                assert created.status == 201, f"Canvas agent create POST returned {created.status}"
                canvas_agent_id = created.json().get("id")
                assert canvas_agent_id, "No agent id in canvas creation response"
                expect(canvas.title).to_have_text(canvas_name, timeout=UI_ELEMENT_TIMEOUT)
                _expect_mode(form, "preview")
                _expect_rendered_markdown(form)

            with allure.step("Step 11 — No console errors from the Instructions editor / Markdown render"):
                assert not console_errors, f"Console errors: {console_errors!r}"
        finally:
            with allure.step("Step 12 — Cleanup: delete the created agents"):
                for aid in (agent_id, canvas_agent_id, other_id):
                    if aid:
                        try:
                            agent_api.delete_agent(aid)
                        except Exception as exc:
                            logger.warning("Cleanup failed for agent %s: %s", aid, exc)


def agent_api_has_agent(agent_api, name: str) -> bool:
    """True if an agent with this exact name exists in the project (API list)."""
    listing = agent_api.list_agents()
    rows = listing.get("rows", listing) if isinstance(listing, dict) else listing
    return any(r.get("name") == name for r in rows)
