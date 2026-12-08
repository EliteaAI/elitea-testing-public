"""UI test — Elitea Builder module: single row, tooltip and toggle persistence (ELITEA-5209).

Verifies that the merged "Elitea Builder" module (EL-7383) appears exactly once in the
chat Modules panel, the agent editor Modules dropdown and Settings -> General ->
Default Modules (no Skill Builder / Project Context Builder rows), carries the
documented tooltip, and that toggling it in chat persists a single ``elitea_builder``
key in ``meta.internal_tools`` while other modules stay unchanged.

AFS: test-specs/chat-interface/l1_elitea-builder-single-row-tooltip-toggle-persistence_ELITEA-5209.md

Case-text clarifications (live contract asserted, not the stale case text):
    - Tooltip text now also mentions "and other project settings" (F1); the (i) hover
      icon exists in the agent editor dropdown, the chat panel shows inline text (F2).
    - The stored key is ``elitea_builder`` (not ``internal_mcp``); off stores ``[]`` (F4).
Out of scope here: step 6 (no user without MCP exposure; platform-wide flag) and the
"Toolkits & Indexes internal tools" clause (surface unidentified, F3).
"""

import logging

import allure
import pytest
from pages.agent_detail_page import AgentDetailPage
from pages.chat_page import ChatPage
from pages.project_general_settings_page import ProjectGeneralSettingsPage
from playwright.sync_api import expect

logger = logging.getLogger(__name__)

pytestmark = [pytest.mark.ui, pytest.mark.chat, pytest.mark.p0, pytest.mark.regression]

TIMEOUT = 10_000
NETWORK_TIMEOUT = 15_000
TOAST_TEXT = "Modules configuration updated"
BUILDER_TITLE = "Elitea Builder"
BUILDER_KEY = "elitea_builder"
LEGACY_KEYS = ("skill_builder", "project_context_builder", "internal_mcp")
LEGACY_TITLES = ("Skill Builder", "Project Context Builder", "Agent & Pipeline Builder")
TOOLTIP_TEXT = "Create and edit agents, pipelines, skills, project context and other project settings from the chat."


def _internal_tools(conversation_api, conversation_id: str) -> list[str]:
    meta = conversation_api.get_conversation(int(conversation_id)).get("meta") or {}
    return meta.get("internal_tools") or []


@allure.issue(
    "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/"
    "chat/elitea-builder/ELITEA-5209_elitea-builder-module-ui-and-toggle.md",
    "onetest-ai Test Case link",
)
@pytest.mark.tms("ELITEA-5209")
@allure.title("Elitea Builder module: single row, tooltip and toggle persistence")
def test_elitea_builder_module_single_row_tooltip_persistence(page, conversation_id, conversation_api, agent_id):
    chat = ChatPage(page)

    with allure.step("Step 1 — Chat + > Modules: one Elitea Builder row, no legacy builder rows"):
        chat.navigate_to_chat(conversation_id=conversation_id)
        chat.dismiss_platform_release_banner_if_present()
        chat.open_internal_tools_menu(timeout=NETWORK_TIMEOUT)
        titles = chat.get_module_row_titles()
        assert list(titles.values()).count(BUILDER_TITLE) == 1, f"Expected one '{BUILDER_TITLE}' row, got {titles}"
        assert BUILDER_KEY in titles
        for key in LEGACY_KEYS:
            assert key not in titles, f"Legacy module row '{key}' still rendered: {titles}"
        for legacy in LEGACY_TITLES:
            assert legacy not in titles.values(), f"Legacy row title '{legacy}' still rendered: {titles}"

    with allure.step("Step 4 — Switch Elitea Builder on: GET shows elitea_builder once, no legacy key"):
        # Another module on first, so step 5 can prove other modules are unchanged.
        expect(chat.toast_message).to_have_count(0, timeout=TIMEOUT)
        chat.click_module_toggle("ask_user", timeout=NETWORK_TIMEOUT)
        expect(chat.toast_message).to_have_count(0, timeout=TIMEOUT)
        chat.click_module_toggle(BUILDER_KEY, timeout=NETWORK_TIMEOUT)
        expect(chat.toast_message).to_have_text(TOAST_TEXT, timeout=TIMEOUT)
        assert chat.is_module_toggle_checked(BUILDER_KEY)
        tools = _internal_tools(conversation_api, conversation_id)
        assert tools.count(BUILDER_KEY) == 1, f"Expected '{BUILDER_KEY}' exactly once, got {tools}"
        for key in LEGACY_KEYS:
            assert key not in tools, f"Legacy key '{key}' stored: {tools}"
        assert "ask_user" in tools

    with allure.step("Step 5 — Switch it off: no builder key stored, other modules unchanged"):
        expect(chat.toast_message).to_have_count(0, timeout=TIMEOUT)
        chat.click_module_toggle(BUILDER_KEY, timeout=NETWORK_TIMEOUT)
        expect(chat.toast_message).to_have_text(TOAST_TEXT, timeout=TIMEOUT)
        assert not chat.is_module_toggle_checked(BUILDER_KEY)
        tools = _internal_tools(conversation_api, conversation_id)
        assert BUILDER_KEY not in tools and not any(k in tools for k in LEGACY_KEYS), f"Builder key remains: {tools}"
        assert tools == ["ask_user"], f"Other modules changed: {tools}"
        chat.close_modules_panel(timeout=TIMEOUT)

    with allure.step("Step 2/3 — Agent editor Modules dropdown: one Elitea Builder entry, tooltip on hover"):
        detail = AgentDetailPage(page)
        detail.navigate(agent_id)
        detail.dismiss_platform_release_banner_if_present()
        detail.open_modules_menu(timeout=TIMEOUT)
        keys = detail.module_menu_item_keys()
        assert keys.count(BUILDER_KEY) == 1, f"Expected one Elitea Builder entry, got {keys}"
        for key in LEGACY_KEYS:
            assert key not in keys, f"Legacy entry '{key}' in agent Modules: {keys}"
        row_titles = [t.split("\n")[0].strip() for t in detail.module_menu_item_titles()]
        assert row_titles.count(BUILDER_TITLE) == 1, row_titles
        for legacy in LEGACY_TITLES:
            assert legacy not in row_titles, f"Legacy title '{legacy}' in agent Modules: {row_titles}"
        row = page.locator(detail.MODULES_MENU_ITEM.format(BUILDER_KEY))
        detail.modules_menu_item_info_icon.within(row).hover()
        expect(detail.open_tooltips.filter(has_text=TOOLTIP_TEXT)).to_be_visible(timeout=TIMEOUT)

    with allure.step("Step 3 — Settings > General > Default Modules: one Elitea Builder entry, no legacy"):
        settings = ProjectGeneralSettingsPage(page)
        settings.open_default_modules()
        expect(settings.default_module_title(BUILDER_TITLE)).to_have_count(1, timeout=TIMEOUT)
        for legacy in LEGACY_TITLES:
            expect(settings.default_module_title(legacy)).to_have_count(0, timeout=TIMEOUT)
