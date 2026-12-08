"""Chat page object for Elitea chat interface.

Provides locators and methods for interacting with chat conversations,
message input, participants, and chat settings.
"""

import json
import logging
import re
import time
from playwright.sync_api import Page, expect
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from .base_page import BasePage
from .locator_descriptor import LocatorDescriptor, OptionalLocatorDescriptor, ScopedLocator
from components.mui import Dialog, Popper
from utils.actions import action
from config import settings

logger = logging.getLogger("elitea.pages.chat")


class FeatureNotAvailableError(Exception):
    """Raised when a UI feature is not available in the current UI version."""
    pass


class ChatPage(BasePage):
    """Page object for Elitea chat interface (/chat).

    Handles:
    - Message sending and history
    - Model selection
    - Chat settings and context
    - Sidebar navigation
    - File attachments
    - Message actions (copy, delete, regenerate)

    URL: /chat, /chat/{conversation_id}
    """

    # ------------------------------------------------------------------
    # Message input area
    # ------------------------------------------------------------------

    message_input = LocatorDescriptor(
        testid="chat-message-input",
        fallback=lambda page: page.locator('textarea#standard-multiline-static'),
        description="Main message input textarea. Uses stable ID #standard-multiline-static"
    )

    send_button = LocatorDescriptor(
        testid="chat-send-button",
        fallback=lambda page: page.get_by_role("button", name="send your question"),
        description="Send message button"
    )

    # Re-pointed ELITEA-2197/2200: "chat-attach-button" never existed in
    # EliteaUI src (dead testid, tech debt — the field only "worked" via its
    # now-forbidden `fallback=`). This is the showLabel AttachmentButton
    # instance rendered inside the plus-menu popper
    # (PlusChatButton.jsx's MenuList, `testId="chat-attach-menuitem-button"`)
    # — the one the case's own steps click. Only visible once the popper is
    # open; use open_attach_menuitem() to open the plus menu first.
    attach_files_button = LocatorDescriptor(
        testid="chat-attach-menuitem-button",
        description="'Attach Files' menu item inside the open plus-menu popper.",
    )

    # ------------------------------------------------------------------
    # Mid-turn interjection / message queuing (ELITEA-2875/2876/2877/2878)
    # All testids below are real, on-main, confirmed live 2026-10-16 — see
    # test-specs/chat-interface/_surface.md § Mid-turn interjection.
    # Gated by the project-tier `midturn_injection_enabled` module-settings
    # flag (fixtures.data_fixtures.midturn_injection_enabled) — none of these
    # elements render at all while the feature is off for the project.
    # ------------------------------------------------------------------

    interjection_composer = LocatorDescriptor(
        testid="interjection-composer",
        description=(
            "Composer wrapper present ONLY while `isStreaming && isInjectable` "
            "(UserInput.jsx) — appears once the running turn reports it is "
            "listening, NOT the instant Send is clicked. There is a "
            "'Waking the agent…'/early-stream window before (and after) it "
            "where this is absent — never assert interjectability from a "
            "loading indicator alone, wait for this testid instead."
        ),
    )

    chat_inject_button = LocatorDescriptor(
        testid="chat-inject-button",
        description=(
            "Send-to-running-agent icon, alongside the Stop icon, once "
            "interjection_composer is present. Disabled while the composer "
            "is empty (UserInput.jsx `disabled={!question.trim()}`)."
        ),
    )

    interjection_queue_area = LocatorDescriptor(
        testid="interjection-queue-area",
        description=(
            "Pending-injection queue container (PendingInjectionList.jsx). "
            "Only rendered while `pendingInjections.length > 0` — it UNMOUNTS "
            "entirely (not merely empties) once the queue drains to 0; assert "
            "absence via `.count() == 0`, not a '0 remaining' text read."
        ),
    )

    interjection_queue_label = LocatorDescriptor(
        testid="interjection-queue-label",
        description=(
            "Queue count label inside interjection_queue_area. Exact live "
            "text is 'Waiting messages – {N}' (EN DASH, confirmed live "
            "PendingInjectionList.jsx) — not the hyphen/middot some case text "
            "paraphrases use; assert the literal en-dash string."
        ),
    )

    interjection_queue_item = LocatorDescriptor(
        testid="interjection-queue-item",
        description=(
            "One per queued interjection (PendingInjectionItem.jsx), in "
            "submission order (ChatBox.jsx's `stopQueueRef` always appends "
            "to the tail). `.nth(i)` here enumerates a count-verified set in "
            "submission order, not a positional pick."
        ),
    )

    interjection_queue_remove_button = LocatorDescriptor(
        testid="interjection-queue-remove",
        description=(
            "Per-queued-item remove/delete icon. Only rendered while "
            "`!item.inFlight` — hidden for the head-of-queue item currently "
            "being sent (PendingInjectionItem.jsx)."
        ),
    )

    # Substring-match testid selector for "does this queue item carry ANY
    # attachment-related element" (ELITEA-2877) — same sanctioned
    # testid-rung-constant idiom as CHAT_ATTACHMENT_CHIP_PREFIX above.
    # PendingInjectionItem.jsx only ever renders the item's text (confirmed
    # live/source-read) — there is no attach-while-queued path at all, so
    # this should always resolve to 0 for a plain-text interjection.
    INTERJECTION_QUEUE_ITEM_ATTACHMENT_SELECTOR = '[data-testid*="attachment"]'

    # Stop control — NO testid, NO forwarded accessible name exists today
    # (UserInput.jsx: a bare icon `BaseBtn` wrapped only in a `Tooltip` whose
    # title "Stop generating" is not wired as an aria-label). Confirmed via
    # source read + live DOM walk 2026-10-16/17 (ELITEA-2878 implementation):
    # the Stop button and the inject button share one `sendButtonContainer`
    # row, each in its OWN sibling `Box`; the inject button is the only
    # stable, uniquely-testid'd anchor in that row, so this is scoped
    # relative to it (two ancestor hops to its `sendButtonContainer` Box,
    # then the one preceding-sibling Box that contains NO testid'd
    # descendant — the Stop button's own container; the Attach-Files Box
    # earlier in the row DOES contain a testid'd descendant and is excluded
    # by the predicate) — the standard "scope to a declared parent" ladder
    # technique for a 2-button row, not a positional pick on an arbitrary
    # list. `testid needed: chat-stop-button` on the Stop `BaseBtn` in
    # UserInput.jsx — flagged for the migrator (this case's own executed
    # path, test-specs AFS Concrete Handles table).
    STOP_BUTTON = ScopedLocator(
        xpath="../../preceding-sibling::div[not(.//*[@data-testid])]//button",
        suggested_testid="chat-stop-button",
        description=(
            "Stop-generation icon button, resolved relative to "
            "chat_inject_button's own sendButtonContainer Box (two ancestor "
            "hops) -> the one preceding sibling Box with no testid'd "
            "descendant (excludes the Attach-Files Box earlier in the same "
            "footer row). Only present while streaming (same `!isStreaming "
            "|| isUploadingAttachments` branch as chat_inject_button's "
            "parent). xpath= used because rungs 1-4 all fail: no testid, no "
            "accessible name (Tooltip title isn't forwarded as aria-label), "
            "no stable label/css distinguishing it from any other icon "
            "button in the composer footer."
        ),
    )

    COMPOSER_STOP_BUTTON = ScopedLocator(
        xpath=(
            "//*[@data-testid='chat-input']/ancestor::*"
            "[not(.//ul)]"
            "//button[not(@aria-label) and not(@data-testid) and not(normalize-space()) and .//*[local-name()='svg']]"
        ),
        suggested_testid="chat-stop-button",
        description=(
            "Stop-generation icon button next to 'Agent is running…' (UserInput.jsx BaseBtn + StopIcon). Unlike "
            "chat_inject_button it is shown for every streaming run, injectable or not. xpath because rungs 1-4 "
            "fail: icon-only, no aria-label (Tooltip title not forwarded), no testid. Resolved among the ancestors "
            "of the composer input that do not contain the messages list (`ul`), i.e. only the composer box, as an "
            "unlabelled, testid-less, text-less svg button."
        ),
    )

    # AI-authored message marker — resolved inside a messages_container <li>
    # (ELITEA-2876/2878). AI messages render <BrandLogo> as <img alt="Elitea">
    # in their header (ApplicationAnswerHeader.jsx); user messages render a
    # <UserAvatar> initials circle instead, with no <img alt="Elitea">
    # descendant — confirmed live 2026-10-16/17. css= (not testid=): no
    # data-testid exists on this element on DEV; the alt text is the
    # library's own stable public contract on the <img>, not a generated
    # MUI class, so it is a legitimate css= rung.
    AI_MESSAGE_LOGO = ScopedLocator(
        css='img[alt="Elitea"]',
        suggested_testid="chat-message-ai-author-marker",
        description=(
            "BrandLogo <img alt='Elitea'> inside an AI-authored message's "
            "header — presence distinguishes an AI message from a "
            "user-authored one (UserAvatar renders no such <img>)."
        ),
    )

    # Toggle switch inside a plus-menu participant row (toolkit / MCP items,
    # ELITEA-2455) — resolved within the row locator. role=switch is the MUI
    # Switch's own ARIA contract; no testid on DEV.
    PARTICIPANT_MENU_ITEM_SWITCH = ScopedLocator(
        role="switch",
        suggested_testid="chat-plus-menu-participant-switch",
        description="Toggle switch within a toolkit/MCP participant row of the plus menu.",
    )

    # ------------------------------------------------------------------
    # Sidebar / drawer
    # ------------------------------------------------------------------

    sidebar_toggle = LocatorDescriptor(
        testid="sidebar-toggle",
        fallback=lambda page: page.get_by_role("button", name="open drawer"),
        description="Sidebar toggle button"
    )

    create_conversation_button = LocatorDescriptor(
        testid="sidebar-new-chat-button",
        description=(
            "+Chat / +Conversation button in the top sidebar nav. Disabled while "
            "a new blank conversation is open and unsent; re-enables immediately "
            "on Send. (ELITEA-2090)"
        ),
    )

    search_conversations_input = LocatorDescriptor(
        testid="conversation-search-input",
        fallback=lambda page: page.locator('input[placeholder="Search conversations..."]'),
        description="Search conversations input field in sidebar"
    )

    search_conversations_clear_button = LocatorDescriptor(
        testid="conversation-search-clear-button",
        description=(
            "Clear/X icon button next to the search input (ELITEA-2162 — "
            "testid added, EliteaAI/EliteaUI@386245c9, Conversations.jsx "
            "~L686). Renders whenever the search bar is active, alongside "
            "search_conversations_input."
        ),
    )

    # Search no-results empty state (ELITEA-2163). Rendered by ChatHistory.jsx inside the sidebar
    # chats list when an active search matches nothing.
    sidebar_chats_list = LocatorDescriptor(
        testid="sidebar-chats-list",
        description="Sidebar chats list container; holds the search empty-state texts.",
    )

    SEARCH_NO_RESULTS_TEXT = ScopedLocator(
        xpath=".//span[normalize-space()='No chats found']",
        suggested_testid="chat-search-no-results-text",
        description=(
            "Empty-state headline in the sidebar chats list for a non-matching search. Plain <span> "
            "(non-interactive: no role/label), no testid, no stable css attribute, so rungs 1-4 fail."
        ),
    )

    SEARCH_NO_RESULTS_HINT = ScopedLocator(
        xpath=".//span[normalize-space()='Try adjusting your search terms']",
        suggested_testid="chat-search-no-results-hint",
        description=(
            "Empty-state sub-line under the headline; plain <span>, no testid/role/label/stable css, "
            "so rungs 1-4 fail."
        ),
    )

    # ------------------------------------------------------------------
    # Project selector (ELITEA-2095)
    # ------------------------------------------------------------------
    # The role=combobox trigger showing "Project: {name}" in the sidebar.
    # Realized as ``project-selector-trigger-combobox`` on the actual
    # interactive node: SidebarProjectSelect.jsx wires a base
    # data-testid="project-selector-trigger" onto its shared ProjectSelect ->
    # SingleSelect component, which auto-suffixes "-combobox" onto the
    # role=combobox node via SelectDisplayProps (SingleSelect.jsx's existing,
    # pre-established convention — declared improvisation, see PR description
    # for ELITEA-2095: no sanctioned shape for a bare, non-suffixed trigger
    # testid on this shared component).
    project_selector_trigger = LocatorDescriptor(
        testid="project-selector-trigger-combobox",
        description=(
            "Sidebar project selector combobox trigger. Click opens the "
            "project dropdown."
        ),
    )

    # ------------------------------------------------------------------
    # Model selector
    # ------------------------------------------------------------------

    model_selector = LocatorDescriptor(
        testid="model-selector-button",
        fallback=lambda page: page.locator('[class*="model"], button:has-text("GPT"), button:has-text("Claude")'),
        description="Model selector dropdown button"
    )

    # ------------------------------------------------------------------
    # Chat actions
    # ------------------------------------------------------------------

    # ------------------------------------------------------------------
    # Context Budget panel (right sidebar, visible after first message)
    # LOCATOR NOTE: The panel has no data-testid. Located by its heading
    # text "Context Budget" which is stable in the DOM structure:
    #   generic > generic > "Context Budget" + info icon
    #             generic > "22 / 64 000 tokens" + percentage
    #             generic > Strategy / Messages / Summaries rows
    # ------------------------------------------------------------------

    context_budget_panel = LocatorDescriptor(
        testid="context-budget-panel",
        fallback=lambda page: page.locator('main').get_by_text("Context Budget").locator("xpath=ancestor::div[2]"),
        description=(
            "Context Budget panel in the right sidebar. "
            "Appears only after at least one message has been sent."
        ),
    )

    context_budget_tokens_display = LocatorDescriptor(
        testid="context-budget-tokens",
        fallback=lambda page: page.locator('main').get_by_text("Context Budget").locator("xpath=ancestor::div[3]").locator("div").nth(1),
        description=(
            "Token usage display inside Context Budget panel. "
            "Shows text like '22 / 64 000 tokens'."
        ),
    )

    context_window_mode_balanced_tab = LocatorDescriptor(
        testid="context-window-mode-balanced",
        description=(
            "'Balanced · <size>' toggle button of the Context management widget "
            "(ContextWindowModeSelector.jsx). State: aria-pressed."
        ),
    )

    context_window_mode_full_tab = LocatorDescriptor(
        testid="context-window-mode-full",
        description=(
            "'Full · <size>' toggle button of the Context management widget "
            "(ContextWindowModeSelector.jsx). State: aria-pressed."
        ),
    )

    context_budget_messages_count = LocatorDescriptor(
        testid="context-budget-messages-count",
        description="Messages counter value inside the Context Budget panel (e.g. '4').",
    )

    context_budget_summaries_count = LocatorDescriptor(
        testid="context-budget-summaries-count",
        description="Summaries counter value inside the Context Budget panel (e.g. '0').",
    )

    edit_context_button = LocatorDescriptor(
        testid="context-budget-edit-button",
        description=(
            "Edit context settings button in the right panel Context Budget "
            "section (ContextBudgetHeader.jsx). Testid renamed for ELITEA-2218 "
            "— the previous 'context-settings-button' testid this field pointed "
            "at no longer exists anywhere in EliteaUI source (confirmed via a "
            "fresh 'git grep', zero hits): the panel was refactored into "
            "ContextBudgetExpanded/ContextBudgetHeader/ContextBudgetCompact "
            "since this field was last verified, dropping the old testid. The "
            "'fallback=' this field carried is also removed — dead code per "
            "policy, and the role-based fallback text ('Edit context settings') "
            "is itself unstable (surfaces as a Tooltip title, not an accessible "
            "name)."
        ),
    )

    context_budget_warning_icon = LocatorDescriptor(
        testid="context-budget-warning-icon",
        description=(
            "Attention/warning icon next to the token-usage percentage, shown "
            "ONLY once utilization reaches 100% (ContextBudgetProgress.jsx's "
            "``isHighUtilization``, threshold = ``HIGH_UTILIZATION_THRESHOLD: 1`` "
            "i.e. 100%). Conditionally rendered (not present in the DOM at all "
            "below the threshold) — assert absence via ``.count() == 0`` before, "
            "presence via ``.wait_for(state='visible')`` once the max is reached. "
            "Testid added for ELITEA-2218 (previously no handle existed)."
        ),
    )

    # ------------------------------------------------------------------
    # "Edit context settings" dialog (ContextStrategyModalContent) — testids
    # added for ELITEA-2218 (none of this dialog's fields/Save button had a
    # data-testid before). Distinct handles from the global Settings > Memory
    # page's (autosave-broken, #1129) fields — this dialog has its own
    # explicit Save button / submitForm(), a different code path.
    # ------------------------------------------------------------------

    context_modal_max_tokens_input = LocatorDescriptor(
        testid="context-modal-max-tokens-input",
        description=(
            "Max Context Tokens numeric input inside the 'Edit context settings' "
            "dialog (ContextStrategyTokenManagement.jsx). Type text via "
            "press_sequentially(), not fill() — MUI/React onChange requirement."
        ),
    )

    context_modal_target_summary_tokens_input = LocatorDescriptor(
        testid="context-modal-target-summary-tokens-input",
        description=(
            "Target Summary Tokens numeric input inside the 'Edit context "
            "settings' dialog (ContextStrategySummarization.jsx). Must stay "
            "below Max Context Tokens (form validation: 'less-than-max-context')."
        ),
    )

    context_modal_preserve_recent_input = LocatorDescriptor(
        testid="context-modal-preserve-recent-input",
        description=(
            "Preserve Recent Messages numeric input inside the 'Edit context "
            "settings' dialog (ContextStrategyTokenManagement.jsx). Forcing "
            "this LOW (project MIN=1) is what makes the post-summarization "
            "Messages counter drop observable/provable — otherwise enough "
            "raw recent messages stay un-summarized to keep the total high "
            "regardless of summarization actually running."
        ),
    )

    context_modal_save_button = LocatorDescriptor(
        testid="context-modal-save-button",
        description=(
            "Save button in the 'Edit context settings' dialog "
            "(ContextStrategyModalContent.jsx) — submits via Formik's "
            "submitForm(); disabled until the form is dirty + valid. Saving "
            "does NOT auto-close the dialog (no onClose call in the submit "
            "handler) — close explicitly (e.g. Escape key) afterward."
        ),
    )

    plus_menu_button = LocatorDescriptor(
        testid="plus-menu-button",
        fallback=lambda page: page.get_by_role("button", name="plus menu"),
        description="Plus menu button - entry point for adding participants, internal tools, and attachments"
    )

    # ------------------------------------------------------------------
    # File attachments — chip list + overflow (ELITEA-2197/2200)
    # ------------------------------------------------------------------
    # FileList.jsx per-item chip, dynamic by render index (0-based, stable
    # within one attach sequence). ELITEA-2197/2200 add-data-testid addition.
    CHAT_ATTACHMENT_CHIP = '[data-testid="chat-attachment-chip-{}"]'
    # Prefix match for "how many visible chips are rendered" — same
    # shared-suffix counting precedent as PLUS_MENU_ITEM_SUFFIX below.
    CHAT_ATTACHMENT_CHIP_PREFIX = '[data-testid^="chat-attachment-chip-"]'

    chat_attachment_overflow_button = LocatorDescriptor(
        testid="chat-attachment-overflow-button",
        description="'+N' overflow control in FileList.jsx; rendered only when hiddenAttachments.length > 0.",
    )

    # Per-hidden-attachment item inside the opened overflow Menu, dynamic by
    # actualIndex = maxItemsToShow + index. The Menu is NOT keepMounted —
    # items exist in the DOM only while it's open. ELITEA-2197/2200 addition.
    CHAT_ATTACHMENT_OVERFLOW_ITEM = '[data-testid="chat-attachment-overflow-item-{}"]'
    CHAT_ATTACHMENT_OVERFLOW_ITEM_PREFIX = '[data-testid^="chat-attachment-overflow-item-"]'

    internal_tools_menuitem = LocatorDescriptor(
        testid="internal-tools-menuitem",
        description=(
            "Modules menuitem inside plus menu dropdown (formerly Internal "
            "Tools). Switched from a raw role/text locator to this "
            "pre-existing on-main testid (ELITEA-2162) — same-element "
            "conditional pair, shape (a) per canon ruling #277 (only the "
            "used branch is named; PlusChatButton.jsx's EXPANDABLE_ITEMS "
            "entry). HOVER (not click) reveals the submenu, same mechanism "
            "as agents_menuitem below."
        ),
    )

    # Legacy locator - kept for backward compatibility but no longer works
    internal_tools_toggle = LocatorDescriptor(
        testid="internal-tools-toggle",
        fallback=lambda page: page.locator('button[aria-label="enable internal tools"]'),
        description="DEPRECATED: Internal tools toggle button (moved to plus menu in v2.0.3)"
    )

    # ------------------------------------------------------------------
    # Modules panel toggle switches (ELITEA-2162) — 8 fixed tool keys wired
    # in PlusChatButton.jsx's renderSubmenuContent() (originally 7; "Ask
    # User"/ask_user added to the live product after ELITEA-2162's
    # analysis — see MODULE_TOGGLE_ORDER note, ELITEA-2464); testid first
    # added in EliteaAI/EliteaUI@386245c9 via inputProps, which MUI v7's
    # <Switch> silently drops (resolved 0 elements) — the working
    # implementation is EliteaAI/EliteaUI@e22e9881, which moves the testid
    # to slotProps.input. Cherry-pick e22e9881 (not 386245c9 alone) for
    # this testid to render. Template per the dynamic-testid convention
    # (.agents/testing.md § Locator policy). Stable keys confirmed live against
    # src/[fsd]/shared/lib/constants/internalTools.constants.js.
    # ------------------------------------------------------------------
    MODULES_TOGGLE_SWITCH = '[data-testid="modules-toggle-{}"]'
    MODULES_TOGGLE_SWITCH_PREFIX = '[data-testid^="modules-toggle-"]'
    MODULES_ROW_PREFIX = '[data-testid^="modules-row-"]'

    # (tool_key, accessible name) — DOM/case order, live-confirmed. "ask_user"
    # ("Ask User") added 2026-08-07 (ELITEA-2464 exploration) — live product
    # change post-dating ELITEA-2162's original 7-entry analysis (2026-08-03);
    # see EliteaAI/elitea-testing-public#1293. EL-6540 (EliteaAI/EliteaUI@79fd2a55)
    # then renamed "Image creation"/"Agents & Pipeline Builder"/"Smart Tool
    # Selection", moved ask_user before planner, and added skill_builder +
    # project_context_builder (rendered when MCP is visible — DEV/stage2 show
    # all 10, confirmed in CI screenshots 2026-10-05).
    MODULE_TOGGLE_ORDER = (
        ("image_generation", "Image Creation"),
        ("data_analysis", "Data Analysis"),
        ("internal_mcp", "Agent & Pipeline Builder"),
        ("skill_builder", "Skill Builder"),
        ("project_context_builder", "Project Context Builder"),
        ("ask_user", "Ask User"),
        ("planner", "Planner"),
        ("pyodide", "Python Sandbox"),
        ("swarm", "Swarm Mode"),
        ("lazy_tools_mode", "Smart Tools Selection"),
    )

    # ------------------------------------------------------------------
    # "+" menu -> Agents submenu -> "+ Create New Agent" (ELITEA-2166)
    # ------------------------------------------------------------------

    agents_menuitem = LocatorDescriptor(
        testid="agents-menuitem",
        description=(
            "'Agents' menuitem inside the plus-menu dropdown. HOVER (not "
            "click) reveals the Agents submenu — PlusChatButton.jsx wires "
            "submenu reveal via onMouseEnter, same mechanism as "
            "internal_tools_menuitem above."
        ),
    )

    agents_create_new_button = LocatorDescriptor(
        testid="agents-create-new-button",
        description=(
            "'+ Create New Agent' item inside the Agents submenu. "
            "ELITEA-2166 add-data-testid addition to PlusChatSubmenu.jsx's "
            "showCreateNew MenuItem, templated ${sectionKey}-create-new-button "
            "(sectionKey='agents' for this submenu)."
        ),
    )

    invite_users_menuitem = LocatorDescriptor(
        testid="invite-users-menuitem",
        description=(
            "'Invite Users' menuitem inside the plus-menu dropdown. Only "
            "rendered for Team projects (PlusChatButton.jsx's "
            "!isPrivateProject guard) — absent entirely (not merely "
            "disabled) for Private projects. ELITEA-2166 add-data-testid "
            "addition — the item previously carried no testid at all, "
            "which blocked a testid-only 'is absent for Private projects' "
            "assertion."
        ),
    )

    # ------------------------------------------------------------------
    # "+" menu -> Pipelines submenu -> "+ Create New Pipeline" (ELITEA-2079)
    # ------------------------------------------------------------------

    pipelines_menuitem = LocatorDescriptor(
        testid="pipelines-menuitem",
        description=(
            "'Pipelines' entry inside the plus-menu dropdown. HOVER (not "
            "click) reveals the Pipelines submenu — PlusChatButton.jsx's "
            "EXPANDABLE_ITEMS static config, same onMouseEnter mechanism "
            "as agents_menuitem/mcps_menuitem."
        ),
    )

    pipelines_create_new_button = LocatorDescriptor(
        testid="pipelines-create-new-button",
        description=(
            "'+ Create New Pipeline' item inside the Pipelines submenu. "
            "Same generic PlusChatSubmenu.jsx showCreateNew MenuItem "
            "already used by agents_create_new_button, templated "
            "${sectionKey}-create-new-button (sectionKey='pipelines')."
        ),
    )

    mcps_create_new_button = LocatorDescriptor(
        testid="mcps-create-new-button",
        description=(
            "'+ Create New MCP' item inside the MCPs submenu (ELITEA-2085) "
            "— same generic PlusChatSubmenu.jsx showCreateNew MenuItem as "
            "agents_create_new_button/pipelines_create_new_button, "
            "templated ${sectionKey}-create-new-button (sectionKey='mcps')."
        ),
    )

    # ------------------------------------------------------------------
    # In-message table/diagram edit-canvas entry points (ELITEA-2086/2088)
    # ------------------------------------------------------------------

    table_edit_button = LocatorDescriptor(
        testid="chat-table-edit-button",
        description=(
            "Pencil/edit icon in the toolbar above an AI-generated "
            "Markdown table (MarkdownTableBlock.jsx) — opens the table "
            "edit canvas. Page-wide: correct as long as a test only has "
            "one editable table on screen."
        ),
    )

    diagram_edit_button = LocatorDescriptor(
        testid="chat-diagram-edit-button",
        description=(
            "Pencil/edit icon in the toolbar above an AI-generated "
            "Mermaid diagram (MermaidCodeBlock.jsx) — opens the diagram "
            "edit canvas. Page-wide: correct as long as a test only has "
            "one editable diagram on screen."
        ),
    )

    # Suffix-match template counting every top-level plus-menu item
    # currently rendered — same convention as CONVERSATION_MENU_ITEM_PREFIX
    # below. Safe to query page-wide: MUI Poppers in this codebase unmount
    # their contents while closed, so only whichever menu is actually open
    # contributes matches.
    PLUS_MENU_ITEM_SUFFIX = '[data-testid$="-menuitem"]'

    # ------------------------------------------------------------------
    # Composer version-selector trigger (ELITEA-2166)
    # ------------------------------------------------------------------
    # NOT the same element as AgentDetailPage's "agent-version-selector-
    # trigger" (a different component, ApplicationVersionSelect.jsx,
    # rendered on the agent detail page's own tab bar) — this is the
    # composer's OWN version button, rendered by VersionSelector.jsx
    # (chat/ui/chat-input), which carried no testid until this case.
    # Declared improvisation (canon gap): see PR description.
    chat_version_selector_trigger = LocatorDescriptor(
        testid="chat-version-selector-trigger",
        description=(
            "Composer's version-selector button, shown once an agent/"
            "pipeline participant with versions is active (e.g. text "
            "'base')."
        ),
    )

    # ------------------------------------------------------------------
    # Message actions
    # ------------------------------------------------------------------

    copy_message_button = LocatorDescriptor(
        testid="message-copy-button",
        fallback=lambda page: page.locator('button[aria-label="Copy to clipboard"]'),
        description="Copy message to clipboard button"
    )

    regenerate_button = LocatorDescriptor(
        testid="message-regenerate-button",
        fallback=lambda page: page.get_by_role("button", name="Regenerate"),
        description="Regenerate AI response button"
    )

    # ELITEA-2181: new fields, deliberately NOT reusing copy_message_button /
    # regenerate_button above — both point at testids ("message-copy-button",
    # "message-regenerate-button") that do not exist in source (pre-existing
    # tech debt, kept via their ``fallback=`` role/aria-label lookups; left
    # untouched here). These use the real, confirmed-live testids added for
    # this case (`chat-copy-button`, `chat-regenerate-button`) with no
    # fallback, per the testid-only locator policy.
    copy_action_button = LocatorDescriptor(
        testid="chat-copy-button",
        description="Copy-to-clipboard icon on a completed AI message (hover-revealed)."
    )

    # DEV split the single copy icon into "Copy markdown" / "Copy text"
    # (ApplicationAnswerActions.jsx); ``chat-copy-button`` is gone from DEV.
    copy_markdown_action_button = LocatorDescriptor(
        testid="chat-copy-markdown-button",
        description="Copy-as-markdown icon on a completed AI message (hover-revealed).",
    )

    copy_text_action_button = LocatorDescriptor(
        testid="chat-copy-text-button",
        description="Copy-as-text icon on a completed AI message (hover-revealed).",
    )

    # Same split on the user's own message (UserMessage.jsx, EL-5838). Before
    # the split the user-message copy icon carried no testid at all.
    user_copy_markdown_action_button = LocatorDescriptor(
        testid="user-message-copy-markdown-button",
        description="Copy-as-markdown icon on a user message (hover-revealed).",
    )

    regenerate_action_button = LocatorDescriptor(
        testid="chat-regenerate-button",
        description=(
            "Regenerate icon on a completed AI message (hover-revealed). Prior to "
            "ELITEA-2181 this element had neither a testid nor an aria-label."
        )
    )

    delete_action_button = LocatorDescriptor(
        testid="chat-delete-button",
        description=(
            "Delete icon on a completed AI message (hover-revealed). The existing "
            "testid was on-main already; ``delete_message()`` locates it "
            "positionally (tech debt, untouched) — this field lets new assertions "
            "use the testid directly."
        )
    )

    # ------------------------------------------------------------------
    # Voice / TTS Controls
    # ------------------------------------------------------------------
    # VoiceMiniPlayer appears in chat only when Read-out and Voice mode
    # features are activated. By default it should NOT be visible.

    voice_mini_player = OptionalLocatorDescriptor(
        testid="chat-voice-mini-player",
        description="Voice mini player container. Only visible when voice features activated."
    )

    voice_play_stop_button = LocatorDescriptor(
        testid="chat-voice-play-stop-button",
        description="Play/Stop button in voice mini player"
    )

    voice_settings_button = LocatorDescriptor(
        testid="chat-voice-settings-button",
        description="Voice settings button in voice mini player"
    )

    read_out_button = LocatorDescriptor(
        testid="chat-read-out-button",
        description="Read out (speaker) button on AI messages to start TTS"
    )

    # ------------------------------------------------------------------
    # Messages
    # ------------------------------------------------------------------
    # The chat UI renders all messages (user + AI) as
    # <li class="MuiListItem-root"> inside a <ul class="MuiList-root">.
    # This is consistent across regular chat, agent-participant chat,
    # and embedded chat.

    messages_list = LocatorDescriptor(
        testid="chat-message-list",
        fallback=lambda page: page.locator('main'),
        description="Main messages list container"
    )

    messages_container = LocatorDescriptor(
        testid="chat-message-item",
        fallback=lambda page: page.locator('main ul.MuiList-root > li.MuiListItem-root'),
        description="Individual message items (user + AI)"
    )

    # An AI-generated Markdown table's rendered (non-edit) form
    # (MarkdownTableBlock.jsx) — headers/rows are fully dynamic AI content
    # with no stable per-cell identity to testid, so read via raw CSS
    # scoped inside the testid-anchored messages_container, same idiom as
    # _extract_message_body's own p/li scoping below (ELITEA-2086/2087).
    RENDERED_TABLE_HEADER_CELL = "table thead th"
    RENDERED_TABLE_ROW = "table tbody tr"
    RENDERED_TABLE_CELL = "td"
    # Fenced code blocks (``` ... ```) rendered by react-markdown inside an AI
    # message — third-party markdown output, no testid possible (permanent css rung).
    # Declared improvisation (third-party markdown output, #579 exception).
    RENDERED_CODE_BLOCK = "pre"

    diagram_svg_container = LocatorDescriptor(
        testid="chat-mermaid-diagram-svg-container",
        description=(
            "Wrapping Box MermaidDiagramOutput/DiagramOutput.jsx renders "
            "the Mermaid-library SVG into. Shared between the "
            "conversation-view diagram and the canvas's live preview — "
            "only one is ever mounted at a time (the conversation copy is "
            "swapped for EditingPlaceholder while the canvas is open), so "
            "a single testid is safe (ELITEA-2088)."
        ),
    )

    # Sanctioned #579 exception (third-party widget subtree — the SVG
    # itself is Mermaid.js-rendered, not app JSX) — scoped raw selectors
    # (standard Mermaid CSS classes) as children of diagram_svg_container.
    MERMAID_NODE = ".node"
    # NOT ".edgePath" (that's the group WRAPPER, <g class="edgePaths">,
    # plural) — the individual edge <path> elements carry class
    # "flowchart-link" (confirmed live, ELITEA-2088 implementer
    # exploration: mermaid 11.16.0's actual per-edge class list is
    # "edge-thickness-normal edge-pattern-solid ... flowchart-link").
    MERMAID_EDGE = ".flowchart-link"

    # The actual overflow-y:scroll SimpleBar content-wrapper wrapping
    # chat-message-list (confirmed live: sits 2 DOM levels above the
    # chat-message-list <ul>). Use to assert genuine scrollability
    # (scrollHeight > clientHeight) and to drive a real scroll interaction —
    # a CSS-overflow check alone doesn't prove a user can actually scroll.
    chat_messages_scroll_container = LocatorDescriptor(
        testid="chat-messages-scroll-container",
        description="Scrollable messages region (SimpleBar content-wrapper).",
    )

    # ------------------------------------------------------------------
    # In-progress answer widget (ELITEA-2181 — streaming response display)
    # ------------------------------------------------------------------
    # RotatingMessages.jsx placeholder, ApplicationThinkView.jsx/ActionView.jsx
    # accordion + chip + pause-scroll toggle. All four testids were added for
    # this case (previously had no stable handle at all); confirmed live on
    # ``automation/testids`` before wiring.

    answer_loading_placeholder = LocatorDescriptor(
        testid="chat-answer-loading-placeholder",
        description=(
            "Pre-content RotatingMessages placeholder shown while the AI answer "
            "is loading and no content has arrived yet. Text cycles through 9 "
            "known phrases every ~2s — assert presence of the element, never a "
            "specific phrase."
        )
    )

    answer_thought_accordion = LocatorDescriptor(
        testid="chat-answer-thought-accordion",
        description=(
            "'Thought for <n> secs' reasoning/tool accordion header (renders once "
            "content starts streaming). Scoping parent for the model chip and the "
            "Pause/Resume-scroll toggle."
        )
    )

    answer_model_chip = LocatorDescriptor(
        testid="chat-answer-model-chip",
        description=(
            "Model-name chip (e.g. 'Anthropic Claude 4.5 Sonnet') inside the "
            "Thought accordion's chip row. Only named on ActionView.jsx's chip "
            "when toolkitType == 'model' (canon ruling #277 shape (a) — the "
            "shared component's other chip kinds stay unnamed)."
        )
    )

    answer_pause_scroll_toggle = LocatorDescriptor(
        testid="chat-answer-pause-scroll-toggle",
        description=(
            "'Pause scroll' / 'Resume scroll' toggle scoped to the Thought "
            "accordion (NOT a bubble/page-level control — CLARIFICATION issue "
            "#1100). Label flips in place; same element throughout."
        )
    )

    answer_tool_chip = LocatorDescriptor(
        testid="chat-answer-tool-chip",
        description=(
            "Toolkit/tool-call chip inside the Thought accordion's chip row "
            "(ActionView.jsx's model/tool ternary, else-branch — canon ruling "
            "#277 shape (b): both branches named since ELITEA-2212/2215 assert "
            "presence + text and ELITEA-2213 asserts absence on its own "
            "executed path). Text is '{toolkit_name}: {tool_name}'."
        )
    )

    # Chat-area conversation-starter tile (NewConversationView.jsx's call site
    # onto the shared EllipsisTextWithTooltip, ELITEA-2369 — the new-
    # conversation landing view this case's flow actually renders through,
    # confirmed via live exploration; NOT ChatConversationStarters.jsx, a
    # different call site consumed only by the embedded ChatBox.jsx surface)
    # — static testid, one per rendered tile; select a specific tile via
    # .filter(has_text=...) (same idiom as PARTICIPANT_ROW_PREFIX above). Only
    # this call site is wired (a caller-supplied `testId` prop, per the shared-
    # component testid discipline) — ChatConversationStarters.jsx's own call
    # site of the same shared component is intentionally left unwired (out of
    # this case's executed code path, canon ruling #511).
    CHAT_STARTER_TILE = '[data-testid="chat-conversation-starter-tile"]'

    # ------------------------------------------------------------------
    # "Entity created via chat" chip (GeneratedEntityChip.jsx, ELITEA-3368) —
    # ONE shared component across every in-chat "Build with AI"/create-via-
    # chat flow (Agent/Pipeline/Toolkit/Skill/Project Context). Confirmed
    # live: the chip's own container has NO onClick — only its two
    # hover-revealed child buttons do (see open_generated_entity_chip()).
    # ------------------------------------------------------------------

    generated_entity_chip = LocatorDescriptor(
        testid="generated-entity-chip",
        description=(
            "'Entity created' chip rendered below an assistant answer that "
            "created an Agent/Pipeline/Toolkit/Skill/Project Context via "
            "chat. Label text = the created entity's name. Only renders "
            "once !isStreaming && !isLoading — wait for it, don't assume "
            "it's present the instant the response text appears. Its own "
            "container has NO onClick (confirmed live via source read) — "
            "a bare .click() is a silent no-op; hover it first and use "
            "GENERATED_ENTITY_CHIP_OPEN_BUTTON / "
            "GENERATED_ENTITY_CHIP_DELETE_BUTTON."
        ),
    )

    GENERATED_ENTITY_CHIP_OPEN_BUTTON = ScopedLocator(
        role="button",
        name="Open entity",
        suggested_testid="generated-entity-chip-open-button",
    )

    GENERATED_ENTITY_CHIP_DELETE_BUTTON = ScopedLocator(
        role="button",
        name="Delete entity",
        suggested_testid="generated-entity-chip-delete-button",
    )

    @action("Open a generated-entity chip's entity (hover then click Open entity)")
    def open_generated_entity_chip(self, entity_label: str | None = None, timeout: int = 10000):
        """Hover the 'entity created' chip and click its 'Open entity' button.

        A bare click on the chip's own container does nothing (confirmed
        live — the chip Box has no onClick, only its hover-revealed child
        buttons do, ELITEA-3368). This method performs the required
        hover-then-click sequence.

        Args:
            entity_label: When more than one chip could render in the same
                answer, filter by the chip's visible label text (e.g.
                "Project Context"). Not needed when exactly one chip is
                expected (the common case).
            timeout: Maximum wait time in milliseconds.
        """
        chip = self.generated_entity_chip
        if entity_label:
            chip = chip.filter(has_text=entity_label)
        chip.first.wait_for(state="visible", timeout=timeout)
        chip.first.hover()
        open_btn = self.GENERATED_ENTITY_CHIP_OPEN_BUTTON.within(chip.first)
        open_btn.wait_for(state="visible", timeout=timeout)
        open_btn.click(timeout=timeout)
        logger.info("Opened generated-entity chip (label filter=%r)", entity_label)

    LAST_MESSAGE_LINK = ScopedLocator(
        css="a[href]",
        suggested_testid="chat-message-link",
        description="Any anchor rendered inside a message body; resolve via .within(message). ELITEA-5210.",
    )

    @action("Count anchors inside the last message body")
    def count_links_in_last_message(self) -> int:
        """Number of ``<a href>`` elements inside the last message (ELITEA-5210: no entity URL link)."""
        return self.LAST_MESSAGE_LINK.within(self.messages_container.last).count()

    @action("Delete a generated-entity chip's entity (hover, Delete entity, confirm)")
    def delete_generated_entity_chip(self, entity_label: str, timeout: int = 10000):
        """Hover the chip labelled *entity_label*, click 'Delete entity' and confirm the dialog (ELITEA-5210)."""
        chip = self.generated_entity_chip.filter(has_text=entity_label).first
        chip.wait_for(state="visible", timeout=timeout)
        chip.hover()
        delete_btn = self.GENERATED_ENTITY_CHIP_DELETE_BUTTON.within(chip)
        delete_btn.wait_for(state="visible", timeout=timeout)
        delete_btn.click(timeout=timeout)
        self.delete_confirm_dialog.wait_for(state="visible", timeout=timeout)
        self.delete_confirm_button.click(timeout=timeout)
        self.delete_confirm_dialog.wait_for(state="hidden", timeout=timeout)

    # ------------------------------------------------------------------
    # HITL sensitive-action authorization card — direct toolkit call, no
    # agent (ELITEA-2211..2214). Same underlying ChatHitlActions.jsx
    # component AgentDetailPage already has locators for; ChatPage had none
    # (confirmed via grep before this addition).
    # ------------------------------------------------------------------

    sensitive_action_panel = LocatorDescriptor(
        testid="sensitive-action-panel",
        description=(
            "HITL Sensitive Action Authorization card. Renders only when "
            "hitlInterrupt.guardrail_type is 'sensitive_tool'/"
            "'parallel_sensitive_tools' (ChatHitlActions.jsx) — its mere "
            "presence, vs the OTHER container testid 'chat-hitl-actions-panel', "
            "IS the 'sensitive' signal."
        )
    )

    sensitive_action_authorize_button = LocatorDescriptor(
        testid="sensitive-action-authorize-button",
        description="Authorize (green) button on the sensitive-action card.",
    )

    sensitive_action_block_button = LocatorDescriptor(
        testid="sensitive-action-block-button",
        description="Block (red) button on the sensitive-action card.",
    )

    sensitive_action_block_with_comment_button = LocatorDescriptor(
        testid="sensitive-action-block-with-comment-button",
        description=(
            "'Block with Comment' collapsed-state trigger button "
            "(BlockWithCommentControl.jsx)."
        ),
    )

    sensitive_action_block_comment_input = LocatorDescriptor(
        testid="sensitive-action-block-comment-input",
        description="Comment textarea shown after clicking 'Block with Comment'.",
    )

    sensitive_action_block_comment_submit_button = LocatorDescriptor(
        testid="sensitive-action-block-comment-submit-button",
        description=(
            "Submit button in the expanded Block-with-Comment control (same "
            "visible label as the collapsed trigger — testid disambiguates)."
        ),
    )

    # ------------------------------------------------------------------
    # Active participant / skill-mention popper (ELITEA-1736 testid rework)
    # ------------------------------------------------------------------

    switch_participant_button = LocatorDescriptor(
        testid="chat-switch-participant-button",
        description=(
            "Composer's active-participant button (was 'Switch Agent'/"
            "'Switch Pipeline' Tooltip-derived accessible name). Shown once"
            " an agent or pipeline is added as a chat participant."
        )
    )

    # Composer chip's own avatar <img>, scoped inside switch_participant_button
    # (ELITEA-2362). imgTestId added to AgentEditorPanel.jsx's EntityIcon call —
    # same scoped-static-testid idiom as PARTICIPANT_AVATAR/chat-participant-avatar
    # (ELITEA-2361), but a DIFFERENT physical element (composer chip, not the
    # Participants-panel row).
    CHAT_SWITCH_PARTICIPANT_AVATAR = '[data-testid="chat-switch-participant-avatar"]'

    # ------------------------------------------------------------------
    # Composer agent/pipeline settings button (ELITEA-2362)
    # ------------------------------------------------------------------
    # Sibling control to switch_participant_button and chat_version_selector_trigger
    # inside the same ButtonGroup (AgentEditorPanel.jsx). The testid itself already
    # existed on automation/testids (same rework that added
    # chat-version-selector-trigger) but had never been wired into ChatPage until
    # this case's Test Outline step referenced it (canon #511).
    chat_participant_settings_button = LocatorDescriptor(
        testid="chat-participant-settings-button",
        description=(
            "Composer's agent/pipeline settings icon button (SettingIcon), "
            "shown alongside switch_participant_button and "
            "chat_version_selector_trigger inside the same ButtonGroup. "
            "Opens the agent/pipeline settings canvas in-place."
        ),
    )

    mention_skill_list = LocatorDescriptor(
        testid="skill-mention-list",
        description="Container for the '~mention' skill autocomplete popper's item list"
    )

    # Dynamic per-row testid for a skill in the mention popper — templated,
    # never an inline f-string get_by_test_id (.claude/rules/page-objects.md).
    MENTION_SKILL_ITEM = '[data-testid="skill-mention-item-{}"]'

    # ------------------------------------------------------------------
    # Composer's typed-"@" USER mention popper (ELITEA-2168) — a distinct
    # component (UserMentionList.jsx) from both the "~" skill-mention
    # popper above and the Users PARTICIPANTS dropdown below.
    # ------------------------------------------------------------------

    user_mention_list = LocatorDescriptor(
        testid="chat-user-mention-list",
        description=(
            "Composer's typed-'@' user-mention popper container "
            "(UserMentionList.jsx). Lists every OTHER participant plus "
            "'Everyone'."
        ),
    )

    # Dynamic per-row testid for a user (or "Everyone") in the mention
    # popper. The row's own id is the participant-LINK id (`participant.id`
    # in ChatBox.jsx's `users` memo) for a specific user — NOT the platform
    # user id — or the literal string "@everyone" for the Everyone row
    # (confirmed via source). Callers of `select_user_mention()` only know
    # a display name ahead of time, so the exact-match template is combined
    # with a prefix-match + `.filter(has_text=...)` fallback, same idiom as
    # `MENTION_SKILL_ITEM`/`MENTION_SKILL_ITEM_PREFIX` above.
    USER_MENTION_ITEM = '[data-testid="chat-user-mention-item-{}"]'
    USER_MENTION_ITEM_PREFIX = '[data-testid^="chat-user-mention-item-"]'

    # ------------------------------------------------------------------
    # Participant removal + "Mention skill" popper testid rework
    # (ELITEA-1793 framework-alignment rework, issue #35 — closes PR #52's
    # raw text/aria-label/xpath-ancestor/role-based handle gap; EliteaUI
    # draft PR EliteaAI/EliteaUI#548, commits ab81f3b/be48cd5 on
    # automation/testids)
    # ------------------------------------------------------------------

    # Empty-state row inside the mention popper ("No skills attached to
    # this agent") — scoped sub-selector, resolved against
    # ``self.mention_skill_list``, never a page-level field.
    MENTION_LIST_EMPTY = '[data-testid="skill-mention-list-empty"]'

    # Prefix-match selector enumerating every mention-item row regardless
    # of skill name — used by ``is_skill_in_mention_popper()`` to fall back
    # to a substring (e.g. description) search across all rows.
    MENTION_SKILL_ITEM_PREFIX = '[data-testid^="skill-mention-item-"]'

    # "Agents in this conversation" collapsed-participants badge — dynamic
    # per entity section (this case only ever calls ``.format("agents")``).
    PARTICIPANTS_BADGE = '[data-testid="chat-participants-badge-{}"]'

    # The badge's clickable trigger IconButton — static, but only ever
    # resolved scoped under a ``PARTICIPANTS_BADGE`` container (multiple
    # sections can render simultaneously, each with its own trigger).
    # Declared improvisation: the AFS specced a testid for the wrapping Box
    # only; this button is the actual click target and has no accessible
    # name, so a second testid was added to keep the click testid-only
    # (see .agents/role-overrides.md's canon-gap protocol).
    PARTICIPANTS_BADGE_BUTTON = '[data-testid="chat-participants-badge-button"]'

    participants_popper = LocatorDescriptor(
        testid="chat-participants-popper",
        description="'Agents'/'Pipelines'/etc. participants popper container (Popper/Grow Paper)"
    )

    # "All users" footer item in the Users participants dropdown
    # (DropdownFooter.jsx, ELITEA-2168). CONFIRMED PRODUCT DEFECT (issue
    # #1119): clicking it does NOT insert an @Everyone mention into the
    # composer, unlike the composer's own typed-"@" -> "Everyone" path
    # (which works correctly — see ``select_user_mention``).
    participants_all_users_button = LocatorDescriptor(
        testid="chat-participants-all-users-button",
        description=(
            "'All users' footer item in the Users participants dropdown. "
            "Known defect #1119 — click currently no-ops."
        ),
    )

    # Dynamic per-participant row inside the participants popper —
    # uniqueId = getChatParticipantUniqueId(participant), e.g.
    # "application_4687_399" for an agent participant.
    PARTICIPANT_ROW = '[data-testid="chat-participant-row-{}"]'

    # Prefix-match enumerating every currently-rendered participant row
    # regardless of uniqueId — same idiom as CONVERSATION_ITEM_PREFIX /
    # MENTION_SKILL_ITEM_PREFIX. Used to resolve a row by its VISIBLE agent
    # name (e.g. "Reflexion v1.0") when the caller doesn't know the
    # participant's numeric id/project_id ahead of time (a Catalog/public
    # agent's row uniqueId embeds PUBLIC_PROJECT_ID, a UI-side env value
    # this suite has no need to duplicate — ELITEA-2075).
    PARTICIPANT_ROW_PREFIX = '[data-testid^="chat-participant-row-"]'

    # Hover-reveal "Remove <entityType>" icon button — static, scoped via
    # the row's dynamic testid (multiple simultaneous rows disambiguate
    # through the parent row selector, not this button's own testid).
    PARTICIPANT_REMOVE_BUTTON = '[data-testid="chat-participant-remove-button"]'

    # Hover-reveal "Edit <entityType>"/"View settings" icon button
    # (EditParticipantButton.jsx) — same static testid for BOTH states (the
    # component swaps its icon/aria-label based on edit permission, not the
    # testid — testid=identity ruling); scoped via the row's dynamic testid,
    # same pattern as PARTICIPANT_REMOVE_BUTTON above (ELITEA-2075 addition).
    PARTICIPANT_EDIT_VIEW_BUTTON = '[data-testid="chat-participant-edit-view-button"]'

    # Orange warning-triangle icon + disconnected/misconfigured message row
    # (ParticipantItem.jsx's attentionMessageRow, shared between MCP and
    # Pipeline participant warnings per issues #684/#687) — scoped via the
    # row's dynamic testid, same pattern as PARTICIPANT_REMOVE_BUTTON above
    # (ELITEA-2085 addition).
    PARTICIPANT_WARNING_ICON = '[data-testid="chat-participant-warning-icon"]'

    # Participant's avatar <img> (EntityIcon -> EliteAImage.jsx, alt="elitea")
    # inside the EXPANDED PARTICIPANTS panel row — static testid, scoped via
    # the row's own dynamic testid, same pattern as PARTICIPANT_REMOVE_BUTTON
    # above (ELITEA-2361 addition; wired only on ParticipantItem.jsx's normal
    # non-error card branch — canon #511 scope discipline, the misconfigured/
    # attention-card branch's own EntityIcon call is a different, unexercised
    # code path).
    PARTICIPANT_AVATAR = '[data-testid="chat-participant-avatar"]'

    # ------------------------------------------------------------------
    # Users participant type (ELITEA-2095) — independent of the Agent/
    # Pipeline/Toolkit/MCP participant work above (different participant
    # type: "Users", the conversation's own members). The collapsed
    # "Users in this conversation" badge reuses the EXISTING
    # PARTICIPANTS_BADGE template (.format("users")) — no new template
    # needed there; is_participants_badge_visible(section="users") /
    # open_participants_popover(section="users") already work as-is.
    # ------------------------------------------------------------------

    participants_users_avatar = LocatorDescriptor(
        testid="chat-participants-users-avatar",
        description=(
            "Avatar in the expanded PARTICIPANTS panel's USERS section, "
            "showing the participant's initials/name (e.g. 'TB')."
        ),
    )

    # "+N" overflow-count text (ELITEA-2168) — always rendered (empty
    # string content when there is no overflow, per
    # ExpandedParticipantsList.jsx), so presence alone does not imply
    # overflow; read its text to check for a value.
    participants_users_overflow_count = LocatorDescriptor(
        testid="chat-participants-users-overflow-count",
        description=(
            "'+N' overflow-count Typography in the expanded PARTICIPANTS "
            "panel's USERS section, shown once more than "
            "usersToDisplay.length users are participants."
        ),
    )

    # Conversation date-group heading container ("today"/"this_week"/
    # "older") — scopes BOTH the group's header text AND that group's own
    # conversation items (DateGroup.jsx renders header + Collapse'd items
    # in one outer element). The reliable way to assert "conversation X is
    # under Today specifically" — replaces the raw ``:has(h6) > button``
    # CSS in get_conversation_list_items() (tracked tech debt,
    # role-overrides.md) for Today-scoping.
    CONVERSATION_GROUP_HEADER = '[data-testid="chat-conversation-group-header-{}"]'

    # Individual conversation list item — dynamic per conversation id.
    CONVERSATION_ITEM = '[data-testid="chat-conversation-item-{}"]'

    # Prefix-match selector enumerating every conversation item regardless of
    # id — same pattern as MENTION_SKILL_ITEM_PREFIX above. Used to find "any
    # OTHER conversation" to navigate to.
    CONVERSATION_ITEM_PREFIX = '[data-testid^="chat-conversation-item-"]'

    # ------------------------------------------------------------------
    # Conversation context menu (three-dot) + delete-confirmation dialog
    # (ELITEA-2114)
    # ------------------------------------------------------------------

    # The 3-dot menu button's testid ("conversation-menu-menu-button") is
    # NOT globally unique — ConversationItem.jsx passes the same static
    # id="conversation-menu" to every DotMenu instance, so an unscoped
    # query resolves to N elements once N conversations are on screen
    # (confirmed live: "strict mode violation ... resolved to 2 elements").
    # Always resolve it scoped inside a CONVERSATION_ITEM container — see
    # get_conversation_menu_button().
    CONVERSATION_MENU_BUTTON = '[data-testid="conversation-menu-menu-button"]'

    # Context-menu item template — {} is one of CONVERSATION_MENU_ITEM_KEYS.
    # Only the currently-open conversation's own MUI Menu is mounted in the
    # DOM (menus unmount their content while closed), so — unlike the menu
    # button above — this does not need per-conversation scoping.
    CONVERSATION_MENU_ITEM = '[data-testid="chat-conversation-menu-{}-menuitem"]'

    # Prefix-match selector enumerating every menu item currently rendered
    # (i.e. belonging to whichever conversation's menu is open) — used to
    # assert the total item count, catching unexpected extra/missing items.
    CONVERSATION_MENU_ITEM_PREFIX = '[data-testid^="chat-conversation-menu-"][data-testid$="-menuitem"]'

    # The 7 stable menu-item keys wired in ConversationItem.jsx's menuItems
    # array. "pin" covers both the "Pin on top" and "Unpin" labels — one
    # stable testid, state carried by the label text (not a second testid),
    # per the testid=identity/state=data-* ruling.
    CONVERSATION_MENU_ITEM_KEYS = (
        "rename", "move-to", "playback", "make-public", "share", "pin", "delete",
        "export",
    )

    # ------------------------------------------------------------------
    # Inline conversation-rename editor (ELITEA-2099)
    # ------------------------------------------------------------------
    # While editing, ConversationItem.jsx swaps the row for an editor — it is
    # NOT inside the chat-conversation-item-{id} container. No testids exist
    # on the target env for any of the three controls (the folder editor has
    # chat-folder-name-*, the conversation one does not).
    conversation_name_input = LocatorDescriptor(
        css='input[type="text"][autocomplete="off"]',
        suggested_testid="chat-conversation-name-input",
        description=(
            "Inline conversation-name text input shown while renaming "
            "(Input.StyledInputEnhancer in ConversationItem.jsx). Unique on /chat "
            "while editing: the composer is not a type=text input."
        ),
    )

    conversation_name_confirm_button = LocatorDescriptor(
        css='div:has(> svg[viewBox="0 0 14 10"])',
        suggested_testid="chat-conversation-name-confirm-button",
        description=(
            "Check (save) icon wrapper Box onClick={onSave}; icon-only, no "
            "aria-label/role/testid, so the check svg's viewBox identifies it."
        ),
    )

    CONVERSATION_NAME_CANCEL_BUTTON = ScopedLocator(
        xpath="following-sibling::div",
        suggested_testid="chat-conversation-name-cancel-button",
        description=(
            "X (cancel) icon wrapper: the only div sibling following the check "
            "wrapper (resolve within conversation_name_confirm_button). xpath "
            "because rungs 1-4 fail: icon-only, no attributes of any kind."
        ),
    )

    # ------------------------------------------------------------------
    # "Move to" submenu (ELITEA-2135/ELITEA-2137) + pin state (ELITEA-2149)
    # ------------------------------------------------------------------
    # Testids added this pass, commit cf348d32 on EliteaUI's
    # automation/testids ("test: [EL-2135] add data-testid for Move-to
    # submenu items + pin icon/state"). DotMenu.jsx's BasicMenuItem never
    # forwarded `testId` to nested-submenu items before this commit, so no
    # "Move to" submenu item ever rendered a data-testid regardless of its
    # `key` — fixed by adding `testId: subMenuItem.key` to DotMenu.jsx's
    # subCommonProps.

    move_to_create_folder_menuitem = LocatorDescriptor(
        testid="chat-move-to-create-folder-menuitem",
        description=(
            "'Create folder' item inside the 'Move to' submenu "
            "(ConversationItem.jsx's context menu). Static testid — "
            "distinct from the top-level create-folder icon in the CHATS "
            "header (ELITEA-2132's create_folder_button)."
        ),
    )

    move_to_back_to_list_menuitem = LocatorDescriptor(
        testid="chat-move-to-back-to-list-menuitem",
        description="'Back to the list' item inside the 'Move to' submenu.",
    )

    # Dynamic per-folder submenu entry — {} is the target folder's numeric
    # id. Never a globally-unique static field since N folders can each
    # render their own submenu item.
    MOVE_TO_FOLDER_ITEM = '[data-testid="chat-move-to-folder-{}-menuitem"]'

    # Pin icon inside a conversation item — non-unique testid (the SAME
    # value renders once per pinned conversation), ALWAYS resolved scoped
    # inside a CONVERSATION_ITEM-scoped element, never at page level.
    PIN_ICON = '[data-testid="chat-pin-icon"]'

    # App-wide toast message (shared component — see ArtifactsPage.
    # success_toast_message / SkillsListPage.import_success_toast_message
    # for the same testid declared on other pages, existing repo
    # precedent of each page declaring its own field for a shared
    # component).
    toast_message = LocatorDescriptor(
        testid="toast-message",
        description="App-wide success/error toast message.",
    )

    # Toast severity root (Toast.jsx's MUI <Alert>) — ELITEA-2197/2200
    # addition. Testid is the stable identity; severity is state carried via
    # data-severity, per the "testid = identity, state via data-*" policy —
    # never a severity-suffixed testid.
    toast_alert = LocatorDescriptor(
        testid="toast-alert",
        description="App-wide toast Alert root; carries data-severity (info/warning/error/success).",
    )

    # Severity-scoped toast alert selector — testid identity + data-severity
    # state filter, the compliant shape for a state-dependent assertion.
    TOAST_ALERT_SEVERITY = '[data-testid="toast-alert"][data-severity="{}"]'

    # ------------------------------------------------------------------
    # Share Chat modal (ELITEA-3779) — ShareChatModal.jsx, opened from the
    # context menu's "Share" item. Team/Externally tabs render only in owner
    # mode (share-tab-team / share-tab-externally); a Private-project chat
    # opens the links-only form without tabs, so they are not declared here.
    # ------------------------------------------------------------------
    share_chat_name = LocatorDescriptor(
        testid="share-chat-name",
        description="Chat-name subtitle under the 'Share Chat' title of the share modal.",
    )
    share_close_button = LocatorDescriptor(
        testid="share-close",
        description="Close (X) button of the 'Share Chat' modal.",
    )
    share_tab_externally = LocatorDescriptor(
        testid="share-tab-externally",
        description="'Externally' tab of the Share Chat modal (owner/editor mode of a Team chat, setting enabled).",
    )
    share_tab_externally_count = LocatorDescriptor(
        testid="share-tab-externally-count",
        description="Active-link count badge inside the 'Externally' tab.",
    )
    share_generate_link_button = LocatorDescriptor(
        testid="share-generate-link",
        description="Primary button of the link form; disabled until the chat has a message.",
    )

    # ------------------------------------------------------------------
    # Export-chat modal (ELITEA-3784) — ExportConversationModal.jsx.
    # All testids observed on DEV by the analyst.
    # ------------------------------------------------------------------
    export_chat_modal = LocatorDescriptor(
        testid="export-chat-modal",
        description="'Export chat' modal opened from the conversation context menu's Export item.",
    )
    export_chat_modal_chat_name = LocatorDescriptor(
        testid="export-chat-modal-chat-name",
        description="Chat name shown inside the Export chat modal.",
    )
    export_chat_modal_export_button = LocatorDescriptor(
        testid="export-chat-modal-export-button",
        description="'Export' confirm button of the Export chat modal.",
    )
    export_chat_modal_option_without = LocatorDescriptor(
        testid="export-chat-modal-option-without",
        description="'Without attachments' option wrapper (default selected).",
    )
    export_chat_modal_option_with = LocatorDescriptor(
        testid="export-chat-modal-option-with",
        description="'With attachments' option wrapper (disabled when the chat has no attachments).",
    )
    export_chat_modal_option_radio = ScopedLocator(
        css='input[type="radio"]',
        suggested_testid="export-chat-modal-option-radio",
        description="Radio input inside an export option wrapper; resolve via .within(option_wrapper).",
    )
    export_chat_modal_option_description = LocatorDescriptor(
        testid="export-chat-modal-option-description",
        description="Description line under the export options.",
    )
    export_chat_modal_progress = LocatorDescriptor(
        testid="export-chat-modal-progress",
        description="Transient progress block ('Exporting chat... N files') shown while a ZIP export runs (ELITEA-3764).",
    )

    # Icon inside a conversation context-menu item (ELITEA-3779) — resolve via
    # .within(chat.get_conversation_menu_item("export")). css=svg: the icon is an
    # MUI SvgIcon with no testid of its own; exactly one per item scoped this way.
    conversation_menu_item_icon = ScopedLocator(
        css="svg",
        suggested_testid="chat-conversation-menu-item-icon",
        description="Leading icon svg of a conversation context-menu item; scope with .within(menu_item).",
    )

    # Whole open conversation context menu by ARIA role (ELITEA-3779). ConversationItem.jsx
    # gives the "Duplicate" item no `key`, so DEV serves it no testid and the
    # CONVERSATION_MENU_ITEM_PREFIX enumeration cannot see it. Role enumeration sees every
    # rendered item. Only the open conversation's menu is mounted, so this is unambiguous.
    conversation_menu_all_items = LocatorDescriptor(
        role="menuitem",
        suggested_testid="chat-conversation-menu-item-{}",
        description="Every item of the open conversation context menu (enumerated, never picked).",
    )

    conversation_menu_duplicate_item = LocatorDescriptor(
        role="menuitem",
        name="Duplicate",
        suggested_testid="chat-conversation-menu-duplicate-menuitem",
        description="'Duplicate' item of the open conversation context menu (no key => no testid on DEV).",
    )

    # CSS selectors for the in-page MutationObserver in click_export_capturing_progress
    # (JS cannot take a Playwright Locator). Derived from the declarations above so
    # each testid is written exactly once.
    EXPORT_PROGRESS_SELECTOR = f'[data-testid="{export_chat_modal_progress.testid}"]'
    EXPORT_MODAL_SELECTOR = f'[data-testid="{export_chat_modal.testid}"]'

    # Toast dismiss (X) icon button — ELITEA-2200 addition (Toast.jsx's
    # custom `action` IconButton, replacing MUI's unlabeled default close).
    toast_dismiss_button = LocatorDescriptor(
        testid="toast-dismiss-button",
        description="Close (X) icon button on the app-wide toast Alert.",
    )

    # Delete-confirmation dialog (DeleteEntityModal.jsx, rendered via the
    # shared BaseModal.jsx). Same testids as artifacts_page.py /
    # mcp_form_page.py's own delete_confirm_* fields — this is a shared
    # component reused across pages, each page object declares its own
    # LocatorDescriptor for it (existing repo precedent).
    delete_confirm_dialog = LocatorDescriptor(
        testid="delete-confirm-dialog",
        description="Delete-confirmation modal container (shared DeleteEntityModal).",
    )

    delete_confirm_title = LocatorDescriptor(
        testid="delete-confirm-title",
        description=(
            "Delete-confirmation modal title (BaseModal.jsx DialogTitle "
            "wrapper, ELITEA-2114). A fresh, correct handle — does NOT "
            "depend on the broken id=\"alert-dialog-title\" wiring (BUG #694)."
        ),
    )

    delete_confirm_message = LocatorDescriptor(
        testid="delete-confirm-message",
        description="Delete-confirmation modal body text.",
    )

    delete_confirm_cancel_button = LocatorDescriptor(
        testid="delete-confirm-cancel-button",
        description="Cancel button inside the delete-confirmation modal (ELITEA-2114).",
    )

    delete_confirm_button = LocatorDescriptor(
        testid="delete-confirm-button",
        description="Delete (confirm) button inside the delete-confirmation modal.",
    )

    DELETE_CONFIRM_BACKDROP = ScopedLocator(
        css=".MuiBackdrop-root",
        suggested_testid="delete-confirm-backdrop",
        description=(
            "Dimming backdrop of the delete-confirmation modal (ELITEA-2116); resolve via "
            ".within(delete_confirm_dialog). css= is MUI's public MuiBackdrop-root class (not a "
            "generated css-* one); no testid is served on the target env."
        ),
    )

    # ------------------------------------------------------------------
    # Chat folders — creation via CHATS header icon (ELITEA-2132)
    # ------------------------------------------------------------------
    # All handles below carry testids added directly to EliteaUI during the
    # analyst pass for this case (commit 6fceb3e2 on automation/testids) —
    # the whole "Folders" feature area had zero data-testid coverage before
    # this. Reuses CONVERSATION_MENU_BUTTON (the shared, non-unique DotMenu
    # button testid, scoped inside FOLDER_ITEM) for the folder dot-menu —
    # FolderAccordion.jsx wires the same DotMenu id="conversation-menu" as
    # ConversationItem.jsx.

    conversations_panel_heading = LocatorDescriptor(
        testid="chat-conversations-heading",
        description=(
            "'Chats' heading in the CHATS panel header (Conversations.jsx). "
            "ADDED this implementation — used as step-1 proof the CHATS "
            "panel itself is displayed."
        ),
    )

    create_folder_button = LocatorDescriptor(
        testid="chat-create-folder-button",
        description=(
            "CHATS panel header 'Create folder' icon, positioned immediately "
            "before the search button. Conversations.jsx renders this in two "
            "mutually-exclusive branches (expanded/collapsed sidebar) with "
            "the same testid — only one branch is ever mounted at a time."
        ),
    )

    search_conversations_button = LocatorDescriptor(
        testid="conversation-search-button",
        description=(
            "Search-conversations icon button (ConversationSearchButton.jsx) "
            "— pre-existing testid (not added this implementation), used as "
            "the positional anchor for the folder-creation icon's step-2 "
            "'immediately before the search icon' check. Distinct from "
            "search_conversations_input, which is the search text field."
        ),
    )

    # Generic app-wide success/confirmation toast (Toast.jsx) — pre-existing
    # testid, shared across pages (see ArtifactsPage.success_toast_message /
    # SkillsListPage.import_success_toast_message for the same-component
    # precedent, one field per consuming page object). Used by the Modules
    # panel's "Modules configuration updated" confirmation (ELITEA-2162).
    toast_message = LocatorDescriptor(
        testid="toast-message",
        description="App-wide success/confirmation toast (Toast.jsx).",
    )

    folder_name_input = LocatorDescriptor(
        testid="chat-folder-name-input",
        description=(
            "Inline folder-name editor input (FolderItem.jsx) — shared "
            "between the create-new-folder and rename-existing-folder "
            "flows. Only one folder can be in edit mode at a time, so no "
            "scoping is needed."
        ),
    )

    folder_name_confirm_button = LocatorDescriptor(
        testid="chat-folder-name-confirm-button",
        description=(
            "Checkmark (confirm) icon next to the folder-name editor input. "
            "Carries a data-disabled=\"true\"/\"false\" attribute (added "
            "ELITEA-2458) reflecting FolderItem.jsx's isFolderSaveEnabled "
            "state — testid identity is unchanged, only a sibling state "
            "attribute is new, per the testid=identity/state=data-* policy. "
            "Read via is_folder_name_confirm_enabled()."
        ),
    )

    # Confirm-button validation tooltip content — ADDED ELITEA-2458 (the
    # MUI Tooltip wrapping folder_name_confirm_button had no testid on its
    # popper content before this; only reachable via the ambient
    # role="tooltip" landmark or the wrapping Box's inconsistent
    # accessible name, see that AFS's Axis-2 note). Only mounts once the
    # confirm button is hovered/focused AND the name is currently invalid
    # (FolderItem.jsx's title prop is '' when valid, so MUI renders no
    # popper at all in that state) — read via
    # get_folder_name_confirm_tooltip_text().
    FOLDER_NAME_CONFIRM_TOOLTIP_CONTENT = '[data-testid="chat-folder-name-confirm-tooltip-content"]'

    folder_name_cancel_button = LocatorDescriptor(
        testid="chat-folder-name-cancel-button",
        description="X (cancel) icon next to the folder-name editor input.",
    )

    # Folder item row (whole accordion) — dynamic per folder id. Carries
    # data-expanded="true"/"false" on the SAME element (testid = stable
    # identity, state via data-* attribute — PR #581 ruling), scoping BOTH
    # the header (icon/name/expand-arrow/dot-menu) AND the body (empty
    # state / conversation list) as descendants.
    FOLDER_ITEM = '[data-testid="chat-folder-item-{}"]'
    # All folder rows (prefix match on the id-scoped testid) — for list snapshots (ELITEA-2120).
    FOLDER_ITEMS = '[data-testid^="chat-folder-item-"]'

    # Scoped sub-selectors — non-unique across simultaneously-rendered
    # folders, ALWAYS resolved via .locator() on a FOLDER_ITEM-scoped
    # element, never at page level.
    FOLDER_ICON = '[data-testid="chat-folder-icon"]'
    FOLDER_EXPAND_ICON = '[data-testid="chat-folder-expand-icon"]'
    FOLDER_EMPTY_STATE = '[data-testid="chat-folder-empty-state"]'
    # Pin icon rendered inside a folder row only while the folder is pinned
    # (FolderAccordion.jsx) — presence == pinned state (ELITEA-2130).
    FOLDER_PIN_BUTTON = '[data-testid="chat-folder-pin-button"]'

    # Folder dot-menu "Delete" item — ADDED this implementation
    # (FolderItem.jsx's menuItems had no `key`, so DotMenu/BasicMenuItem
    # never emitted a data-testid for them; ConversationItem.jsx's sibling
    # items already follow this exact key -> "{key}-menuitem" convention —
    # mirrored here as a one-line addition, EliteaUI
    # src/[fsd]/features/chat/conversation-list/ui/folders/FolderItem.jsx).
    # Only "delete" was keyed — Rename/Pin are untouched by this case's own
    # test, per the team's testid-scope ruling (testids go only on elements
    # a test actually touches).
    FOLDER_MENU_DELETE_ITEM = '[data-testid="chat-folder-menu-delete-menuitem"]'

    # Folder dot-menu "Rename" item. The testid is NOT served on the target env
    # (FolderItem.jsx menuItems carry no `key`), so it is declared on the ladder
    # (role+name) with the hint — replaces the dead FOLDER_MENU_RENAME_ITEM
    # constant (ELITEA-2131).
    folder_menu_rename_item = LocatorDescriptor(
        role="menuitem",
        name="Rename",
        suggested_testid="chat-folder-menu-rename-menuitem",
        description="'Rename' item in the open folder dot-menu popper.",
    )

    # Folder dot-menu "Pin on top" item (ELITEA-2152). No testid served on the target env
    # (FolderItem.jsx menuItems carry no `key`) — ladder rung 2 (role+name), unique in the open popper.
    folder_menu_pin_item = LocatorDescriptor(
        role="menuitem",
        name="Pin on top",
        suggested_testid="chat-folder-menu-pin-menuitem",
        description="'Pin on top' item in the open folder dot-menu popper.",
    )

    # Folder dot-menu "Unpin" item (ELITEA-2153). Same menu as "Pin on top"; no testid served,
    # ladder rung 2 (role+name), unique in the open popper.
    folder_menu_unpin_item = LocatorDescriptor(
        role="menuitem",
        name="Unpin",
        suggested_testid="chat-folder-menu-unpin-menuitem",
        description="'Unpin' item in the open folder dot-menu popper.",
    )

    # ------------------------------------------------------------------
    # Folder dot-menu "New chat" (ELITEA-2757)
    # ------------------------------------------------------------------

    # FolderItem.jsx menuItems carry no `key` for "New chat", so DEV serves no
    # testid for it — ladder rung 2 (role+name), unique in the open popper menu.
    folder_menu_items = LocatorDescriptor(
        role="menuitem",
        suggested_testid="chat-folder-menu-item-{}",
        description="All items of the open folder dot-menu popper (enumerated, never picked).",
    )

    folder_menu_new_chat_item = LocatorDescriptor(
        role="menuitem",
        name="New chat",
        suggested_testid="chat-folder-menu-new-chat-menuitem",
        description="'New chat' item in the open folder dot-menu popper.",
    )

    # The folder's OWN dot-menu button. It shares the non-unique
    # `conversation-menu-menu-button` testid with the dot-menus of conversation
    # items nested in an expanded folder, and the folder header has no testid of
    # its own, so exclude buttons that sit inside a conversation item.
    folder_own_menu_button = ScopedLocator(
        xpath=(
            './/*[@data-testid="conversation-menu-menu-button"]'
            '[not(ancestor::*[starts-with(@data-testid, "chat-conversation-item-")])]'
        ),
        suggested_testid="chat-folder-menu-button",
        description=(
            "Folder header dot-menu button within a chat-folder-item row; rungs 1-4 fail: the "
            "shared testid also matches nested conversation items' buttons, so conversation "
            "item descendants are excluded (no positional pick)."
        ),
    )

    # Currently selected model name label (landing and in-conversation).
    model_selector_name = LocatorDescriptor(
        testid="model-selector-name",
        description="Selected model name text in the model selector.",
    )

    # Composer bottom-bar controls (ELITEA-2466). The speaking-mode button
    # (SendButton.jsx) replaces the send button while the input is empty.
    speaking_mode_button = LocatorDescriptor(
        role="button",
        name="enter speaking mode",
        suggested_testid="chat-speaking-mode-button",
        description="Waveform button shown instead of Send while the input is empty.",
    )

    USER_MESSAGE_AVATAR = ScopedLocator(
        xpath=".//*[contains(@class, 'MuiAvatar-root')]",
        suggested_testid="chat-message-user-avatar",
        description=(
            "UserAvatar.jsx renders an MUI <Avatar> (initials or <img>) with no testid "
            "(testId prop unset in the message header); no role/label/id exists on it, "
            "so rungs 1-4 fail. Scoped inside a chat-message-item <li>."
        ),
    )

    voice_input_button = LocatorDescriptor(
        role="button",
        name="start voice input",
        suggested_testid="chat-voice-input-button",
        description="Microphone button in the composer bottom bar.",
    )

    model_settings_button = LocatorDescriptor(
        testid="model-settings-button",
        description="Gear button opening model settings in the composer bottom bar.",
    )

    def __init__(self, page: Page):
        super().__init__(page)
        
    @action("Navigate to chat")
    def navigate_to_chat(self, conversation_id: str = None):
        """Navigate to chat page and wait until ready.

        When navigating to a specific conversation the SPA may redirect to
        the last-viewed conversation stored in the browser session.  If that
        happens we retry once with a hard reload.

        Automatically waits for the page to load (spinner disappears, input
        visible). For explicit waiting (e.g., after sending a message), use
        wait_for_page_load().

        Args:
            conversation_id: Optional conversation ID to navigate to specific chat
        """
        # Wait a moment for page URL to settle (may be in navigation)
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=5000)
        except Exception:
            pass  # Page might not be loaded yet

        # Check if already on chat page (skip navigation if so)
        current_url = self.page.url
        already_on_chat = "/chat" in current_url and "about:blank" not in current_url

        if already_on_chat:
            logger.info("Already on chat page (%s), skipping navigation", current_url)
        else:
            path = f"/chat/{conversation_id}" if conversation_id else "/chat"
            self.navigate(path)

            # If we targeted a specific conversation, verify the SPA didn't redirect
            if conversation_id and f"/chat/{conversation_id}" not in self.page.url:
                logger.warning(
                    "SPA redirected to %s instead of /chat/%s — retrying",
                    self.page.url, conversation_id,
                )
                self.page.goto(
                    f"{settings.elitea_url}{settings.app_prefix}/chat/{conversation_id}",
                    wait_until="domcontentloaded",
                )
                try:
                    self.page.wait_for_load_state("networkidle", timeout=30000)
                except Exception:
                    logger.debug("navigate_to_chat: networkidle not reached after SPA redirect — continuing")

        self.wait_for_page_load()
        logger.info(f"Navigated to chat, page loaded (actual URL: {self.page.url})")

    def wait_for_page_load(self, timeout: int = 30000):
        """Wait for chat page to fully load.

        Args:
            timeout: Maximum wait time in ms (default 30s)
        """
        import time as _time

        # Wait for network idle — best-effort: TTS WebSocket connections from prior
        # tests can keep the network active indefinitely, preventing networkidle.
        # The element-level waits below are the real readiness signals.
        try:
            self.wait_for_network(timeout=timeout)
        except Exception:
            logger.debug("wait_for_page_load: networkidle not reached — continuing")

        # Primary check: message input is visible AND editable (page is truly usable).
        # Waiting for "visible" alone is not sufficient — the textarea becomes visible
        # before the page finishes loading, but "fill()" requires the element to be
        # editable as well. The context default timeout (10s) would expire during fill()
        # if we only waited for visibility here.
        try:
            self.message_input.wait_for(state="visible", timeout=timeout)
            # Poll for editable state — Playwright's wait_for() only supports
            # attached/detached/visible/hidden states, not editable.
            deadline = _time.monotonic() + timeout / 1000.0
            while _time.monotonic() < deadline:
                if self.message_input.is_editable():
                    break
                _time.sleep(0.2)
            else:
                logger.warning("Message input did not become editable within timeout")
            logger.info("Chat page loaded - message input visible and editable")
        except Exception:
            # Fallback: check for full-page loading spinner and wait for it
            spinner = self.page.locator('svg[class*="CircularProgress"], [role="progressbar"], [class*="spinner"]')
            if spinner.count() > 0:
                try:
                    spinner.first.wait_for(state="hidden", timeout=timeout)
                    logger.info("Loading spinner disappeared")
                except Exception:
                    logger.warning("Spinner did not disappear within timeout — continuing")
            # Try message input again
            self.message_input.wait_for(state="visible", timeout=15000)
            deadline = _time.monotonic() + 15.0
            while _time.monotonic() < deadline:
                if self.message_input.is_editable():
                    break
                _time.sleep(0.2)
            logger.info("Chat page loaded after spinner wait")
        
    def get_selected_project_text(self) -> str:
        """Return the visible text of the sidebar project selector trigger.

        Reads ``project_selector_trigger``'s own text (e.g. "Project:
        Elitea Testing Team") — a testid-only handle. There is no separate
        testid'd element exposing the raw numeric project id in the
        sidebar (only the combobox's display text), so callers verifying a
        project switch assert against the project NAME here and, where a
        numeric id must be confirmed, cross-check via the API (e.g.
        ``ConversationAPI.get_conversation()``'s ``project_id`` field)
        rather than reaching for a raw, non-testid DOM handle.
        """
        text = self.project_selector_trigger.text_content() or ""
        return text.strip()

    @action("Send message")
    def send_message(self, text: str, use_enter: bool = False):
        """Send a message in the chat.

        Args:
            text: Message text to send
            use_enter: If True, use Enter key instead of clicking send button
        """
        logger.info(f"Sending message: {text[:50]}...")
        # For very large inputs (>1000 chars) use JavaScript to set the value directly.
        # Playwright's fill() triggers React's onChange handler on every character which
        # makes filling 100k-character strings extremely slow (minutes vs milliseconds).
        # Using JS to set the value + dispatch a synthetic input event updates React
        # state instantly regardless of content length.
        if len(text) > 1000:
            element = self.message_input.element_handle()
            self.page.evaluate(
                """(args) => {
                    const [el, value] = args;
                    const nativeInputValueSetter = Object.getOwnPropertyDescriptor(
                        window.HTMLTextAreaElement.prototype, 'value'
                    ).set;
                    nativeInputValueSetter.call(el, value);
                    el.dispatchEvent(new Event('input', { bubbles: true }));
                    el.dispatchEvent(new Event('change', { bubbles: true }));
                }""",
                [element, text],
            )
        else:
            self.message_input.fill(text)

        if use_enter:
            self.message_input.press("Enter", timeout=60000)
        else:
            # Wait for send button to be visible and enabled, then click.
            # force=True is needed because MUI overlay elements can
            # intercept pointer events on the send button.
            self.send_button.wait_for(state="visible", timeout=5000)
            self.send_button.click(force=True, timeout=5000)
            
    @action("Send multi-line message")
    def send_message_with_shift_enter(self, lines: list):
        """Send a multi-line message using Shift+Enter for line breaks.

        Args:
            lines: List of text lines to send
        """
        logger.info(f"Sending multi-line message with {len(lines)} lines")
        for i, line in enumerate(lines):
            self.message_input.type(line)
            if i < len(lines) - 1:
                self.message_input.press("Shift+Enter")
        self.send_button.click(force=True)

    # ------------------------------------------------------------------
    # Mid-turn interjection / message queuing (ELITEA-2875/2876/2877/2878)
    # ------------------------------------------------------------------

    @action("Wait for interjectable window")
    def wait_for_interjectable(self, timeout: int = 30000):
        """Wait until the running turn reports it is listening for interjections.

        ``interjection_composer`` appears only once ``isStreaming &&
        isInjectable`` (UserInput.jsx) — i.e. AFTER the early "Waking the
        agent…"/pre-stream window, not the instant Send is clicked. Callers
        must wait for this before attempting an interjection; attempting one
        earlier would test the wrong (not-yet-interjectable) state.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        self.interjection_composer.wait_for(state="visible", timeout=timeout)
        logger.info("Interjectable window reached (interjection-composer present)")

    @action("Queue an interjection message")
    def queue_interjection(self, text: str, timeout: int = 5000):
        """Type *text* and click the inject button to queue a mid-turn interjection.

        Caller must already be in the interjectable window (see
        ``wait_for_interjectable``). Does not wait for the queue item to
        appear — callers that need that signal poll ``get_interjection_queue_count()``
        or read ``interjection_queue_item`` directly.

        Args:
            text: Interjection message text.
            timeout: Maximum wait for the inject button to become clickable.
        """
        logger.info("Queuing interjection: %s...", text[:50])
        self.message_input.fill(text)
        self.chat_inject_button.wait_for(state="visible", timeout=timeout)
        self.chat_inject_button.click(force=True, timeout=timeout)

    def get_interjection_queue_count(self) -> int:
        """Return the number of currently queued (not yet consumed) interjections."""
        return self.interjection_queue_item.count()

    def get_interjection_queue_label_text(self, timeout: int = 5000) -> str:
        """Return the exact text of the queue count label (e.g. 'Waiting messages – 2')."""
        self.interjection_queue_label.wait_for(state="visible", timeout=timeout)
        return (self.interjection_queue_label.text_content() or "").strip()

    def get_interjection_queue_item_texts(self) -> list[str]:
        """Return the text of every currently queued interjection, in queue order (0..N-1)."""
        items = self.interjection_queue_item
        return [items.nth(i).text_content() or "" for i in range(items.count())]

    def is_inject_button_errored(self) -> bool:
        """Return True if chat_inject_button carries an aria-disabled/error state.

        A successful queue click leaves the button with no such attribute —
        callers assert ``not is_inject_button_errored()`` right after
        ``queue_interjection()`` to confirm the click succeeded cleanly.
        """
        return self.chat_inject_button.get_attribute("aria-disabled") is not None

    def get_user_message_texts(self) -> list[str]:
        """Return the body text of every USER-authored timeline entry, top-to-bottom.

        Filters out AI-authored entries via ``_is_ai_message`` — used to
        assert submission order (e.g. initial prompt -> A -> B -> C)
        independent of each message's own interleaved agent response.
        """
        messages = self.messages_container
        texts = []
        for i in range(messages.count()):
            msg = messages.nth(i)
            if not self._is_ai_message(msg):
                texts.append(self._extract_message_body(msg))
        return texts

    def get_queue_item_attachment_descendant_count(self, index: int = 0) -> int:
        """Return the count of attachment-related descendants on queue item *index*.

        ``PendingInjectionItem.jsx`` only ever renders the item's text — there
        is no attach-while-queued path at all, so this should always be 0 for
        a plain-text interjection.
        """
        item = self.interjection_queue_item.nth(index)
        return item.locator(self.INTERJECTION_QUEUE_ITEM_ATTACHMENT_SELECTOR).count()

    TOOL_CHIP_SELECTOR = '[data-testid="chat-answer-tool-chip"]'

    @action("Wait until the rendered tool-chip count exceeds a baseline")
    def wait_for_tool_chip_count_above(self, baseline: int, timeout: int = 90000):
        """Condition-wait (no sleep) until more than *baseline* tool chips are rendered."""
        self.page.wait_for_function(
            "([sel, n]) => document.querySelectorAll(sel).length > n",
            arg=[self.TOOL_CHIP_SELECTOR, baseline],
            timeout=timeout,
        )

    def get_participant_rows(self):
        """All participant rows of the (expanded) Participants panel."""
        return self.page.locator(self.PARTICIPANT_ROW_PREFIX)

    def get_composer_stop_button(self):
        """The icon-only Stop button shown while a run streams (injectable or not)."""
        return self.COMPOSER_STOP_BUTTON.within(self.page)

    def click_stop(self, timeout: int = 5000):
        """Click the Stop-generation control (see ``STOP_BUTTON``'s declaration docstring).

        One click rescues ALL currently-queued interjections and drains them
        automatically, one at a time (ChatBox.jsx's `stopQueueRef` safety-net
        rescue + `drainQueue()`) — this method only performs the single click;
        callers wait for the drain themselves (``wait_for_interjection_drain``).

        Args:
            timeout: Maximum wait for the Stop control to be clickable.
        """
        stop_button = self.STOP_BUTTON.within(self.chat_inject_button)
        stop_button.wait_for(state="visible", timeout=timeout)
        stop_button.click(timeout=timeout)
        logger.info("Clicked Stop control")

    def wait_for_interjection_drain(self, timeout: int = 30000):
        """Wait until the queue has fully drained (no pending interjections, no active run).

        Polls BOTH ``interjection_composer`` and ``interjection_queue_area``
        down to 0 — the full-drain signal confirmed live (never a fixed
        sleep): a run may finish streaming while items remain queued, and a
        queue may empty mid-turn while the composer is still active for the
        last item's response.

        Args:
            timeout: Maximum total wait time in milliseconds.

        Raises:
            TimeoutError: if the drain does not complete within ``timeout``.
        """
        logger.info("Waiting for interjection queue to fully drain (timeout=%dms)...", timeout)
        deadline = time.monotonic() + timeout / 1000.0
        while time.monotonic() < deadline:
            if self.interjection_composer.count() == 0 and self.interjection_queue_area.count() == 0:
                logger.info("Interjection queue fully drained")
                return
            time.sleep(0.5)
        raise TimeoutError(
            f"Interjection queue did not fully drain within {timeout}ms — "
            f"composer_present={self.interjection_composer.count()}, "
            f"queue_present={self.interjection_queue_area.count()}"
        )

    def get_message_count(self) -> int:
        """Get the count of messages in the chat history.

        Returns:
            Number of messages displayed
        """
        count = self.messages_container.count()
        logger.info(f"Message count: {count}")
        return count

    def get_messages_scroll_metrics(self) -> dict:
        """Return scrollHeight/clientHeight/scrollTop for the messages scroll container."""
        return self.chat_messages_scroll_container.evaluate(
            "el => ({scrollHeight: el.scrollHeight, clientHeight: el.clientHeight, "
            "scrollTop: el.scrollTop})"
        )

    def is_messages_scrollable(self) -> bool:
        """Return True if the messages region genuinely overflows (scrollHeight > clientHeight)."""
        metrics = self.get_messages_scroll_metrics()
        return metrics["scrollHeight"] > metrics["clientHeight"]

    def scroll_messages_container(self, delta_y: int = 200) -> tuple[int, int]:
        """Perform a real scroll on the messages container; return (scrollTop_before, scrollTop_after).

        A CSS ``overflow-y: scroll`` container with content that happens to
        fit exactly would pass a height-only check without ever proving the
        user can actually scroll — this drives an actual wheel interaction
        and reads ``scrollTop`` before/after so the caller can assert it
        changed.

        Args:
            delta_y: Vertical scroll delta in pixels (positive = scroll down).
        """
        before = self.chat_messages_scroll_container.evaluate("el => el.scrollTop")
        self.chat_messages_scroll_container.hover()
        self.page.mouse.wheel(0, delta_y)
        self.page.wait_for_timeout(300)
        after = self.chat_messages_scroll_container.evaluate("el => el.scrollTop")
        logger.info("Scrolled messages container: scrollTop %s -> %s", before, after)
        return before, after
        
    @staticmethod
    def _is_ai_message(message_locator) -> bool:
        """Return True if *message_locator* (a ``chat-message-item`` ``<li>``) is AI-authored.

        AI messages render ``<BrandLogo>`` as ``<img alt="Elitea">`` in their
        header (``ApplicationAnswerHeader.jsx``); user messages render a
        ``<UserAvatar>`` initials circle instead — confirmed live 2026-10-16/17
        (ELITEA-2876/2878 implementation). Used to filter the timeline down to
        USER-authored entries when asserting submission order independent of
        each message's own agent response.
        """
        return ChatPage.AI_MESSAGE_LOGO.within(message_locator).count() > 0

    @staticmethod
    def _extract_message_body(message_locator) -> str:
        """Extract the body text from a message ``<li>``, excluding headers.

        Each message ``<li>`` contains a header row (sender name,
        timestamp, etc.) and a body area.  For AI messages the body
        is an ``<Answer>`` div rendered via ``<Markdown>`` which
        produces ``<p>`` tags for paragraphs and ``<ul><li>`` for
        bullet/numbered lists.  For user messages the body is a
        ``<Typography variant="bodyMedium">`` span.

        The extractor collects text from all ``<p>`` and ``<li>``
        elements so that list responses (e.g. branch listings) are
        captured in full rather than only the introductory sentence.

        Returns an empty string when no body content is found (e.g.
        the AI is still streaming or the response is empty).  This
        is intentional — callers like ``wait_for_message_content_stable``
        treat empty text as "not ready yet" and keep polling.
        """
        # AI messages: content is rendered via Markdown which produces <p> for
        # paragraphs and <ul><li> for bullet lists.  Collect all block-level
        # text nodes so that list items are not silently dropped.
        # Strategy: grab the inner text of all <p> and <li> elements in
        # document order, then join them.  Using `inner_text()` on the
        # container would include header metadata (sender name, timestamp),
        # so we enumerate block elements explicitly.
        block_elements = message_locator.locator('p, li')
        if block_elements.count() > 0:
            parts = []
            for i in range(block_elements.count()):
                parts.append(block_elements.nth(i).text_content() or "")
            text = "\n".join(p for p in parts if p.strip()).strip()
            if text:
                return text

        # User messages: content is in bodyMedium Typography spans.
        # EXCLUDE spans inside `[data-testid="injected-message-chunk"]`
        # (ELITEA-2875/2876/2877/2878 fix, 2026-10-17): when a mid-turn
        # interjection was sent against THIS message's run, the original
        # message's own <li> grows an extra "sent while running: <text>"
        # annotation block rendered via its OWN nested bodyMedium span —
        # confirmed live via a real DOM dump. The un-scoped selector
        # previously concatenated that annotation's text into the body,
        # corrupting every caller's read of the ORIGINAL message once an
        # interjection had fired against its run (first observed:
        # ELITEA-2875 implementation — a 4-entry timeline's entry 0 read
        # back as "<prompt>\nInterjection message" instead of just
        # "<prompt>"). No other caller's message ever contains this testid,
        # so excluding it only affects content that was wrong before.
        body_spans = message_locator.locator(
            '.MuiTypography-bodyMedium:not([data-testid="injected-message-chunk"] .MuiTypography-bodyMedium)'
        )
        if body_spans.count() > 0:
            parts = []
            for i in range(body_spans.count()):
                parts.append(body_spans.nth(i).text_content() or "")
            text = "\n".join(parts).strip()
            if text:
                return text

        return ""

    def get_rendered_table_data(self, message_locator=None) -> list[dict]:
        """Read a Markdown table rendered inline in an AI message
        (``MarkdownTableBlock.jsx``'s non-edit rendering, NOT the
        DataGrid editor) into a list of ``{header: cell_text}`` dicts,
        in row order (ELITEA-2086/2087).

        DECLARED IMPROVISATION: the table's headers/rows are fully
        AI-generated dynamic content (varies every generation — AFS
        ELITEA-2086 § Test Data) with no stable per-cell identity to hang
        a testid on, the same situation as an AI message's paragraph/list
        body text — which this class already reads via raw CSS scoped
        inside the testid-anchored ``messages_container``
        (:meth:`_extract_message_body`) rather than per-element testids.
        This method follows that same established in-file idiom.

        Args:
            message_locator: The message ``<li>`` Locator to read the
                table from. Defaults to the last message.
        """
        message = message_locator if message_locator is not None else self.messages_container.last
        headers_loc = message.locator(self.RENDERED_TABLE_HEADER_CELL)
        header_count = headers_loc.count()
        # MUI TableCell pads its text node — confirmed live (ELITEA-2086)
        # header/cell text_content() returns e.g. " Rank " not "Rank".
        headers = [(headers_loc.nth(i).text_content() or "").strip() for i in range(header_count)]
        rows_loc = message.locator(self.RENDERED_TABLE_ROW)
        data = []
        for r in range(rows_loc.count()):
            cells = rows_loc.nth(r).locator(self.RENDERED_TABLE_CELL)
            cell_count = cells.count()
            row = {
                headers[i]: (cells.nth(i).text_content() or "").strip()
                for i in range(min(header_count, cell_count))
            }
            data.append(row)
        return data

    def wait_for_diagram_rendered(self, timeout: int = 30000):
        """Wait until the Mermaid diagram's SVG container is visible and
        has rendered at least one child node (ELITEA-2088)."""
        self.diagram_svg_container.wait_for(state="visible", timeout=timeout)
        self.diagram_svg_container.locator(self.MERMAID_NODE).first.wait_for(
            state="attached", timeout=timeout
        )

    def get_diagram_node_count(self) -> int:
        """Return the number of Mermaid diagram node elements currently rendered."""
        return self.diagram_svg_container.locator(self.MERMAID_NODE).count()

    def get_diagram_edge_count(self) -> int:
        """Return the number of Mermaid diagram edge/connection elements currently rendered."""
        return self.diagram_svg_container.locator(self.MERMAID_EDGE).count()

    def get_last_message_text(self) -> str:
        """Get the text content of the last message body.

        Extracts the body content (excluding header/metadata) from
        the last message ``<li>`` element.

        Returns:
            Text of the last message body
        """
        last_msg = self.messages_container.last
        text = self._extract_message_body(last_msg)
        logger.info(f"Last message: {text[:50]}...")
        return text

    def get_last_message_full_text(self) -> str:
        """Last message body PLUS rendered table cells and fenced code blocks.

        :meth:`get_last_message_text` only reads ``<p>``/``<li>`` text, so a
        branch list rendered as a code block or table is invisible to it.
        Additive helper (ELITEA-0143 adjust) — existing readers are unchanged.
        """
        last_msg = self.messages_container.last
        parts = [self._extract_message_body(last_msg)]
        for row in self.get_rendered_table_data(last_msg):
            parts.extend(row.values())
        blocks = last_msg.locator(self.RENDERED_CODE_BLOCK)
        for i in range(blocks.count()):
            parts.append(blocks.nth(i).text_content() or "")
        return "\n".join(p for p in parts if p and p.strip())

    def get_message_text_at(self, index: int) -> str:
        """Get the text content of the message body at *index* (ELITEA-2369).

        Unlike :meth:`get_last_message_text`, this reads a SPECIFIC message
        position rather than whichever message is currently last — needed
        right after Send, where a transient AI placeholder message (e.g.
        "Waking the agent…") can already render at ``initial_count + 1``
        before the reply arrives, making ``.last`` race-prone for reading
        back the user's OWN just-sent message at ``initial_count``.
        """
        message = self.messages_container.nth(index)
        text = self._extract_message_body(message)
        logger.info(f"Message at index {index}: {text[:50]}...")
        return text


    def wait_for_ai_response(self, initial_count: int = 0, timeout: int = 60000):
        """Wait for the AI to fully respond after sending a message.

        Waits for a new AI message to appear AND for its Copy button to become
        visible, which indicates the response is fully rendered (not still
        streaming). This is more reliable than checking text stability because
        it doesn't depend on specific transient message strings.

        After the user sends a message, the conversation grows by at least 2:
        the user's own message at index ``initial_count``, and the AI's response
        at index ``initial_count + 1``.

        Args:
            initial_count: Number of messages present *before* the user sent
                           the message (captured via ``get_message_count()``).
            timeout: Maximum wait time in milliseconds (default 60s for toolkit
                     execution which may involve external API calls).
        """
        logger.info(
            "Waiting for AI response with Copy button (initial_count=%d, timeout=%dms)...",
            initial_count,
            timeout,
        )
        # User's message lands at nth(initial_count).
        # AI's response lands at nth(initial_count + 1).
        ai_response_index = initial_count + 1
        ai_message = self.messages_container.nth(ai_response_index)

        # Step 1: Wait for the AI message element to appear
        ai_message.wait_for(state="visible", timeout=timeout)
        logger.info("AI response element appeared at index %d", ai_response_index)

        # Step 2: Wait for the Copy button within that message to appear
        # The Copy button only renders when the message is fully generated.
        # EL-5838 (EliteaUI 1e7385ae4) split the single `chat-copy-button`
        # ("Copy to clipboard") into Copy markdown / Copy text — same render
        # condition, same visibility (ApplicationAnswerActions.jsx). Accept
        # either build: DEV serves the split, older envs (stage2) still the
        # single button. The former raw `aria-label="Copy to clipboard"`
        # lookup matched only the old build, so every caller timed out on DEV.
        cls = type(self)
        copy_button = cls.copy_markdown_action_button.resolve(ai_message).or_(
            cls.copy_action_button.resolve(ai_message)
        )
        deadline = time.monotonic() + timeout / 1000.0
        poll_interval = 0.5
        copy_button_seen = False

        while time.monotonic() < deadline:
            try:
                if copy_button.count() > 0 and copy_button.first.is_visible():
                    if not copy_button_seen:
                        logger.info("Copy button visible, verifying content...")
                        copy_button_seen = True
                    # Step 3: Verify message body has non-transient content
                    # The Copy button can appear before actual content renders
                    current_text = self._extract_message_body(ai_message)
                    if current_text and not self._is_transient_message(current_text):
                        logger.info("AI response complete — content verified: %s...", current_text[:50])
                        self.wait_for_network(timeout=5000)
                        return
                    logger.debug("Copy button visible but content still transient: %s", current_text[:50] if current_text else "(empty)")
            except Exception:
                pass  # Element temporarily detached during re-render
            time.sleep(poll_interval)

        # Timeout reached - log what we have for debugging
        try:
            current_text = self._extract_message_body(ai_message)
            logger.warning(
                "Timeout waiting for AI response. Copy button seen: %s, Current text: %s",
                copy_button_seen,
                current_text[:200] if current_text else "(empty)"
            )
        except Exception:
            pass

        raise TimeoutError(
            f"AI response did not complete within {timeout}ms — "
            f"Copy button {'appeared but content was transient' if copy_button_seen else 'never appeared'}"
        )

    def wait_for_message_body_growth(
        self, message_locator, previous_length: int, timeout: int = 60000
    ) -> str:
        """Condition-wait until a message's body text grows past a prior length.

        Polls ``_extract_message_body(message_locator)`` until its length
        exceeds ``previous_length`` — proves progressive streaming (ELITEA-2181)
        without a fixed ``sleep()``. Returns the new (grown) body text so the
        caller can chain successive growth checks without re-extracting.

        Args:
            message_locator: the message ``<li>`` Locator being sampled
                              (e.g. ``messages_container.nth(ai_index)``).
            previous_length: the previously-observed body-text length; the
                              wait resolves the instant a fresh sample exceeds it.
            timeout: maximum wait time in milliseconds.

        Raises:
            TimeoutError: if the body text has not grown within ``timeout``.
        """
        logger.info(
            "Waiting for message body to grow past %d chars (timeout=%dms)...",
            previous_length,
            timeout,
        )
        poll_interval = 0.5  # seconds
        deadline = time.monotonic() + timeout / 1000.0

        while time.monotonic() < deadline:
            try:
                current_text = self._extract_message_body(message_locator)
            except Exception:
                current_text = ""
            if len(current_text) > previous_length:
                logger.info(
                    "Message body grew: %d -> %d chars", previous_length, len(current_text)
                )
                return current_text
            time.sleep(poll_interval)

        raise TimeoutError(
            f"Message body did not grow past {previous_length} chars within {timeout}ms"
        )

    def wait_for_message_body_text(self, message_locator, expected_text: str, timeout: int = 5000) -> str:
        """Condition-wait until a message's body text equals *expected_text* exactly.

        ELITEA-2878 fix (2026-10-17): confirmed live that clicking Stop
        rescues the head-of-queue item by REPLACING the content of the
        ORIGINAL (already-visible) message's own ``<li>`` DOM node in place
        — it is not a new element appearing. ``wait_for(state="visible")``
        on that already-visible node resolves instantly and does not wait
        for its text to actually change, which races the rescue and can read
        back stale (pre-Stop) content. Unlike
        :meth:`wait_for_message_body_growth` (which only detects the text
        getting LONGER), this polls for exact equality, since a rescued
        interjection's text can be SHORTER than the long-running prompt it
        replaces.

        Args:
            message_locator: the message ``<li>`` Locator being sampled.
            expected_text: the exact body text to wait for.
            timeout: maximum wait time in milliseconds.

        Returns:
            The matched text (always == expected_text on success).

        Raises:
            TimeoutError: if the body text does not match within ``timeout``.
        """
        poll_interval = 0.3  # seconds
        deadline = time.monotonic() + timeout / 1000.0
        last_seen = ""
        while time.monotonic() < deadline:
            try:
                last_seen = self._extract_message_body(message_locator)
            except Exception:
                last_seen = ""
            if last_seen == expected_text:
                return last_seen
            time.sleep(poll_interval)
        raise TimeoutError(
            f"Message body never equalled {expected_text!r} within {timeout}ms — last seen {last_seen!r}"
        )

    # Transient messages that indicate generation is still in progress
    TRANSIENT_MESSAGES = frozenset([
        "waking the agent",
        "waking the agent…",
        "waking the agent...",
        "thinking",
        "thinking…",
        "thinking...",
    ])

    def _is_transient_message(self, text: str) -> bool:
        """Check if the message is a transient state that should be ignored.

        Normalises non-breaking spaces (``\\xa0``, used by the "Waking the
        agent…" placeholder when an agent is cold-starting after being newly
        added as a chat participant — confirmed live during ELITEA-1736
        implementer Phase 2) to regular spaces before matching against
        ``TRANSIENT_MESSAGES``, which is written with plain-space literals.
        Without this, the nbsp variant silently fails the membership check
        and ``wait_for_message_content_stable`` treats the placeholder as
        real, stable content — a false-stable race, not a real defect.

        Also detects dynamic status patterns like "Thought for X seconds"
        and "Packing its tools" which are streaming status indicators.
        """
        normalized = text.replace("\xa0", " ").lower().strip()
        # Check exact matches against TRANSIENT_MESSAGES
        if normalized.rstrip(".…") in self.TRANSIENT_MESSAGES or \
           normalized in self.TRANSIENT_MESSAGES:
            return True
        # Check dynamic patterns (streaming status indicators)
        if normalized.startswith("thought for "):
            return True
        if "packing" in normalized and "tool" in normalized:
            return True
        return False

    def wait_for_message_content_stable(
        self, stable_duration_ms: int = 2000, timeout: int = 30000
    ):
        """Wait until the last message content stops changing.

        Polls the last message text at short intervals and considers it
        stable once the text hasn't changed for *stable_duration_ms*.
        Ignores transient states like "Waking the agent…" or "Thinking…".

        Args:
            stable_duration_ms: Duration in ms the content must remain
                unchanged before it's considered stable.
            timeout: Maximum total wait time in milliseconds.
        """
        logger.info(
            "Waiting for message content to stabilise "
            "(stable=%dms, timeout=%dms)...",
            stable_duration_ms,
            timeout,
        )
        poll_interval = 0.5  # seconds
        stable_duration = stable_duration_ms / 1000.0
        deadline = time.monotonic() + timeout / 1000.0

        last_text = ""
        stable_since = time.monotonic()

        while time.monotonic() < deadline:
            try:
                current_text = self._extract_message_body(
                    self.messages_container.last
                )
            except Exception:
                current_text = ""

            # Skip transient messages - they don't count as stable content
            if self._is_transient_message(current_text):
                logger.debug("Skipping transient message: %s", current_text[:50])
                time.sleep(poll_interval)
                continue

            if current_text != last_text:
                last_text = current_text
                stable_since = time.monotonic()

            if (
                last_text
                and time.monotonic() - stable_since >= stable_duration
            ):
                logger.info("Message content stable after %.1fs", time.monotonic() - (stable_since - stable_duration))
                return

            time.sleep(poll_interval)

        # If we only saw transient messages, raise an error
        if self._is_transient_message(last_text) or not last_text:
            raise TimeoutError(
                f"Timed out waiting for non-transient message content. "
                f"Last message: '{last_text}'"
            )
        logger.warning("Timed out waiting for stable message content (last: %s)", last_text[:100])

    def wait_for_generation_complete(self, timeout: int = 60000):
        """Wait until the AI finishes generating the full response.

        Call this after ``wait_for_ai_response`` to guarantee you read the
        complete response rather than a mid-generation snapshot.

        Args:
            timeout: Maximum wait in milliseconds (default 60 s — long enough
                     for toolkit execution which involves an external API call).
        """
        logger.info("Waiting for generation to complete (Speaking mode button)...")
        # The Speaking mode button appears when generation is complete
        # During generation, a stop button is shown instead
        speaking_mode_btn = self.page.locator(
            'span[aria-label="Speaking mode"], '
            'button[aria-label="enter speaking mode"]'
        )
        deadline = time.monotonic() + timeout / 1000.0
        while time.monotonic() < deadline:
            try:
                if speaking_mode_btn.count() > 0 and speaking_mode_btn.first.is_visible():
                    logger.info("Generation complete — Speaking mode button visible")
                    return
            except Exception:
                pass  # element temporarily detached during re-render
            time.sleep(0.5)
        raise TimeoutError(
            f"Generation did not complete within {timeout} ms — "
            "Speaking mode button never appeared"
        )

    def wait_for_input_ready(self, timeout: int = 10000):
        """Wait until the message input is visible and interactable.

        Useful after sending a message when the SPA may navigate to a new
        URL (``/chat/{id}?name=...``) and re-render the page.
        """
        self.page.wait_for_load_state("domcontentloaded", timeout=timeout)
        self.message_input.wait_for(state="visible", timeout=timeout)

    def wait_for_message_count(self, expected_count: int, timeout: int = 10000):
        """Wait until the displayed message count reaches *expected_count*.

        Args:
            expected_count: Minimum number of messages expected.
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Waiting for message count >= %d", expected_count)
        self.messages_container.nth(expected_count - 1).wait_for(
            state="visible", timeout=timeout,
        )

    def wait_for_navigation(self, url_pattern: str, timeout: int = 10000):
        """Wait for the page URL to match *url_pattern*.

        Args:
            url_pattern: Substring that the URL must contain.
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Waiting for URL to contain '%s'", url_pattern)
        self.page.wait_for_url(lambda url: url_pattern in url, timeout=timeout)

    def is_input_empty(self) -> bool:
        """Check if message input is empty.
        
        Returns:
            True if input is empty
        """
        value = self.message_input.input_value()
        return len(value.strip()) == 0
        
    def is_send_button_enabled(self) -> bool:
        """Check if send button is enabled.

        Returns:
            True if send button is enabled
        """
        return self.send_button.is_enabled()

    def get_chat_starter_tiles(self):
        """Return the Locator matching ALL rendered chat-area conversation
        starter tiles (ELITEA-2369) — use ``.count()`` to verify "clickable
        suggestion tiles" render in the chat area.
        """
        return self.page.locator(self.CHAT_STARTER_TILE)

    @action("Click a conversation starter tile in the chat area")
    def click_chat_starter_tile(self, match_text: str, timeout: int = 10000) -> str:
        """Click the chat-area starter tile whose text CONTAINS *match_text*
        (ELITEA-2369) — resolves via ``CHAT_STARTER_TILE`` +
        ``.filter(has_text=...)``, same idiom as
        :meth:`get_participant_row_by_name`. Returns the tile's own full
        (stripped) text at click time, so callers can assert the composer
        was populated with the SAME text actually clicked rather than a
        hardcoded literal (the live starter text uses a typographic
        apostrophe the case text doesn't — AFS § Test Data).
        """
        tile = self.page.locator(self.CHAT_STARTER_TILE).filter(has_text=match_text)
        tile.first.wait_for(state="visible", timeout=timeout)
        starter_text = (tile.first.text_content() or "").strip()
        tile.first.click()
        return starter_text
        
    @action("Clear chat history")
    def clear_chat_history(self):
        """Click the Clear chat history button."""
        logger.info("Clearing chat history")
        self.clear_history_button.click()
        
    def click_model_selector(self):
        """Click the model selector to open model menu."""
        logger.info("Opening model selector")
        self.model_selector.first.click()
        
    def get_selected_model(self) -> str:
        """Get the currently selected model name.
        
        Returns:
            Model name (e.g., 'GPT-5 mini', 'Claude 4.6')
        """
        model_text = self.model_selector.first.text_content()
        logger.info(f"Selected model: {model_text}")
        return model_text
        
    def open_sidebar(self):
        """Open the sidebar drawer to show full text labels.

        The sidebar has two states:
        - Collapsed: shows only icons (mini-sidebar)
        - Expanded: shows icons + text labels

        The "open drawer" button toggles between these states.
        """
        logger.info("Opening sidebar")
        # Check if already expanded (Agents text visible)
        agents_btn = self.page.get_by_role("button", name="Agents", exact=True)
        if agents_btn.is_visible():
            logger.info("Sidebar already expanded")
            return

        # Click the toggle to expand
        if self.sidebar_toggle.is_visible():
            self.sidebar_toggle.click()
            self.page.wait_for_timeout(300)  # Allow animation

    def close_sidebar(self):
        """Close the sidebar drawer to show only icons (mini-sidebar).

        Clicks the drawer toggle to collapse to icon-only mode.
        """
        logger.info("Closing sidebar")
        # Check if already collapsed (Agents text not visible)
        agents_btn = self.page.get_by_role("button", name="Agents", exact=True)
        if not agents_btn.is_visible():
            logger.info("Sidebar already collapsed")
            return

        # Click the toggle to collapse
        if self.sidebar_toggle.is_visible():
            self.sidebar_toggle.click()
            self.page.wait_for_timeout(300)  # Allow animation
        
    @action("Open Attach Files menu item")
    def open_attach_menuitem(self, timeout: int = 10000):
        """Open the plus menu and reveal the 'Attach Files' item inside it.

        Flow: click plus_menu_button -> wait for the showLabel
        AttachmentButton instance rendered inside the popper
        (``chat-attach-menuitem-button`` / ``self.attach_files_button``) to
        become visible. It only exists in the DOM while the popper is open
        (ELITEA-2197/2200 exploration — re-points the previously-dead
        ``attach_files_button`` field at this real testid).

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Opening plus menu -> Attach Files menu item")
        self.plus_menu_button.wait_for(state="visible", timeout=timeout)
        self.plus_menu_button.click()
        self.attach_files_button.wait_for(state="visible", timeout=timeout)

    def is_attach_menuitem_disabled(self) -> bool:
        """Return the real DOM `disabled` state of the (already-open) attach menu item.

        Blocked while a run is active (``disableAttachments || isLoading ||
        isStreaming`` in NewChatInput.jsx — ELITEA-2877), confirmed live via
        both the DOM attribute and ``pointer-events: none``. Caller must have
        already opened the popper via ``open_attach_menuitem()``.
        """
        return self.attach_files_button.evaluate("el => el.disabled === true")

    def wait_for_attach_menuitem_enabled(self, timeout: int = 10000):
        """Poll until the (already-open) attach menu item's `disabled` DOM attribute clears.

        ELITEA-2877 fix (2026-10-17): confirmed live that the re-enable does
        NOT land synchronously with the drain signal
        (``wait_for_interjection_drain``) — a one-shot check right after drain
        can race a short propagation window and read ``disabled`` stale.
        Caller must have already opened the popper via
        ``open_attach_menuitem()`` and must re-open it after a prior
        ``Escape`` if the popper was closed between calls.

        Args:
            timeout: Maximum wait time in milliseconds.

        Raises:
            TimeoutError: if the attribute does not clear within ``timeout``.
        """
        deadline = time.monotonic() + timeout / 1000.0
        while time.monotonic() < deadline:
            if self.attach_files_button.evaluate("el => el.disabled === false"):
                return
            time.sleep(0.3)
        raise TimeoutError(f"chat-attach-menuitem-button did not re-enable within {timeout}ms")

    def open_file_chooser(self, timeout: int = 10000):
        """Open the plus menu's Attach Files item and return the FileChooser dialog.

        Use this when the test needs to inspect chooser properties (e.g.
        ``is_multiple()``) before selecting files.  For the common case of
        just attaching a file, call ``attach_file()`` instead.

        Args:
            timeout: Maximum wait for the file chooser to appear (ms).

        Returns:
            playwright.sync_api.FileChooser
        """
        self.open_attach_menuitem(timeout=timeout)
        with self.page.expect_file_chooser(timeout=timeout) as fc_info:
            self.attach_files_button.click()
        return fc_info.value

    @action("Attach file")
    def attach_file(self, file_path: str, timeout: int = 10000):
        """Attach a file to the message.

        Clicks the attach button, waits for the OS file chooser, selects
        the file, then waits for the upload network activity to settle.

        Args:
            file_path: Absolute or relative path to the file to attach.
            timeout: Maximum wait for the file chooser to appear (ms).
        """
        logger.info("Attaching file: %s", file_path)
        file_chooser = self.open_file_chooser(timeout=timeout)
        file_chooser.set_files(file_path)
        self.wait_for_network(timeout=timeout)

    @action("Attach files via plus menu (multi-select in one chooser action)")
    def attach_files_via_menu(self, file_paths, timeout: int = 10000):
        """Open the plus-menu 'Attach Files' item and select the given files.

        Args:
            file_paths: A path or list of paths, passed to a single
                ``file_chooser.set_files(...)`` call. Selecting several files
                in one chooser action is the only way to exceed the
                attachment limit or feed multiple files at once — a second,
                separate chooser action is unreachable once the button
                disables at max capacity (ELITEA-2197 exploration, issue
                #1122).
            timeout: Maximum wait for the file chooser / toast (ms).

        Returns:
            playwright.sync_api.FileChooser — already resolved with the
            files selected.
        """
        logger.info("Attaching %s via plus menu", file_paths)
        self.open_attach_menuitem(timeout=timeout)
        with self.page.expect_file_chooser(timeout=timeout) as fc_info:
            self.attach_files_button.click()
        file_chooser = fc_info.value
        file_chooser.set_files(file_paths)
        return file_chooser

    def wait_for_toast(self, timeout: int = 10000):
        """Wait for the app-wide toast message to become visible."""
        self.toast_message.wait_for(state="visible", timeout=timeout)

    def get_toast_text(self, timeout: int = 10000) -> str:
        """Wait for the toast and return its message text."""
        self.wait_for_toast(timeout=timeout)
        return (self.toast_message.text_content() or "").strip()

    def get_toast_alert(self, severity: str):
        """Return the toast Alert locator scoped to a specific data-severity value.

        Testid identity (``toast-alert``) + a ``data-severity`` state filter
        — the compliant shape for a state-dependent assertion (state is
        never encoded in the testid itself).

        Args:
            severity: e.g. "warning", "info", "error", "success".
        """
        return self.page.locator(self.TOAST_ALERT_SEVERITY.format(severity))

    @action("Dismiss toast")
    def dismiss_toast(self, timeout: int = 10000):
        """Click the toast's dismiss (X) button and wait for it to detach."""
        self.toast_dismiss_button.click()
        self.toast_message.wait_for(state="hidden", timeout=timeout)

    def get_attachment_chip_count(self) -> int:
        """Count of currently visible attachment chips (FileList.jsx, excludes overflow)."""
        return self.page.locator(self.CHAT_ATTACHMENT_CHIP_PREFIX).count()

    def wait_for_attachment_chip_count(self, expected: int, timeout: int = 10000):
        """Wait until exactly *expected* attachment chips are rendered."""
        self.page.wait_for_function(
            "([sel, n]) => document.querySelectorAll(sel).length === n",
            arg=[self.CHAT_ATTACHMENT_CHIP_PREFIX, expected],
            timeout=timeout,
        )

    def get_attachment_overflow_count(self) -> int:
        """Parse the '+N' overflow count from the overflow button's text.

        Returns 0 if the overflow control isn't rendered (all attachments
        fit as visible chips).
        """
        if self.chat_attachment_overflow_button.count() == 0:
            return 0
        text = self.chat_attachment_overflow_button.text_content() or ""
        match = re.search(r"\+(\d+)", text)
        return int(match.group(1)) if match else 0

    def get_total_attached_file_count(self) -> int:
        """Total attached files = visible chips + overflow number.

        Never hardcode a "N visible" split — FileList.jsx's visible/overflow
        boundary is container-width-dependent (ELITEA-2197 exploration).
        """
        return self.get_attachment_chip_count() + self.get_attachment_overflow_count()

    def get_visible_attachment_names(self) -> list:
        """Filenames of the currently visible attachment chips, in render order."""
        chips = self.page.locator(self.CHAT_ATTACHMENT_CHIP_PREFIX)
        return [(chips.nth(i).text_content() or "").strip() for i in range(chips.count())]

    def get_overflow_attachment_names(self, timeout: int = 5000) -> list:
        """Open the overflow menu (if present) and return the hidden filenames.

        The overflow Menu is NOT keepMounted (FileList.jsx) — items only
        exist in the DOM while the menu is open, so this opens it, reads
        names, then closes it again (Escape) to leave the page as found.
        """
        if self.chat_attachment_overflow_button.count() == 0:
            return []
        self.chat_attachment_overflow_button.click()
        items = self.page.locator(self.CHAT_ATTACHMENT_OVERFLOW_ITEM_PREFIX)
        items.first.wait_for(state="visible", timeout=timeout)
        names = [(items.nth(i).text_content() or "").strip() for i in range(items.count())]
        self.page.keyboard.press("Escape")
        return names

    def get_all_attached_file_names(self) -> list:
        """All attached filenames — visible chips + overflow menu contents."""
        return self.get_visible_attachment_names() + self.get_overflow_attachment_names()


    @action("Copy message")
    def copy_message(self, message_index: int = -1):
        """Copy a message to clipboard.

        Hovers over the target message to reveal action buttons, then clicks
        the copy button within that message. Waits for the clipboard operation
        to complete.

        Args:
            message_index: Index of message to copy (-1 for last)
        """
        logger.info(f"Copying message at index {message_index}")

        # Get the target message block
        message_block = self.messages_container.nth(message_index)
        message_block.scroll_into_view_if_needed()

        # Hover over the message to reveal action buttons
        message_block.hover()
        self.page.wait_for_timeout(500)  # Wait for hover effect

        # Find and click the copy button within this message. "Copy markdown"
        # keeps the pre-split behaviour (the single icon copied markdown):
        # AI answer or user message on the EL-5838 build, or the single
        # `chat-copy-button` on an older build (see wait_for_ai_response).
        cls = type(self)
        copy_button = (
            cls.copy_markdown_action_button.resolve(message_block)
            .or_(cls.user_copy_markdown_action_button.resolve(message_block))
            .or_(cls.copy_action_button.resolve(message_block))
        )
        if copy_button.count() == 0:
            from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
            raise PlaywrightTimeoutError(
                f"No copy button found on message at index {message_index}"
            )
        copy_button.first.click()

        # Wait for clipboard API to complete (async operation)
        self.page.wait_for_timeout(500)
        logger.info("Copy to clipboard completed")

    @action("Delete message")
    def delete_message(self, message_index: int = -1):
        """Delete a message by hovering over it and clicking the delete button.

        The delete button has NO aria-label. It's a button inside a generic
        container with text "Delete". The button only becomes visible on hover
        over the message. After clicking, a confirmation dialog appears.

        Args:
            message_index: Index of message to delete (-1 for last)
        """
        logger.info(f"Deleting message at index {message_index}")

        # Get the target message block
        message_block = self.messages_container.nth(message_index)
        message_block.scroll_into_view_if_needed()

        # Hover over the message to reveal action buttons
        message_block.hover()
        self.page.wait_for_timeout(500)  # Wait for hover effect

        # Find the delete button within this message
        # The delete button structure:
        # - It's the 3rd button after Copy and Regenerate buttons
        # - Inside a generic with accessible name "Delete"
        # - Has NO aria-label attribute

        # Strategy: Get all buttons in the message, filter by position
        # Buttons appear in order: Copy (index 0), Regenerate (index 1), Delete (index 2)
        buttons = message_block.locator('button')
        button_count = buttons.count()
        logger.info(f"Found {button_count} buttons in message")

        # The delete button is typically the last button (or 3rd if all 3 are present)
        # Use -1 to get the last button which should be Delete
        delete_button = buttons.last

        # Click the delete button
        delete_button.click(force=True)
        logger.info("Clicked delete button")

        # Handle the confirmation dialog
        dialog = Dialog.wait_for(self.page, timeout=5000)
        Dialog.click_button(dialog, "Confirm")
        logger.info("Confirmed message deletion")

        # Wait for deletion to complete
        self.page.wait_for_timeout(1000)
        
    @action("Regenerate response")
    def regenerate_response(self):
        """Click regenerate button on last AI message."""
        logger.info("Regenerating AI response")
        self.regenerate_button.click()
        
    @action("Search participants")
    def search_participants_with_hash(self, query: str):
        """Use # to search for participants to add.

        Types ``#query`` into the message input and waits for a dropdown.

        Args:
            query: Search query after #

        Raises:
            TimeoutError: If no dropdown appears within 5 seconds.
        """
        logger.info(f"Searching participants with #{query}")
        self.message_input.fill(f"#{query}")
        # Wait for search results dropdown (multiple possible selectors)
        self.page.wait_for_selector(
            '[role="listbox"], [role="option"], [class*="dropdown"], '
            '[class*="popper"], [class*="autocomplete"], [class*="mention"]',
            timeout=5000,
        )
        
    @action("Select participant")
    def select_participant_from_search(self, participant_name: str):
        """Select a participant from # search results.
        
        Args:
            participant_name: Name of participant to select
        """
        logger.info(f"Selecting participant: {participant_name}")
        option = self.page.get_by_role("option", name=participant_name).first
        option.click()
        
    def edit_context_settings(self):
        """Open context settings dialog."""
        logger.info("Opening context settings")
        self.edit_context_button.click()
        
    def toggle_internal_tools(self):
        """Toggle internal tools checkbox."""
        logger.info("Toggling internal tools")
        self.internal_tools_toggle.click()

    def close_open_dialogs(self):
        """Close any open dialogs or modals by pressing Escape."""
        dialog = self.page.locator('[role="dialog"], [class*="MuiDialog-root"], [class*="modal"]')
        if dialog.count() > 0:
            self.page.keyboard.press("Escape")
            self.page.wait_for_timeout(500)

    def wait_for_model_menu(self, timeout: int = 5000):
        """Wait for model selector menu to appear after clicking.

        Returns the menu locator.
        """
        menu = self.page.locator('[role="menu"], [role="listbox"], [class*="menu"], [class*="popover"]')
        menu.first.wait_for(state="visible", timeout=timeout)
        return menu

    def wait_for_hash_search_dropdown(self, timeout: int = 5000):
        """Wait for # mention search results panel to appear.

        In v2.0.3+, typing #query shows a search results panel above the input
        with matching agents, pipelines, etc.

        Returns the search results panel locator or raises TimeoutError.
        """
        # Look for the search results panel that contains "Search results" heading
        # or the results container with agent/pipeline items
        search_results = self.page.locator(
            ':has-text("Search results"), '
            '[class*="dropdown"], [class*="popper"], '
            '[class*="autocomplete"], [class*="mention"]'
        ).filter(has=self.page.locator(':text("agent"), :text("pipeline")'))

        search_results.first.wait_for(state="visible", timeout=timeout)
        return search_results

    def get_hash_search_first_option(self):
        """Get the first clickable option from hash search results.

        The hash search panel structure:
        - "Search results" title
        - List of participant cards with EntityIcon + name text

        Each card contains an SVG icon and the participant name in a Typography.
        Returns the first clickable card locator or None if no options.
        """
        # Find the search results panel
        results_title = self.page.locator('text=/search results/i').first
        if results_title.count() == 0:
            return None

        # Go up to the container and find clickable cards with icons
        container = results_title.locator('xpath=ancestor::div[3]')

        # Participant cards have an SVG icon and text
        cards = container.locator('div').filter(
            has=self.page.locator('svg')
        ).filter(
            has=self.page.locator('p:not(:has-text("Search results")):not(:has-text("No matching"))')
        )

        if cards.count() > 0:
            return cards.first

        # Fallback: look for any element with agent/pipeline type labels
        cards = container.locator('div:has(p:text("agent")), div:has(p:text("pipeline"))')
        if cards.count() > 0:
            return cards.first

        return None


    def is_hash_search_dropdown_visible(self) -> bool:
        """Check if the # mention search results panel is currently visible.

        Returns:
            True if the search results panel is visible, False if it has closed.
        """
        search_results = self.page.get_by_text("Search results")
        return search_results.count() > 0 and search_results.first.is_visible()

    def wait_for_search_dialog(self, timeout: int = 5000):
        """Wait for search conversations input to appear.

        Clicking "Search chats" button opens an inline search textbox
        (not a modal dialog). Placeholder is "Search conversations...".

        Returns the search input locator.
        """
        search_input = self.page.locator(
            'input[placeholder*="Search conversations"], '
            'input[placeholder*="Search chats"], '
            '[role="searchbox"]'
        )
        search_input.first.wait_for(state="visible", timeout=timeout)
        return search_input

    def wait_for_sidebar_expanded(self, timeout: int = 5000):
        """Wait for sidebar to expand and show full labels."""
        # Sidebar items are buttons with text labels when expanded
        # Use exact=True to avoid matching conversation items with "Agents" in their name
        agents_btn = self.page.get_by_role("button", name="Agents", exact=True)
        agents_btn.wait_for(state="visible", timeout=timeout)

    def has_error_notification(self) -> bool:
        """Check if an error notification is present on the page.

        Returns:
            True if error notification visible, False otherwise.
        """
        error = self.page.locator('[role="alert"], [class*="error"], [class*="notification"]')
        return error.count() > 0 and error.first.is_visible()

    def open_search_conversations(self):
        """Open search conversations via the Search chats button.

        Uses the "Search chats" button in the conversations panel header.
        This reveals an inline search textbox (not a dialog).
        """
        logger.info("Opening search conversations via button")
        search_btn = self.page.get_by_role("button", name="Search chats")
        search_btn.wait_for(state="visible", timeout=5000)
        search_btn.click()
        
    def navigate_to_agents(self):
        """Navigate to Agents page via the sidebar drawer."""
        logger.info("Navigating to Agents")
        self.open_sidebar()
        # Sidebar items are buttons with accessible names
        # Use exact=True to avoid matching conversation items with "Agents" in their name
        agents_btn = self.page.get_by_role("button", name="Agents", exact=True)
        agents_btn.wait_for(state="visible", timeout=5000)
        agents_btn.click()

    # ------------------------------------------------------------------
    # "+ Create New Agent" canvas entry point (ELITEA-2166)
    # ------------------------------------------------------------------

    def get_open_plus_menu_item_count(self) -> int:
        """Return how many top-level plus-menu items are currently rendered.

        Scoped by the shared ``-menuitem`` testid suffix (``PLUS_MENU_ITEM_SUFFIX``);
        safe page-wide since MUI Poppers in this codebase unmount their
        contents while closed — same precedent as
        ``get_open_conversation_menu_item_count()`` below.
        """
        return self.page.locator(self.PLUS_MENU_ITEM_SUFFIX).count()

    def get_open_plus_menu_item_testids(self) -> list[str]:
        """Return the sorted ``data-testid`` of every top-level plus-menu item
        currently rendered (ELITEA-2166 — enumerate the set, never hardcode a count)."""
        ids = self.page.locator(self.PLUS_MENU_ITEM_SUFFIX).evaluate_all(
            "els => els.map(e => e.getAttribute('data-testid'))"
        )
        return sorted(ids)

    @action("Open Create New Agent canvas")
    def open_create_new_agent_canvas(self, timeout: int = 10000):
        """Open the in-chat 'Create New Agent' canvas.

        Flow: click plus_menu_button -> CLICK agents_menuitem (the Agents
        submenu opens on click on STAGE2 — hover did not reveal it, ELITEA-2166
        re-analysis; same as ``test_new_conversation_add_participants``) ->
        click agents_create_new_button.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Opening Create New Agent canvas via plus menu")
        self.plus_menu_button.wait_for(state="visible", timeout=timeout)
        self.plus_menu_button.click()
        self.agents_menuitem.wait_for(state="visible", timeout=timeout)
        self.agents_menuitem.click()
        self.agents_create_new_button.wait_for(state="visible", timeout=timeout)
        self.agents_create_new_button.click()
        logger.info("Create New Agent canvas opened")

    @action("Open Create New Pipeline canvas")
    def open_create_new_pipeline_canvas(self, timeout: int = 10000):
        """Open the in-chat 'Create New Pipeline' canvas (ELITEA-2079).

        Flow: click plus_menu_button -> HOVER pipelines_menuitem (reveals
        the Pipelines submenu via onMouseEnter, same mechanism as
        ``open_create_new_agent_canvas``) -> click
        pipelines_create_new_button.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Opening Create New Pipeline canvas via plus menu")
        self.plus_menu_button.wait_for(state="visible", timeout=timeout)
        self.plus_menu_button.click()
        self.pipelines_menuitem.wait_for(state="visible", timeout=timeout)
        self.pipelines_menuitem.hover()
        self.pipelines_create_new_button.wait_for(state="visible", timeout=timeout)
        self.pipelines_create_new_button.click()
        logger.info("Create New Pipeline canvas opened")

    @action("Open Create New MCP canvas")
    def open_create_new_mcp_canvas(self, timeout: int = 10000):
        """Open the in-chat 'Create New MCP' canvas (ELITEA-2085).

        Flow: click plus_menu_button -> HOVER mcps_menuitem (reveals the
        MCPs submenu via onMouseEnter, same mechanism as
        ``open_create_new_agent_canvas``) -> click mcps_create_new_button.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Opening Create New MCP canvas via plus menu")
        self.plus_menu_button.wait_for(state="visible", timeout=timeout)
        self.plus_menu_button.click()
        self.mcps_menuitem.wait_for(state="visible", timeout=timeout)
        self.mcps_menuitem.hover()
        self.mcps_create_new_button.wait_for(state="visible", timeout=timeout)
        self.mcps_create_new_button.click()
        logger.info("Create New MCP canvas opened")

    @action("Click table edit icon")
    def click_table_edit_icon(self, timeout: int = 10000):
        """Click the pencil/edit icon on an AI-generated Markdown table
        (ELITEA-2086/2087), opening the table edit canvas.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Clicking table edit icon")
        self.table_edit_button.wait_for(state="visible", timeout=timeout)
        self.table_edit_button.click()

    @action("Click diagram edit icon")
    def click_diagram_edit_icon(self, timeout: int = 10000):
        """Click the pencil/edit icon on an AI-generated Mermaid diagram
        (ELITEA-2088), opening the diagram edit canvas.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Clicking diagram edit icon")
        self.diagram_edit_button.wait_for(state="visible", timeout=timeout)
        self.diagram_edit_button.click()

    # ------------------------------------------------------------------
    # Conversation management helpers
    # ------------------------------------------------------------------

    @action("Create new conversation")
    def click_create_conversation(self, timeout: int = 10000):
        """Click the "+ Conversation" button in the sidebar.

        Uses data-testid attribute locator for stability across label changes.
        The button label varies by current route (e.g. "Chat" on /chat, "Create"
        on settings pages) so text-based locators are unreliable.

        LOCATOR: [data-testid="sidebar-new-chat-button"]

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Clicking +Conversation button")
        btn = self.page.get_by_test_id("sidebar-new-chat-button").first
        btn.wait_for(state="visible", timeout=timeout)
        btn.click(force=True)
        # Wait for the "Creating conversation..." state to finish
        self.page.wait_for_timeout(1000)
        # networkidle is best-effort: /chat has a persistent WebSocket that
        # keeps the network active indefinitely, preventing networkidle from
        # being reached.  The message_input wait below is the real signal.
        try:
            self.wait_for_network(timeout=timeout)
        except Exception:
            logger.debug("click_create_conversation: networkidle not reached — continuing")
        # The message input should become available in the new conversation
        self.message_input.wait_for(state="visible", timeout=timeout)
        logger.info("New conversation created, URL: %s", self.page.url)

    @action("Create new conversation")
    def click_create_new_conversation(self, timeout: int = 10000):
        """Click the "+Conversation" button in the sidebar.

        Uses data-testid attribute locator for stability across label changes.

        LOCATOR: [data-testid="sidebar-new-chat-button"]

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Clicking +Conversation button")
        btn = self.page.get_by_test_id("sidebar-new-chat-button").first
        btn.wait_for(state="visible", timeout=timeout)
        btn.click(force=True)
        self.page.wait_for_timeout(1000)
        # networkidle is best-effort: /chat has a persistent WebSocket that
        # keeps the network active indefinitely, preventing networkidle from
        # being reached.  The message_input wait below is the real signal.
        try:
            self.wait_for_network(timeout=timeout)
        except Exception:
            logger.debug("click_create_new_conversation: networkidle not reached — continuing")
        self.message_input.wait_for(state="visible", timeout=timeout)
        logger.info("New conversation created, URL: %s", self.page.url)

    def get_conversation_list_items(self):
        """Return a Playwright locator for conversation items in the sidebar list.

        Each conversation is rendered as a <button> element that is a direct
        child of the conversation list container.  That container also holds
        date-group headers (h6 elements like "Today", "Yesterday") as siblings.

        The selector ``:has(h6) > button`` exploits this structural relationship:
        - ``:has(h6)`` — the list container that holds at least one date-group heading
        - ``> button`` — direct-child conversation item buttons only

        This avoids brittle CSS class names (which are MUI-generated and change
        between builds) and correctly excludes toolbar buttons (which are nested
        deeper or have aria-label attributes).
        """
        return self.page.locator(':has(h6) > button')

    def is_conversation_group_visible(self, group: str = "today", timeout: int = 5000) -> bool:
        """Return True if the date-group container for *group* is visible.

        LOCATOR: ``CONVERSATION_GROUP_HEADER`` (``chat-conversation-group-
        header-{group}``, added ELITEA-2095) — a stable testid replacing a
        raw ``<h6>``-text lookup. The container renders whenever the group
        has at least one conversation and is expanded by default
        (``DEFAULT_EXPANDED_GROUP`` in EliteaUI); it is NOT scoped to the
        collapsed/expanded animation state itself — callers wanting to
        assert "expanded" do so via ``is_conversation_in_group()`` finding a
        real item underneath, per the project's state-via-data-attribute
        policy (there is no separate collapsed/expanded testid).

        Args:
            group: Date-group key — "today" (default), "this_week", or
                "older".
            timeout: Maximum wait time in milliseconds.
        """
        container = self.page.locator(self.CONVERSATION_GROUP_HEADER.format(group))
        try:
            container.first.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False

    def get_conversation_group_header(self, group: str = "today"):
        """Return the Locator for a date-group heading container.

        Same handle as ``is_conversation_group_visible`` (``CONVERSATION_
        GROUP_HEADER``), but returns the raw Locator instead of a bool —
        needed by callers that compare its ``bounding_box()`` against
        another element (e.g. ELITEA-2132's "new folder entry renders
        ABOVE the 'Today' heading" positional check), not just whether it
        exists.

        Args:
            group: Date-group key — "today" (default), "this_week", or
                "older".
        """
        return self.page.locator(self.CONVERSATION_GROUP_HEADER.format(group))

    def is_conversation_in_group(
        self, conversation_id: str | int, group: str = "today", timeout: int = 5000,
    ) -> bool:
        """Return True if *conversation_id* renders inside date-group *group* specifically.

        Scopes the dynamic ``CONVERSATION_ITEM`` testid WITHIN the dynamic
        ``CONVERSATION_GROUP_HEADER`` container (DateGroup.jsx renders the
        header row and its own Collapse'd conversation items in one outer
        element) — this is what actually proves "conversation X is under
        Today", not merely that both render somewhere on the page. Replaces
        the raw ``:has(h6) > button`` CSS in ``get_conversation_list_items()``
        (tracked tech debt, role-overrides.md) for Today-scoping.

        Args:
            conversation_id: Numeric conversation id.
            group: Date-group key — "today" (default), "this_week", or
                "older".
            timeout: Maximum wait time in milliseconds.
        """
        group_container = self.page.locator(self.CONVERSATION_GROUP_HEADER.format(group))
        item = group_container.locator(self.CONVERSATION_ITEM.format(conversation_id))
        try:
            item.first.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False

    @action("Select conversation in date-group")
    def click_conversation_in_group(
        self, conversation_id: str | int, group: str = "today", timeout: int = 5000,
    ):
        """Click the conversation item scoped within date-group *group*.

        Args:
            conversation_id: Numeric conversation id.
            group: Date-group key — "today" (default), "this_week", or
                "older".
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Clicking conversation %s in group %r", conversation_id, group)
        group_container = self.page.locator(self.CONVERSATION_GROUP_HEADER.format(group))
        item = group_container.locator(self.CONVERSATION_ITEM.format(conversation_id))
        item.wait_for(state="visible", timeout=timeout)
        item.click(force=True)
        self.wait_for_network(timeout=timeout)

    @action("Select any other conversation")
    def click_first_other_conversation(self, exclude_id: str | int, timeout: int = 5000):
        """Click the first sidebar conversation item OTHER than *exclude_id*.

        Used to force a genuine navigation away from the currently-open
        conversation: the bare "/chat" route auto-redirects back to the
        last-viewed conversation (SPA "resume" behavior), so navigating to
        it does not reliably leave a specific conversation — clicking a
        DIFFERENT real conversation does (ELITEA-2095 case step 2).

        Args:
            exclude_id: Conversation id to skip.
            timeout: Maximum wait time in milliseconds.

        Raises:
            AssertionError: If no other conversation item is found.
        """
        items = self.page.locator(self.CONVERSATION_ITEM_PREFIX)
        items.first.wait_for(state="visible", timeout=timeout)
        exclude_testid = f"chat-conversation-item-{exclude_id}"
        for i in range(items.count()):
            item = items.nth(i)
            target_testid = item.get_attribute("data-testid")
            if target_testid != exclude_testid:
                logger.info("Clicking other conversation: %s", target_testid)
                item.click(force=True)
                # A deterministic wait on the URL, not wait_for_network(): the
                # resulting client-side route change may involve no new
                # network request (conversation data already cached), so
                # networkidle can report "settled" before the SPA's router
                # has actually pushed the new URL — confirmed live, this was
                # a real flake source (ELITEA-2095).
                target_id = target_testid.removeprefix("chat-conversation-item-")
                self.wait_for_conversation_url(target_id, timeout=timeout)
                return
        raise AssertionError(
            f"No other conversation item found besides {exclude_testid!r} "
            "to navigate away to"
        )

    def get_conversation_names(self, timeout: int = 5000) -> list[str]:
        """Return the names of all conversations visible in the sidebar list.

        Uses the same locator as get_conversation_list_items() to ensure consistency.

        Args:
            timeout: Time to wait for at least one item to appear.

        Returns:
            List of conversation name strings (may be empty).
        """
        items = self.get_conversation_list_items()
        try:
            items.first.wait_for(state="visible", timeout=timeout)
        except Exception:
            logger.info("No conversation items visible in list")
            return []
        
        names = []
        for i in range(items.count()):
            try:
                text = items.nth(i).text_content().strip()
                if text:
                    names.append(text)
            except Exception as e:
                logger.debug(f"Failed to extract text from item {i}: {e}")
                continue
        
        logger.info(f"Found {len(names)} conversation(s): {names}")
        return names

    @action("Select conversation")
    def select_conversation_from_list(self, name: str, timeout: int = 5000):
        """Click a conversation in the sidebar list by its name.

        Uses ``force=True`` because MUI overlay divs (``css-1pybsfx``)
        can intercept pointer events in the conversations panel.

        Args:
            name: The conversation name to click.
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Selecting conversation: %s", name)
        item = self.page.locator(f'text="{name}"').first
        item.wait_for(state="visible", timeout=timeout)
        item.click(force=True)
        self.wait_for_network(timeout=timeout)

    @action("Select conversation by ID")
    def select_conversation_by_id(self, conversation_id: str | int, timeout: int = 5000):
        """Click a conversation in the sidebar list by its numeric ID.
        
        This is more reliable than name-based selection because conversation names
        can be auto-renamed after the first message is sent.
        
        Attempts multiple strategies:
        1. Look for data-conversation-id or similar attributes
        2. Look for href containing /chat/{id}
        3. Fallback: extract ID from all visible conversations and match
        
        Args:
            conversation_id: Numeric conversation ID (can be string or int).
            timeout: Maximum wait time in milliseconds.
            
        Raises:
            AssertionError: If conversation with given ID is not found.
        """
        conv_id = str(conversation_id)
        logger.info("Selecting conversation by ID: %s", conv_id)
        
        # Strategy 1: Try data attributes
        item = self.page.locator(
            f'[data-conversation-id="{conv_id}"], '
            f'[data-id="{conv_id}"], '
            f'[id*="conversation-{conv_id}"]'
        ).first
        
        if item.count() > 0:
            logger.info("Found conversation via data attribute")
            item.wait_for(state="visible", timeout=timeout)
            item.click(force=True)
            self.wait_for_network(timeout=timeout)
            return
        
        # Strategy 2: Look for href with /chat/{id}
        item = self.page.locator(f'a[href*="/chat/{conv_id}"]').first
        if item.count() > 0:
            logger.info("Found conversation via href attribute")
            item.wait_for(state="visible", timeout=timeout)
            item.click(force=True)
            self.wait_for_network(timeout=timeout)
            return
        
        # Strategy 3: JavaScript evaluation to find by href in onclick/data
        result = self.page.evaluate(f"""
            () => {{
                const elements = Array.from(document.querySelectorAll('[class*="conversation"]'));
                for (const el of elements) {{
                    const onclick = el.getAttribute('onclick') || '';
                    const href = el.getAttribute('href') || '';
                    const data = el.getAttribute('data-href') || '';
                    if (onclick.includes('{conv_id}') || href.includes('{conv_id}') || data.includes('{conv_id}')) {{
                        return el.textContent || null;
                    }}
                }}
                return null;
            }}
        """)
        
        if result:
            logger.info("Found conversation via JS evaluation, clicking by text: %s", result)
            item = self.page.locator(f'text="{result}"').first
            item.wait_for(state="visible", timeout=timeout)
            item.click(force=True)
            self.wait_for_network(timeout=timeout)
            return
        
        raise AssertionError(
            f"Could not find conversation with ID {conv_id} in the sidebar. "
            "The conversation list may not have loaded, or the ID doesn't match any visible conversation."
        )

    def conversation_exists_in_list(self, name: str, timeout: int = 3000) -> bool:
        """Check whether a conversation with *name* is visible in the sidebar.

        Uses ``:has-text()`` for partial matching because conversation
        names may be truncated with "..." in the sidebar.

        Args:
            name: Conversation name (or prefix) to look for.
            timeout: How long to wait for it to appear.

        Returns:
            True if the conversation is visible, False otherwise.
        """
        try:
            self.page.locator(f':has-text("{name}")').first.wait_for(
                state="visible", timeout=timeout,
            )
            return True
        except Exception:
            return False

    def open_search_conversations_button(self, timeout: int = 5000):
        """Click the search conversations icon/button in the conversations sidebar.

        The search button appears as an icon in the conversations panel header
        inside ``<main>`` (not ``<aside>``).  It has a stable ``aria-label``.

        A banner overlay (z-index 1200) may cover the button on first load,
        so we dismiss it before clicking.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Opening search conversations via button")
        self.dismiss_banner_if_present()
        search_btn = self.page.get_by_test_id("conversation-search-button")
        search_btn.wait_for(state="visible", timeout=timeout)
        search_btn.click()

    @action("Type conversation search query")
    def type_conversation_search_query(self, query: str, timeout: int = 10000):
        """Type *query* into the already-open search input and wait for the
        debounced ``folder/prompt_lib`` filter response to resolve.

        Preconditions: search must already be active (call
        open_search_conversations_button() first — search_conversations_input
        visible). Overwrites any existing text via Ctrl+A + typed keys, which
        also serves as "clear and type" for a follow-up query.

        LOCATOR: search_conversations_input is a plain MUI ``InputBase``
        (SimpleSearchBar.jsx) — click(click_count=3) [triple-click, selects
        all text OS-independently — Ctrl+A does NOT select-all in a Chromium
        text field on macOS, only Meta+A does] + press_sequentially (not
        fill()) so React's controlled onChange actually fires per-keystroke,
        matching the mui-patterns.md convention. The filter fires
        ``GET .../elitea_core/folder/prompt_lib/{project}?...&query=<value>
        &grouped=true`` ~500ms after the last keystroke (useDebounceValue).

        Args:
            query: Substring to search for (case-insensitive match against
                conversation name).
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Typing conversation search query: %r", query)
        self.search_conversations_input.click(click_count=3)
        with self.page.expect_response(
            lambda r: "/folder/prompt_lib/" in r.url and f"query={query}" in r.url,
            timeout=timeout,
        ):
            self.search_conversations_input.press_sequentially(query, delay=50)
        logger.info("Search filter response received for query: %r", query)

    def get_conversation_item(self, conversation_id: str | int):
        """Return the Locator for a single conversation item row by id
        (page-wide, unscoped — CONVERSATION_ITEM). Works for both the plain
        sidebar list and search-mode results (both render the same testid).
        """
        return self.page.locator(self.CONVERSATION_ITEM.format(conversation_id))

    def get_conversation_item_rows(self):
        """Return the Locator matching ALL rendered conversation item rows
        (CONVERSATION_ITEM_PREFIX) — for count assertions on filtered
        search results.
        """
        return self.page.locator(self.CONVERSATION_ITEM_PREFIX)

    @action("Click a conversation item")
    def click_conversation_item(self, conversation_id: str | int, timeout: int = 5000):
        """Click a conversation item row by id (e.g. a search result) to open it.

        Args:
            conversation_id: Numeric conversation id.
            timeout: Maximum wait time in milliseconds.
        """
        item = self.get_conversation_item(conversation_id)
        item.wait_for(state="visible", timeout=timeout)
        item.click()

    def search_conversations_via_button(self, query: str, timeout: int = 5000):
        """Open the search dialog and type a query.

        Args:
            query: Text to type into the search input.
            timeout: Maximum wait time in milliseconds.
        """
        self.open_search_conversations_button(timeout=timeout)
        search_input = self.page.locator(
            '[role="dialog"] input, [role="search"] input, '
            'input[placeholder*="Search"], input[placeholder*="search"]'
        )
        search_input.first.wait_for(state="visible", timeout=timeout)
        search_input.first.fill(query)
        logger.info("Searched conversations for: %s", query)

    def delete_conversation_ui(self, timeout: int = 5000):
        """Delete the current conversation via the UI three-dot / delete button.

        Looks for a delete button inside the conversations panel context
        menu or action buttons, then confirms the deletion dialog.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Deleting conversation via UI")
        # The conversation panel may have a delete icon or context menu
        delete_btn = self.page.locator(
            'button[aria-label="Delete conversation"], '
            'button[aria-label="delete conversation"], '
            'button[aria-label="Delete"]'
        )
        delete_btn.first.wait_for(state="visible", timeout=timeout)
        delete_btn.first.click()

        # Handle confirmation dialog
        dialog = Dialog.wait_for(self.page, timeout=timeout)
        Dialog.click_first_button(dialog, "Confirm", "Delete")
        self.wait_for_network(timeout=timeout)
        logger.info("Conversation deleted via UI")

    def open_conversation_menu(self, conv_name: str = None, timeout: int = 5000):
        """Open the three-dot context menu on a conversation list item.

        Hovers the conversation item to reveal the hidden menu button,
        then clicks it via JS (to bypass MUI overlay).  If *conv_name*
        is ``None``, operates on the first conversation in the list.

        Args:
            conv_name: Name of the conversation to target.
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Opening conversation menu for: %s", conv_name or "(first)")
        if conv_name:
            item = self.page.locator(
                f'[role="button"][aria-roledescription="draggable"]:has-text("{conv_name}")'
            ).first
        else:
            item = self.page.locator(
                '[role="button"][aria-roledescription="draggable"]'
            ).first
        item.wait_for(state="visible", timeout=timeout)
        item.hover()
        self.page.wait_for_timeout(500)

        # Click the three-dot button via JS — it may be hidden by CSS
        menu_btn = item.locator("#conversation-menu-action")
        menu_btn.wait_for(state="attached", timeout=timeout)
        menu_btn.evaluate("el => el.click()")
        self.page.wait_for_timeout(300)
        logger.info("Conversation context menu opened")

    @action("Rename conversation")
    def rename_conversation_via_menu(
        self, new_name: str, conv_name: str = None, timeout: int = 5000,
    ):
        """Rename a conversation using the three-dot → Rename flow.

        Opens the context menu, clicks *Rename*, clears the inline input,
        types *new_name*, and presses Enter to confirm.

        Args:
            new_name: The new conversation name.
            conv_name: Current name of the conversation (``None`` = first).
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Renaming conversation to '%s'", new_name)
        self.open_conversation_menu(conv_name, timeout=timeout)

        # Click "Rename" menu item (was "Edit" in older versions)
        self.page.locator('[role="menuitem"]:has-text("Rename")').click()
        self.page.wait_for_timeout(500)

        # Find the inline rename input (MUI Input or textbox)
        rename_input = self.page.locator(
            "input.MuiInputBase-input.MuiInput-input, "
            '[class*="conversation"] input, '
            'input[type="text"]'
        ).first
        rename_input.wait_for(state="visible", timeout=timeout)
        rename_input.clear()
        rename_input.fill(new_name)
        rename_input.press("Enter")
        self.page.wait_for_timeout(500)
        self.wait_for_network(timeout=timeout)
        logger.info("Conversation renamed to '%s'", new_name)

    @action("Delete conversation")
    def delete_conversation_via_menu(
        self, conv_name: str = None, timeout: int = 5000,
    ):
        """Delete a conversation via three-dot → Delete → confirm dialog.

        Args:
            conv_name: Name of the conversation to delete (``None`` = first).
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Deleting conversation via three-dot menu: %s", conv_name or "(first)")
        self.open_conversation_menu(conv_name, timeout=timeout)

        # Click "Delete" menu item
        self.page.locator('[role="menuitem"]:has-text("Delete")').click()

        # Handle confirmation dialog
        dialog = Dialog.wait_for(self.page, timeout=timeout)
        Dialog.click_button(dialog, "Delete")
        self.wait_for_network(timeout=timeout)
        logger.info("Conversation deleted via menu")

    def click_create_folder(self, timeout: int = 5000):
        """Click the "Create folder" button in the Conversations panel.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Clicking Create folder")
        btn = self.page.get_by_label("Create folder").get_by_role("button")
        btn.wait_for(state="visible", timeout=timeout)
        btn.click()

    def get_delete_button_count(self) -> int:
        """Get count of delete message buttons visible on the page.

        Delete buttons have aria-label="Delete" and appear on hover
        over messages. This count indicates the number of messages
        that have been interacted with or are actively shown.

        Returns:
            Number of delete buttons found
        """
        delete_btns = self.page.locator('button[aria-label="Delete"]')
        count = delete_btns.count()
        logger.info(f"Delete button count: {count}")
        return count

    def wait_for_conversation_url(self, conv_id: str, timeout: int = 10000):
        """Wait for URL to reflect the conversation ID.

        Args:
            conv_id: Conversation ID to wait for in URL
            timeout: Maximum wait time in milliseconds
        """
        logger.info(f"Waiting for URL to contain /chat/{conv_id}")
        self.page.wait_for_url(
            lambda url: f"/chat/{conv_id}" in url,
            timeout=timeout
        )

    def wait_for_naming_label_to_resolve(self, timeout: int = 10000):
        """Wait for 'Naming' placeholder to be replaced with actual title.

        After creating a conversation, the backend asynchronously generates
        a title based on the first message. The UI shows "Naming" as a
        placeholder until this completes.

        Args:
            timeout: Maximum wait time in milliseconds
        """
        logger.info("Waiting for 'Naming' label to resolve to actual title")
        naming_label = self.page.locator('text="Naming"')
        if naming_label.count() > 0:
            try:
                naming_label.first.wait_for(state="hidden", timeout=timeout)
                logger.info("Naming label resolved")
            except Exception as e:
                logger.info(f"Naming label did not resolve within timeout: {e}")

    def get_conversation_link_count(self) -> int:
        """Get count of conversation items in the sidebar list.

        Delegates to get_conversation_list_items() which locates role="button"
        elements inside the conversationList panel.

        Returns:
            Number of conversation items found
        """
        items = self.get_conversation_list_items()
        count = items.count()
        logger.info(f"Conversation link count: {count}")
        return count

    def get_conversation_link_titles(self, limit: int = 5) -> list[str]:
        """Get titles of conversations in sidebar (first N items).

        Returns text content of conversation list items, useful for verifying
        titles are not stuck on placeholder values like "Naming".

        Args:
            limit: Maximum number of titles to return

        Returns:
            List of conversation title strings
        """
        items = self.get_conversation_list_items()
        count = min(items.count(), limit)
        titles = [items.nth(i).text_content() or "" for i in range(count)]
        logger.info(f"Conversation link titles (first {limit}): {titles}")
        return titles

    def wait_for_conversations_to_load(self, timeout: int = 5000) -> bool:
        """Wait for at least one conversation to appear in sidebar.

        Returns True if conversations loaded, False if not available.
        Used to verify the conversation list populates after actions.

        Args:
            timeout: Maximum wait time in milliseconds

        Returns:
            True if conversations loaded, False otherwise
        """
        logger.info("Waiting for conversations to load in sidebar")
        items = self.get_conversation_list_items()
        try:
            items.first.wait_for(state="attached", timeout=timeout)
            logger.info("Conversations loaded")
            return True
        except Exception:
            logger.info("No conversations loaded within timeout")
            return False

    def click_delete_menu_item(self):
        """Click Delete menu item in conversation context menu.

        Must be called after open_conversation_menu() has been used
        to reveal the context menu.
        """
        logger.info("Clicking Delete menu item")
        self.page.locator('[role="menuitem"]:has-text("Delete")').click()

    # ------------------------------------------------------------------
    # Conversation context menu by id + delete-confirmation (ELITEA-2114)
    # ------------------------------------------------------------------
    # Distinct from open_conversation_menu()/click_delete_menu_item() above
    # (name-based targeting, raw #conversation-menu-action id + role-text
    # selectors — tracked tech debt, ELITEA-2114 Concrete Handles). These
    # target by conversation id and use the real per-item testids.

    def get_conversation_item(self, conversation_id: str | int):
        """Return the Locator for a conversation's whole sidebar item (id-scoped).

        The SAME testid renders once total regardless of which section
        it's currently in (date-grouped list, inside a folder, or the
        pinned section — ELITEA-2135/ELITEA-2149) — scoping via a parent
        container (e.g. ``CONVERSATION_GROUP_HEADER``, ``FOLDER_ITEM``) is
        what distinguishes location, not a different testid.
        """
        return self.page.locator(self.CONVERSATION_ITEM.format(conversation_id))

    def hover_conversation_item(self, conversation_id: str | int, timeout: int = 5000):
        """Hover *conversation_id*'s sidebar item to reveal its 3-dot menu button.

        The button is present in the DOM at all times but CSS
        ``display:none`` until hover (ConversationItem.jsx's ``menuWrapper``
        style) — this only hovers; it does not click.
        """
        item = self.get_conversation_item(conversation_id)
        item.wait_for(state="visible", timeout=timeout)
        item.hover()

    def get_conversation_menu_button(self, conversation_id: str | int):
        """Return the item-scoped 3-dot menu button Locator for *conversation_id*.

        Returns a Locator (not a bool) so the caller can assert visibility
        transitions with ``expect()`` — same precedent as
        ``get_conversation_list_items()``.
        """
        item = self.page.locator(self.CONVERSATION_ITEM.format(conversation_id))
        return item.locator(self.CONVERSATION_MENU_BUTTON)

    @action("Open conversation context menu")
    def open_conversation_context_menu(self, conversation_id: str | int, timeout: int = 5000):
        """Hover *conversation_id*'s sidebar item and click its scoped 3-dot menu button."""
        logger.info("Opening context menu for conversation %s", conversation_id)
        self.hover_conversation_item(conversation_id, timeout=timeout)
        menu_button = self.get_conversation_menu_button(conversation_id)
        menu_button.wait_for(state="visible", timeout=timeout)
        menu_button.click(force=True)

    def get_conversation_menu_item(self, item_key: str):
        """Return the Locator for a context-menu item by its stable key.

        *item_key* must be one of ``CONVERSATION_MENU_ITEM_KEYS``. Assumes
        the conversation's context menu is already open (see
        ``open_conversation_context_menu()``).
        """
        return self.page.locator(self.CONVERSATION_MENU_ITEM.format(item_key))

    def get_open_conversation_menu_item_count(self) -> int:
        """Return how many context-menu items are currently rendered.

        Scoped to whichever conversation's menu is open (menus unmount
        their items while closed, so this can't pick up a stale menu).
        """
        return self.page.locator(self.CONVERSATION_MENU_ITEM_PREFIX).count()

    def get_open_conversation_menu_items(self):
        """Return the Locator matching every currently rendered context-menu item."""
        return self.page.locator(self.CONVERSATION_MENU_ITEM_PREFIX)

    def get_open_conversation_menu_item_keys(self) -> list[str]:
        """Return the open context menu's item keys in DOM (= visual) order.

        Enumerates EVERY match of ``CONVERSATION_MENU_ITEM_PREFIX`` and strips the
        ``chat-conversation-menu-`` / ``-menuitem`` affixes from each testid.
        """
        items = self.get_open_conversation_menu_items()
        prefix, suffix = "chat-conversation-menu-", "-menuitem"
        keys = []
        for i in range(items.count()):
            testid = items.nth(i).get_attribute("data-testid") or ""
            keys.append(testid[len(prefix):-len(suffix)])
        return keys

    @action("Export the open chat modal and capture the download")
    def click_export_and_capture_download(self, timeout: int = 30000):
        """Click the modal's Export button inside ``expect_download`` and return the Download."""
        with self.page.expect_download(timeout=timeout) as download_info:
            self.export_chat_modal_export_button.click()
        return download_info.value

    @action("Export with attachments, capturing the transient progress UI and the download")
    def click_export_capturing_progress(self, timeout: int = 60000) -> dict:
        """Click Export while a MutationObserver records the transient progress state.

        The progress block (``export-chat-modal-progress``) and the 'Exporting...'
        button label only exist for the duration of the fetch, so they are
        sampled by an observer installed BEFORE the click (ELITEA-3764).

        Returns ``{"download", "progress_seen", "modal_text"}``.
        """
        self.page.evaluate(
            """([sel, modalSel]) => {
                window.__exportProgress = {seen: false, text: ''};
                const sample = () => {
                    if (document.querySelector(sel)) {
                        window.__exportProgress.seen = true;
                        const m = document.querySelector(modalSel);
                        window.__exportProgress.text = m ? m.innerText : '';
                    }
                };
                window.__exportObserver = new MutationObserver(sample);
                window.__exportObserver.observe(document.body,
                    {subtree: true, childList: true, characterData: true, attributes: true});
                sample();
            }""",
            [self.EXPORT_PROGRESS_SELECTOR, self.EXPORT_MODAL_SELECTOR],
        )
        with self.page.expect_download(timeout=timeout) as download_info:
            self.export_chat_modal_export_button.click()
        download = download_info.value
        info = self.page.evaluate(
            "() => { window.__exportObserver && window.__exportObserver.disconnect(); return window.__exportProgress; }"
        )
        return {"download": download, "progress_seen": info["seen"], "modal_text": info["text"]}

    @action("Rename conversation via inline editor (check icon)")
    def rename_conversation_via_checkmark(self, new_name: str, timeout: int = 5000):
        """Type *new_name* into the already-open inline rename editor and click the check icon.

        Assumes the menu's Rename item was clicked (editor open). Waits for the
        editor to close after the save click.
        """
        logger.info("Saving inline conversation rename: %r", new_name)
        self.conversation_name_input.fill(new_name)
        self.conversation_name_confirm_button.click()
        self.conversation_name_input.wait_for(state="hidden", timeout=timeout)

    def get_conversation_name_cancel_button(self):
        """Return the X (cancel) icon Locator of the open inline rename editor."""
        return self.CONVERSATION_NAME_CANCEL_BUTTON.within(self.conversation_name_confirm_button)

    @action("Click conversation context-menu item")
    def click_conversation_menu_item(self, item_key: str, timeout: int = 5000):
        """Click a context-menu item (e.g. ``"delete"``) by its stable key.

        See ``CONVERSATION_MENU_ITEM_KEYS``. Distinct from the pre-existing
        ``click_delete_menu_item()`` (raw ``:has-text("Delete")`` pattern,
        tracked tech debt) — this resolves the real per-item testid.
        """
        logger.info("Clicking conversation menu item: %s", item_key)
        item = self.get_conversation_menu_item(item_key)
        item.wait_for(state="visible", timeout=timeout)
        item.click()

    # ------------------------------------------------------------------
    # "Move to" submenu flow (ELITEA-2135/ELITEA-2137)
    # ------------------------------------------------------------------

    @action("Click 'Move to' and wait for its submenu")
    def click_move_to_and_wait_for_submenu(self, max_attempts: int = 4, timeout: int = 5000):
        """Click the already-open context menu's 'Move to' item and reliably
        reach the open-submenu state.

        Known, filed defect (EliteaAI/elitea-testing-public#1117): a single
        click on 'Move to' does not reliably open its submenu — roughly
        half of ~6 isolated repros needed a second click, and hovering
        never opens it at all. Live-verified: a longer FIXED wait after one
        click does NOT open it (tested up to 1.5s of pure dwell) — the
        retry CLICK is what's load-bearing, not additional wait time. This
        polls for the submenu's mount (``move_to_create_folder_menuitem``)
        after each click and retries the click itself, up to
        *max_attempts* times.

        Assumes the conversation's context menu is already open (see
        ``open_conversation_context_menu``).

        Args:
            max_attempts: Maximum number of clicks on 'Move to' before
                giving up.
            timeout: Maximum wait time in milliseconds for the initial
                'Move to' item and the overall submenu-open call.

        Raises:
            TimeoutError: if the submenu never mounts within *max_attempts*.
        """
        move_to_item = self.get_conversation_menu_item("move-to")
        move_to_item.wait_for(state="visible", timeout=timeout)
        move_to_item.click()
        for attempt in range(1, max_attempts + 1):
            try:
                self.move_to_create_folder_menuitem.wait_for(state="visible", timeout=500)
                logger.info("'Move to' submenu opened after %d click(s)", attempt)
                return
            except Exception:
                if attempt == max_attempts:
                    raise TimeoutError(
                        f"'Move to' submenu did not open after {max_attempts} "
                        "clicks (known defect EliteaAI/elitea-testing-public#1117)"
                    )
                logger.debug(
                    "'Move to' submenu not open yet — retrying click (attempt %d/%d)",
                    attempt + 1, max_attempts,
                )
                move_to_item.click()

    @action("Open conversation's 'Move to' submenu")
    def open_move_to_submenu(self, conversation_id: str | int, max_attempts: int = 4, timeout: int = 5000):
        """Open *conversation_id*'s context menu, then its 'Move to' submenu.

        Composes ``open_conversation_context_menu`` +
        ``click_move_to_and_wait_for_submenu`` for callers that don't need
        to assert the context menu's own contents first.

        Args:
            conversation_id: Numeric conversation id.
            max_attempts: Forwarded to ``click_move_to_and_wait_for_submenu``.
            timeout: Maximum wait time in milliseconds.
        """
        self.open_conversation_context_menu(conversation_id, timeout=timeout)
        self.click_move_to_and_wait_for_submenu(max_attempts=max_attempts, timeout=timeout)

    def get_move_to_folder_item(self, folder_id: str | int):
        """Return the Locator for an existing folder's entry inside the open 'Move to' submenu."""
        return self.page.locator(self.MOVE_TO_FOLDER_ITEM.format(folder_id))

    @action("Select existing folder in 'Move to' submenu")
    def select_move_to_folder(self, folder_id: str | int, timeout: int = 5000):
        """Click an existing folder's entry inside the open 'Move to' submenu.

        Args:
            folder_id: Numeric id of the target folder.
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Selecting existing folder %s in 'Move to' submenu", folder_id)
        item = self.get_move_to_folder_item(folder_id)
        item.wait_for(state="visible", timeout=timeout)
        item.click()

    @action("Select 'Create folder' in 'Move to' submenu")
    def select_move_to_create_folder(self, timeout: int = 5000):
        """Click 'Create folder' inside the open 'Move to' submenu."""
        logger.info("Selecting 'Create folder' in 'Move to' submenu")
        self.move_to_create_folder_menuitem.wait_for(state="visible", timeout=timeout)
        self.move_to_create_folder_menuitem.click()

    @action("Set folder name in inline editor")
    def set_folder_name(self, name: str):
        """Replace the inline folder-name editor's value via keyboard events.

        MUI/React form fields don't fire ``onChange`` on Playwright's
        ``fill()`` (``.claude/rules/mui-patterns.md``) — click() + clear()
        + press_sequentially() is the project's established pattern
        (``AgentFormPage.fill_form()``) for reliably replacing a
        pre-filled value. A bare ``Control+a`` press without a following
        ``clear()`` was live-verified NOT sufficient here — the select-all
        lost the race against React's own re-render of the default value,
        producing ``"New folder6New folder"`` (input APPENDED, not
        replaced) instead of ``"New folder6"``. Assumes the editor is
        already open and ``folder_name_input`` is visible/focused (e.g.
        right after ``click_create_folder_button()`` or
        ``select_move_to_create_folder()``).

        Args:
            name: New folder name to type.
        """
        logger.info("Setting folder name to %r", name)
        self.folder_name_input.click()
        self.page.wait_for_timeout(100)  # Wait for focus
        self.folder_name_input.clear()
        self.page.wait_for_timeout(100)  # Wait for clear to complete
        self.folder_name_input.press_sequentially(name, delay=30)

    def is_conversation_pinned(self, conversation_id: str | int, timeout: int = 5000) -> bool:
        """Return True if *conversation_id*'s sidebar item carries ``data-pinned="true"``.

        Mirrors ``is_conversation_active``'s state-via-data-attribute
        pattern (ELITEA-2149).
        """
        item = self.page.locator(self.CONVERSATION_ITEM.format(conversation_id))
        item.wait_for(state="visible", timeout=timeout)
        return item.get_attribute("data-pinned") == "true"

    def get_pin_icon(self, conversation_id: str | int):
        """Return the ``PIN_ICON`` Locator scoped inside *conversation_id*'s item.

        ``PIN_ICON`` is a non-unique testid — the same value renders once
        per pinned conversation — so it must always be resolved scoped
        inside a single ``CONVERSATION_ITEM`` (ELITEA-2149), never at page
        level. Returns a Locator (not a bool) so callers can use
        ``.count()`` for the 0->1 transition check or ``expect()`` for
        visibility, same precedent as ``get_conversation_menu_button()``.
        """
        item = self.page.locator(self.CONVERSATION_ITEM.format(conversation_id))
        return item.locator(self.PIN_ICON)

    def is_conversation_active(self, conversation_id: str | int, timeout: int = 5000) -> bool:
        """Return True if *conversation_id*'s sidebar item carries ``data-active="true"``.

        Mirrors the project's state-via-data-attribute pattern
        (``data-expanded`` et al.) — a stable replacement for a CSS-class
        or URL-only proxy for "this row is the highlighted/active
        conversation" (ELITEA-2114).
        """
        item = self.page.locator(self.CONVERSATION_ITEM.format(conversation_id))
        item.wait_for(state="visible", timeout=timeout)
        return item.get_attribute("data-active") == "true"

    def wait_for_conversation_url_change(self, exclude_id: str | int, timeout: int = 10000):
        """Wait until the URL points at ``/chat/{some_id}`` where ``some_id != exclude_id``.

        Used after the ACTIVE conversation is deleted and the app
        auto-selects a replacement: the replacement's id isn't
        deterministic when other conversations exist in the project
        (ELITEA-2114 Automation Hints), so this asserts "moved to SOME
        other conversation" rather than a specific id.
        """
        exclude_str = str(exclude_id)
        logger.info("Waiting for URL to move away from conversation %s", exclude_str)
        self.page.wait_for_url(
            lambda url: bool(re.search(r"/chat/(\d+)", url)) and f"/chat/{exclude_str}" not in url,
            timeout=timeout,
        )

    @action("Confirm delete conversation")
    def confirm_delete_conversation(self, conversation_id: str | int, timeout: int = 10000):
        """Click the delete-confirm button and return the DELETE response.

        Waits for the network response so callers can assert its status
        code (e.g. 204) — proves the deletion is real, not just a
        client-side list splice (ELITEA-2114 Axis 2 addition).
        """
        with self.page.expect_response(
            lambda r: (
                r.request.method == "DELETE"
                and "/conversation/prompt_lib/" in r.url
                and str(conversation_id) in r.url
            ),
            timeout=timeout,
        ) as resp_info:
            self.delete_confirm_button.click()
        return resp_info.value

    # ------------------------------------------------------------------
    # Internal Tools / Image Creation
    # ------------------------------------------------------------------

    def open_internal_tools_menu(self, timeout: int = 5000):
        """Open the Modules panel via plus menu → Modules.

        Clicks plus menu, then "Modules" menuitem to reveal the tools
        panel with toggles for Image creation, Data Analysis, Planner, etc.

        Args:
            timeout: Maximum wait time in milliseconds

        Raises:
            FeatureNotAvailableError: If the plus menu or Modules menuitem
                is not visible
        """
        logger.info("Opening modules menu via plus menu")

        # Dismiss the platform release-notes modal if present — on a cold
        # chat page this session, it is a full-screen overlay that
        # intercepts the plus-menu click below (ELITEA-3370 gate finding,
        # 2026-10-19). Belt-and-suspenders with BasePage.navigate()'s own
        # dismiss_popups() call: callers that skip navigate() (already on
        # /chat) or reach this page via a raw page.goto() still get it.
        self.dismiss_platform_release_banner_if_present()

        # Step 1: Open plus menu
        if not self.plus_menu_button.is_visible():
            raise FeatureNotAvailableError(
                "Plus menu button not visible — feature may not be available "
                "in current UI version"
            )
        self.plus_menu_button.wait_for(state="visible", timeout=timeout)
        self.plus_menu_button.click()
        self.page.wait_for_timeout(300)  # Menu animation

        # Step 2: Click the "Modules" menuitem to reveal the submenu.
        # DEV no longer opens the submenu on hover (adjusted 2026-11,
        # ELITEA-3370 / #2966) — an explicit click is required.
        self.internal_tools_menuitem.wait_for(state="visible", timeout=timeout)
        self.internal_tools_menuitem.click()

        # Wait for the tools panel with switches to appear
        self.page.locator(self.MODULES_TOGGLE_SWITCH_PREFIX).first.wait_for(
            state="visible", timeout=timeout
        )
        logger.info("Modules menu opened")

    def get_visible_switch_count(self) -> int:
        """Count visible toggle switches in internal tools panel.

        Use after open_internal_tools_menu() to verify expected tool count.

        Returns:
            Number of visible switch elements
        """
        return self.page.locator('[role="switch"]').count()

    @action("Enable image creation")
    def enable_image_creation(self, timeout: int = 5000):
        """Enable the Image creation toggle in internal tools menu.

        Opens the internal tools menu if not already open, then enables
        the Image creation switch.

        Args:
            timeout: Maximum wait time in milliseconds
        """
        logger.info("Enabling Image creation")

        # Check if menu is already open by looking for the switch
        image_switch = self.page.get_by_role("switch", name="Image creation")
        if image_switch.count() == 0:
            self.open_internal_tools_menu(timeout=timeout)
            image_switch = self.page.get_by_role("switch", name="Image creation")

        image_switch.wait_for(state="visible", timeout=timeout)

        # Check if already enabled (checked attribute)
        is_checked = image_switch.is_checked()
        if not is_checked:
            image_switch.click()
            logger.info("Image creation enabled")
        else:
            logger.info("Image creation was already enabled")

        # Close the menu by clicking elsewhere
        self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(300)

    @action("Disable image creation")
    def disable_image_creation(self, timeout: int = 5000):
        """Disable the Image creation toggle in internal tools menu.

        Args:
            timeout: Maximum wait time in milliseconds
        """
        logger.info("Disabling Image creation")

        image_switch = self.page.get_by_role("switch", name="Image creation")
        if image_switch.count() == 0:
            self.open_internal_tools_menu(timeout=timeout)
            image_switch = self.page.get_by_role("switch", name="Image creation")

        image_switch.wait_for(state="visible", timeout=timeout)

        is_checked = image_switch.is_checked()
        if is_checked:
            image_switch.click()
            logger.info("Image creation disabled")
        else:
            logger.info("Image creation was already disabled")

        self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(300)

    def is_image_creation_enabled(self, timeout: int = 5000) -> bool:
        """Check if Image creation toggle is enabled.

        Args:
            timeout: Maximum wait time in milliseconds

        Returns:
            True if Image creation is enabled, False otherwise
        """
        image_switch = self.page.get_by_role("switch", name="Image creation")
        if image_switch.count() == 0:
            self.open_internal_tools_menu(timeout=timeout)
            image_switch = self.page.get_by_role("switch", name="Image creation")

        image_switch.wait_for(state="visible", timeout=timeout)
        is_checked = image_switch.is_checked()

        self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(300)

        return is_checked

    # ------------------------------------------------------------------
    # Modules panel toggles — testid-based (ELITEA-2162). New call sites
    # use MODULES_TOGGLE_SWITCH / tool_key, not the role="switch" + display
    # -title handles above (get_internal_tool_switch(),
    # enable/disable_image_creation() — pre-existing, untouched here).
    # ------------------------------------------------------------------

    def get_module_toggle_switch(self, tool_key: str):
        """Return the Locator for a Modules-panel toggle switch by its
        stable internal tool key (testid-based).

        Must be called while the Modules panel is open (after
        open_internal_tools_menu()).

        Args:
            tool_key: Internal tool key, e.g. "image_generation",
                "data_analysis" — see MODULE_TOGGLE_ORDER for the full
                key/accessible-name mapping.
        """
        return self.page.locator(self.MODULES_TOGGLE_SWITCH.format(tool_key))

    def get_module_toggle_switches(self):
        """Return the Locator matching ALL rendered Modules-panel toggle
        switches (MODULES_TOGGLE_SWITCH_PREFIX) — for count assertions
        (e.g. "0 switches" once the panel is closed).
        """
        return self.page.locator(self.MODULES_TOGGLE_SWITCH_PREFIX)

    def get_rendered_module_toggle_keys(self) -> list[str]:
        """Return the tool keys of every rendered Modules-panel toggle, in DOM order.

        The toggle set differs per env (ELITEA-2162), so callers enumerate it
        at runtime instead of relying on MODULE_TOGGLE_ORDER. Reads the
        testid attribute of the already-declared prefix locator.
        """
        prefix = "modules-toggle-"
        ids = self.get_module_toggle_switches().evaluate_all(
            "els => els.map(e => e.getAttribute('data-testid'))"
        )
        return [i[len(prefix):] for i in ids if i and i.startswith(prefix)]

    def get_module_row_titles(self) -> dict[str, str]:
        """Return {module key: row title (first text line)} for every Modules-panel row, in DOM order.

        Rows are ``modules-row-<key>`` list items (ModuleRow.jsx); inner text is
        "<title>\\n<description>". Used to assert how many rows carry a given title.
        """
        prefix = "modules-row-"
        rows = self.page.locator(self.MODULES_ROW_PREFIX).evaluate_all(
            "els => els.map(e => [e.getAttribute('data-testid'), e.innerText])"
        )
        return {tid[len(prefix):]: (text or "").strip().split("\n")[0] for tid, text in rows if tid}

    def verify_module_toggle_order(self, timeout: int = 5000):
        """Assert all MODULE_TOGGLE_ORDER switches are visible, each with
        its expected accessible name, in DOM order.

        Must be called while the Modules panel is open (after
        open_internal_tools_menu()).

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        all_switches = self.get_module_toggle_switches()
        expect(all_switches).to_have_count(len(self.MODULE_TOGGLE_ORDER), timeout=timeout)
        for index, (tool_key, title) in enumerate(self.MODULE_TOGGLE_ORDER):
            expect(all_switches.nth(index)).to_have_attribute(
                "data-testid", f"modules-toggle-{tool_key}", timeout=timeout
            )
            switch = self.get_module_toggle_switch(tool_key)
            expect(switch).to_be_visible(timeout=timeout)
            expect(switch).to_have_accessible_name(title, timeout=timeout)
        logger.info("Verified all %d module toggles in order", len(self.MODULE_TOGGLE_ORDER))

    @action("Toggle a Modules panel switch")
    def click_module_toggle(self, tool_key: str, timeout: int = 10000):
        """Click a Modules-panel toggle switch (testid-based) and wait for
        the PUT that persists ``meta.internal_tools`` to resolve, then wait
        for the "Modules configuration updated" confirmation toast.

        Does NOT close the Modules panel — Escape does not close it
        (live-confirmed); use close_modules_panel() for that.

        LOCATOR: uses ``force=True`` (mui-patterns.md § MUI Overlay
        Interception) — each switch has an adjacent ``InfoTooltip`` icon
        whose ``role="tooltip"`` popper can render over the switch and
        intercept the click if the cursor is still near it from the
        preceding hover-to-open-menu step. Also waits for the switch to be
        ENABLED first — PlusChatButton.jsx briefly disables it while the
        previous toggle's PUT is settling; a click during that window is a
        native no-op (a disabled ``<input>`` ignores clicks even with
        ``force=True``, which only bypasses Playwright's own actionability
        checks, not the browser's disabled-element semantics) and would
        otherwise hang this method's expect_response wait forever.

        Args:
            tool_key: Internal tool key — see MODULE_TOGGLE_ORDER.
            timeout: Maximum wait time in milliseconds.
        """
        switch = self.get_module_toggle_switch(tool_key)
        expect(switch).to_be_enabled(timeout=timeout)
        with self.page.expect_response(
            lambda r: "/elitea_core/conversation/prompt_lib/" in r.url and r.request.method == "PUT",
            timeout=timeout,
        ):
            switch.click(force=True)
        expect(self.toast_message).to_be_visible(timeout=timeout)
        logger.info("Toggled module %r; confirmation toast visible", tool_key)

    @action("Ensure a Modules panel switch is checked")
    def ensure_module_toggle_checked(self, tool_key: str, timeout: int = 10000):
        """Click a Modules-panel toggle switch ON if not already checked,
        WITHOUT waiting for a confirmation toast (ELITEA-3254 family AFS —
        confirmed live: the ``project_context_builder`` toggle shows no
        "Modules configuration updated" toast unlike other toggles, so
        :meth:`click_module_toggle`'s toast-wait hangs on it). Polls the
        switch's own checked state instead — the condition this toggle
        actually guarantees.

        Does NOT close the Modules panel — use :meth:`close_modules_panel`
        for that.

        Args:
            tool_key: Internal tool key — see MODULE_TOGGLE_ORDER.
            timeout: Maximum wait time in milliseconds.
        """
        switch = self.get_module_toggle_switch(tool_key)
        expect(switch).to_be_enabled(timeout=timeout)
        if not switch.is_checked():
            switch.click(force=True)
            expect(switch).to_be_checked(timeout=timeout)
        logger.info("Module %r is checked", tool_key)

    def is_module_toggle_checked(self, tool_key: str) -> bool:
        """Return whether a Modules-panel toggle switch is currently checked.

        Args:
            tool_key: Internal tool key — see MODULE_TOGGLE_ORDER.
        """
        return self.get_module_toggle_switch(tool_key).is_checked()

    def is_module_toggle_visually_checked(self, tool_key: str) -> bool:
        """Return whether a Modules-panel toggle switch's VISUAL indicator
        shows it as checked (ELITEA-2464, case step 6 — "verify each toggle
        displays its current on/off state").

        MUI applies a ``Mui-checked`` CSS class to the switch's ancestor
        ``<span class="MuiSwitch-switchBase">`` — a rendering signal
        independent of the native ``<input>`` element's own ``.checked``
        DOM property (which ``is_module_toggle_checked()`` reads). Both
        derive from the same React ``checked`` prop but are two separately
        rendered DOM signals, so comparing them makes "the toggle displays
        its current state" a real, falsifiable check (a regression where
        the visual class stops tracking the underlying state would be
        caught) rather than reading ``is_checked()`` against itself.
        Live-confirmed 2026-08-07: toggling the switch flips
        ``input.checked`` and the ancestor's ``Mui-checked`` class
        together, from `false`/absent to `true`/present.

        Uses ``evaluate()`` on the testid-anchored switch locator to read
        the ancestor's class list — not a new selector/locator (mui-patterns.md
        precedent, e.g. ``chat_messages_scroll_container.evaluate(...)``).

        Args:
            tool_key: Internal tool key — see MODULE_TOGGLE_ORDER.
        """
        switch = self.get_module_toggle_switch(tool_key)
        return switch.evaluate(
            "el => el.closest('.MuiSwitch-switchBase')?.classList.contains('Mui-checked') ?? false"
        )

    def get_module_toggle_count(self) -> int:
        """Count visible Modules-panel toggle switches (testid-based)."""
        return self.get_module_toggle_switches().count()

    def close_modules_panel(self, timeout: int = 5000):
        """Close the Modules panel via an outside click.

        Escape does NOT close it (live-confirmed: switch count stays at 7
        after Escape) — only a click outside the popper
        (ClickAwayListener in PlusChatButton.jsx, which checks
        ``subMenuRef.contains(event.target)``) does. Clicks the TOP-LEFT
        corner of the scrollable messages region rather than its default
        center — the Modules popper renders as an absolutely-positioned
        overlay that visually covers the CENTER of the messages container
        (live-confirmed: a center-point click's coordinates land inside
        the popper's own bounding box, so ClickAwayListener treats it as
        an inside click and never fires close), so a corner well clear of
        both the plus-menu list and the switches panel is required for a
        genuine "outside" click.

        On a brand-new conversation with zero messages, the scrollable
        messages region (``chat-messages-scroll-container``) has not
        rendered yet (confirmed live, ELITEA-3254 family AFS) — falls back
        to the page's own top-left corner in that case, which is equally
        "outside" the popper.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        if self.chat_messages_scroll_container.count() > 0:
            self.chat_messages_scroll_container.click(position={"x": 10, "y": 10})
        else:
            self.page.mouse.click(10, 10)
        expect(self.get_module_toggle_switches()).to_have_count(0, timeout=timeout)
        logger.info("Modules panel closed via outside click")

    @action("Select model")
    def select_model(self, model_name: str, timeout: int = 5000):
        """Select a specific LLM model from the model selector.

        Args:
            model_name: Name of the model to select (e.g., "GPT-5.2", "Claude 4.6 Sonnet")
            timeout: Maximum wait time in milliseconds
        """
        logger.info(f"Selecting model: {model_name}")

        # Click the model selector to open the dropdown
        self.model_selector.first.click()

        # Wait for menu to appear
        menu = self.page.locator('[role="menu"], [role="listbox"]')
        menu.first.wait_for(state="visible", timeout=timeout)

        # Find and click the model option
        model_option = self.page.locator(f'[role="menuitem"]:has-text("{model_name}")')
        model_option.wait_for(state="visible", timeout=timeout)
        model_option.click()

        # Wait for menu to close and selection to apply
        self.page.wait_for_timeout(500)
        logger.info(f"Model '{model_name}' selected")

    def get_images_in_last_message(self) -> int:
        """Get count of generated images in the last message.

        Returns:
            Number of meaningful images (> 50px) in the last message,
            excluding small UI elements like the sender avatar.
        """
        last_msg = self.messages_container.last
        images = last_msg.locator('img:not([alt="EliteaStage"]):not([class*="avatar"])')
        count = sum(
            1 for i in range(images.count())
            if (box := images.nth(i).bounding_box()) and box["width"] > 50 and box["height"] > 50
        )
        logger.info(f"Found {count} images in last message")
        return count

    def wait_for_image_in_response(self, timeout: int = 60000):
        """Wait for a generated image in the last AI message, failing fast if generation ends without one.

        Uses native browser-side polling (wait_for_function, 100ms interval). Returns as soon
        as an image is found. If the send button re-enables with no image, raises AssertionError
        immediately rather than waiting out the full timeout.

        Avatar images (alt='Elitea' / alt='EliteaStage') are excluded.

        Args:
            timeout: Maximum wait time in milliseconds

        Raises:
            AssertionError: If AI finished responding with no image in last message
            TimeoutError: If timeout is reached before either condition
        """
        from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

        logger.info("Waiting for image in last AI message (timeout=%dms)...", timeout)
        try:
            handle = self.page.wait_for_function(
                """() => {
                    const msgs = document.querySelectorAll(
                        'main ul.MuiList-root > li.MuiListItem-root'
                    );
                    if (!msgs.length) return null;
                    const lastMsg = msgs[msgs.length - 1];

                    // Non-avatar image present — success
                    for (const img of lastMsg.querySelectorAll('img')) {
                        const alt = img.alt || '';
                        if (alt !== 'Elitea' && alt !== 'EliteaStage' && img.src?.length > 0) {
                            return 'image';
                        }
                    }

                    // Fail fast: send button enabled means generation is complete
                    // Use multiple selectors with case-insensitive aria-label match
                    const btn = document.querySelector(
                        '[data-testid="chat-send-button"], button[aria-label*="send" i], button[type="submit"]'
                    );
                    if (btn && !btn.disabled && btn.getAttribute('aria-disabled') !== 'true') {
                        return 'done';
                    }

                    return null;
                }""",
                timeout=timeout,
            )
        except PlaywrightTimeoutError:
            raise TimeoutError(f"No image appeared in response within {timeout}ms")

        result = handle.json_value()
        if result == "image":
            logger.info("Image found in last AI message")
        elif result == "done":
            raise AssertionError("AI finished responding but no image found in last message")

    def get_generated_image_src(self) -> str | None:
        """Get the source URL of the generated image in the last message.

        Skips small UI elements (like the sender avatar, which is < 50px) and
        returns the src of the first large image (width > 50px AND height > 50px).

        Returns:
            Image source URL or None if no generated image found
        """
        last_msg = self.messages_container.last
        images = last_msg.locator('img:not([alt="EliteaStage"]):not([class*="avatar"])')
        for i in range(images.count()):
            img = images.nth(i)
            box = img.bounding_box()
            if box and box["width"] > 50 and box["height"] > 50:
                src = img.get_attribute("src")
                logger.info(f"Generated image src: {src[:50] if src else 'None'}...")
                return src
        return None

    # ------------------------------------------------------------------
    # Participants Panel helpers
    # ------------------------------------------------------------------

    def is_participants_panel_expanded(self) -> bool:
        """Return True if the Participants panel is expanded (showing full content).

        In v2.0.3+, the Participants panel is collapsed by default. When collapsed,
        only a narrow strip with icons is visible. When expanded, the full
        "Participants" title and "Context Budget" section are visible.

        Returns:
            True if the panel is expanded (Participants title is visible).
        """
        participants_title = self.page.locator('main').get_by_text("Participants", exact=True)
        return participants_title.count() > 0 and participants_title.first.is_visible()

    def expand_participants_panel(self, timeout: int = 5000) -> bool:
        """Expand the Participants panel if it's currently collapsed.

        In v2.0.3+, the Participants panel is collapsed by default per AC2.
        This method finds and clicks the expand button (DoubleLeftIcon) to
        show the full panel with Context Budget.

        Args:
            timeout: Maximum wait time in milliseconds.

        Returns:
            True if panel is now expanded, False if expand button not found.
        """
        if self.is_participants_panel_expanded():
            logger.info("Participants panel already expanded")
            return True

        logger.info("Attempting to expand Participants panel...")

        # The expand button is in the collapsed panel area on the right side.
        # It's a button containing the DoubleLeftIcon (chevron pointing left).
        # Look for buttons in the rightmost area of main that aren't in the chat area.
        expand_btn = self.page.evaluate("""() => {
            // Find the collapsed participants panel expand button
            // It's the button in the rightmost section that shows a percentage (0%)
            const mainEl = document.querySelector('main');
            if (!mainEl) return false;

            // Look for buttons near a percentage display (collapsed Context Budget shows "0%")
            const allButtons = mainEl.querySelectorAll('button');
            for (const btn of allButtons) {
                const parent = btn.parentElement;
                if (parent && parent.textContent && /\\d+%/.test(parent.textContent)) {
                    btn.click();
                    return true;
                }
            }

            // Alternative: find the rightmost button in main that's not the message actions
            const rect = mainEl.getBoundingClientRect();
            const rightThreshold = rect.right - 100;  // Within 100px of right edge
            for (const btn of allButtons) {
                const btnRect = btn.getBoundingClientRect();
                if (btnRect.left > rightThreshold && !btn.getAttribute('aria-label')) {
                    btn.click();
                    return true;
                }
            }
            return false;
        }""")

        if expand_btn:
            self.page.wait_for_timeout(500)  # Wait for animation
            if self.is_participants_panel_expanded():
                logger.info("Successfully expanded Participants panel")
                return True

        logger.warning("Could not find Participants panel expand button")
        return False

    def collapse_participants_panel(self, timeout: int = 5000) -> bool:
        """Collapse the Participants panel if it's currently expanded.

        Args:
            timeout: Maximum wait time in milliseconds.

        Returns:
            True if panel is now collapsed, False if collapse button not found.
        """
        if not self.is_participants_panel_expanded():
            logger.info("Participants panel already collapsed")
            return True

        logger.info("Attempting to collapse Participants panel...")

        # The collapse button is next to the "Participants" title
        participants_title = self.page.locator('main').get_by_text("Participants", exact=True)
        if participants_title.count() > 0:
            # Find the button in the same container as the title
            parent = participants_title.first.locator("xpath=ancestor::div[1]")
            collapse_btn = parent.locator('button')
            if collapse_btn.count() > 0:
                collapse_btn.first.click()
                self.page.wait_for_timeout(500)  # Wait for animation
                if not self.is_participants_panel_expanded():
                    logger.info("Successfully collapsed Participants panel")
                    return True

        logger.warning("Could not find Participants panel collapse button")
        return False

    # Participants panel's own expand/collapse toggle IconButton
    # (Participants.jsx, ELITEA-2168) — a deterministic, testid-backed
    # replacement for the raw-JS heuristics above, added for THIS case's own
    # use. The two legacy methods and their existing caller
    # (test_open_conversation_today_section.py) are left untouched
    # (additive-only — Hard Rule 3). State is exposed as
    # ``data-expanded="true"/"false"`` on the same element (testid=identity/
    # state=data-* ruling), never a state-conditional testid.
    participants_panel_toggle_button = LocatorDescriptor(
        testid="chat-participants-panel-toggle-button",
        description=(
            "Participants panel's own expand/collapse IconButton. State: "
            "`data-expanded` attribute ('true'/'false')."
        ),
    )

    @action("Expand Participants panel via its own toggle button")
    def expand_participants_panel_via_toggle(self, timeout: int = 5000):
        """Click the Participants panel's toggle button until it reports expanded.

        Testid-backed replacement for the legacy ``expand_participants_panel()``
        heuristic, for this case's own use (ELITEA-2168) — deterministic,
        does not rely on percentage-text or right-edge-button JS probing.
        """
        self.participants_panel_toggle_button.wait_for(state="visible", timeout=timeout)
        if self.participants_panel_toggle_button.get_attribute("data-expanded") != "true":
            self.participants_panel_toggle_button.click()
        expect(self.participants_panel_toggle_button).to_have_attribute(
            "data-expanded", "true", timeout=timeout,
        )

    @action("Collapse Participants panel via its own toggle button")
    def collapse_participants_panel_via_toggle(self, timeout: int = 5000):
        """Click the Participants panel's toggle button until it reports collapsed.

        Testid-backed replacement for the legacy ``collapse_participants_panel()``
        heuristic, which failed live during this case's own analyst session
        ("Could not find Participants panel collapse button" — AFS §
        Concrete Handles).
        """
        self.participants_panel_toggle_button.wait_for(state="visible", timeout=timeout)
        if self.participants_panel_toggle_button.get_attribute("data-expanded") != "false":
            self.participants_panel_toggle_button.click()
        expect(self.participants_panel_toggle_button).to_have_attribute(
            "data-expanded", "false", timeout=timeout,
        )

    def get_participant_row_by_name(self, name: str, timeout: int = 10000):
        """Return the (expanded PARTICIPANTS panel) participant row matching
        *name* by its visible text (e.g. ``"Reflexion v1.0"``) — ELITEA-2075.

        Resolves via ``PARTICIPANT_ROW_PREFIX`` + ``.filter(has_text=...)``
        rather than the exact ``PARTICIPANT_ROW`` template, since a Catalog/
        public agent's row uniqueId embeds ``PUBLIC_PROJECT_ID`` (a UI-side
        env value this suite has no reason to duplicate) — same "keyed by a
        value not known in advance" idiom as
        ``AgentDetailPage.is_model_option_visible``.

        Call after :meth:`expand_participants_panel_via_toggle` — this reads
        the row rendered in the expanded side panel, not the collapsed
        badge's popper.
        """
        row = self.page.locator(self.PARTICIPANT_ROW_PREFIX).filter(has_text=name)
        row.first.wait_for(state="visible", timeout=timeout)
        return row.first

    def get_participant_row_count(self) -> int:
        """Return the number of participant rows currently rendered in the
        EXPANDED Participants panel (``PARTICIPANT_ROW_PREFIX``, ELITEA-3368).

        Call after :meth:`expand_participants_panel_via_toggle`. Zero means
        no entity (of any type) is currently a chat participant.
        """
        return self.page.locator(self.PARTICIPANT_ROW_PREFIX).count()

    def get_participant_avatar(self, participant_row, timeout: int = 10000):
        """Return the avatar ``<img>`` Locator scoped inside *participant_row*
        (an EXPANDED PARTICIPANTS panel row from
        :meth:`get_participant_row_by_name`) — testid-based
        (``PARTICIPANT_AVATAR``, ELITEA-2361), same scoped-static-testid idiom
        as :meth:`open_agent_participant_settings`'s use of
        ``PARTICIPANT_EDIT_VIEW_BUTTON``.
        """
        avatar = participant_row.locator(self.PARTICIPANT_AVATAR)
        avatar.wait_for(state="visible", timeout=timeout)
        return avatar

    @action("Open agent participant settings (View settings / Edit agent)")
    def open_agent_participant_settings(self, participant_name: str, timeout: int = 10000):
        """Hover the participant row matching *participant_name* in the
        EXPANDED PARTICIPANTS panel and click its "View settings"/"Edit
        agent" icon (``EditParticipantButton`` — same component, same
        testid, for both states — ELITEA-2075).

        Call after :meth:`expand_participants_panel_via_toggle`. Opens the
        agent's settings canvas (``AgentEditor.jsx``) in-place — read-only
        (``viewMode=Public``) for a public agent the user lacks edit
        permission on, editable otherwise.
        """
        logger.info("Opening participant settings for %r", participant_name)
        row = self.get_participant_row_by_name(participant_name, timeout=timeout)
        row.scroll_into_view_if_needed()
        row.hover()
        self.page.wait_for_timeout(300)  # hover-reveal CSS transition

        edit_btn = row.locator(self.PARTICIPANT_EDIT_VIEW_BUTTON)
        edit_btn.wait_for(state="visible", timeout=timeout)
        edit_btn.click(force=True)

    # ------------------------------------------------------------------
    # Context Budget helpers
    # ------------------------------------------------------------------

    def wait_for_context_management_widget(self, timeout: int = 60000) -> None:
        """Expand the Participants panel and wait for the Context management widget."""
        self.expand_participants_panel_via_toggle(timeout=timeout)
        self.context_budget_panel.wait_for(state="visible", timeout=timeout)

    def get_context_window_mode_state(self) -> dict:
        """Return the widget's window-mode state.

        Returns:
            ``{"selected": "balanced"|"full", "balanced_label": str, "full_label": str}``
            where the labels are the tab texts, e.g. ``"Full · 400K"``.
        """
        pressed = {
            mode: tab.get_attribute("aria-pressed") == "true"
            for mode, tab in (
                ("balanced", self.context_window_mode_balanced_tab),
                ("full", self.context_window_mode_full_tab),
            )
        }
        selected = [m for m, on in pressed.items() if on]
        assert len(selected) == 1, f"Exactly one window mode should be selected, got {pressed}"
        return {
            "selected": selected[0],
            "balanced_label": (self.context_window_mode_balanced_tab.text_content() or "").strip(),
            "full_label": (self.context_window_mode_full_tab.text_content() or "").strip(),
        }

    def get_context_budget_available_tokens(self) -> int:
        """Return N from the widget's 'of N tokens' line (usable window after the safety margin)."""
        text = self.context_budget_tokens_display.first.text_content() or ""
        match = re.search(r"of\s+([\d\s\u00a0\u202f,]+)\s*tokens", text)
        if not match:
            raise ValueError(f"Cannot parse 'of N tokens' from {text!r}")
        return int(re.sub(r"[\s\u00a0\u202f,]+", "", match.group(1)))

    def is_context_budget_panel_visible(self) -> bool:
        """Return True if the Context Budget panel is visible in the sidebar.

        The panel only appears after at least one message has been sent in
        the conversation.

        Returns:
            True if the Context Budget heading is visible.
        """
        budget_heading = self.page.locator('main').get_by_text("Context Budget", exact=True)
        visible = budget_heading.count() > 0 and budget_heading.first.is_visible()
        logger.info("Context Budget panel visible: %s", visible)
        return visible

    def wait_for_context_budget_panel(self, timeout: int = 10000) -> None:
        """Wait until the Context Budget panel becomes visible.

        In v2.0.3+, the Participants panel (containing Context Budget) is
        collapsed by default. This method will automatically expand the panel
        if needed before waiting for the Context Budget heading.

        Should be called after sending the first message in a conversation.

        Args:
            timeout: Maximum wait time in milliseconds.

        Raises:
            TimeoutError: If the panel does not appear within *timeout*.
        """
        logger.info("Waiting for Context Budget panel to appear...")

        # First, expand the Participants panel if it's collapsed (v2.0.3+ behavior)
        if not self.is_participants_panel_expanded():
            logger.info("Participants panel is collapsed, expanding it first...")
            self.expand_participants_panel(timeout=timeout // 2)

        budget_heading = self.page.locator('main').get_by_text("Context Budget", exact=True)
        budget_heading.wait_for(state="visible", timeout=timeout)
        logger.info("Context Budget panel is visible")

    def get_context_budget_tokens_text(self) -> str:
        """Return the raw tokens display string from the Context Budget panel.

        The text has the format ``"22 / 64 000 tokens"`` (may include spaces
        in the number for locale formatting).

        Returns:
            Raw text of the token usage line (e.g. ``"22 / 64 000 tokens"``).

        Raises:
            TimeoutError: If the panel is not visible.
        """
        # Find the token display by matching text pattern "N / M tokens"
        # The element is inside the Context Budget panel in the right sidebar
        token_locator = self.page.locator('main').get_by_text(re.compile(r"\d+\s*/\s*[\d\s]+tokens"))
        text = token_locator.first.text_content() or ""
        logger.info("Context Budget tokens display: %r", text)
        return text.strip()

    def get_context_budget_max_tokens(self) -> int:
        """Parse and return the max-tokens value from the Context Budget panel.

        Extracts the second number from ``"22 / 64 000 tokens"``-style text,
        stripping spaces used as thousands separators.

        Returns:
            Max token limit as integer (e.g. 64000 from ``"22 / 64 000 tokens"``).

        Raises:
            ValueError: If the text cannot be parsed.
        """
        text = self.get_context_budget_tokens_text()
        # Format: "N / M tokens" where M may contain spaces (locale thousands sep)
        # e.g. "22 / 64 000 tokens" → max=64000
        # Note: May contain narrow no-break space (\u202f) or regular space
        try:
            after_slash = text.split("/")[1]  # " 64 000 tokens"
            numeric_part = after_slash.replace("tokens", "").strip()  # "64 000"
            # Remove all whitespace characters including Unicode spaces
            cleaned = re.sub(r"[\s\u00a0\u202f,]+", "", numeric_part)
            max_tokens = int(cleaned)
            logger.info("Parsed max tokens from Context Budget: %d", max_tokens)
            return max_tokens
        except (IndexError, ValueError) as exc:
            raise ValueError(
                f"Cannot parse max tokens from Context Budget text: {text!r}"
            ) from exc

    def wait_for_context_budget_max_tokens(self, expected: int, timeout: int = 10000) -> int:
        """Wait until the Context Budget panel's max-tokens reading equals *expected*.

        ``updateContextStrategy`` invalidates the same RTK-Query tag
        ``getContextStatus`` provides, so the sidebar's max-tokens reading
        updates via cache refetch shortly after a successful Save — not
        necessarily within the single ``wait_for_network()`` call right after
        the click (confirmed live: a one-shot read immediately after Save
        can still show the pre-save value). Polls the same
        deadline/poll_interval idiom as ``wait_for_ai_response()`` rather
        than a fixed sleep.

        Returns:
            The final observed max-tokens value (equal to *expected* if this
            returns normally).

        Raises:
            AssertionError: If *expected* is not observed within *timeout*.
        """
        logger.info("Waiting for Context Budget max-tokens to read %d", expected)
        deadline = time.monotonic() + timeout / 1000.0
        poll_interval = 0.5
        last_seen = None
        while time.monotonic() < deadline:
            try:
                last_seen = self.get_context_budget_max_tokens()
                if last_seen == expected:
                    logger.info("Context Budget max-tokens reached %d", expected)
                    return last_seen
            except ValueError:
                pass  # Transient unparseable text during re-render
            time.sleep(poll_interval)
        raise AssertionError(
            f"Context Budget max-tokens did not reach {expected} within {timeout}ms "
            f"(last observed: {last_seen})"
        )

    def get_context_budget_messages_count(self) -> str:
        """Return the Messages counter text from the Context Budget panel (e.g. "4").

        Uses the dedicated ``context-budget-messages-count`` testid rather
        than regex-parsing the whole panel's ``textContent``.

        This is a one-shot read — the counter updates asynchronously shortly
        after the panel becomes visible, so call
        ``wait_for_context_budget_messages_count()`` first when a specific
        value is expected (mirrors the ``wait_for_message_count()`` +
        ``get_message_count()`` pattern used elsewhere in this class).
        """
        text = self.context_budget_messages_count.first.text_content() or ""
        return text.strip()

    def wait_for_context_budget_messages_count(self, expected: str, timeout: int = 10000) -> None:
        """Wait until the Context Budget Messages counter reads *expected*.

        The counter updates asynchronously shortly after the Context Budget
        panel/heading becomes visible — a one-shot read immediately after
        ``wait_for_context_budget_panel()`` can observe a stale value (e.g.
        "0") before the real count renders (confirmed live: PR #693 review
        round 2 reproduced a failure reading '0' where the failure
        screenshot, captured moments later, already showed the correct
        value rendered). Call this before ``get_context_budget_messages_count()``
        whenever a specific value is expected.

        Args:
            expected: Expected counter text (e.g. "4").
            timeout: Maximum wait time in milliseconds.

        Raises:
            TimeoutError: If the counter does not reach *expected* within *timeout*.
        """
        logger.info("Waiting for Context Budget Messages counter to read %r", expected)
        target = self.context_budget_messages_count.filter(
            has_text=re.compile(rf"^\s*{re.escape(expected)}\s*$")
        )
        target.first.wait_for(state="visible", timeout=timeout)
        logger.info("Context Budget Messages counter reached %r", expected)

    def get_context_budget_summaries_count(self) -> str:
        """Return the Summaries counter text from the Context Budget panel (e.g. "0").

        Uses the dedicated ``context-budget-summaries-count`` testid rather
        than regex-parsing the whole panel's ``textContent``.

        This is a one-shot read — see
        ``get_context_budget_messages_count()`` docstring for why
        ``wait_for_context_budget_summaries_count()`` should be called first
        when a specific value is expected.
        """
        text = self.context_budget_summaries_count.first.text_content() or ""
        return text.strip()

    def wait_for_context_budget_summaries_count(self, expected: str, timeout: int = 10000) -> None:
        """Wait until the Context Budget Summaries counter reads *expected*.

        See ``wait_for_context_budget_messages_count()`` for why this poll
        is needed — the same async-update race applies to the Summaries
        counter.

        Args:
            expected: Expected counter text (e.g. "0").
            timeout: Maximum wait time in milliseconds.

        Raises:
            TimeoutError: If the counter does not reach *expected* within *timeout*.
        """
        logger.info("Waiting for Context Budget Summaries counter to read %r", expected)
        target = self.context_budget_summaries_count.filter(
            has_text=re.compile(rf"^\s*{re.escape(expected)}\s*$")
        )
        target.first.wait_for(state="visible", timeout=timeout)
        logger.info("Context Budget Summaries counter reached %r", expected)

    def is_context_budget_warning_visible(self) -> bool:
        """Return True if the high-utilization warning icon is rendered.

        The icon (``context-budget-warning-icon``) is conditionally mounted —
        it does not exist in the DOM at all below 100% utilization — so this
        checks ``count() > 0`` rather than a plain visibility check.
        """
        return self.context_budget_warning_icon.count() > 0 and self.context_budget_warning_icon.first.is_visible()

    def wait_for_context_budget_warning_icon(self, timeout: int = 10000) -> None:
        """Wait until the high-utilization warning icon appears (utilization = 100%)."""
        logger.info("Waiting for Context Budget warning icon (100%% utilization)...")
        self.context_budget_warning_icon.first.wait_for(state="visible", timeout=timeout)
        logger.info("Context Budget warning icon is visible")

    def set_context_strategy_thresholds(
        self, max_context_tokens: int, target_summary_tokens: int, preserve_recent_messages: int
    ) -> None:
        """Set Max Context Tokens + Target Summary Tokens + Preserve Recent
        Messages in the already-open 'Edit context settings' dialog, then Save.

        Requires ``edit_context_settings()`` to have been called first (dialog
        open). Sets Max Context Tokens BEFORE Target Summary Tokens so the
        form's own 'less-than-max-context' validation sees the new ceiling
        before the target value is checked against it.

        Uses click() + select_text() + Backspace + press_sequentially()
        (never fill()) — these are plain MUI text inputs (type="text",
        inputMode="numeric") whose onChange only fires on real keyboard
        events (.claude/rules/mui-patterns.md). A plain ``Control+a`` +
        press_sequentially() (no explicit Backspace) was tried first and
        left the OLD value in place with the new digits prepended in front
        of it (e.g. typing "1000" over a "10000" default produced
        "100010000") — confirmed live; ``select_text()`` + ``Backspace``
        (the existing ``credential_create_page.py`` clear-field pattern)
        reliably empties the field first.

        Args:
            max_context_tokens: New Max Context Tokens value (project MIN 1000).
            target_summary_tokens: New Target Summary Tokens value (project MIN
                100; must stay below ``max_context_tokens``).
            preserve_recent_messages: New Preserve Recent Messages value
                (project MIN 1). Forcing this low is what makes a post-
                summarization Messages-count drop observable — otherwise
                enough raw recent messages stay un-summarized to keep the
                total high regardless of summarization actually running.
        """
        logger.info(
            "Setting context strategy thresholds: max_context_tokens=%d, "
            "target_summary_tokens=%d, preserve_recent_messages=%d",
            max_context_tokens, target_summary_tokens, preserve_recent_messages,
        )
        self.context_modal_max_tokens_input.click()
        self.context_modal_max_tokens_input.select_text()
        self.context_modal_max_tokens_input.press("Backspace")
        self.context_modal_max_tokens_input.press_sequentially(str(max_context_tokens), delay=30)

        self.context_modal_target_summary_tokens_input.click()
        self.context_modal_target_summary_tokens_input.select_text()
        self.context_modal_target_summary_tokens_input.press("Backspace")
        self.context_modal_target_summary_tokens_input.press_sequentially(str(target_summary_tokens), delay=30)

        self.context_modal_preserve_recent_input.click()
        self.context_modal_preserve_recent_input.select_text()
        self.context_modal_preserve_recent_input.press("Backspace")
        self.context_modal_preserve_recent_input.press_sequentially(str(preserve_recent_messages), delay=30)

        self.context_modal_save_button.click()
        self.wait_for_network()
        logger.info("Context strategy thresholds saved")

    def close_context_settings_dialog(self, timeout: int = 5000) -> None:
        """Close the 'Edit context settings' dialog via Escape.

        ContextStrategyModalContent's own keydown handler calls ``onClose()``
        on Escape (mirrors the Cancel button) — no dedicated close-icon
        testid is needed. Saving does not auto-close the dialog, so this is
        a required separate step after ``set_context_strategy_thresholds()``.
        """
        self.page.keyboard.press("Escape")
        Dialog.wait_for_hidden(self.page, timeout=timeout)
        logger.info("Context settings dialog closed")

    # ------------------------------------------------------------------
    # "Add users" modal (ELITEA-2167) — search/select/chip/Add/Cancel/Close
    # picker reached via the plus menu -> "Invite Users" (Team projects
    # only). Distinct from ``open_add_teammate_dialog()`` immediately below,
    # which only detects that SOME picker/dialog opened (raw role-based
    # handles, pre-existing tech debt) — these methods drive the actual
    # picker via the testid-compliant handles added for this case
    # (AddNewUserModal.jsx / AutoCompleteDropDown.jsx / UserSearchSelect.jsx
    # on ``automation/testids``).
    # ------------------------------------------------------------------

    add_users_dialog = LocatorDescriptor(
        testid="add-users-dialog",
        description="'Add users' modal container (AddNewUserModal.jsx via the shared BaseModal).",
    )

    add_users_close_button = LocatorDescriptor(
        testid="add-users-close-button",
        description="X (Close) button in the 'Add users' modal header.",
    )

    add_users_search_input = LocatorDescriptor(
        testid="add-users-search-input",
        description="'Search users...' combobox inside the 'Add users' modal.",
    )

    add_users_cancel_button = LocatorDescriptor(
        testid="add-users-cancel-button",
        description="Cancel button in the 'Add users' modal — discards the pending selection.",
    )

    add_users_confirm_button = LocatorDescriptor(
        testid="add-users-confirm-button",
        description=(
            "Add (confirm) button in the 'Add users' modal — disabled "
            "until at least one user is selected."
        ),
    )

    # Dynamic per-user option row / selected chip — the user id isn't known
    # ahead of a search, so these are PREFIX-match templates (same
    # convention as CONVERSATION_ITEM_PREFIX / MENTION_SKILL_ITEM_PREFIX
    # above), disambiguated by name via ``.filter(has_text=...)`` — the same
    # idiom already used by ``wait_for_context_budget_summaries_count()``.
    ADD_USERS_OPTION_PREFIX = '[data-testid^="add-users-option-"]'
    ADD_USERS_CHIP_PREFIX = '[data-testid^="add-users-chip-"]'

    # Selected chip's own delete (X) icon (ELITEA-2168) — deliberately named
    # "add-users-remove-chip-{userId}", NOT "add-users-chip-remove-{userId}":
    # the latter would start with the same "add-users-chip-" prefix
    # ``ADD_USERS_CHIP_PREFIX`` above already matches, which would make a
    # chip-count/name query also match this delete icon and double-count it
    # (AFS § Concrete Handles amendment). Prefix-match + ``.filter(has_text=
    # ...)`` since the chip's own delete icon has no accessible text of its
    # own — resolved by scoping within the chip container found by name.
    ADD_USERS_CHIP_REMOVE_PREFIX = '[data-testid^="add-users-remove-chip-"]'

    @action("Open Add users modal")
    def open_add_users_modal(self, timeout: int = 10000):
        """Open the 'Add users' modal via the plus menu -> 'Invite Users'.

        Only available in Team projects — ``invite_users_menuitem`` is
        absent entirely (not merely disabled) for Private projects.
        """
        logger.info("Opening 'Add users' modal via plus menu -> Invite Users")
        self.plus_menu_button.wait_for(state="visible", timeout=timeout)
        self.plus_menu_button.click()
        self.invite_users_menuitem.wait_for(state="visible", timeout=timeout)
        self.invite_users_menuitem.click()
        self.add_users_dialog.wait_for(state="visible", timeout=timeout)

    @action("Search and select a user in the Add users modal")
    def search_and_select_add_user(self, query: str, name: str, timeout: int = 10000):
        """Type *query* into the search field and select the option matching *name*.

        Selection filters the already-fetched user list client-side (no
        network call — see AFS § Network Behavior), so the only real wait
        is React re-rendering the option list, not a server round trip —
        waited for via the option's own visibility, never a fixed sleep.

        Resolves the specific option via ``ADD_USERS_OPTION_PREFIX`` (the
        option's own testid is keyed by user id, which is unknown ahead of
        a search) filtered by *name* — the same testid-anchored-locator +
        ``.filter(has_text=...)`` idiom used elsewhere in this class
        (``wait_for_context_budget_summaries_count``), not a raw text
        selector standing alone.

        Args:
            query: Search substring (e.g. "sa").
            name: Exact visible name of the option to select (e.g.
                "Hrach Sargsyan") — case's own examples are not always the
                alphabetically-first match, so position alone can't be
                relied on.
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Searching Add users modal for %r, selecting %r", query, name)
        self.add_users_search_input.click()
        self.add_users_search_input.press_sequentially(query, delay=50)
        option = self.page.locator(self.ADD_USERS_OPTION_PREFIX).filter(has_text=name)
        option.first.wait_for(state="visible", timeout=timeout)
        option.first.click()

    @action("Search and select a user in the Add users modal (verified)")
    def search_and_select_add_user_verified(
        self, query: str, name: str, timeout: int = 10000, retries: int = 2,
    ) -> None:
        """Same intent as ``search_and_select_add_user()``, but verifies the
        typed query actually landed in the search field before waiting for
        the option, retrying the type if it didn't (ELITEA-2168).

        Confirmed live: making several selections in the same open 'Add
        users' session can occasionally leave the search field's
        React-controlled value silently reset to ``''`` right after a
        click+type — the SAME ``onClickOption`` callback that adds a chip
        also calls ``setInputValue('')``, and a late-flushed state update
        from a JUST-PRIOR selection can race in and clobber what was just
        typed. A plain ``press_sequentially()`` has no way to detect this;
        this method reads ``input_value()`` back and retries the type
        (click + clear + retype) if it doesn't match, before ever waiting
        on the option.

        Additive sibling — does NOT modify ``search_and_select_add_user()``
        itself (Hard Rule 3: that method has an existing merged caller,
        ELITEA-2167's test, which is not being regression-tested here).

        Only clears the field when it is NOT already empty. Confirmed live
        this implementation: MUI Autocomplete treats Backspace on an
        ALREADY-empty input as "delete the last selected chip" (a standard
        Autocomplete UX pattern) — pressing Control+a/Backspace
        unconditionally after a just-completed selection (which itself
        resets ``inputValue`` to ``''``) silently DESELECTED the
        previously-added chip instead of merely clearing text, corrupting
        multi-selection sequences (e.g. only the 2nd of 2 queued users
        actually persisted). Clearing is now conditional on the field
        genuinely having leftover content.

        Also waits for the (already-open) modal's org-user list to finish
        its initial async fetch before the FIRST search of a session:
        ``open_add_users_modal()`` only waits for the dialog to be
        visible, not for ``useUserList``'s underlying fetch to resolve —
        searching immediately after open can race a still-empty
        ``optionList``, silently returning zero matches for a query that
        would otherwise succeed a moment later (confirmed live this
        implementation). Detected by clicking the field first and waiting
        for ANY unfiltered option row to render.

        Args:
            query: Search substring (e.g. "sa").
            name: Exact visible name of the option to select.
            timeout: Maximum wait time in milliseconds for the option itself.
            retries: Extra attempts if the typed query doesn't land (default 2).
        """
        option = self.page.locator(self.ADD_USERS_OPTION_PREFIX).filter(has_text=name)
        last_exc: Exception | None = None
        for attempt in range(retries + 1):
            self.add_users_search_input.click()
            try:
                self.page.locator(self.ADD_USERS_OPTION_PREFIX).first.wait_for(
                    state="visible", timeout=timeout,
                )
            except Exception:
                logger.warning(
                    "Add users org-user list not loaded yet — retrying "
                    "(attempt %d/%d)", attempt + 1, retries + 1,
                )
                continue
            if self.add_users_search_input.input_value():
                self.add_users_search_input.press("Control+a")
                self.add_users_search_input.press("Backspace")
            self.add_users_search_input.press_sequentially(query, delay=50)
            try:
                actual = self.add_users_search_input.input_value()
            except Exception:
                actual = None
            if actual != query:
                logger.warning(
                    "Add users search query did not land as typed (got %r, "
                    "expected %r) — retrying (attempt %d/%d)",
                    actual, query, attempt + 1, retries + 1,
                )
                continue
            try:
                option.first.wait_for(state="visible", timeout=timeout)
                option.first.click()
                return
            except Exception as exc:
                last_exc = exc
                logger.warning(
                    "Option %r not found after query %r landed — retrying (attempt %d/%d)",
                    name, query, attempt + 1, retries + 1,
                )
        raise last_exc or AssertionError(
            f"Could not select {name!r} via query {query!r} after {retries + 1} attempts"
        )

    def get_add_users_chip_names(self) -> list[str]:
        """Return the visible names on every currently selected chip in the
        (still-open) 'Add users' modal."""
        chips = self.page.locator(self.ADD_USERS_CHIP_PREFIX)
        return [(chips.nth(i).text_content() or "").strip() for i in range(chips.count())]

    def wait_for_add_users_chip(self, name: str, timeout: int = 5000) -> None:
        """Wait until a chip for *name* is visible in the (open) 'Add users' modal.

        Callers making several ``search_and_select_add_user()`` calls back
        to back (ELITEA-2168 steps needing multiple selections in a row)
        must settle each selection's React re-render before starting the
        next search: the SAME ``onClickOption`` callback that adds the
        chip also resets the search input's ``inputValue`` to ``''`` — a
        rapid next click+type can race that reset and silently drop the
        next query's keystrokes (confirmed live this implementation —
        the option list re-opens unfiltered because the typed query never
        landed). Not needed after a single selection followed by a
        DIFFERENT action (Add/Cancel/Close all already settle their own
        state independently).
        """
        chip = self.page.locator(self.ADD_USERS_CHIP_PREFIX).filter(has_text=name)
        chip.first.wait_for(state="visible", timeout=timeout)

    @action("Remove a selected chip in the Add users modal")
    def remove_add_users_chip(self, name: str, timeout: int = 5000):
        """Click *name*'s own delete (X) icon on its selected chip in the
        (open) 'Add users' modal, deselecting it (ELITEA-2168).

        Resolves the chip container via ``ADD_USERS_CHIP_PREFIX`` filtered
        by *name* (same idiom as ``get_add_users_chip_names()``), then
        clicks its own delete icon scoped WITHIN that chip via
        ``ADD_USERS_CHIP_REMOVE_PREFIX`` — the prefix-match avoids needing
        the user id, which callers of this method don't have (they only
        know the display name that was searched/selected).

        Does NOT call ``dismiss_add_users_dropdown()`` — no results popper
        is open at this point in the flow this method is used for. The
        NEXT action after this call must be ``add_users_confirm_button``
        clicked directly rather than ``click_add_users_confirm()`` — the
        latter unconditionally presses Escape first, which closes the
        whole dialog (not just a results popper) when nothing is open to
        dismiss (AFS § Automation Hints — blind-Escape-after-chip-removal
        gotcha).

        Args:
            name: Exact visible name on the chip to remove (e.g.
                "Tatiana Bontsevich").
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Removing Add users chip for %r", name)
        chip = self.page.locator(self.ADD_USERS_CHIP_PREFIX).filter(has_text=name)
        chip.first.wait_for(state="visible", timeout=timeout)
        chip.first.locator(self.ADD_USERS_CHIP_REMOVE_PREFIX).click()

    def is_add_users_option_present(self, name: str, timeout: int = 3000) -> bool:
        """Return True if an option matching *name* is currently rendered in
        the (already-searched, still-open) 'Add users' results dropdown.

        Used to confirm ``excludedUserIds`` correctly drops already-added
        participants from subsequent searches (AFS Axis 2 addition, step 7)
        — a short default timeout since this is an absence-capable check,
        not a "wait for it to eventually appear" one.
        """
        option = self.page.locator(self.ADD_USERS_OPTION_PREFIX).filter(has_text=name)
        try:
            option.first.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False

    def is_add_users_confirm_enabled(self) -> bool:
        """Return True if the 'Add users' modal's Add button is enabled."""
        return self.add_users_confirm_button.is_enabled()

    def is_add_users_results_open(self) -> bool:
        """Return True if the 'Add users' modal's Autocomplete results
        popper is currently VISIBLE (ELITEA-2168).

        The popper's own visibility is driven purely by
        ``optionList.length > 0 && filteredOptionsCount > 0`` — NOT by
        "was there a recent search action". Confirmed live this
        implementation: removing an already-selected chip via its own
        delete icon can flip this back to true (the removed user is no
        longer excluded, so an empty-query filter now matches again),
        re-opening the results list WITHOUT any further click/type,
        silently intercepting a later click on Add/Cancel/Close. Checks
        each ``ADD_USERS_OPTION_PREFIX`` row's own visibility (CSS
        ``display: none`` on the popper leaves the rows attached but not
        visible) rather than mere DOM presence.
        """
        options = self.page.locator(self.ADD_USERS_OPTION_PREFIX)
        return options.count() > 0 and options.first.is_visible()

    def dismiss_add_users_dropdown(self):
        """Close the still-open MUI Autocomplete results popper WITHOUT
        closing the 'Add users' dialog itself (native Escape).

        MUST be called before clicking Cancel/Add/Close after a selection —
        the popper genuinely covers those buttons and intercepts pointer
        events otherwise (confirmed live, AFS § Automation Hints). Do not
        reach for ``force=True`` — the popper's z-order makes a forced
        click land on an unpredictable element.
        """
        self.page.keyboard.press("Escape")

    @action("Confirm Add users selection")
    def click_add_users_confirm(self, timeout: int = 5000):
        """Dismiss any open results dropdown, then click Add."""
        self.dismiss_add_users_dropdown()
        self.add_users_confirm_button.wait_for(state="visible", timeout=timeout)
        self.add_users_confirm_button.click()

    @action("Cancel Add users modal")
    def click_add_users_cancel(self, timeout: int = 5000):
        """Dismiss any open results dropdown, then click Cancel (discards selection)."""
        self.dismiss_add_users_dropdown()
        self.add_users_cancel_button.wait_for(state="visible", timeout=timeout)
        self.add_users_cancel_button.click()

    @action("Close Add users modal via X")
    def click_add_users_close(self, timeout: int = 5000):
        """Dismiss any open results dropdown, then click the X (Close) button (discards selection)."""
        self.dismiss_add_users_dropdown()
        self.add_users_close_button.wait_for(state="visible", timeout=timeout)
        self.add_users_close_button.click()

    # Selector-string form of PARTICIPANTS_BADGE/PARTICIPANTS_BADGE_BUTTON,
    # for use inside in-page JS (``document.querySelector``) — the count
    # itself is CSS generated content (see the two methods below), which
    # only ``window.getComputedStyle`` can read, so this pairing has to
    # cross into ``page.evaluate``/``page.wait_for_function`` rather than
    # a plain Locator call.
    _PARTICIPANTS_BADGE_BUTTON_SELECTOR = (
        '[data-testid="chat-participants-badge-{}"] [data-testid="chat-participants-badge-button"]'
    )

    def get_participants_badge_count(self, section: str = "users", timeout: int = 5000) -> str:
        """Return the visible count on the collapsed participants badge for
        *section* (e.g. "2" after two invited users are Added, ELITEA-2167).

        The count is rendered as CSS generated content
        (``::after { content: "<n>" }`` — ``CollapsedPerticapantsList.jsx``'s
        ``collapsedTriggerButton`` style), never as real DOM text — confirmed
        live: ``text_content()``/``innerHTML`` on the button return no digits
        at all, only ``window.getComputedStyle(el, '::after').content`` does.
        A DOM-text read (``text_content()``, ``get_by_text``, ``has_text=``)
        can never observe this value, hence the computed-style read below.
        """
        badge_container = self.page.locator(self.PARTICIPANTS_BADGE.format(section))
        badge_button = badge_container.locator(self.PARTICIPANTS_BADGE_BUTTON)
        badge_button.first.wait_for(state="visible", timeout=timeout)
        raw = badge_button.first.evaluate("el => window.getComputedStyle(el, '::after').content")
        return raw.strip('"')

    def wait_for_participants_badge_count(
        self, expected: str, section: str = "users", timeout: int = 10000,
    ):
        """Wait until the collapsed participants badge for *section*'s CSS
        generated-content count reads *expected*.

        Same CSS-generated-content fact as ``get_participants_badge_count()``
        above: the number lives in ``::after``'s computed style, not DOM
        text, so a ``Locator.filter(has_text=...)``/``wait_for()`` pair (which
        only ever inspects DOM text) can never match it — it silently times
        out watching a value that was never going to appear (confirmed via a
        live repro this session: the same click flow that visibly renders
        "2" on screen still times out on the old ``text_content()``-based
        wait). ``page.wait_for_function`` is Playwright's own
        condition-based polling primitive (the framework-native equivalent of
        ``wait_for_selector`` for a computed-style condition, not a fixed
        sleep) — it re-queries the DOM/computed style each poll until the
        predicate is true or *timeout* elapses.
        """
        badge_container = self.page.locator(self.PARTICIPANTS_BADGE.format(section))
        badge_button = badge_container.locator(self.PARTICIPANTS_BADGE_BUTTON)
        badge_button.first.wait_for(state="attached", timeout=timeout)
        selector = self._PARTICIPANTS_BADGE_BUTTON_SELECTOR.format(section)
        self.page.wait_for_function(
            """
            ([selector, expected]) => {
                const el = document.querySelector(selector);
                if (!el) return false;
                const content = window.getComputedStyle(el, '::after').content;
                return content === `"${expected}"`;
            }
            """,
            arg=[selector, expected],
            timeout=timeout,
        )

    # Multi-person icon wrapper on a conversation's sidebar row (ELITEA-2167)
    # — ALWAYS rendered (single- and multi-owner conversations alike); state
    # (has an icon or not) is carried by its own ``data-has-icon`` attribute
    # per the testid=identity/state=data-* ruling, never by the wrapper's
    # mere presence/absence.
    CONVERSATION_MULTI_USER_ICON = '[data-testid="conversation-multi-user-icon"]'

    def wait_for_conversation_multi_user_icon(
        self, conversation_id: str | int, expected_has_icon: bool, timeout: int = 10000,
    ):
        """Assert *conversation_id*'s sidebar item's multi-person icon wrapper
        settles to ``data-has-icon="true"``/``"false"`` per *expected_has_icon*.

        Scopes ``CONVERSATION_MULTI_USER_ICON`` within the conversation's own
        ``CONVERSATION_ITEM`` container, then waits on its ``data-has-icon``
        attribute — confirmed live against a negative control (an empty
        wrapper, ``data-has-icon="false"``, on a single-owner conversation vs.
        a populated one, ``data-has-icon="true"``, once 2+ users are
        participants).

        Uses ``expect().to_have_attribute()`` (Playwright's own auto-retrying,
        condition-based assertion) rather than a one-shot read — confirmed
        live this session: the attribute genuinely settles asynchronously
        right after a conversation is freshly created (a one-shot read
        straight after DOM attachment can catch a transient pre-update
        "false" that flips to "true" moments later once the sidebar's
        participant count propagates from the just-completed send). The
        negative-control wrapper is also legitimately CSS-hidden while
        ``data-has-icon="false"`` (confirmed via the Playwright call log
        resolving to a hidden element throughout) — ``to_have_attribute``
        doesn't require visibility, only DOM presence, so it's correct for
        both the hidden/false and the visible/true cases.
        """
        item = self.page.locator(self.CONVERSATION_ITEM.format(conversation_id))
        icon_wrapper = item.locator(self.CONVERSATION_MULTI_USER_ICON)
        expect(icon_wrapper).to_have_attribute(
            "data-has-icon", "true" if expected_has_icon else "false", timeout=timeout,
        )

    new_conversation_greeting = LocatorDescriptor(
        testid="chat-new-conversation-greeting",
        description=(
            "Blank-conversation greeting section ('Hello, {user}! What can "
            "I do for you today?') — visible only for a brand-new, unsent "
            "conversation (ELITEA-2167)."
        ),
    )

    NEW_CONVERSATION_GREETING_LOGO = ScopedLocator(
        css="img",
        suggested_testid="chat-new-conversation-logo-image",
        description=(
            "Brand logo inside the blank-conversation greeting (ELITEA-2117); resolve via "
            ".within(new_conversation_greeting). Only <img> in the greeting; alt text is env-specific, "
            "no testid is served on the target env."
        ),
    )

    # Prefix match for every date-group header (Today / This week / Older) — count assertions only.
    CONVERSATION_GROUP_HEADER_PREFIX = '[data-testid^="chat-conversation-group-header-"]'

    def open_add_teammate_dialog(self, timeout: int = 5000) -> tuple[bool, str]:
        """Open the 'Invite Users' dialog via the plus menu.

        In v2.0.3+, adding teammates/users is done via the plus menu → "Invite Users"
        option. This option is ONLY available in Team Projects (not Private Projects).

        Per story #5188 AC3: "Adding Participants is Only Allowed via the `+` Icon"
        The "Invite Users" menuitem only appears when:
        - The project is a Team Project (not Private)
        - The user has permission to invite others

        Args:
            timeout: Maximum wait time in milliseconds

        Returns:
            Tuple of (success: bool, reason: str)
            - (True, "") if dialog opened successfully
            - (False, reason) if feature not available with explanation
        """
        logger.info("Attempting to open Invite Users dialog via plus menu")

        # Open the plus menu
        plus_menu = self.page.get_by_role("button", name="plus menu")
        if not plus_menu.is_visible():
            return (False, "Plus menu button not visible")

        plus_menu.click()
        self.page.wait_for_timeout(500)

        # Look for "Invite Users" menuitem in the plus menu
        invite_users = self.page.get_by_role("menuitem", name="Invite Users")

        if invite_users.count() == 0:
            # Close the menu
            self.page.keyboard.press("Escape")
            logger.info("'Invite Users' not found in plus menu — likely a Private Project")
            return (False, "Invite Users option not available — this feature is only available in Team Projects, not Private Projects (per story #5188)")

        if not invite_users.is_enabled():
            self.page.keyboard.press("Escape")
            logger.info("'Invite Users' is disabled — user may not have permission")
            return (False, "Invite Users option is disabled — user may not have invite permissions")

        invite_users.click()
        self.page.wait_for_timeout(500)

        # Wait for a user picker dialog
        picker = self.page.locator(
            '[role="dialog"], [role="listbox"], '
            'input[placeholder*="user" i], input[placeholder*="email" i], '
            'input[placeholder*="search" i]'
        )
        try:
            picker.first.wait_for(state="visible", timeout=timeout)
            logger.info("Invite Users dialog opened")
            return (True, "")
        except Exception as e:
            logger.warning(f"Invite Users dialog did not appear: {e}")
            return (False, f"Dialog did not appear after clicking Invite Users: {e}")

    # ------------------------------------------------------------------
    # Participant management helpers
    # ------------------------------------------------------------------

    def wait_for_add_agent_button(self, timeout: int = 15000) -> None:
        """Wait for the 'plus menu' button to be visible (entry point for adding agents)."""
        self.page.get_by_role("button", name="plus menu").wait_for(state="visible", timeout=timeout)

    @action("Add agent participant")
    def add_agent_participant(self, agent_name_prefix: str, timeout: int = 10000):
        """Add an agent as a chat participant via the plus menu → Agents flow.

        Opens the plus menu, clicks 'Agents', searches for agents whose name starts with
        *agent_name_prefix*, selects the first result, and waits for the agent to be added.

        Args:
            agent_name_prefix: Search prefix (e.g. "autotest_")
            timeout: Maximum wait time in milliseconds
        """
        logger.info("Adding agent participant with prefix '%s'", agent_name_prefix)

        # Step 1: Open plus menu
        plus_btn = self.page.get_by_role("button", name="plus menu")
        plus_btn.wait_for(state="visible", timeout=timeout)
        plus_btn.click(force=True)
        self.page.wait_for_timeout(300)  # Menu animation

        # Step 2: Click "Agents" menuitem
        agents_menu = self.page.get_by_role("menuitem", name="Agents")
        agents_menu.wait_for(state="visible", timeout=timeout)
        agents_menu.click()
        self.page.wait_for_timeout(300)  # Submenu animation

        # Step 3: Search for agent in the search input
        search_input = self.page.get_by_placeholder("Search agents...")
        search_input.wait_for(state="visible", timeout=timeout)
        search_input.click()
        search_input.press_sequentially(agent_name_prefix, delay=50)
        self.page.wait_for_timeout(500)  # Search debounce

        # Step 4: Select the agent from results
        agent_item = self.page.locator(
            f'li[role="menuitem"]:has-text("{agent_name_prefix}")'
        ).first
        agent_item.wait_for(state="visible", timeout=timeout)
        agent_item.click()

        # Wait for the API write to complete
        self.wait_for_network(timeout=timeout)

        logger.info("Agent added as chat participant")

    @action("Add toolkit participant")
    def add_toolkit_participant(self, toolkit_name: str, timeout: int = 10000):
        """Add a toolkit as a chat participant via the plus menu → Toolkits flow.

        Opens the plus menu, clicks 'Toolkits', searches for toolkits whose name
        contains *toolkit_name*, selects the first result, and waits for the
        toolkit to be added.

        Args:
            toolkit_name: Toolkit name or prefix to search for
            timeout: Maximum wait time in milliseconds
        """
        logger.info("Adding toolkit participant '%s'", toolkit_name)

        # Step 1: Open plus menu
        plus_btn = self.page.get_by_role("button", name="plus menu")
        plus_btn.wait_for(state="visible", timeout=timeout)
        plus_btn.click(force=True)
        self.page.wait_for_timeout(300)  # Menu animation

        # Step 2: Click "Toolkits" menuitem
        toolkits_menu = self.page.get_by_role("menuitem", name="Toolkits")
        toolkits_menu.wait_for(state="visible", timeout=timeout)
        toolkits_menu.click()
        self.page.wait_for_timeout(300)  # Submenu animation

        # Step 3: Search for toolkit in the search input
        search_input = self.page.get_by_placeholder("Search toolkits...")
        search_input.wait_for(state="visible", timeout=timeout)
        search_input.click()
        search_input.press_sequentially(toolkit_name[:20], delay=50)
        self.page.wait_for_timeout(500)  # Search debounce

        # Step 4: Select the toolkit from results
        toolkit_item = self.page.locator(
            f'li[role="menuitem"]:has-text("{toolkit_name[:15]}")'
        ).first
        toolkit_item.wait_for(state="visible", timeout=timeout)
        toolkit_item.click()

        # Wait for the API write to complete
        self.wait_for_network(timeout=timeout)

        logger.info("Toolkit '%s' added as chat participant", toolkit_name)

    # ------------------------------------------------------------------
    # HITL sensitive-action authorization card — direct toolkit call, no
    # agent (ELITEA-2211..2214)
    # ------------------------------------------------------------------

    def wait_for_sensitive_action_panel(self, timeout: int = 30000) -> bool:
        """Wait for the Sensitive Action Authorization card to appear.

        Mirrors ``AgentDetailPage.wait_for_sensitive_action_authorization()``
        but for the direct-toolkit-call flow on the main ``/chat`` page (no
        agent) and WITHOUT auto-clicking Authorize — callers choose
        Authorize / Block / Block with Comment themselves, since
        ELITEA-2211..2214 each exercise a different one of the three.

        Args:
            timeout: Maximum wait time in milliseconds.

        Returns:
            True if the panel appeared, False otherwise.
        """
        logger.info("Waiting for Sensitive Action Authorization panel (direct toolkit call)")
        try:
            self.sensitive_action_panel.wait_for(state="visible", timeout=timeout)
            logger.info("Sensitive Action Authorization panel appeared")
            return True
        except Exception:
            logger.warning(
                "Sensitive Action Authorization panel did NOT appear within %dms", timeout
            )
            return False

    # ------------------------------------------------------------------
    # Slash-mention dropdown: '/' -> toolkit/MCP picker -> tool picker
    # (ELITEA-2202/2203/2204)
    # ------------------------------------------------------------------

    slash_mention_list = LocatorDescriptor(
        testid="slash-mention-list",
        description=(
            "Slash-mention dropdown container (toolkit/MCP participant "
            "picker), shown while the composer starts with '/'. Renders "
            "'Mention Toolkit or MCP' as its title, then either participant "
            "cards or 'No matching results'."
        ),
    )

    slash_mention_tool_list = LocatorDescriptor(
        testid="slash-mention-tool-list",
        description=(
            "Available-tools list shown after selecting a toolkit from the "
            "slash-mention dropdown. Titled '{toolkit_name} available "
            "tools'."
        ),
    )

    toolkits_menuitem = LocatorDescriptor(
        testid="toolkits-menuitem",
        description=(
            "'Toolkits' entry in the open plus-menu popper (hover-triggered "
            "-- a plain .click() works, it hovers first)."
        ),
    )

    mcps_menuitem = LocatorDescriptor(
        testid="mcps-menuitem",
        description=(
            "'MCPs' entry in the open plus-menu popper (hover-triggered). "
            "Gated by useIsMcpVisible() platform settings."
        ),
    )

    toolkits_search_input = LocatorDescriptor(
        testid="toolkits-search-input",
        description="Search field inside the plus-menu's Toolkits submenu.",
    )

    mcps_search_input = LocatorDescriptor(
        testid="mcps-search-input",
        description="Search field inside the plus-menu's MCPs submenu.",
    )

    # Dynamic testids -- class-level template constants (.agents/testing.md
    # § Locator policy). Format with (project_id, toolkit_id) unless noted.
    SLASH_MENTION_ITEM = '[data-testid="slash-mention-item-{}_{}"]'
    SLASH_MENTION_TOOL_ITEM = '[data-testid="slash-mention-tool-item-{}"]'  # format(tool_name)
    TOOLKIT_PARTICIPANT_MENU_ITEM = '[data-testid="toolkits-menu-item-toolkit-{}-{}"]'
    MCP_PARTICIPANT_MENU_ITEM = '[data-testid="mcps-menu-item-mcp-{}-{}"]'
    # Prefix wildcards (same shared-suffix-counting precedent as
    # PLUS_MENU_ITEM_SUFFIX above) -- used for count/order checks that
    # don't care about one specific dynamic suffix.
    SLASH_MENTION_ITEM_PREFIX = '[data-testid^="slash-mention-item-"]'
    SLASH_MENTION_TOOL_ITEM_PREFIX = '[data-testid^="slash-mention-tool-item-"]'

    @action("Open slash-mention dropdown")
    def open_slash_mention_dropdown(self, timeout: int = 10000):
        """Click the message input and type '/' to open the slash-mention
        dropdown (ELITEA-2202/2203/2204). Waits for ``slash_mention_list``
        to become visible.
        """
        self.message_input.click()
        self.message_input.press_sequentially("/")
        self.slash_mention_list.wait_for(state="visible", timeout=timeout)

    @action("Close slash-mention dropdown via outside click")
    def close_slash_mention_dropdown(self, timeout: int = 10000):
        """Click a neutral point inside the message list to close the
        slash-mention dropdown (``ClickAwayListener``) and wait for it to
        detach.

        Do NOT use Escape -- confirmed live NOT to close this
        Popper+ClickAwayListener shape (AFS ELITEA-2202 step 4 /
        ``_surface.md`` § Modules panel documents the identical quirk for
        the sibling plus-menu "Modules" popper).
        """
        self.messages_list.click(position={"x": 10, "y": 10})
        self.slash_mention_list.wait_for(state="detached", timeout=timeout)

    def get_slash_mention_item(self, project_id: int, toolkit_id: int):
        """Return the Locator for a slash-mention dropdown item (toolkit or MCP)."""
        return self.page.locator(self.SLASH_MENTION_ITEM.format(project_id, toolkit_id))

    def get_slash_mention_tool_item(self, tool_name: str):
        """Return the Locator for a per-tool row in the available-tools list."""
        return self.page.locator(self.SLASH_MENTION_TOOL_ITEM.format(tool_name))

    def get_slash_mention_item_count(self) -> int:
        """Count of toolkit/MCP items currently shown in the slash-mention
        dropdown (same prefix-count idiom as ``get_attachment_chip_count()``)."""
        return self.slash_mention_list.locator(self.SLASH_MENTION_ITEM_PREFIX).count()

    def get_slash_mention_tool_testids(self) -> list[str]:
        """Ordered list of ``data-testid`` values for the rows currently
        shown in the open available-tools list (DOM order == configured
        ``selected_tools`` order, ELITEA-2204)."""
        items = self.slash_mention_tool_list.locator(self.SLASH_MENTION_TOOL_ITEM_PREFIX)
        return [items.nth(i).get_attribute("data-testid") for i in range(items.count())]

    @action("Select toolkit from slash-mention dropdown")
    def select_slash_mention_toolkit(self, project_id: int, toolkit_id: int, timeout: int = 10000):
        """Click a toolkit/MCP card in the open slash-mention dropdown.

        Replaces the '/' fragment with '/{toolkit_name}' and opens the
        available-tools list (``slash_mention_tool_list``). Waits past the
        container's mere visibility into its ``isToolsFetching`` loading
        state actually resolving (``useToolkitsDetailsQuery`` -- confirmed
        live: the container renders immediately with a loading spinner and
        ZERO tool-item testids, so waiting on container visibility alone
        races the fetch and reads an empty list, ELITEA-2204) -- waits for
        the first tool-item row to attach instead.
        """
        item = self.get_slash_mention_item(project_id, toolkit_id)
        item.wait_for(state="visible", timeout=timeout)
        item.click()
        self.slash_mention_tool_list.wait_for(state="visible", timeout=timeout)
        self.slash_mention_tool_list.locator(self.SLASH_MENTION_TOOL_ITEM_PREFIX).first.wait_for(
            state="visible", timeout=timeout,
        )

    @action("Select tool from available-tools list")
    def select_slash_mention_tool(self, tool_name: str, timeout: int = 10000):
        """Click a tool row in the open available-tools list.

        Replaces the composer fragment with '/{toolkit_name}/{tool_name} '
        (confirmed live trailing space).
        """
        item = self.get_slash_mention_tool_item(tool_name)
        item.wait_for(state="visible", timeout=timeout)
        item.click()

    @action("Open plus menu -> Toolkits submenu")
    def open_toolkits_submenu(self, timeout: int = 10000):
        """Open the plus menu and click 'Toolkits' to reveal its submenu
        (search input + toggle-switch item rows)."""
        self.plus_menu_button.wait_for(state="visible", timeout=timeout)
        self.plus_menu_button.click()
        self.toolkits_menuitem.wait_for(state="visible", timeout=timeout)
        self.toolkits_menuitem.click()
        self.toolkits_search_input.wait_for(state="visible", timeout=timeout)

    @action("Add toolkit participant via slash-menu toggle")
    def add_toolkit_participant_via_slash_menu(
        self, project_id: int, toolkit_id: int, timeout: int = 10000,
    ):
        """Add a toolkit as a chat participant via the plus menu's Toolkits
        submenu toggle-switch row (ELITEA-2203).

        NOT a reuse of the legacy ``add_toolkit_participant()`` (agents'
        select-and-close flow, ``li[role="menuitem"]:has-text(...)``
        locators) -- Toolkits/MCPs rows here render as toggle switches
        (``showToggle: true``) and clicking a row toggles participant
        membership WITHOUT closing the submenu, a genuinely different
        interaction shape.

        Opens the plus menu, clicks 'Toolkits', and clicks the matching
        row (resolved directly by its dynamic testid -- the list is sorted
        newest-first, so a just-created toolkit is already on the first,
        unfiltered page; no need to type into the search field, which
        avoids racing this fixture's long, timestamp-suffixed generated
        name against a per-keystroke, non-debounced search call).
        Does NOT close the popper afterward -- caller decides (see
        ``add_mcp_participant_via_slash_menu`` for the two-in-one-popper
        case, or ``close_plus_menu_popper`` to close alone).
        """
        self.open_toolkits_submenu(timeout=timeout)
        item = self.page.locator(self.TOOLKIT_PARTICIPANT_MENU_ITEM.format(project_id, toolkit_id))
        item.wait_for(state="visible", timeout=timeout)
        item.click()
        self.wait_for_network(timeout=timeout)

    @action("Add MCP participant via slash-menu toggle (same open popper)")
    def add_mcp_participant_via_slash_menu(
        self, project_id: int, toolkit_id: int, timeout: int = 10000,
    ):
        """Add an MCP as a chat participant via the plus menu's MCPs submenu
        toggle-switch row, WITHOUT closing the popper first (ELITEA-2203
        quirk: closing (``Escape``) and re-clicking ``plus_menu_button``
        between the Toolkits and MCPs submenus toggles the whole popper
        CLOSED instead of reopening it -- go directly from one submenu to
        the other within the same open popper; ``mcps_menuitem`` is
        hover-triggered so a plain ``.click()`` works without reopening
        anything).

        Resolves the row directly by its dynamic testid, same
        no-search-needed reasoning as ``add_toolkit_participant_via_slash_menu``.

        Call this directly after ``add_toolkit_participant_via_slash_menu``
        (same open popper) -- do not close in between.
        """
        self.mcps_menuitem.wait_for(state="visible", timeout=timeout)
        self.mcps_menuitem.click()
        self.mcps_search_input.wait_for(state="visible", timeout=timeout)
        item = self.page.locator(self.MCP_PARTICIPANT_MENU_ITEM.format(project_id, toolkit_id))
        item.wait_for(state="visible", timeout=timeout)
        item.click()
        self.wait_for_network(timeout=timeout)

    @action("Close plus-menu popper via outside click")
    def close_plus_menu_popper(self, timeout: int = 5000):
        """Click a neutral point inside the message list to close the
        plus-menu popper. Do NOT use Escape (ELITEA-2203 quirk -- closes
        the popper in a way that then blocks the next open, see
        ``add_mcp_participant_via_slash_menu`` docstring)."""
        self.messages_list.click(position={"x": 10, "y": 10})

    def is_agent_participant_in_composer(self, agent_name: str, timeout: int = 10000) -> bool:
        """Return True if *agent_name* is shown as the active agent in the composer.

        LOCATOR: ``chat-switch-participant-button`` — the composer's
        active-participant button, added to EliteaUI on ``automation/testids``
        during the ELITEA-1736 testid rework (draft PR EliteaAI/EliteaUI#541).
        Previously located via its Tooltip-derived accessible name
        ("Switch Agent"/"Switch Pipeline"); the testid resolves the same
        physical element regardless of which participant type is active.
        Replaces the model-name display used when no agent participant is
        active.

        NOTE (ELITEA-1736 Phase-2 exploration): the "Agents in this
        conversation" collapsed-participants badge documented in the AFS
        renders its participant count via a CSS ``::after`` pseudo-element
        (``content: "${count}"`` in ``CollapsedPerticapantsList.jsx``), which
        has no DOM text node and is not readable via ``text_content()`` or
        any accessible-name query — confirmed by reading the EliteaUI
        source. This button is the stable, semantic signal instead; the
        AFS's own Expected Results names both as equivalent evidence of
        participant membership.

        Args:
            agent_name: The agent's exact display name.
            timeout: Maximum wait time in milliseconds.
        """
        switch_participant_btn = self.switch_participant_button
        switch_participant_btn.wait_for(state="visible", timeout=timeout)
        text = switch_participant_btn.text_content() or ""
        found = agent_name in text
        logger.info(
            "Switch-participant composer button text: %r — contains agent name %r: %s",
            text, agent_name, found,
        )
        return found

    def get_switch_participant_avatar(self, timeout: int = 10000):
        """Return the avatar ``<img>`` Locator scoped inside
        ``switch_participant_button`` (the composer's own agent-chip avatar,
        ELITEA-2362) — testid-based (``CHAT_SWITCH_PARTICIPANT_AVATAR``),
        same scoped-static-testid idiom as :meth:`get_participant_avatar`'s
        use of ``PARTICIPANT_AVATAR`` inside a Participants-panel row, but a
        DIFFERENT physical element (composer chip, not the panel row).

        Call after the composer's chip is visible (e.g. after
        :meth:`is_agent_participant_in_composer` returns True, or after
        waiting on ``switch_participant_button`` directly).
        """
        avatar = self.switch_participant_button.locator(self.CHAT_SWITCH_PARTICIPANT_AVATAR)
        avatar.wait_for(state="visible", timeout=timeout)
        return avatar

    def is_switch_agent_button_visible(self, timeout: int = 3000) -> bool:
        """Return True if the active-participant composer button currently exists.

        Unlike ``is_agent_participant_in_composer()`` (which asserts a
        *positive* expectation and raises if the button never appears —
        the correct behavior for its existing callers), this is a safe
        boolean check for callers that need to assert the button's
        *absence* (e.g. after removing the last agent participant) without
        a TimeoutError. Added for ELITEA-1793; the two methods are
        intentionally not merged to keep ``is_agent_participant_in_composer``'s
        existing raise-on-timeout contract byte-identical for its callers.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        try:
            self.switch_participant_button.wait_for(
                state="visible", timeout=timeout,
            )
            return True
        except Exception:
            return False

    @action("Send chat message with skill mention")
    def send_message_with_skill_mention(
        self, skill_name: str, prompt: str, timeout: int = 10000,
    ):
        """Type "~<skill_name> <prompt>" in the main chat input and send it.

        Same "Mention skill" popper mechanics as
        ``AgentDetailPage.send_chat_message_with_mention`` (``MentionSkillList``
        — a plain div-based list, now testid-backed: ``skill-mention-list``
        for the container and ``skill-mention-item-{name}`` per row, added to
        EliteaUI on ``automation/testids`` during the sibling ELITEA-1735
        rework, commit 916fcc3, draft PR EliteaAI/EliteaUI#540; confirmed
        already live for this chat-participant surface too during the
        ELITEA-1736 testid rework). Uses ``press_sequentially`` throughout —
        never ``fill()`` — because filling the whole textbox value would
        destroy the mention chip inserted after selecting from the popper.

        Args:
            skill_name: Exact name of the attached skill to mention.
            prompt: Text to append after the mention chip.
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Sending mention message: ~%s %s", skill_name, prompt[:60])
        self.message_input.wait_for(state="visible", timeout=timeout)
        self.message_input.click()
        self.message_input.press_sequentially("~", delay=50)

        self.mention_skill_list.wait_for(state="visible", timeout=timeout)
        mention_item = self.mention_skill_list.locator(
            self.MENTION_SKILL_ITEM.format(skill_name)
        )
        mention_item.wait_for(state="visible", timeout=timeout)
        mention_item.click()
        self.page.wait_for_timeout(300)

        self.message_input.press_sequentially(f" {prompt}", delay=30)
        self.page.wait_for_timeout(300)

        self.send_button.wait_for(state="visible", timeout=timeout)
        self.send_button.click(force=True, timeout=timeout)
        logger.info("Mention message sent (~%s)", skill_name)

    # ------------------------------------------------------------------
    # Participant removal + "Mention skill" popper inspection (ELITEA-1793)
    # ------------------------------------------------------------------

    def is_participants_badge_visible(self, timeout: int = 3000, section: str = "agents") -> bool:
        """Return True if the participants badge for *section* exists in the DOM.

        LOCATOR: ``chat-participants-badge-{section}`` (dynamic per entity
        section) — added to EliteaUI on ``automation/testids`` during the
        ELITEA-1793 testid rework (draft PR EliteaAI/EliteaUI#548, closing
        the framework-alignment audit's gap on PR #52's raw
        ``[aria-label="Agents in this conversation"]`` handle). This
        container **disappears entirely from the DOM** once the
        participant count returns to 0 for that section (it is not
        rendered showing a "0" label) — callers must assert absence via
        this method, not a text-content check for "0".

        Args:
            timeout: Maximum wait time in milliseconds.
            section: Entity section — "agents" (default), "pipelines",
                "toolkits", "mcp", or "users" (ELITEA-2167 exercises
                "users" for the Team-project Invite Users flow).
        """
        badge = self.page.locator(self.PARTICIPANTS_BADGE.format(section))
        try:
            badge.first.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False

    def get_participants_user_avatar_text(self, timeout: int = 5000) -> str:
        """Return the initials/text on the expanded PARTICIPANTS panel's USERS avatar.

        Must be called after ``expand_participants_panel()``. Used to read
        WHICH participant is shown (e.g. "TB"), not merely that a USERS
        section is present — case step 8 asks for "the correct participant".

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        self.participants_users_avatar.first.wait_for(state="visible", timeout=timeout)
        return (self.participants_users_avatar.first.text_content() or "").strip()

    def open_participants_popover(self, timeout: int = 10000, section: str = "agents"):
        """Click the participants badge for *section* to open the participants popper.

        LOCATORS: ``chat-participants-badge-{section}`` (badge wrapper) →
        ``chat-participants-badge-button`` (its clickable IconButton,
        scoped under the badge wrapper) → ``chat-participants-popper`` (the
        opened Popper/Grow content container) — all added to EliteaUI on
        ``automation/testids`` during the ELITEA-1793 testid rework, closing
        the framework-alignment audit's gap on PR #52's raw
        ``[aria-label=...]`` + CSS-tag-and-text-filter + xpath-ancestor
        handles.

        Returns the ``participants_popper`` Locator.

        Args:
            timeout: Maximum wait time in milliseconds.
            section: Entity section — "agents" (default), "pipelines",
                "toolkits", "mcp", or "users" (ELITEA-2167 exercises
                "users" for the Team-project Invite Users flow).
        """
        badge_container = self.page.locator(self.PARTICIPANTS_BADGE.format(section))
        badge_button = badge_container.locator(self.PARTICIPANTS_BADGE_BUTTON)
        badge_button.first.wait_for(state="visible", timeout=timeout)
        badge_button.first.click()

        self.participants_popper.wait_for(state="visible", timeout=timeout)
        return self.participants_popper

    def dismiss_participants_popover(self):
        """Press Escape to dismiss an open participants popper (ELITEA-2167) —
        same idiom as ``dismiss_mention_popper()``."""
        self.page.keyboard.press("Escape")

    @action("Remove agent participant from chat")
    def remove_agent_participant(self, agent_id: int, timeout: int = 10000):
        """Remove the agent participant identified by *agent_id* from chat.

        Opens the participants popper, resolves the participant row
        directly via its dynamic ``chat-participant-row-{uniqueId}``
        testid (``uniqueId`` = ``getChatParticipantUniqueId(participant)``
        in EliteaUI — for an agent participant this is
        ``application_{agent_id}_{project_id}``, confirmed both live and by
        reading ``participants.helpers.js`` during the ELITEA-1793 testid
        rework), hovers it to reveal its hover-only "Remove agent" icon
        button (``chat-participant-remove-button``, same hover-reveal
        pattern as the agent-detail Skills card's remove control — see
        ``.agents/memory/qa-engineer/agent_skill_card_remove_control_quirks.md``),
        clicks it, and confirms via the "Remove agent?" dialog. No text
        lookup or xpath-ancestor walk needed — replaces PR #52's raw
        text-and-ancestor-walk and accessible-name-based handles.

        Args:
            agent_id: Numeric ID of the participant agent to remove.
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Removing agent participant id=%s from chat", agent_id)
        popper = self.open_participants_popover(timeout=timeout)

        # Use simplified testid format matching EliteaUI main (b4d00fcc+)
        # Changed from composite application_{id}_{project_id} to bare {id}
        # Collision-safety concern tracked in elitea_issues#6621
        row = popper.locator(self.PARTICIPANT_ROW.format(agent_id))
        row.wait_for(state="visible", timeout=timeout)
        row.scroll_into_view_if_needed()
        row.hover()
        self.page.wait_for_timeout(300)  # hover-reveal CSS transition

        remove_btn = row.locator(self.PARTICIPANT_REMOVE_BUTTON)
        remove_btn.wait_for(state="visible", timeout=timeout)
        remove_btn.click(force=True)

        dialog = Dialog.wait_for(self.page, timeout=timeout)
        Dialog.click_button(dialog, "Remove")
        self.wait_for_network(timeout=timeout)

        # Residual real-mouse hover can keep :hover engaged on the wrong
        # element after the confirm click (same gotcha documented for the
        # agent-detail Skills card remove control, ELITEA-1792 implementer
        # memory) — reset before any subsequent hover-reveal check.
        self.page.mouse.move(0, 0)
        logger.info("Agent participant id=%s removed from chat", agent_id)

    @action("Open Remove-user confirmation for a Users-dropdown row")
    def open_remove_user_dialog(self, user_id: int, timeout: int = 10000):
        """Open a fresh 'Users' participants popover (closing it first if
        already open), hover *user_id*'s row, click its delete icon, and
        return the resulting 'Remove user?' dialog WITHOUT confirming or
        cancelling it (ELITEA-2168) — the caller decides, since the case's
        own steps 9/10 diverge here: step 9 clicks Remove, step 10 clicks
        Cancel on a DIFFERENT row.

        Generalizes ``remove_agent_participant()``'s row-resolution +
        hover-reveal mechanism to the "user" entity type via the new
        ``chat-participant-row-user_{user_id}_`` row testid (same
        ``PARTICIPANT_ROW``/``getChatParticipantUniqueId()`` template
        family ELITEA-1793 already established for Agents/Pipelines/
        Toolkits/MCP rows). Does not modify ``remove_agent_participant()``
        itself (additive-only — Hard Rule 3).

        No ``project_id`` argument — unlike agent/pipeline participants,
        ``getChatParticipantUniqueId()``'s ``entity_meta?.project_id``
        segment is genuinely empty for "user" participants (confirmed
        live this implementation: the platform user entity has no
        project scope), so the rendered testid always ends with a bare
        trailing underscore, e.g. ``chat-participant-row-user_7_``, never
        ``..._user_7_471``.

        Always resets the mouse to (0, 0) before hovering — a residual
        real-mouse ``:hover`` left on a just-removed row's former position
        can otherwise prevent the NEXT row's delete icon from reliably
        revealing (AFS step 10 gotcha, same class already documented for
        ``remove_agent_participant()``).

        Args:
            user_id: The participant's ``entity_meta.id`` (platform user id).
            timeout: Maximum wait time in milliseconds.

        Returns:
            The dialog Locator (pass to ``components.mui.Dialog.click_button``).
        """
        logger.info("Opening Remove-user dialog for user_id=%s", user_id)
        # Always close (if open) and reopen fresh, rather than reusing an
        # already-open popper as-is: right after a just-confirmed Remove,
        # the popper can still be showing the PRE-removal participant list
        # for a moment before the badge/list re-render settles (confirmed
        # live this implementation) — reusing it as "already open" then
        # races that in-flight re-render. A fresh close+reopen forces a
        # clean re-render against current state.
        if self.participants_popper.is_visible():
            self.dismiss_participants_popover()
            self.participants_popper.wait_for(state="hidden", timeout=timeout)
        popper = self.open_participants_popover(section="users", timeout=timeout)

        unique_id = f"user_{user_id}_"
        row = popper.locator(self.PARTICIPANT_ROW.format(unique_id))

        # UserMenu.jsx's sortedUsers is recomputed (in-place Array.sort())
        # on every render of the popper, which can tear down and rebuild
        # row DOM nodes between two SEPARATE actions on the same element
        # (confirmed live this implementation: a plain
        # row.wait_for(visible) immediately followed by
        # row.scroll_into_view_if_needed() intermittently hit "Element is
        # not attached to the DOM"). A single ``hover()`` call — which
        # already performs its own visible/stable/auto-scroll
        # actionability checks internally — resolves the element fresh
        # right before acting, cutting the race window from two
        # round-trips to one. Retried once for the rare case a re-render
        # lands mid-hover.
        self.page.mouse.move(0, 0)
        last_exc: Exception | None = None
        for attempt in range(3):
            try:
                # force=True skips Playwright's "wait until stable" check
                # (bounding box unchanged across consecutive frames) —
                # confirmed live this implementation: the popper's row
                # list keeps re-rendering continuously enough that
                # "stable" is never satisfied within a normal timeout,
                # even though the element itself is genuinely visible and
                # actionable throughout. A real mouse-move event is still
                # dispatched (force only bypasses the pre-check), so the
                # CSS :hover-reveal on the delete icon still activates.
                row.hover(timeout=timeout, force=True)
                self.page.wait_for_timeout(300)  # hover-reveal CSS transition
                remove_btn = row.locator(self.PARTICIPANT_REMOVE_BUTTON)
                remove_btn.wait_for(state="visible", timeout=timeout)
                remove_btn.click(force=True)
                break
            except Exception as exc:
                last_exc = exc
                logger.warning(
                    "Row for user_id=%s detached mid-interaction — retrying (attempt %d/3)",
                    user_id, attempt + 1,
                )
        else:
            raise last_exc

        return Dialog.wait_for(self.page, timeout=timeout)

    @action("Open USERS participants dropdown of an unsent chat via avatar hover")
    def open_unsent_users_participants_popper(self, timeout: int = 10000):
        """Hover the USERS avatar group of an UNSENT team chat and open its dropdown (ELITEA-2170).

        The badge trigger is hidden until the users section is hovered, and an "@" cover
        overlay intercepts a normal hover, hence ``force=True``. Call after
        :meth:`expand_participants_panel_via_toggle`. Returns the popper Locator.
        """
        self.participants_users_avatar.first.wait_for(state="visible", timeout=timeout)
        self.participants_users_avatar.first.hover(force=True)
        # UsersParticipantDropdown.jsx renders this button outside any badge wrapper (unsent chat).
        badge_button = self.page.locator(self.PARTICIPANTS_BADGE_BUTTON)
        badge_button.first.wait_for(state="visible", timeout=timeout)
        badge_button.first.click()
        self.participants_popper.wait_for(state="visible", timeout=timeout)
        return self.participants_popper

    @action("Open Remove-user dialog for a USERS dropdown row by name")
    def open_remove_user_dialog_by_name(self, name: str, timeout: int = 10000):
        """Hover the popper row containing *name*, click its trash icon, return the dialog (ELITEA-2170).

        Row id is dynamic (``chat-participant-row-user_<id>_``) so it is resolved by prefix +
        visible name; the remove button is always scoped inside that row. Does not confirm.
        """
        row = self.participants_popper.locator(self.PARTICIPANT_ROW_PREFIX).filter(has_text=name)
        row.first.hover(timeout=timeout, force=True)
        remove_btn = row.first.locator(self.PARTICIPANT_REMOVE_BUTTON)
        remove_btn.wait_for(state="visible", timeout=timeout)
        remove_btn.click(force=True)
        return Dialog.wait_for(self.page, timeout=timeout)

    def hover_remove_user_button(self, name: str, timeout: int = 10000):
        """Hover the popper row for *name* and return its remove (trash) button Locator (ELITEA-2170)."""
        row = self.participants_popper.locator(self.PARTICIPANT_ROW_PREFIX).filter(has_text=name)
        row.first.hover(timeout=timeout, force=True)
        btn = row.first.locator(self.PARTICIPANT_REMOVE_BUTTON)
        btn.wait_for(state="visible", timeout=timeout)
        return btn

    @action("Open Mention skill popper")
    def open_mention_skill_popper(self, timeout: int = 10000):
        """Clear the message input and type "~" to open the "Mention skill" popper.

        Uses ``press_sequentially`` — never ``fill()`` — because a
        ``fill()`` bypasses the mention-trigger keyup handler and the
        popper never opens (same gotcha as ``send_message_with_skill_mention``).
        Clears any pre-existing content (e.g. a literal "~" left over from a
        previously dismissed popper — dismissing via Escape does NOT clear
        the input) via Control+a/Backspace before typing, so the trigger is
        always a single fresh "~" and never something like "~~" that no
        longer opens the popper.

        NOTE: the composer's message input is a *fresh* element after any
        re-render (e.g. right after an agent participant is added/removed) —
        ``self.message_input`` re-resolves the ``LocatorDescriptor`` on each
        access (a live ``get_by_test_id`` locator, not a captured element
        handle), so no manual re-snapshot/ref bookkeeping is needed here.

        Returns the ``mention_skill_list`` Locator (``skill-mention-list``
        testid — REUSE of the same field ``send_message_with_skill_mention``
        already uses; replaces PR #52's raw heading-text-and-ancestor-walk
        handle). Contains either skill-name rows (when the active agent participant
        has attached skills) or the empty-state row
        (``skill-mention-list-empty``, "No skills attached to this agent")
        when there is no participant, or the participant has no skills.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        self.message_input.wait_for(state="visible", timeout=timeout)
        self.message_input.click()
        self.message_input.press("Control+a")
        self.message_input.press("Backspace")
        self.message_input.press_sequentially("~", delay=50)

        self.mention_skill_list.wait_for(state="visible", timeout=timeout)
        return self.mention_skill_list

    def is_skill_in_mention_popper(self, popper, skill_name: str, timeout: int = 3000) -> bool:
        """Return True if *skill_name* appears as a row inside an open mention popper.

        First tries an exact match via the row's ``skill-mention-item-{name}``
        testid (``MENTION_SKILL_ITEM``, same pattern as
        ``send_message_with_skill_mention``). Falls back to a substring
        match across all mention-item rows (``MENTION_SKILL_ITEM_PREFIX``)
        for callers checking a row's *description* text rather than its
        exact name (e.g. this case's step 3 assertion) — replaces PR #52's
        raw exact-text-match handle.

        Args:
            popper: The popper container Locator returned by
                ``open_mention_skill_popper()``.
            skill_name: Exact skill name, or a substring of a row's text
                (e.g. its description) to look for.
            timeout: Maximum wait time in milliseconds.
        """
        try:
            exact_item = popper.locator(self.MENTION_SKILL_ITEM.format(skill_name))
            exact_item.first.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            pass

        try:
            matching_rows = popper.locator(self.MENTION_SKILL_ITEM_PREFIX).filter(
                has_text=skill_name,
            )
            matching_rows.first.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False

    def is_mention_popper_empty_state(self, popper, timeout: int = 3000) -> bool:
        """Return True if the mention popper shows the "No skills attached to this agent" empty state.

        LOCATOR: ``skill-mention-list-empty`` (``MENTION_LIST_EMPTY``) —
        added to EliteaUI on ``automation/testids`` during the ELITEA-1793
        testid rework, replacing PR #52's raw empty-state-text handle.

        Args:
            popper: The popper container Locator returned by
                ``open_mention_skill_popper()``.
            timeout: Maximum wait time in milliseconds.
        """
        try:
            popper.locator(self.MENTION_LIST_EMPTY).first.wait_for(
                state="visible", timeout=timeout,
            )
            return True
        except Exception:
            return False

    def dismiss_mention_popper(self):
        """Press Escape to dismiss an open "Mention skill" popper without selecting anything."""
        self.page.keyboard.press("Escape")

    def is_mention_popper_open(self, timeout: int = 2000) -> bool:
        """Return True if the "Mention skill" popper is currently visible.

        LOCATOR: ``mention_skill_list`` (``skill-mention-list`` testid) —
        REUSE of the same field used elsewhere in this file; replaces
        PR #52's raw heading-text handle.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        try:
            self.mention_skill_list.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False

    @action("Open user-mention popper via '@'")
    def open_user_mention_popper(self, timeout: int = 10000):
        """Clear the message input and type "@" to open the composer's
        user-mention popper (ELITEA-2168 — ``UserMentionList.jsx``, distinct
        from both the participants dropdown and the "~" skill-mention
        popper above).

        Same ``press_sequentially``-not-``fill()`` discipline as
        ``open_mention_skill_popper()`` — a ``fill()`` bypasses the
        mention-trigger keyup handler and the popper never opens (AFS §
        Automation Hints — mention-input mechanics). Clears any
        pre-existing content first, same as ``open_mention_skill_popper()``.

        Returns the ``user_mention_list`` Locator.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        self.message_input.wait_for(state="visible", timeout=timeout)
        self.message_input.click()
        self.message_input.press("Control+a")
        self.message_input.press("Backspace")
        self.message_input.press_sequentially("@", delay=50)

        self.user_mention_list.wait_for(state="visible", timeout=timeout)
        return self.user_mention_list

    @action("Select a participant from the open user-mention popper")
    def select_user_mention(self, name_or_everyone: str, timeout: int = 10000):
        """Click the row matching *name_or_everyone* in the open user-mention
        popper (ELITEA-2168).

        "Everyone" resolves via the exact ``chat-user-mention-item-@everyone``
        testid — the literal id ``ChatBox.jsx``'s ``users`` memo assigns
        that row (AFS § Concrete Handles). Any other value is treated as a
        display name and resolved via ``USER_MENTION_ITEM_PREFIX`` +
        ``.filter(has_text=...)`` (same testid-anchored-locator idiom as
        ``search_and_select_add_user()``), since a specific participant's
        mention-row id is the participant-LINK id (``participant.id``), not
        a value callers know ahead of time.

        Args:
            name_or_everyone: Exact visible participant name, or the
                literal string "Everyone".
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Selecting user mention: %r", name_or_everyone)
        if name_or_everyone == "Everyone":
            row = self.page.locator(self.USER_MENTION_ITEM.format("@everyone"))
        else:
            row = self.page.locator(self.USER_MENTION_ITEM_PREFIX).filter(has_text=name_or_everyone)
        row.first.wait_for(state="visible", timeout=timeout)
        row.first.click()

    # ------------------------------------------------------------------
    # UI state wait helpers
    # ------------------------------------------------------------------

    def wait_for_input_empty(self, timeout: int = 5000):
        """Wait until the message input textarea becomes empty.

        Encapsulates the raw page.wait_for_function pattern.
        Use after send_message_with_shift_enter() to confirm the message was submitted.

        Args:
            timeout: Maximum wait time in milliseconds
        """
        self.page.wait_for_function(
            """() => {
                const ta = document.querySelector('textarea#standard-multiline-static');
                return ta && ta.value.trim() === '';
            }""",
            timeout=timeout,
        )
        logger.info("Message input is empty")

    def wait_for_sidebar_collapsed(self, timeout: int = 5000):
        """Wait for the sidebar to collapse — expanded text labels become hidden.

        The sidebar is considered collapsed when the 'Agents' button's text
        is no longer visible (only icon remains in mini-sidebar mode).

        Args:
            timeout: Maximum wait time in milliseconds
        """
        # When collapsed, sidebar buttons show only icons, not text
        # Check for the text "Agents" being hidden (not the button itself)
        agents_text = self.page.locator('nav :text("Agents"), aside :text("Agents")').first
        try:
            agents_text.wait_for(state="hidden", timeout=timeout)
        except Exception:
            # Some deployments keep mini-sidebar visible; fall back to network settle
            self.page.wait_for_load_state("networkidle", timeout=timeout)
        logger.info("Sidebar collapsed")

    def get_internal_tool_switch(self, tool_name: str):
        """Get the toggle switch locator for a named internal tool.

        Must be called while the internal tools menu is open
        (after open_internal_tools_menu()).

        Args:
            tool_name: Accessible name of the tool
                (e.g. "Image Creation", "Data Analysis", "Planner")

        Returns:
            Playwright Locator for the switch element
        """
        return self.page.get_by_role("switch", name=tool_name)

    # ------------------------------------------------------------------
    # TTS (Text-to-Speech) Controls
    # ------------------------------------------------------------------

    def is_voice_mini_player_visible(self) -> bool:
        """Check if Voice Mini Player is visible in chat.

        The Voice Mini Player should NOT be visible by default.
        It only appears when Read-out and Voice mode features are activated.

        Returns:
            True if Voice Mini Player is visible, False otherwise.
        """
        return self.voice_mini_player is not None and self.voice_mini_player.count() > 0 and self.voice_mini_player.first.is_visible()

    @action("Click read out button")
    def click_read_out(self, message_index: int = -1, timeout: int = 10000):
        """Click the 'Read out' (speaker) button on a message to start TTS.

        The read out button appears on AI messages and triggers text-to-speech
        playback. When clicked, a playback control bar appears with play/stop
        and settings controls.

        Args:
            message_index: Index of message (-1 for last AI message).
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Clicking Read out button on message %d", message_index)
        message = self.messages_container.nth(message_index)
        message.scroll_into_view_if_needed()
        message.hover()
        self.page.wait_for_timeout(500)

        # Find read out button by testid
        read_out_btn = message.locator('[data-testid="chat-read-out-button"]')

        # Wait for button to be visible and ENABLED (disabled while AI is generating)
        read_out_btn.first.wait_for(state="visible", timeout=timeout)
        # Wait until not disabled
        self.page.wait_for_function(
            """(selector) => {
                const btn = document.querySelector(selector);
                return btn && !btn.disabled;
            }""",
            arg='[data-testid="chat-read-out-button"]',
            timeout=timeout
        )
        read_out_btn.first.click()
        self.page.wait_for_timeout(500)
        logger.info("Read out button clicked, TTS playback started")

    def is_tts_playing(self) -> bool:
        """Check if TTS playback is currently active.

        Looks for the TTS control bar that appears during playback.

        Returns:
            True if TTS control bar is visible, False otherwise.
        """
        # Check for play/stop button in voice mini player using direct locator
        # (LocatorDescriptor raises error if testid not found, so use page.locator directly)
        try:
            locator = self.page.locator('[data-testid="chat-voice-play-stop-button"]')
            return locator.count() > 0 and locator.first.is_visible()
        except Exception:
            return False

    def wait_for_tts_controls(self, timeout: int = 5000):
        """Wait for TTS playback controls to become visible.

        The control bar appears after clicking Read out and contains
        play/stop button, settings gear, and volume controls.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Waiting for TTS playback controls...")
        # Wait for voice mini player to appear
        self.voice_mini_player.first.wait_for(state="visible", timeout=timeout)
        logger.info("TTS playback controls visible")

    @action("Open voice settings from TTS")
    def open_voice_settings_from_tts(self, timeout: int = 5000):
        """Open the Voice Settings dialog from the TTS playback control bar.

        Must be called while TTS playback is active (after click_read_out).
        Clicks the gear/settings icon in the TTS control bar.

        Args:
            timeout: Maximum wait time in milliseconds.

        Returns:
            Locator to the Voice Settings dialog.
        """
        from components.voice_settings import VoiceSettingsDialog

        logger.info("Opening Voice Settings from TTS control bar")
        self.voice_settings_button.first.wait_for(state="visible", timeout=timeout)
        self.voice_settings_button.first.click()

        dialog = VoiceSettingsDialog.wait_for(self.page, timeout=timeout)
        return dialog

    def trigger_tts_and_open_settings(self, message_index: int = -1, timeout: int = 10000):
        """Convenience method: trigger TTS on a message and open Voice Settings.

        Combines click_read_out and open_voice_settings_from_tts into a single
        action for tests that need to access voice settings from chat.

        Idempotent: if TTS is already playing (mini player visible), skips
        click_read_out and goes directly to opening settings. This allows
        tests to call this method multiple times without worrying about state.

        Args:
            message_index: Index of message (-1 for last).
            timeout: Maximum wait time in milliseconds.

        Returns:
            Locator to the Voice Settings dialog.
        """
        if not self.is_tts_playing():
            self.click_read_out(message_index=message_index, timeout=timeout)
            self.wait_for_tts_controls(timeout=timeout)
        return self.open_voice_settings_from_tts(timeout=timeout)

    # ------------------------------------------------------------------
    # Chat folder methods (ELITEA-2132)
    # ------------------------------------------------------------------

    @action("Open folder-name editor")
    def click_create_folder_button(self, timeout: int = 5000):
        """Click the CHATS header 'Create folder' icon (testid-based).

        Distinct from the legacy ``click_create_folder()`` (``get_by_label``,
        pre-dates the testid policy — left in place as tracked tech debt).
        New automation should use this method. Waits for the inline
        folder-name editor input to become visible before returning.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Clicking chat-create-folder-button")
        self.create_folder_button.wait_for(state="visible", timeout=timeout)
        self.create_folder_button.click()
        self.folder_name_input.wait_for(state="visible", timeout=timeout)
        logger.info("Folder-name editor opened")

    def get_folder_item(self, folder_id: str | int):
        """Return the Locator for a folder's whole accordion row (id-scoped).

        Args:
            folder_id: Numeric folder id (as returned by the create-folder
                response, or read back from the DOM).
        """
        return self.page.locator(self.FOLDER_ITEM.format(folder_id))

    def get_folder_items(self):
        """Return the Locator matching every folder row in the sidebar (for count / text snapshots)."""
        return self.page.locator(self.FOLDER_ITEMS)

    def is_folder_expanded(self, folder_id: str | int) -> bool:
        """Return True if *folder_id*'s row carries ``data-expanded="true"``."""
        value = self.get_folder_item(folder_id).get_attribute("data-expanded")
        return value == "true"

    @action("Expand folder")
    def expand_folder(self, folder_id: str | int, timeout: int = 5000):
        """Click a folder row to expand it; waits for ``data-expanded`` to flip.

        Args:
            folder_id: Numeric folder id.
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Expanding folder %s", folder_id)
        self.get_folder_item(folder_id).click()
        expanded_item = self.page.locator(
            f'{self.FOLDER_ITEM.format(folder_id)}[data-expanded="true"]'
        )
        expanded_item.wait_for(state="visible", timeout=timeout)
        logger.info("Folder %s expanded", folder_id)

    def is_conversation_in_folder(
        self, folder_id: str | int, conversation_id: str | int, timeout: int = 5000,
    ) -> bool:
        """Return True if *conversation_id* renders inside folder *folder_id* specifically.

        Scopes the dynamic ``CONVERSATION_ITEM`` testid WITHIN the dynamic
        ``FOLDER_ITEM`` container — the same id-scoping precedent as
        ``is_conversation_in_group()`` for date groups (ELITEA-2135/
        ELITEA-2137), replacing a raw ``get_folder_item(...).locator(...)``
        chain built inline in test code.

        Args:
            folder_id: Numeric folder id.
            conversation_id: Numeric conversation id.
            timeout: Maximum wait time in milliseconds.
        """
        folder_container = self.get_folder_item(folder_id)
        item = folder_container.locator(self.CONVERSATION_ITEM.format(conversation_id))
        try:
            item.first.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False

    def is_conversation_removed_from_folder(
        self, folder_id: str | int, conversation_id: str | int, timeout: int = 5000,
    ) -> bool:
        """Return True once *conversation_id* is no longer rendered inside folder *folder_id*.

        Waits for the id-scoped ``CONVERSATION_ITEM`` under ``FOLDER_ITEM`` to detach
        (ELITEA-2139) — unlike ``is_conversation_in_folder`` this polls for absence, so a
        not-yet-re-rendered folder right after a move is not read as "gone".
        """
        folder_container = self.get_folder_item(folder_id)
        item = folder_container.locator(self.CONVERSATION_ITEM.format(conversation_id))
        try:
            item.first.wait_for(state="detached", timeout=timeout)
            return True
        except Exception:
            return False

    def get_folder_empty_state_text(self, folder_id: str | int) -> str:
        """Return the empty-state text scoped inside *folder_id*'s row.

        Args:
            folder_id: Numeric folder id.
        """
        item = self.get_folder_item(folder_id)
        return item.locator(self.FOLDER_EMPTY_STATE).text_content() or ""

    def get_folder_empty_state(self, folder_id: str | int):
        """Return the ``FOLDER_EMPTY_STATE`` locator scoped inside *folder_id*'s row (ELITEA-2148).

        The node is mounted while the folder is collapsed (MUI Collapse), so assert
        visibility, not count.
        """
        return self.get_folder_item(folder_id).locator(self.FOLDER_EMPTY_STATE)

    def get_folder_conversation_item(self, folder_id: str | int, conversation_id: str | int):
        """Return the id-scoped ``CONVERSATION_ITEM`` locator inside *folder_id*'s row (ELITEA-2148).

        Children stay DOM-mounted while collapsed; assert ``not_to_be_visible``, not count 0.
        """
        return self.get_folder_item(folder_id).locator(self.CONVERSATION_ITEM.format(conversation_id))

    @action("Delete folder via menu")
    def delete_folder_via_menu(self, folder_id: str | int, timeout: int = 5000):
        """Delete a folder via its scoped 3-dot menu -> Delete -> confirm dialog.

        Mirrors the id-scoped delete flow used for conversations
        (``open_conversation_context_menu`` / ``click_conversation_menu_item``),
        but folder menu items currently carry a testid ONLY on "Delete"
        (``FOLDER_MENU_DELETE_ITEM`` — added this implementation; Rename/Pin
        are untouched, out of this case's testid scope). Reuses the shared,
        non-unique ``CONVERSATION_MENU_BUTTON`` testid (same underlying
        DotMenu component as conversation items), scoped inside the folder's
        own row so it resolves to exactly one element.

        Hovers ``FOLDER_ICON``, NOT the outer ``FOLDER_ITEM`` row, to reveal
        the dot-menu. ``FolderAccordion.jsx`` only flips its ``#Menu``
        visibility on hover of the fixed ~49px header sub-box
        (``summaryContainer``), not the whole accordion. A bare
        ``item.hover()`` targets the row's geometric center, which is safe
        while collapsed but lands inside the (now-visible) body once the
        folder is expanded -- the dot-menu never appears and
        ``menu_button.wait_for`` times out. ``FOLDER_ICON`` lives inside
        ``summaryContainer`` itself and is rendered in both expand states,
        so hovering it reliably lands within the header regardless of
        whether the folder is collapsed or expanded.

        Uses ``.first`` on the ``CONVERSATION_MENU_BUTTON`` match: when the
        folder is EXPANDED and contains a conversation (ELITEA-2135/
        ELITEA-2137's cleanup path — a folder deleted right after a
        conversation was moved into and left visible inside it), the
        conversation's OWN dot-menu button shares the same non-unique
        testid and also resolves within the folder's scope, causing a
        strict-mode "resolved to 2 elements" violation. ``FolderAccordion.jsx``
        always renders the header (``summaryContainer``, containing the
        folder's own ``DotMenu``) BEFORE the accordion body/children in DOM
        order, so ``.first`` reliably picks the folder's own button
        regardless of expand state or content — degrading to the same
        single match ELITEA-2132's original (empty-folder) usage always saw.

        Falls back to :meth:`delete_folder_via_api` when the dot-menu
        "Delete" item (``FOLDER_MENU_DELETE_ITEM``) doesn't appear within
        *timeout*. That testid has regressed to dead THREE times on
        EliteaUI (tracked in ``EliteaAI/elitea-testing-public#1309``); every
        caller of this method uses it purely for cleanup, wrapped in its own
        ``try``/``except`` — so a swallowed timeout here silently never
        deletes the folder, and #1309 confirmed 19 folders leaked into the
        shared DEV project this way. The fallback keeps cleanup actually
        working while #1309 (a product-side regression) stays open.

        Args:
            folder_id: Numeric folder id.
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Deleting folder %s via 3-dot menu", folder_id)
        item = self.get_folder_item(folder_id)
        item.locator(self.FOLDER_ICON).hover()
        menu_button = item.locator(self.CONVERSATION_MENU_BUTTON).first
        menu_button.wait_for(state="visible", timeout=timeout)
        menu_button.click(force=True)

        delete_item = self.page.locator(self.FOLDER_MENU_DELETE_ITEM)
        try:
            delete_item.wait_for(state="visible", timeout=timeout)
        except Exception:
            logger.warning(
                "Folder %s: dot-menu 'Delete' item (FOLDER_MENU_DELETE_ITEM) "
                "did not appear within %sms — testid regressed dead again "
                "(EliteaAI/elitea-testing-public#1309); falling back to "
                "API delete",
                folder_id,
                timeout,
            )
            # Close the still-open dot-menu before falling back, so it
            # doesn't linger over subsequent page interactions.
            try:
                self.page.keyboard.press("Escape")
            except Exception:
                pass
            self.delete_folder_via_api(folder_id, timeout=timeout)
            logger.info("Folder %s deleted via API fallback", folder_id)
            return
        delete_item.click()

        self.delete_confirm_dialog.wait_for(state="visible", timeout=timeout)
        self.delete_confirm_button.click()
        self.wait_for_network(timeout=timeout)
        logger.info("Folder %s deleted via menu", folder_id)

    @action("Delete folder via API")
    def delete_folder_via_api(
        self, folder_id: str | int, project_id: str | int | None = None, timeout: int = 10000,
    ):
        """Delete a folder directly via the REST API, bypassing the UI dot-menu.

        Calls the same ``DELETE /elitea_core/folder/prompt_lib/{project_id}/{id}``
        endpoint EliteaUI's own ``deleteFolder`` RTK-Query mutation uses
        (``conversationList.api.js``), through ``self.page.request`` —
        Playwright's ``APIRequestContext`` bound to this page's browser
        context, so it reuses whatever session cookies already authenticate
        the UI when there are any.

        Auth fallback mirrors ``ConversationAPI``/``AgentAPI``
        (``api/client.py``): on localhost the EliteaUI dev server
        authenticates via ``VITE_DEV_TOKEN``, not real Keycloak cookies (see
        ``fixtures/api_fixtures.py``'s ``_browser_cookies`` docstring) — a
        cookie-only request 400s there. When this page's browser context
        carries no cookies, the request instead sends
        ``Authorization: Bearer <ELITEA_API_TOKEN>``.

        Used as the ``delete_folder_via_menu()`` cleanup fallback (see that
        method's docstring, ``EliteaAI/elitea-testing-public#1309``); safe to
        call directly for API-first cleanup too.

        Args:
            folder_id: Numeric folder id.
            project_id: Project id (defaults to ``settings.elitea_project_id``).
            timeout: Maximum wait time in milliseconds for the DELETE response.

        Raises:
            RuntimeError: if the API responds with a non-2xx status. Unlike
                ``delete_folder_via_menu()``, this method is NOT internally
                try/except-guarded — callers that want best-effort cleanup
                should wrap the call themselves (matching the existing
                pattern at every current call site).
        """
        project = project_id if project_id is not None else settings.elitea_project_id
        url = (
            f"{settings.elitea_api_base.rstrip('/')}"
            f"/elitea_core/folder/prompt_lib/{project}/{folder_id}"
        )
        headers = {}
        if not self.page.context.cookies() and settings.elitea_api_token:
            headers["Authorization"] = f"Bearer {settings.elitea_api_token}"
        logger.debug("DELETE folder %s (API) %s", folder_id, url)
        response = self.page.request.delete(url, headers=headers, timeout=timeout)
        if not response.ok:
            raise RuntimeError(
                f"API delete of folder {folder_id} failed: "
                f"{response.status} {response.text()}"
            )

    @action("Create folder via API")
    def create_folder_via_api(
        self, name: str, project_id: str | int | None = None, timeout: int = 10000,
    ) -> int:
        """Create an empty chat folder via ``POST /elitea_core/folder/prompt_lib/{project}``.

        Mirrors ``delete_folder_via_api`` (same auth fallback). Returns the new folder id.

        Raises:
            RuntimeError: on a non-2xx response.
        """
        project = project_id if project_id is not None else settings.elitea_project_id
        url = f"{settings.elitea_api_base.rstrip('/')}/elitea_core/folder/prompt_lib/{project}"
        headers = {}
        if not self.page.context.cookies() and settings.elitea_api_token:
            headers["Authorization"] = f"Bearer {settings.elitea_api_token}"
        response = self.page.request.post(url, data={"name": name}, headers=headers, timeout=timeout)
        if not response.ok:
            raise RuntimeError(f"API create of folder {name!r} failed: {response.status} {response.text()}")
        return response.json()["id"]

    @action("Pin folder via API")
    def pin_folder_via_api(
        self, folder_id: str | int, project_id: str | int | None = None, timeout: int = 10000,
    ):
        """Pin a folder via ``PATCH /elitea_core/folder/prompt_lib/{project}/{id}`` ``{"is_pinned": true}``.

        Same call the UI's pin action issues (``folderPinUpdate``); same auth fallback as
        ``create_folder_via_api``. Reload the page afterwards to see it in the sidebar.

        Raises:
            RuntimeError: on a non-2xx response or if the response does not report ``is_pinned``.
        """
        project = project_id if project_id is not None else settings.elitea_project_id
        url = f"{settings.elitea_api_base.rstrip('/')}/elitea_core/folder/prompt_lib/{project}/{folder_id}"
        headers = {}
        if not self.page.context.cookies() and settings.elitea_api_token:
            headers["Authorization"] = f"Bearer {settings.elitea_api_token}"
        response = self.page.request.patch(url, data={"is_pinned": True}, headers=headers, timeout=timeout)
        if not response.ok:
            raise RuntimeError(f"API pin of folder {folder_id} failed: {response.status} {response.text()}")

    def get_folder_pin_button(self, folder_id: str | int):
        """Return the ``FOLDER_PIN_BUTTON`` Locator scoped inside *folder_id*'s row (count 1 == pinned)."""
        return self.get_folder_item(folder_id).locator(self.FOLDER_PIN_BUTTON)

    @action("Move conversation into folder via API")
    def move_conversation_to_folder_via_api(
        self, conversation_id: str | int, folder_id: str | int,
        project_id: str | int | None = None, timeout: int = 10000,
    ) -> None:
        """Move a conversation into a folder via ``PUT /elitea_core/conversation/prompt_lib/{pid}/{id}``.

        The same conversation-edit call the UI's move-to-folder hook issues
        (``useMoveToFolderConversation.hooks.js``); same auth fallback as
        ``create_folder_via_api``.

        Raises:
            RuntimeError: on a non-2xx response.
        """
        project = project_id if project_id is not None else settings.elitea_project_id
        url = (
            f"{settings.elitea_api_base.rstrip('/')}"
            f"/elitea_core/conversation/prompt_lib/{project}/{conversation_id}"
        )
        headers = {}
        if not self.page.context.cookies() and settings.elitea_api_token:
            headers["Authorization"] = f"Bearer {settings.elitea_api_token}"
        response = self.page.request.put(url, data={"folder_id": int(folder_id)}, headers=headers, timeout=timeout)
        if not response.ok:
            raise RuntimeError(
                f"API move of conversation {conversation_id} to folder {folder_id} failed: "
                f"{response.status} {response.text()}"
            )

    @action("Delete conversation via API")
    def delete_conversation_via_api(
        self, conversation_id: str | int, project_id: str | int | None = None, timeout: int = 10000,
    ) -> None:
        """Delete a conversation in *project_id* (default: private project) via the REST API.

        Raises:
            RuntimeError: on a non-2xx response.
        """
        project = project_id if project_id is not None else settings.elitea_project_id
        url = (
            f"{settings.elitea_api_base.rstrip('/')}"
            f"/elitea_core/conversation/prompt_lib/{project}/{conversation_id}"
        )
        headers = {}
        if not self.page.context.cookies() and settings.elitea_api_token:
            headers["Authorization"] = f"Bearer {settings.elitea_api_token}"
        response = self.page.request.delete(url, headers=headers, timeout=timeout)
        if not response.ok:
            raise RuntimeError(
                f"API delete of conversation {conversation_id} failed: {response.status} {response.text()}"
            )

    @action("Click conversation inside folder")
    def click_folder_conversation(self, folder_id: str | int, conversation_id: str | int, timeout: int = 10000):
        """Click a conversation row scoped inside *folder_id*'s accordion row."""
        row = self.get_folder_conversation_items(folder_id, conversation_id)
        row.wait_for(state="visible", timeout=timeout)
        row.click()

    users_access_label = LocatorDescriptor(
        testid="chat-users-access-label",
        description="'Users' heading of the USERS section in the expanded PARTICIPANTS panel.",
    )

    users_access_card = LocatorDescriptor(
        testid="chat-users-access-card",
        description="USERS section card in the expanded PARTICIPANTS panel (Team project conversations).",
    )

    # Context Budget ring + popover (ELITEA-2095): the always-visible panel was replaced by a composer ring
    # that opens a "Context management" popover holding the Messages/Summaries counters.
    context_budget_ring = LocatorDescriptor(
        testid="context-budget-ring",
        description="Context Budget ring button in the composer bottom-right (aria-label 'Context N% used').",
    )

    context_budget_popover = LocatorDescriptor(
        testid="context-budget-popover",
        description="'Context management' popover opened by the Context Budget ring (tokens, Messages, Summaries).",
    )

    CONVERSATION_GROUP_TOGGLE = ScopedLocator(
        css='[role="button"][aria-expanded]',
        suggested_testid="chat-conversation-group-toggle-button",
        description=(
            "Expand/collapse header button of a date group, resolved within the group's "
            "chat-conversation-group-header-{group} container; state is aria-expanded."
        ),
    )

    def get_conversation_group_toggle(self, group: str = "today"):
        """Return the aria-expanded header button of date-group *group* (scoped to its container)."""
        return self.CONVERSATION_GROUP_TOGGLE.within(self.get_conversation_group_header(group))

    @action("Open folder dot-menu")
    def open_folder_menu(self, folder_id: str | int, timeout: int = 5000):
        """Hover the folder icon and open the folder's scoped 3-dot menu."""
        item = self.get_folder_item(folder_id)
        item.locator(self.FOLDER_ICON).hover()
        menu_button = self.folder_own_menu_button.within(item)
        menu_button.wait_for(state="visible", timeout=timeout)
        menu_button.click(force=True)
        self.folder_menu_new_chat_item.wait_for(state="visible", timeout=timeout)

    def get_folder_menu_labels(self) -> list[str]:
        """Return the visible labels of the open folder dot-menu, in order."""
        return [t.strip() for t in self.folder_menu_items.all_text_contents()]

    @action("Start new chat in folder via dot-menu")
    def click_folder_menu_new_chat(self, timeout: int = 5000):
        """Click 'New chat' in the open folder dot-menu (menu closes afterwards)."""
        self.folder_menu_new_chat_item.click()
        self.folder_menu_new_chat_item.wait_for(state="hidden", timeout=timeout)

    def get_folder_conversation_items(self, folder_id: str | int, conversation_id: str | int | None = None):
        """Locator for conversation items inside *folder_id*'s row (one id, or all when None)."""
        item = self.get_folder_item(folder_id)
        if conversation_id is not None:
            return item.locator(self.CONVERSATION_ITEM.format(conversation_id))
        return item.locator(self.CONVERSATION_ITEM_PREFIX)

    @action("Toggle folder")
    def toggle_folder(self, folder_id: str | int):
        """Click the folder icon in the folder's row (expands/collapses it)."""
        self.get_folder_item(folder_id).locator(self.FOLDER_ICON).click()

    @action("Open folder rename editor")
    def open_folder_rename_editor(self, folder_id: str | int, timeout: int = 5000):
        """Open a folder's inline rename editor via its scoped 3-dot menu -> Rename.

        Mirrors ``delete_folder_via_menu()``'s hover-then-open pattern
        (ELITEA-2458): hover ``FOLDER_ICON`` inside the folder's own row to
        reveal the dot-menu (NOT the outer ``FOLDER_ITEM`` row — hovering
        the row lands inside the body once expanded, see that method's
        docstring), scope the shared, non-unique ``CONVERSATION_MENU_BUTTON``
        testid to ``.first`` within the folder's row, click it — but targets
        the ``folder_menu_rename_item`` (role+name) handle instead of Delete.
        Unlike ``FOLDER_MENU_DELETE_ITEM`` (currently dead — regressed,
        tracked in #1309, NOT this case's scope), the Rename testid is
        fresh and functional. Waits for ``folder_name_input`` to become
        visible before returning — the same shared editor ``FolderItem.jsx``
        renders for both the create-new-folder and rename-existing-folder
        flows.

        Args:
            folder_id: Numeric folder id.
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Opening rename editor for folder %s via 3-dot menu", folder_id)
        item = self.get_folder_item(folder_id)
        item.locator(self.FOLDER_ICON).hover()
        menu_button = item.locator(self.CONVERSATION_MENU_BUTTON).first
        menu_button.wait_for(state="visible", timeout=timeout)
        menu_button.click(force=True)

        self.folder_menu_rename_item.wait_for(state="visible", timeout=timeout)
        self.folder_menu_rename_item.click()

        self.folder_name_input.wait_for(state="visible", timeout=timeout)
        logger.info("Rename editor opened for folder %s", folder_id)

    def is_folder_name_confirm_enabled(self) -> bool:
        """Return True if ``folder_name_confirm_button`` is currently clickable.

        Reads the ``data-disabled`` attribute added to the (pre-existing)
        ``chat-folder-name-confirm-button`` testid this implementation
        (ELITEA-2458) — the button's identity/testid is unchanged, only a
        sibling state attribute is new, per the project's
        testid=identity/state=data-* policy. Polarity-neutral name:
        ``True`` = clickable/active (``data-disabled == "false"``).
        """
        value = self.folder_name_confirm_button.get_attribute("data-disabled")
        return value == "false"

    def get_folder_name_confirm_tooltip_text(self, timeout: int = 3000) -> str:
        """Hover the confirm button and read its validation-tooltip text.

        MUI's ``Tooltip`` content only mounts on hover/focus — hovers
        first. Returns ``""`` (never ``None``) when no tooltip appears
        within *timeout*, which is the EXPECTED outcome for every
        valid-name state (``FolderItem.jsx``'s ``title={isFolderNameValid
        ? '' : ...}`` — MUI renders no popper at all for an empty title,
        regardless of whether the name also changed), not a failure.
        """
        from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

        self.folder_name_confirm_button.hover()
        tooltip = self.page.locator(self.FOLDER_NAME_CONFIRM_TOOLTIP_CONTENT)
        try:
            tooltip.wait_for(state="visible", timeout=timeout)
            return tooltip.text_content() or ""
        except PlaywrightTimeoutError:
            return ""

    # ------------------------------------------------------------------
    # In-chat entity creation chip -> Skill editor Canvas (ELITEA-3366)
    # ------------------------------------------------------------------

    # Shared chip for every chat-driven entity-creation flow (agent/pipeline/
    # skill/toolkit); testid on DEV (GeneratedEntityChip.jsx). Resolved inside
    # the last message, so declared as a data-testid constant.
    GENERATED_ENTITY_CHIP = '[data-testid="generated-entity-chip"]'

    skill_canvas_save_button = LocatorDescriptor(
        role="button",
        name="Save",
        exact=True,
        suggested_testid="skill-canvas-save-button",
        description="Skill editor Canvas Save button (SkillEditorSaveButton.jsx, no testid on DEV).",
    )

    skill_canvas_discard_button = LocatorDescriptor(
        role="button",
        name="Discard",
        exact=True,
        suggested_testid="skill-canvas-discard-button",
        description="Skill editor Canvas Discard button (EditorHeader.jsx, no testid on DEV).",
    )

    @action("Get generated-entity chip labels in the last message")
    def get_generated_entity_chip_labels(self) -> list[str]:
        """Return the visible labels of all generated-entity chips in the last message."""
        chips = self.messages_container.last.locator(self.GENERATED_ENTITY_CHIP)
        return [(chips.nth(i).inner_text() or "").strip() for i in range(chips.count())]

    def get_current_conversation_id(self) -> int | None:
        """Return the numeric conversation id parsed from the current URL, or None."""
        match = re.search(r"/chat/(\d+)", self.page.url)
        return int(match.group(1)) if match else None

    def get_tool_chip_and_message_text(self) -> str:
        """Concatenate tool-call chip texts and the last message text (tool-call evidence)."""
        chips = self.answer_tool_chip
        parts = [(chips.nth(i).text_content() or "") for i in range(chips.count())]
        parts.append(self.messages_container.last.inner_text() or "")
        return "\n".join(parts)

    platform_banner_dialog = OptionalLocatorDescriptor(
        testid="platform-banner-center",
        description="Modal release-announcement dialog shown on DEV load; intercepts all pointer events.",
    )

    platform_banner_got_it_button = ScopedLocator(
        role="button",
        name="Got it",
        suggested_testid="platform-banner-got-it-button",
        description="'Got it' dismiss button inside the platform announcement dialog (no testid on DEV).",
    )

    @action("Dismiss the platform announcement dialog if shown")
    def dismiss_platform_banner_dialog(self, timeout: int = 5000):
        """Click 'Got it' on the modal announcement dialog if it appears (best-effort)."""
        try:
            self.platform_banner_dialog.wait_for(state="visible", timeout=timeout)
        except Exception:
            return
        self.platform_banner_got_it_button.within(self.platform_banner_dialog).click()
        self.platform_banner_dialog.wait_for(state="hidden", timeout=timeout)

    # ------------------------------------------------------------------
    # New conversation + four participant types via the plus menu (ELITEA-2455)
    # ------------------------------------------------------------------

    agents_search_input = LocatorDescriptor(
        testid="agents-search-input",
        description="Search field inside the plus-menu's Agents submenu (placeholder 'Search agents...').",
    )

    pipelines_search_input = LocatorDescriptor(
        testid="pipelines-search-input",
        description="Search field inside the plus-menu's Pipelines submenu.",
    )

    toolkits_create_new_button = LocatorDescriptor(
        testid="toolkits-create-new-button",
        description="'Create Toolkit' item inside the plus-menu's Toolkits submenu.",
    )

    # Dynamic menu-row testids (project id, entity id). Agent/Pipeline rows
    # select-and-close the popper; Toolkit/MCP rows are toggles (see above).
    AGENT_PARTICIPANT_MENU_ITEM = '[data-testid="agents-menu-item-agent-{}-{}"]'
    PIPELINE_PARTICIPANT_MENU_ITEM = '[data-testid="pipelines-menu-item-pipeline-{}-{}"]'

    PARTICIPANT_SECTION_TITLE = ScopedLocator(
        xpath="//span[normalize-space(.)='{}' and not(ancestor::li) and ../preceding-sibling::*[local-name()='svg']]",
        suggested_testid="chat-participants-section-title-{}",
        description=(
            "Participants-panel group header (AGENTS/PIPELINES/TOOLKITS/MCPS; text is "
            "'Agents'... uppercased by CSS) -- ParticipantsAccordion title Typography, no "
            "testid on DEV; css classes are generated/structural so xpath is the declared "
            "last resort; anchored on structure (title span whose wrapper follows the accordion's arrow svg), not on MUI classes; excludes the sidebar nav / plus-menu list items (same text). Format arg: 'Agents' | 'Pipelines' | 'Toolkits' | 'MCPs'."
        ),
    )

    PARTICIPANT_ICON_PATHS = ScopedLocator(
        css="svg path",
        suggested_testid="chat-participant-icon-path",
        description=(
            "Every SVG path inside a participant row/card (type icon + connection/info icons). "
            "The entity-type icon has no testid and no unique handle, so tests enumerate ALL "
            "paths (no positional pick) and compare the whole signature between rows. "
            "Declared improvisation: signature comparison instead of picking the type icon."
        ),
    )

    PARTICIPANT_ATTENTION_CARD = ScopedLocator(
        xpath="//div[@data-testid='chat-participant-warning-icon']/parent::*[contains(., '{}')]",
        suggested_testid="chat-participant-attention-card-{}",
        description=(
            "Participant card rendered in 'attention' form (misconfigured / disconnected entity, "
            "e.g. a remote MCP without a session): it carries NO chat-participant-row-* testid, so "
            "it is found as the parent of its warning row that contains the entity name. "
            "Format arg: the entity name."
        ),
    )

    @action("Close plus-menu popper via outside click on the blank-chat greeting")
    def close_plus_menu_popper_on_blank_chat(self, timeout: int = 5000):
        """Outside click for a brand-new unsent conversation, where ``messages_list``
        is not rendered (``close_plus_menu_popper`` needs it). Clicks the greeting."""
        self.new_conversation_greeting.click(position={"x": 5, "y": 5})
        expect(self.toolkits_menuitem).to_be_hidden(timeout=timeout)

    def get_participant_section_title(self, plural_name: str):
        """Locator for a panel group header ('Agents'|'Pipelines'|'Toolkits'|'MCPs')."""
        return self.PARTICIPANT_SECTION_TITLE.within(self.page, plural_name)

    def get_participant_attention_card(self, name: str):
        """The attention-form participant card (warning row inside) for entity *name*."""
        return self.PARTICIPANT_ATTENTION_CARD.within(self.page, name)

    def get_participant_warning_cards(self):
        """All misconfiguration warning cards currently rendered in the panel."""
        return self.page.locator(self.PARTICIPANT_WARNING_ICON)

    def get_participant_icon_signature(self, participant_row) -> str:
        """Concatenated ``d`` of every SVG path in *participant_row* (enumerates all, picks none).

        Rows differ only by entity type in their icon set, so signatures are pairwise
        distinct across agent / pipeline / toolkit / MCP."""
        paths = self.PARTICIPANT_ICON_PATHS.within(participant_row)
        return "|".join(paths.evaluate_all("els => els.map(e => e.getAttribute('d') || '')"))

    # ------------------------------------------------------------------
    # "+" menu -> Skills submenu -> skill participants (ELITEA-4628)
    # ------------------------------------------------------------------

    skills_menuitem = LocatorDescriptor(
        testid="skills-menuitem",
        description=(
            "'Skills' entry inside the plus-menu dropdown. Unlike Agents/Pipelines, the "
            "submenu opens on CLICK (PlusChatButton.handleItemClick); hover did not open it."
        ),
    )

    skills_search_input = LocatorDescriptor(
        testid="skills-search-input",
        description="Search field inside the plus-menu's Skills submenu (placeholder 'Search skills...').",
    )

    skills_create_new_button = LocatorDescriptor(
        testid="skills-create-new-button",
        description="'Create Skill' item inside the plus-menu's Skills submenu.",
    )

    # Skill rows select-and-close the popper. Own skills: project = own project id; catalog: project 1.
    SKILL_PARTICIPANT_MENU_ITEM = '[data-testid="skills-menu-item-skill-{}-{}"]'
    SKILL_PARTICIPANT_MENU_ITEM_PREFIX = '[data-testid^="skills-menu-item-skill-"]'
    PARTICIPANT_CATALOG_TAG = '[data-testid="chat-participant-catalog-tag"]'

    @action("Open the plus-menu Skills submenu (click)")
    def open_skills_submenu(self, timeout: int = 10000):
        self.plus_menu_button.wait_for(state="visible", timeout=timeout)
        self.plus_menu_button.click()
        self.skills_menuitem.wait_for(state="visible", timeout=timeout)
        self.skills_menuitem.click()
        self.skills_search_input.wait_for(state="visible", timeout=timeout)

    def get_skill_menu_item_by_name(self, name: str):
        """Skill row in the open Skills submenu matching *name* (own or catalog)."""
        return self.page.locator(self.SKILL_PARTICIPANT_MENU_ITEM_PREFIX).filter(has_text=name)

    @action("Add a skill as a participant from the plus menu")
    def add_skill_participant(self, name: str, timeout: int = 10000):
        """Open Skills submenu, search *name*, click the single matching row (closes the popper)."""
        self.open_skills_submenu(timeout=timeout)
        self.skills_search_input.fill(name)
        row = self.get_skill_menu_item_by_name(name)
        expect(row).to_have_count(1, timeout=timeout)
        row.click()
        expect(self.skills_search_input).to_be_hidden(timeout=timeout)

    # ------------------------------------------------------------------
    # Leave / return to a running agent chat (ELITEA-4953)
    # ------------------------------------------------------------------

    CONVERSATION_RUNNING_ICON = ScopedLocator(
        testid="chat-list-item-running-icon",
        description="Row spinner (aria-label 'Generating…') inside a conversation list row while a run is active.",
    )

    AGENT_RUNNING_INDICATOR = ScopedLocator(
        xpath="//*[contains(normalize-space(text()), 'Agent is running')]",
        suggested_testid="chat-agent-running-indicator",
        description=(
            "'Agent is running…' bubble shown in an open chat while its run is active; no testid on DEV. "
            "xpath because rungs 1-4 fail: plain text node beside a MUI progressbar, no role/label/stable css."
        ),
    )

    THOUGHT_ACCORDION_TOGGLE = ScopedLocator(
        css="button[aria-expanded]",
        suggested_testid="chat-answer-thought-accordion-toggle",
        description=(
            "Expand/collapse button of the Thought accordion (aria-expanded carries state); resolved inside "
            "answer_thought_accordion. The accordion re-opens collapsed after leaving and returning."
        ),
    )

    TOOL_CHIP_SPINNER = ScopedLocator(
        role="progressbar",
        suggested_testid="chat-answer-tool-chip-progress",
        description=(
            "MUI CircularProgress (role=progressbar) rendered inside a tool chip instead of its icon while that "
            "step is running (ActionView.jsx showProgress); resolved inside answer_tool_chip."
        ),
    )

    open_dialogs = LocatorDescriptor(
        role="dialog",
        suggested_testid="chat-open-dialog",
        description=(
            "Any open MUI dialog (role=dialog). Used only to assert that NO confirmation dialog appears when "
            "leaving a running chat; the platform banner dialog must be dismissed first."
        ),
    )

    def get_conversation_running_icon(self, conversation_id: str | int):
        """The running spinner inside conversation *conversation_id*'s list row."""
        return self.CONVERSATION_RUNNING_ICON.within(self.get_conversation_item(conversation_id))

    def get_running_step_spinner(self):
        """Spinner(s) inside tool chips — one per step that is still running."""
        return self.TOOL_CHIP_SPINNER.within(self.answer_tool_chip)

    def get_agent_running_indicator(self):
        """The 'Agent is running…' bubble locator (page-wide)."""
        return self.AGENT_RUNNING_INDICATOR.within(self.page)

    @action("Add an agent participant by id via the plus menu")
    def add_agent_participant_by_id(self, project_id: str | int, agent_id: str | int, name: str, timeout: int = 10000):
        """Plus menu -> Agents -> search *name* -> click the row for *agent_id*."""
        self.plus_menu_button.wait_for(state="visible", timeout=timeout)
        self.plus_menu_button.click()
        self.agents_menuitem.click()
        self.agents_search_input.wait_for(state="visible", timeout=timeout)
        self.agents_search_input.fill(name)
        row = self.page.locator(self.AGENT_PARTICIPANT_MENU_ITEM.format(project_id, agent_id))
        row.wait_for(state="visible", timeout=timeout)
        row.click()
        expect(self.agents_search_input).to_be_hidden(timeout=timeout)

    new_chat_button = LocatorDescriptor(
        testid="sidebar-new-chat-button",
        description="Sidebar 'New chat' button (opens /chat?create=1 with an empty composer). ELITEA-4956",
    )

    HASH_SEARCH_RESULT_BY_NAME = ScopedLocator(
        xpath="//*[normalize-space(text())='{}']",
        suggested_testid="chat-hash-search-result-item-{}",
        description=(
            "Row of the '#' search-results panel, matched by the (run-unique) agent name; rungs 1-4 fail: "
            "the row has no testid, role or label. Resolved page-wide while the panel is open."
        ),
    )

    SEND_BUTTON_SELECTOR = '[data-testid="chat-send-button"]'

    @action("Start a new chat and select an agent via '#' search")
    def start_new_chat_with_agent_by_hash(self, agent_name: str, timeout: int = 15000):
        """New chat -> type '#<agent name>' -> pick the row; the agent becomes the participant."""
        self.new_chat_button.wait_for(state="visible", timeout=timeout)
        self.new_chat_button.click()
        self.message_input.wait_for(state="visible", timeout=timeout)
        self.message_input.click()
        self.message_input.press_sequentially(f"#{agent_name}")
        result = self.HASH_SEARCH_RESULT_BY_NAME.within(self.page, agent_name)
        result.first.wait_for(state="visible", timeout=timeout)
        result.first.click()
        expect(self.switch_participant_button).to_contain_text(agent_name, timeout=timeout)

    def get_running_conversation_rows(self):
        """List rows that currently show the running spinner."""
        return self.page.locator(self.CONVERSATION_ITEM_PREFIX).filter(
            has=self.CONVERSATION_RUNNING_ICON.within(self.page)
        )

    def get_conversation_item_ids(self) -> set[str]:
        """Ids of every conversation row currently rendered in the list."""
        rows = self.page.locator(self.CONVERSATION_ITEM_PREFIX)
        ids = set()
        for i in range(rows.count()):
            tid = rows.nth(i).get_attribute("data-testid") or ""
            ids.add(tid.removeprefix("chat-conversation-item-"))
        return ids

    @action("Click Send and a conversation row in one browser task")
    def send_and_open_conversation_at_once(self, conversation_id: str | int):
        """Click Send, then the row of *conversation_id*, inside ONE browser task (leaves before first chunk)."""
        self.send_button.wait_for(state="visible", timeout=10000)
        self.get_conversation_item(conversation_id).wait_for(state="visible", timeout=10000)
        self.page.evaluate(
            "([send, row]) => { document.querySelector(send).click(); document.querySelector(row).click(); }",
            [self.SEND_BUTTON_SELECTOR, self.CONVERSATION_ITEM.format(conversation_id)],
        )

    def start_recording_write_requests(self) -> list[str]:
        """Record every outgoing PUT/POST/PATCH request as ``"METHOD url"`` from now on; returns the live list."""
        calls: list[str] = []
        self.page.on(
            "request",
            lambda r: calls.append(f"{r.method} {r.url}") if r.method in ("PUT", "POST", "PATCH") else None,
        )
        return calls

    def start_recording_delete_requests(self) -> list[str]:
        """Record every outgoing DELETE request URL from now on; returns the live list."""
        urls: list[str] = []
        self.page.on("request", lambda r: urls.append(r.url) if r.method == "DELETE" else None)
        return urls

    def start_recording_run_status_frames(self) -> list[dict]:
        """Record every ``chat_run_status`` socket frame from now on; returns the live list (ELITEA-4957).

        Each entry carries ``conversation_id``, ``message_group_uuid`` and ``status`` as sent by the server.
        """
        frames: list[dict] = []

        def _on_frame(payload) -> None:
            if not isinstance(payload, str) or "chat_run_status" not in payload:
                return
            try:
                data = json.loads(payload[payload.index("["):])
            except ValueError:
                return
            if isinstance(data, list) and len(data) > 1 and data[0] == "chat_run_status" and isinstance(data[1], dict):
                frames.append(data[1])

        self.page.on("websocket", lambda ws: ws.on("framereceived", _on_frame))
        return frames

    @action("Activate the attached agent participant in the open chat")
    def activate_agent_participant(self, agent_name: str, timeout: int = 15000):
        """Expand the participants panel, click the agent's row and wait until the composer chip shows it."""
        self.expand_participants_panel_via_toggle()
        self.get_participant_row_by_name(agent_name, timeout=timeout).click()
        expect(self.switch_participant_button).to_contain_text(agent_name, timeout=timeout)

    def get_tool_chip_texts(self) -> list[str]:
        """Text of every currently rendered tool chip, in DOM order."""
        chips = self.answer_tool_chip
        return [(chips.nth(i).text_content() or "").strip() for i in range(chips.count())]

    @action("Expand the Thought accordion if collapsed")
    def expand_thought_accordion(self, timeout: int = 10000):
        toggle = self.THOUGHT_ACCORDION_TOGGLE.within(self.answer_thought_accordion)
        toggle.wait_for(state="visible", timeout=timeout)
        if toggle.get_attribute("aria-expanded") != "true":
            toggle.click()
        expect(toggle).to_have_attribute("aria-expanded", "true", timeout=timeout)

    # ------------------------------------------------------------------
    # Ask User clarifying-question card + "waiting" row dot (ELITEA-4955)
    # ------------------------------------------------------------------

    CONVERSATION_UNREAD_BADGE = ScopedLocator(
        testid="chat-list-item-unread-badge",
        description=(
            "Row dot shown when a chat ended or asked something while not open; data-reason is 'waiting' "
            "(tooltip 'Waiting for your answer') or 'newResponse'."
        ),
    )

    CLARIFY_TEXT = ScopedLocator(
        xpath="//*[normalize-space(text())='{}']",
        suggested_testid="chat-clarifying-question-text-{}",
        description=(
            "Question or option text of the Ask User card (ClarifyingQuestionControl), matched by its exact "
            "text; the card renders no testid, role or label (rungs 1-4 fail)."
        ),
    )

    clarify_continue_button = LocatorDescriptor(
        role="button",
        name="Continue",
        exact=True,
        suggested_testid="chat-clarifying-question-continue-button",
        description="Continue action of the Ask User card; shows as 'Skip' until an option is picked.",
    )

    clarify_skip_button = LocatorDescriptor(
        role="button",
        name="Skip",
        exact=True,
        suggested_testid="chat-clarifying-question-skip-button",
        description="Skip action of the Ask User card; the same button reads 'Continue' once an option is picked.",
    )

    def get_conversation_unread_badge(self, conversation_id: str | int):
        """The unread/waiting dot inside conversation *conversation_id*'s list row."""
        return self.CONVERSATION_UNREAD_BADGE.within(self.get_conversation_item(conversation_id))

    def get_clarify_text(self, text: str):
        """Question/option text element of the Ask User card."""
        return self.CLARIFY_TEXT.within(self.page, text)

    @action("Pick an option on the Ask User card and continue")
    def answer_clarifying_question(self, option: str, timeout: int = 15000):
        """Click *option* on the Ask User card, then Continue."""
        opt = self.get_clarify_text(option)
        opt.last.wait_for(state="visible", timeout=timeout)
        opt.last.click()
        expect(self.clarify_continue_button).to_be_enabled(timeout=timeout)
        self.clarify_continue_button.click()

    # ------------------------------------------------------------------
    # Leave a running chat four ways + "New response" dot (ELITEA-4954)
    # ------------------------------------------------------------------

    sidebar_explore_button = LocatorDescriptor(
        testid="sidebar-explore",
        description="Sidebar 'Explore' trigger; opens the sidebar-explore-menu with the Agents entry. ELITEA-4954",
    )

    sidebar_explore_agents_item = LocatorDescriptor(
        testid="sidebar-explore-agents",
        description="'Agents' entry of the Explore menu (links to /agents). ELITEA-4954",
    )

    sidebar_artifacts_link = LocatorDescriptor(
        role="link",
        name="Artifacts",
        exact=True,
        suggested_testid="sidebar-artifacts-link",
        description="Left-menu 'Artifacts' link (href .../artifacts); unique in the sidebar. ELITEA-4954",
    )

    FORBIDDEN_LEAVE_TEXT_STILL_IN_PROGRESS = LocatorDescriptor(
        xpath="//*[contains(normalize-space(text()), 'Response generation is still in progress')]",
        suggested_testid="chat-leave-guard-in-progress-text",
        description="Leave-guard text that must never appear when leaving a running chat. xpath because rungs 1-4 fail: plain text node, no testid/role/label. ELITEA-4954",
    )

    FORBIDDEN_LEAVE_TEXT_STILL_GENERATING = LocatorDescriptor(
        xpath="//*[contains(normalize-space(text()), 'Output is still generating')]",
        suggested_testid="chat-leave-guard-generating-text",
        description="Leave-guard text that must never appear when leaving a running chat. xpath because rungs 1-4 fail: plain text node, no testid/role/label. ELITEA-4954",
    )

    @action("Open Agents from the left menu")
    def open_agents_from_menu(self, timeout: int = 10000):
        self.sidebar_explore_button.wait_for(state="visible", timeout=timeout)
        self.sidebar_explore_button.click()
        self.sidebar_explore_agents_item.wait_for(state="visible", timeout=timeout)
        self.sidebar_explore_agents_item.click()

    @action("Open Artifacts from the left menu")
    def open_artifacts_from_menu(self, timeout: int = 10000):
        self.sidebar_artifacts_link.wait_for(state="visible", timeout=timeout)
        self.sidebar_artifacts_link.click()

    @action("Click the sidebar New chat button")
    def click_new_chat(self, timeout: int = 10000):
        self.new_chat_button.wait_for(state="visible", timeout=timeout)
        self.new_chat_button.click()

    @action("Start a fresh conversation and confirm the empty new-chat state holds")
    def start_new_chat(self, timeout: int = 10000, attempts: int = 3):
        """Click New chat and require the empty-conversation state to hold.

        After a project switch the app may restore/auto-open a recent conversation a moment *after*
        the click, leaving the URL on ``/chat/<id>``. So: let the list load, click, then require URL
        == ``/chat``, greeting and message input visible; if the URL moved off, click again.
        """
        new_chat_url = re.compile(r"/chat/?(\?.*)?$")
        try:
            self.wait_for_network(timeout=timeout)
        except PlaywrightTimeoutError:  # socket.io polling keeps the network busy; the click wait covers it
            pass
        last_error = None
        for _ in range(attempts):
            self.click_new_chat(timeout=timeout)
            try:
                expect(self.new_conversation_greeting).to_be_visible(timeout=timeout)
                expect(self.page).to_have_url(new_chat_url, timeout=timeout)
                expect(self.message_input).to_be_visible(timeout=timeout)
                # a late auto-open lands after the first match: require the state to hold
                expect(self.page).to_have_url(new_chat_url, timeout=2000)
                return
            except AssertionError as exc:
                last_error = exc
        raise last_error

    @action("Expand the sidebar chat list in-app via the toggle")
    def expand_sidebar_list(self, timeout: int = 10000):
        """Make the conversation rows visible in-app (never goto/reload).

        After arriving on /chat from another page the sidebar may open by itself a moment later, so the rows
        get a short grace period first; the toggle is clicked only if they still are not shown.
        """
        rows = self.get_conversation_item_rows()
        try:
            rows.first.wait_for(state="visible", timeout=4000)
        except Exception:  # still collapsed: open it with the toggle
            self.sidebar_toggle.wait_for(state="visible", timeout=timeout)
            self.sidebar_toggle.click()
        rows.first.wait_for(state="visible", timeout=timeout)

    # ------------------------------------------------------------------
    # Attach (picker + drop) and model switch with attachments (ELITEA-2091)
    # ------------------------------------------------------------------

    composer_drop_zone = LocatorDescriptor(
        testid="chat-input",
        description="Composer container (NewChatInput) — the drop target for dragged-in files.",
    )

    chat_artifact_file_card = LocatorDescriptor(
        testid="chat-artifact-file-card",
        description="File card rendered inside a sent user message for each attached file.",
    )

    # role=option rows of the open model listbox; the current one carries aria-selected="true".
    model_selector_options = LocatorDescriptor(
        role="option",
        suggested_testid="model-selector-option",
        description="Option rows of the open model listbox (testids are model-specific, so rung 2).",
    )
    MODEL_SELECTOR_OPTION = '[data-testid="{}"]'

    @action("Drop files onto the composer")
    def drop_files_on_composer(self, files: list[tuple[str, str]], timeout: int = 10000):
        """Dispatch dragenter/dragover/drop on the composer with a DataTransfer holding *files*.

        Args:
            files: ``(file_name, text_content)`` pairs built in-page as ``File`` objects.
        """
        self.composer_drop_zone.wait_for(state="visible", timeout=timeout)
        self.composer_drop_zone.evaluate(
            """(el, files) => {
                const dt = new DataTransfer();
                for (const [name, content] of files) {
                    dt.items.add(new File([content], name, {type: 'text/plain'}));
                }
                for (const type of ['dragenter', 'dragover', 'drop']) {
                    el.dispatchEvent(new DragEvent(type, {bubbles: true, cancelable: true, dataTransfer: dt}));
                }
            }""",
            files,
        )

    @action("Drag a conversation onto a folder")
    def drag_conversation_to_folder(self, conversation_id: str | int, folder_id: str | int, timeout: int = 10000):
        """Drag a sidebar conversation onto a folder with real mouse events (dnd-kit PointerSensor).

        dnd-kit activates a drag only after the pointer moves >= 8px, so the first move steps
        15px away from the press point before heading to the folder. HTML5 ``drag_to`` /
        synthetic DragEvents are not what dnd-kit listens to.

        Args:
            conversation_id: Id of the (unpinned) conversation to drag.
            folder_id: Id of the target folder.
        """
        source = self.get_conversation_item(conversation_id)
        target = self.get_folder_item(folder_id)
        source.wait_for(state="visible", timeout=timeout)
        target.wait_for(state="visible", timeout=timeout)
        src_box = source.bounding_box()
        mouse = self.page.mouse
        sx = src_box["x"] + src_box["width"] / 2
        sy = src_box["y"] + src_box["height"] / 2
        mouse.move(sx, sy)
        mouse.down()
        mouse.move(sx + 15, sy + 15, steps=5)
        tgt_box = target.bounding_box()
        mouse.move(tgt_box["x"] + tgt_box["width"] / 2, tgt_box["y"] + tgt_box["height"] / 2, steps=15)
        # dnd-kit resolves the droppable on the next animation frame after the last pointer move
        self.page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        mouse.up()
        logger.info("Dragged conversation %s onto folder %s", conversation_id, folder_id)

    @action("Open the model selector")
    def open_model_selector_listbox(self, timeout: int = 10000):
        """Open the model listbox and wait for its options to render."""
        self.model_selector.first.click()
        self.model_selector_options.first.wait_for(state="visible", timeout=timeout)

    @action("Wait for the model listbox to close")
    def wait_for_model_listbox_closed(self, timeout: int = 10000):
        """Wait until no model option is visible."""
        self.model_selector_options.first.wait_for(state="hidden", timeout=timeout)

    def get_model_option_states(self) -> list[tuple[str, str, bool]]:
        """Return ``(testid, display name, selected)`` for every option of the OPEN model listbox."""
        options = self.model_selector_options
        return [
            (
                options.nth(i).get_attribute("data-testid") or "",
                (options.nth(i).inner_text() or "").strip().splitlines()[0].strip(),
                options.nth(i).get_attribute("aria-selected") == "true",
            )
            for i in range(options.count())
        ]

    @action("Select a model option by testid")
    def click_model_option(self, option_testid: str, timeout: int = 10000):
        """Click the option with *option_testid* in the open listbox and wait for the listbox to close."""
        option = self.page.locator(self.MODEL_SELECTOR_OPTION.format(option_testid))
        option.wait_for(state="visible", timeout=timeout)
        option.click()
        option.wait_for(state="hidden", timeout=timeout)

    def get_selected_model_name(self) -> str:
        """Display name in the closed selector (``model-selector-name``)."""
        return (self.model_selector_name.first.text_content() or "").strip()

    # ------------------------------------------------------------------
    # USERS mention dropdown + Share Chat invite flow (ELITEA-2174)
    # ------------------------------------------------------------------

    users_access_collapsed_button = LocatorDescriptor(
        testid="chat-users-access-collapsed-button",
        description="Users card count button (aria-label 'Users in this chat') that opens the users dropdown.",
    )

    users_access_collapsed_badge = LocatorDescriptor(
        testid="chat-users-access-collapsed-badge",
        description="Badge on the users card: participant count including the owner.",
    )

    users_mention_dropdown = LocatorDescriptor(
        testid="chat-users-mention-dropdown",
        description="USERS mention dropdown (UsersMentionDropdown.jsx).",
    )

    users_mention_user = LocatorDescriptor(
        testid="chat-users-mention-user",
        description="One row per participant in the users dropdown; filter by has_text=<name>.",
    )

    share_search_input = LocatorDescriptor(
        testid="share-search",
        description="Search input of the Share Chat (Invite Users) modal.",
    )

    share_dropdown_row = LocatorDescriptor(
        testid="share-dropdown-row",
        description="Search result row of the Share Chat modal; filter by has_text=<name>.",
    )

    share_add_button = LocatorDescriptor(
        testid="share-add",
        description="'Add' button of the Share Chat modal; commits the selected rows to the access list.",
    )

    share_selected_count = LocatorDescriptor(
        testid="share-selected-count",
        description="'N selected' footer of the Share Chat modal search results.",
    )

    share_done_button = LocatorDescriptor(
        testid="share-done",
        description="'Done' button of the Share Chat modal (disabled until users were added).",
    )

    @action("Invite users to the open chat via the Share Chat modal")
    def invite_users_via_share_modal(self, first_names: list[str], timeout: int = 15000):
        """Plus menu -> Invite Users -> search each first name, select the row, Add; then Done."""
        # The plus menu can ignore a click that lands while the project switch is still settling: re-open on miss.
        for attempt in range(3):
            self.plus_menu_button.click()
            try:
                self.invite_users_menuitem.wait_for(state="visible", timeout=5000)
                break
            except PlaywrightTimeoutError:
                if attempt == 2:
                    raise
                self.page.keyboard.press("Escape")
        self.invite_users_menuitem.click()
        self.share_search_input.wait_for(state="visible", timeout=timeout)
        for name in first_names:
            self.share_search_input.click()
            self.share_search_input.press_sequentially(name, delay=40)
            row = self.share_dropdown_row.filter(has_text=name)
            row.first.wait_for(state="visible", timeout=timeout)
            row.first.click()
            self.share_selected_count.wait_for(state="visible", timeout=timeout)
            self.share_add_button.click()
            self.share_selected_count.wait_for(state="hidden", timeout=timeout)
        self.share_done_button.wait_for(state="visible", timeout=timeout)
        self.share_done_button.click()
        self.share_done_button.wait_for(state="hidden", timeout=timeout)

    # ------------------------------------------------------------------
    # Share Chat modal on an EXISTING team conversation (ELITEA-2167) —
    # opened from the Users card's Share icon; footer is Cancel + Save.
    # ------------------------------------------------------------------

    users_access_share_button = LocatorDescriptor(
        testid="chat-users-access-share",
        description="Share icon button on the USERS card of the expanded PARTICIPANTS panel (aria-label 'Share').",
    )

    share_modal = LocatorDescriptor(
        testid="share-modal",
        description="'Share Chat' modal container.",
    )

    share_tab_team = LocatorDescriptor(
        testid="share-tab-team",
        description="'Team' tab of the Share Chat modal (aria-selected when active).",
    )

    share_access_row = LocatorDescriptor(
        testid="share-access-row",
        description="One 'People with access' row of the Share Chat modal (owner first); filter by has_text=<name>.",
    )

    share_save_button = LocatorDescriptor(
        testid="share-save",
        description="'Save' button of the Share Chat modal on an existing conversation.",
    )

    share_cancel_button = LocatorDescriptor(
        testid="share-cancel",
        description="'Cancel' button of the Share Chat modal footer.",
    )

    unsaved_changes_leave_button = LocatorDescriptor(
        role="button",
        name="Leave",
        suggested_testid="share-unsaved-leave-button",
        description="'Leave' button of the 'There are unsaved changes' warning dialog (one dialog open at a time).",
    )

    unsaved_changes_dialog = LocatorDescriptor(
        role="dialog",
        suggested_testid="share-unsaved-dialog",
        description="MUI dialogs; filter has_text='unsaved changes' for the warning shown over Share Chat on Cancel / x.",
    )

    @action("Open the Share Chat modal from the Users card")
    def open_share_modal_from_users_card(self, timeout: int = 15000):
        """Expand the PARTICIPANTS panel, click the Users card's Share icon, wait for the modal."""
        self.expand_participants_panel_via_toggle(timeout=timeout)
        # Share slot is width-collapsed at rest and expands on card hover / focus-within.
        self.users_access_card.hover()
        self.users_access_share_button.wait_for(state="visible", timeout=timeout)
        self.users_access_share_button.click()
        self.share_modal.wait_for(state="visible", timeout=timeout)

    @action("Search, select and Add users in the open Share Chat modal")
    def share_modal_add_user(self, query: str, name: str, timeout: int = 15000):
        """Clear the search, type *query*, pick the row matching *name*, click Add."""
        self.share_search_input.click()
        self.share_search_input.press("Control+A")
        self.share_search_input.press("Backspace")
        self.share_search_input.press_sequentially(query, delay=40)
        row = self.share_dropdown_row.filter(has_text=name)
        row.first.wait_for(state="visible", timeout=timeout)
        row.first.click()
        expect(self.share_selected_count).to_have_text("1 selected", timeout=timeout)
        self.share_add_button.click()
        self.share_selected_count.wait_for(state="hidden", timeout=timeout)

    @action("Dismiss the Share Chat modal discarding changes")
    def share_modal_dismiss_and_leave(self, via, timeout: int = 15000):
        """Click *via* (cancel / close locator), confirm 'Leave' on the unsaved-changes dialog."""
        via.click()
        self.unsaved_changes_leave_button.wait_for(state="visible", timeout=timeout)
        self.unsaved_changes_leave_button.click()
        self.unsaved_changes_leave_button.wait_for(state="hidden", timeout=timeout)
        self.share_modal.wait_for(state="hidden", timeout=timeout)

    @action("Open the users dropdown")
    def open_users_mention_dropdown(self, timeout: int = 10000):
        self.users_access_collapsed_button.wait_for(state="visible", timeout=timeout)
        self.users_access_collapsed_button.click()
        self.users_mention_dropdown.wait_for(state="visible", timeout=timeout)

    @action("Click a user row in the users dropdown")
    def click_users_mention_user(self, name: str, timeout: int = 10000):
        row = self.users_mention_user.filter(has_text=name)
        row.first.wait_for(state="visible", timeout=timeout)
        row.first.click()
        self.users_mention_dropdown.wait_for(state="hidden", timeout=timeout)

    def get_composer_text(self) -> str:
        """Composer is a contenteditable here — read via text_content, not input_value."""
        return self.message_input.text_content() or ""

    # ------------------------------------------------------------------
    # Share Chat multi-select / remove + users dropdown rows (ELITEA-2168)
    # ------------------------------------------------------------------

    share_remove_row_button = ScopedLocator(
        testid="share-remove-row",
        description="x (remove) button of a Share Chat 'People with access' row; visible after row hover. Resolve via .within(row).",
    )

    users_mention_everyone = LocatorDescriptor(
        testid="chat-users-mention-everyone",
        description="'Everyone' row of the users dropdown.",
    )

    users_mention_me = LocatorDescriptor(
        testid="chat-users-mention-me",
        description="Owner's own '(You)' row of the users dropdown (not a clickable user row).",
    )

    users_mention_owner_badge = LocatorDescriptor(
        testid="chat-users-mention-owner",
        description="'Owner' badge inside the own row of the users dropdown.",
    )

    users_mention_name = ScopedLocator(
        testid="chat-users-mention-name",
        description="Name text of a users-dropdown person row; resolve via .within(row).",
    )

    users_mention_row_button = ScopedLocator(
        role="button",
        suggested_testid="chat-users-mention-row-button",
        description="Any button inside a users-dropdown person row (must be absent: only the '@' icon shows); resolve via .within(row).",
    )

    @action("Select several users in the Share Chat search dropdown without clicking Add")
    def share_modal_select_users(self, users: list[tuple[str, str]], timeout: int = 15000):
        """For each (query, name): clear search, type query, click the matching row; count grows by one each."""
        for i, (query, name) in enumerate(users, start=1):
            self.share_search_input.click()
            self.share_search_input.press("Control+A")
            self.share_search_input.press("Backspace")
            self.share_search_input.press_sequentially(query, delay=40)
            row = self.share_dropdown_row.filter(has_text=name)
            row.first.wait_for(state="visible", timeout=timeout)
            row.first.click()
            expect(self.share_selected_count).to_have_text(f"{i} selected", timeout=timeout)

    @action("Toggle a selected user off in the Share Chat search dropdown")
    def share_modal_toggle_user(self, query: str, name: str, timeout: int = 15000):
        self.share_search_input.click()
        self.share_search_input.press("Control+A")
        self.share_search_input.press("Backspace")
        self.share_search_input.press_sequentially(query, delay=40)
        row = self.share_dropdown_row.filter(has_text=name)
        row.first.wait_for(state="visible", timeout=timeout)
        row.first.click()

    @action("Remove a user row in the Share Chat modal")
    def share_modal_remove_user(self, name: str, timeout: int = 15000):
        row = self.share_access_row.filter(has_text=name)
        row.first.wait_for(state="visible", timeout=timeout)
        row.first.hover()
        btn = self.share_remove_row_button.within(row.first)
        btn.wait_for(state="visible", timeout=timeout)
        btn.click()

    @action("Send a message with Enter and wait for the composer to clear")
    def type_and_send_in_composer(self, text: str):
        """Append *text* at the caret of the contenteditable composer (keeps mention chips) and press Enter."""
        self.message_input.press_sequentially(text, delay=40)
        self.message_input.press("Enter")

    # ------------------------------------------------------------------
    # Skill files in chat — artifact cards + tool-output panel text (ELITEA-4923)
    # ------------------------------------------------------------------

    MESSAGE_ARTIFACT_CARD = ScopedLocator(
        testid="chat-artifact-file-card",
        description="Output-file card rendered inside one message (data-name = file name).",
    )

    TOOL_OUTPUT_TEXT = ScopedLocator(
        xpath=".//*[contains(normalize-space(text()), '{}')]",
        suggested_testid="chat-tool-output-panel-text-{}",
        description=(
            "Element whose own text contains {} in the right-hand tool-output panel opened by a tool chip. "
            "The panel container carries no testid on DEV, so it is resolved by its text from the page."
        ),
    )

    def get_last_message_artifact_cards(self):
        """Output-file cards (``chat-artifact-file-card``) inside the last message."""
        return self.MESSAGE_ARTIFACT_CARD.within(self.messages_container.last)

    def get_tool_chips_with_text(self, text: str):
        """Tool chips whose text contains *text* (all messages)."""
        return self.answer_tool_chip.filter(has_text=text)

    def get_tool_output_text(self, text: str):
        """Locator for panel text containing *text* (tool-output panel opened by a chip click)."""
        return self.TOOL_OUTPUT_TEXT.within(self.page, text)

    @action("Send a message and wait for the full AI answer")
    def send_and_wait_for_answer(self, text: str, timeout: int = 120000):
        """Send *text*, wait for the new assistant message to start, then for generation to finish."""
        self.wait_for_input_ready()
        before = self.messages_container.count()
        self.send_message(text, use_enter=True)
        deadline = time.monotonic() + timeout / 1000.0
        while self.messages_container.count() <= before:
            if time.monotonic() > deadline:
                raise TimeoutError(
                    f"Message never appeared after sending (count stayed {before}): {text[:60]}"
                )
            self.page.wait_for_timeout(500)
        self.wait_for_generation_complete(timeout=timeout)
