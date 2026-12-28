"""Pipeline detail page object for pipeline detail/edit operations.

Extends PipelineFormPage with additional functionality:
- Tabs (Configuration, History)
- Actions menu (delete, export, fork)
- YAML/Flow view toggle
- ReactFlow canvas node management
- Embedded chat

URL: /pipelines/all/{id}
"""

import json
import logging
import re
import time
from contextlib import contextmanager

from components.mui import Dialog, Popper
from playwright.sync_api import Locator, Page, expect
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from utils.actions import action

from .locator_descriptor import LocatorDescriptor, ScopedLocator
from .pipeline_form_page import PipelineFormPage

logger = logging.getLogger("elitea.pages.pipeline_detail")


class PipelineDetailPage(PipelineFormPage):
    """Pipeline detail/edit page.

    Inherits form operations from PipelineFormPage.
    Adds: tabs, actions menu, YAML/Flow toggle, ReactFlow canvas, embedded chat.

    URL: /pipelines/all/{id}
    """

    # LocatorDescriptors - testid + fallback pattern
    configuration_tab = LocatorDescriptor(
        testid="pipeline-config-tab",
        fallback=lambda page: page.get_by_role("button", name="General"),
        description="Configuration panel General section header (always visible, replaces old tab)"
    )

    # Collapse/expand toggle for the left configuration panel (ELITEA-2072).
    # `GeneralFormPanel.jsx` — same button serves both directions (icon swaps
    # DoubleLeft/DoubleRight, testid is stable); confirmed live: collapsing
    # unmounts `PipelineConfigurationForm` entirely (`{!collapsed && (...)}`),
    # so the section testids below (toolkits_section etc.) disappear from the
    # DOM rather than merely becoming hidden.
    config_panel_collapse_button = LocatorDescriptor(
        testid="pipeline-config-collapse-button",
        description="Collapse/expand toggle at the top of the left configuration panel"
    )

    history_tab = LocatorDescriptor(
        testid="pipeline-history-tab",
        fallback=lambda page: page.locator('[aria-label="view run history"]'),
        description="View run history icon button (replaces old History tab)"
    )

    # `run-history-list-item` / `data-selected` — testid + state attribute
    # (ELITEA-2011 AFS § Concrete Handles). Same `RunHistoryContainer` /
    # `RunHistoryListItem.jsx` the Agent surface already documents
    # (`AgentDetailPage`, ELITEA-1877/1876) — this page-object mirrors
    # those constants/methods for the Pipeline surface. Same literal
    # testid on every row, positionally distinguished (default sort =
    # Date descending, so index 0 = most recent).
    RUN_HISTORY_LIST_ITEM_SELECTOR = '[data-testid="run-history-list-item"]'
    RUN_HISTORY_LIST_ITEM_SELECTED_SELECTOR = (
        '[data-testid="run-history-list-item"][data-selected="true"]'
    )

    # Breadcrumb trail rendered by the dedicated Run History ROUTE
    # (`/pipelines/:tab/:id/history`, `routes.js:29` — introduced by
    # EliteaAI/EliteaUI@90e20a03, *feat: [EL-6537] Integrate Agent and
    # Pipeline Run History into Breadcrumb Navigation*). On that route the
    # trail is `Pipelines / <pipeline name> / Run History`: every crumb but
    # the last renders `breadcrumb-item` (`BreadcrumbItem.jsx:30`) and the
    # last renders `breadcrumb-current` (`BreadcrumbItem.jsx:17`). Clicking
    # the LAST `breadcrumb-item` (the pipeline-name crumb) is the only
    # affordance that leaves the Run History view — the old panel `X`
    # button no longer mounts anywhere (see `close_run_history`).
    BREADCRUMB_ITEM_SELECTOR = '[data-testid="breadcrumb-item"]'
    BREADCRUMB_CURRENT_SELECTOR = '[data-testid="breadcrumb-current"]'

    copy_id_button = LocatorDescriptor(
        testid="copy-id",
        fallback=lambda page: page.get_by_role("button", name="Copy ID"),
        description="Copy pipeline ID button"
    )

    # Information accordion root (agent-information-section, shared with the
    # Agent detail page). Confirmed live (ELITEA-2020): expanded by default
    # on a freshly created pipeline's detail page — no click needed to reveal
    # "Pipeline ID:"/"Version ID:"/"Pipeline:" rows.
    information_section = LocatorDescriptor(
        testid="agent-information-section",
        description="Information accordion (Pipeline ID / Version ID / Pipeline link rows)",
    )

    # Information section's "Trigger:" row (ELITEA-2041). Confirmed live:
    # rendered by ApplicationInformation.jsx only once `isPipeline &&
    # triggerData?.type` (an RTK-Query GET that does not always settle
    # synchronously with page load — same class of timing gap as
    # trigger_select's own combobox text, see its class docstring above).
    # Added via add-data-testid, EliteaAI/EliteaUI@28dbc5e4. Text content is
    # the concatenated label+value with NO literal space ("Trigger:Chat
    # Message") — confirmed live; the row's flex `gap` CSS is visual only,
    # not a text node.
    information_trigger_row = LocatorDescriptor(
        testid="information-trigger-row",
        description="Information section's Trigger row (label+value, e.g. 'Trigger:Chat Message')",
    )

    # VERSION selector in the entity tab bar (ApplicationVersionSelect.jsx,
    # shared with Agents). The testid reaches the DOM via a `testId` PROP —
    # ApplicationVersionSelect.jsx:228 passes `testId="agent-version-
    # selector-trigger"` down to VersionSelect.jsx -> SingleSelect.jsx,
    # which applies `data-testid={dataTestId}` on the SingleSelect root AND
    # (via `SelectDisplayProps`) a second, template-suffixed
    # `data-testid="agent-version-selector-trigger-combobox"` on the nested
    # MUI-internal `role="combobox"` display div — two distinct DOM nodes,
    # one inside the other. That `-combobox` variant IS real (re-confirmed
    # live 2026-08-07, review fix round 2; `SingleSelect.jsx:661`'s
    # `SelectDisplayProps={dataTestId ? { 'data-testid': ${dataTestId}-combobox } : undefined}`)
    # — but it's constructed at RENDER TIME from a template literal, so the
    # concatenated string never appears literally in source and a plain
    # `git grep` for it returns zero hits by construction, not because it
    # doesn't exist.
    # PROVENANCE, re-verified 2026-09-09 (ELITEA-2002 repair, `#2077`) after
    # `git fetch origin` in `../EliteaUI`: the `-combobox` testid IS on
    # EliteaUI `main` —
    # `origin/main:src/[fsd]/shared/ui/select/SingleSelect.jsx:662`. This
    # supersedes the note previously here recording it as
    # `automation/testids`-only "as of 2026-08-07"; it reached `main` within
    # PR #2058's window. Nothing to add.
    # This field deliberately still uses the NO-suffix testid
    # (`agent-version-selector-trigger`) for a reason unrelated to
    # existence: it's confirmed on BOTH `main` and `automation/testids`,
    # and DOM `textContent` on the outer wrapper already includes the inner
    # `-combobox` div's text — reading it here returns "base" without
    # needing the inner node at all. Matches
    # AgentDetailPage.version_selector_trigger, which reads this exact
    # shared component the same way. (History: round-1 review wrongly
    # called the `-combobox` variant "fabricated" / "zero hits on both
    # main and automation/testids" — corrected 2026-08-07, review fix
    # round 2; see .agents/memory/test-automation-engineer/
    # afs_testid_can_name_a_real_but_wrong_component.md.)
    version_selector = LocatorDescriptor(
        testid="agent-version-selector-trigger",
        description="VERSION selector — text content is the current version name (e.g. 'base')",
    )

    # Version ID (ApplicationInformation.jsx — shared with Agents, rendered
    # via PipelineConfigurationForm.jsx whenever `versionId !== undefined`,
    # confirmed live 2026-08-07, ELITEA-2002 exploration: `copy-version-id`
    # resolves and reads the version's numeric id, e.g. "8311"). Second,
    # independent signal alongside the URL's version-id path segment for
    # confirming a version switch/create actually landed.
    copy_version_id_button = LocatorDescriptor(
        testid="copy-version-id",
        description="Version ID text (Information accordion)",
    )

    # Information accordion's "Pipeline: Show" link (ELITEA-2056). Rendered
    # only when `showPipeline` is passed (ApplicationInformation.jsx),
    # i.e. pipeline-only — same conditional shape as `information_trigger_row`
    # above. Had NO testid before this session; added via add-data-testid,
    # EliteaAI/EliteaUI@22184211. Clicking it opens a modal (NOT a
    # navigation — confirmed live, see `_surface.md`) rendering the
    # pipeline's YAML as a Mermaid diagram.
    information_show_link = LocatorDescriptor(
        testid="pipeline-information-show-link",
        description='Information section\'s "Pipeline: Show" link — opens a '
        "Mermaid-diagram preview modal of the pipeline's YAML",
    )

    # The Show-link modal's Mermaid diagram content. Reuses the PRE-EXISTING
    # `chat-mermaid-diagram-svg-container` testid — hardcoded inside the
    # shared `MermaidDiagramOutput/DiagramOutput.jsx` component that both
    # Chat (`ChatPage.diagram_svg_container`) and this modal
    # (`StyledShowContextModal` -> `MermaidDiagramOutput`) render through.
    # No new testid needed; duplicating the literal across page objects for
    # a shared-component testid is an established precedent here (same as
    # `copy-id`/`copy-version-id`/`agent-information-section`, already
    # duplicated between AgentDetailPage and PipelineDetailPage).
    show_context_diagram_container = LocatorDescriptor(
        testid="chat-mermaid-diagram-svg-container",
        description="Mermaid diagram container inside the Show-link preview modal "
        "(StyledShowContextModal) — shared testid, also used by ChatPage's own "
        "mermaid canvas",
    )

    # Sanctioned #579 exception (third-party widget subtree — the SVG itself
    # is Mermaid.js-rendered, not app JSX) — scoped raw selector (standard
    # Mermaid CSS class) as a child of show_context_diagram_container. Mirrors
    # ChatPage.MERMAID_NODE (chat_page.py) — same shared Mermaid rendering
    # path, same sanctioned pattern, applied here per ELITEA-2056 review.
    MERMAID_NODE = ".node"

    # Mermaid's OWN error diagram (the "bomb" — `<path class="error-icon">` ×6
    # + `<text class="error-text">Syntax error in text</text>`, drawn by
    # mermaid's errorRenderer into the SAME container when a render fails).
    # Same sanctioned #579 exception as MERMAID_NODE: a third-party (Mermaid.js)
    # render node inside the testid parent, not app JSX — no testid can be
    # placed on it. Scoped under show_context_diagram_container only; do NOT
    # extend this to any element that could carry a testid. Referenced by the
    # ELITEA-2056 spec's absence assertion (`to_have_count(0)`) — product
    # defect #2367 (DiagramOutput.jsx `startOnLoad`/`contentLoaded()` race)
    # replaces the rendered diagram with this bomb on ~1 in 4 cold opens.
    MERMAID_ERROR_ICON = ".error-icon"

    # --- Version management (Save As Version / VERSION selector, ELITEA-2002).
    # `save_as_version_button` itself is inherited from PipelineFormPage.
    # Same shared components AgentDetailPage's version-management fields
    # already wire (SaveNewVersionButton.jsx, ApplicationVersionSelect.jsx,
    # BaseModal.jsx) — confirmed live end-to-end on a pipeline detail page,
    # zero add-data-testid work needed.
    create_version_name_input = LocatorDescriptor(
        testid="agent-version-dialog-name-input",
        description='"Create version" dialog — Name field',
    )
    create_version_save_button = LocatorDescriptor(
        testid="agent-version-dialog-save-button",
        description='"Create version" dialog — confirm ("Save") button; '
        "disabled until Name is non-empty",
    )
    create_version_cancel_button = LocatorDescriptor(
        testid="agent-version-dialog-cancel-button",
        description='"Create version" dialog — Cancel button (not exercised by '
        "any current pipeline case — field added for parity with "
        "AgentDetailPage, no call site wires it)",
    )
    create_version_close_button = LocatorDescriptor(
        testid="agent-version-dialog-close-button",
        description='"Create version" dialog — X close button (not exercised by '
        "any current pipeline case — field added for parity with "
        "AgentDetailPage, no call site wires it)",
    )

    # Dynamic (runtime-parameterized) testid for a VERSION-selector option,
    # keyed by version name — same `version-option-{}` template shared by
    # every version selector consumer; see also AgentDetailPage.VERSION_OPTION.
    VERSION_OPTION = '[data-testid="version-option-{}"]'

    # ANY version option, regardless of name — the handle
    # :meth:`close_versions_menu` aims Escape at, and the one whose absence
    # proves the Menu subtree (and with it MUI's invisible backdrop) has
    # actually unmounted. Two exclusions, both load-bearing on the PIPELINE
    # dropdown specifically (verified live 2026-09-09, `/pipelines/all/9421`):
    # `version-option-pin-icon` sits on a nested <svg> INSIDE an option, not
    # on the option MenuItem, and `version-option-set-default-*` are the
    # per-option action items — counting either would keep the "zero options
    # remaining" term permanently unsatisfiable. Ported verbatim from
    # AgentDetailPage.VERSION_OPTION_ANY (PR #2058, issue #2052) — same
    # `ApplicationVersionSelect.jsx:230` component, same testids.
    VERSION_OPTION_ANY = (
        '[data-testid^="version-option-"]'
        ':not([data-testid="version-option-pin-icon"])'
        ':not([data-testid^="version-option-set-default-"])'
    )

    # Open/closed STATE of the VERSION dropdown, read off the trigger's own
    # `aria-expanded`. MUI's `Select` puts the combobox role — and with it
    # `aria-expanded` — on its inner display node, which `SingleSelect.jsx`
    # tags as `{testId}-combobox`
    # (`SelectDisplayProps={dataTestId ? { 'data-testid': `${dataTestId}-combobox` } : undefined}`,
    # `origin/main:src/[fsd]/shared/ui/select/SingleSelect.jsx:662` — a
    # pre-existing testid, present on EliteaUI `main`, not added here; see
    # the PROVENANCE note on `version_selector` above). The attribute is
    # always present and flips "true" <-> "false", so it is a true two-state
    # oracle rather than a presence check: a testid-keyed selector with a
    # state-attribute filter, the shape `.agents/testing.md` § Locator policy
    # prescribes for state. Mirrors
    # AgentDetailPage.VERSION_SELECTOR_COMBOBOX{,_EXPANDED,_COLLAPSED}.
    VERSION_SELECTOR_COMBOBOX = '[data-testid="agent-version-selector-trigger-combobox"]'
    VERSION_SELECTOR_COMBOBOX_EXPANDED = (
        '[data-testid="agent-version-selector-trigger-combobox"][aria-expanded="true"]'
    )
    VERSION_SELECTOR_COMBOBOX_COLLAPSED = (
        '[data-testid="agent-version-selector-trigger-combobox"][aria-expanded="false"]'
    )

    # Three-way convergence predicate for "the page now shows version <name>,
    # fully loaded" — the SINGLE shared source used by both
    # :meth:`confirm_new_version` (Save As Version) and
    # :meth:`select_version_by_name` (VERSION dropdown switch). Mirrors
    # AgentDetailPage.VERSION_CONVERGED_JS.
    #
    # Why three signals and not just trigger-text + URL: neither of those two
    # is backed by `version_details`, so neither proves the version DATA
    # arrived. `ApplicationVersionSelect.jsx`'s
    # `if (isFromCreation) return version;` takes the trigger's selected id
    # straight from the route's version path param, synchronously — so on
    # creation the trigger stops tracking `version_details` entirely.
    # Rendering the trigger's visible NAME then needs only Formik's
    # `versions` array (the id is mapped to an option label via
    # `buildVersionOption`), which is a DIFFERENT Formik field from
    # `version_details` and lands at a different time. Only the Information
    # panel's `copy-version-id` is rendered from `version_details`
    # (`ApplicationInformation.jsx` renders `version_details?.id`), written
    # only after the async version-detail GET lands. So the trigger can
    # already show the NEW name while the panel still renders the PREVIOUS
    # version's id — the measured ~660 ms window in issue #1893. Requiring
    # the Formik-backed id to equal the URL's version-id segment is what
    # proves the version data actually arrived.
    #
    # LOCATOR NOTE: the `[data-testid="…"]` literals are inlined here because
    # `wait_for_function` evaluates in the page, not through a Playwright
    # locator. This is the established in-file shape and is testid-only
    # (`.agents/testing.md` § Locator policy).
    VERSION_CONVERGED_JS = """name => {
        const trigger = document.querySelector('[data-testid="agent-version-selector-trigger"]');
        const versionIdEl = document.querySelector('[data-testid="copy-version-id"]');
        if (!trigger || trigger.innerText.trim() !== name) return false;
        if (!versionIdEl) return false;
        const currentId = versionIdEl.innerText.trim();
        if (!currentId) return false;
        const seg = window.location.pathname.split('/').filter(Boolean).pop();
        return seg === currentId;
    }"""

    # --- Version deletion (ELITEA-2003) — three-dot menu's VERSION-group
    # "Delete" item + its SIMPLE confirm modal. Distinct from
    # `delete_pipeline_via_menu`'s PIPELINE-group "Delete pipeline" item
    # (role-based text match, type-to-confirm dialog): this targets a
    # DIFFERENT menu item and a DIFFERENT (non-typing) confirm modal.
    #
    # `actions_menu_button` uses the testid directly (confirmed live —
    # `${id}-menu-button` template in DotMenu.jsx with `id="agent-actions"`
    # passed from ApplicationControls.jsx) rather than the legacy
    # bounding-box `open_actions_menu()` hack — new code resolves the most
    # stable, semantic handle available (locator policy Hard Rule 6); the
    # existing hack is left unmodified (additive-only) for its own callers.
    actions_menu_button = LocatorDescriptor(
        testid="agent-actions-menu-button",
        description="Three-dot actions menu trigger (header bar).",
    )

    # PIPELINE-group "Export" menu item (ELITEA-2012 AFS Concrete Handles) —
    # a real, on-main testid, confirmed live-resolving for a pipeline detail
    # page. New field distinct from the pre-existing raw-handle
    # `export_pipeline_via_menu()` method (`get_by_role("menuitem",
    # name="Export")`, no download capture) — that method's own caller
    # (`test_pipeline_advanced.py`) is left unmodified per the additive-only
    # contract; this field backs the NEW `export_pipeline_via_menu_and_download()`.
    export_menuitem = LocatorDescriptor(
        testid="agent-actions-export-menuitem",
        description='Three-dot menu — "Export" item (shared Agent/Pipeline testid).',
    )

    # VERSION-group "Delete" menu item — disabled when the currently open
    # version is "base" (ApplicationControls.jsx's `disableDelete`); not
    # exercised by this case (always deletes the non-base ver_to_delete).
    delete_version_menuitem = LocatorDescriptor(
        testid="delete-version-menuitem",
        description='Three-dot menu — VERSION-group "Delete" item.',
    )

    # --- Actions menu (ELITEA-2049 AFS Concrete Handles) — the menu
    # container plus the remaining VERSION/PIPELINE-group items not yet
    # covered by fields above. All pre-existing, on-main testids — zero
    # EliteaUI change needed for these five (mirrors AgentDetailPage's
    # equivalent fields, same shared-component testid family).
    actions_menu = LocatorDescriptor(
        testid="agent-actions-menu",
        description='Three-dot actions menu container ([role="menu"]).',
    )
    # VERSION-group "Share" — copies a VERSION-specific link (URL carries a
    # trailing version-id path segment). NOT the case's "Copy link" target —
    # see `share_agent_menuitem` below. Negative-control pair, same shape
    # already documented by AgentDetailPage (ELITEA-1898).
    share_version_menuitem = LocatorDescriptor(
        testid="share-version-menuitem",
        description='Three-dot menu — VERSION-group "Share" item (version-specific link).',
    )
    # VERSION-group "Fork". Gotcha: DIFFERENT testid from Agent's
    # `agent-actions-fork-menuitem` — `ForkEntityButton.jsx`'s
    # `FORK_MENU_ITEM_KEY_BY_ENTITY` map resolves the key per `entity_name`
    # (`pipelines` -> `pipeline-actions-fork`). Do not reuse the Agent value.
    fork_menuitem = LocatorDescriptor(
        testid="pipeline-actions-fork-menuitem",
        description='Three-dot menu — VERSION-group "Fork" item.',
    )
    # PIPELINE-group "Share" — THIS is the case's "Copy link" step (case-text
    # drift, CLARIFICATION EliteaAI/elitea-testing-public#1337). Gotcha (same
    # as Agent's ELITEA-1898): the testid key is the literal `share-agent`,
    # not renamed per entity — `ApplicationControls.jsx` reuses it for both
    # Agent and Pipeline entities.
    share_agent_menuitem = LocatorDescriptor(
        testid="share-agent-menuitem",
        description='Three-dot menu — PIPELINE-group "Share" item (generic pipeline link; '
        "functionally the case's \"Copy link\").",
    )
    delete_agent_menuitem = LocatorDescriptor(
        testid="delete-agent-menuitem",
        description='Three-dot menu — PIPELINE-group "Delete pipeline" item.',
    )
    # PIPELINE-group "Pin to top" — added via `add-data-testid`
    # (EliteaAI/EliteaUI@f83557e4, ELITEA-2049): threaded an optional `key`
    # param through the shared `usePinMenu()` hook (default `undefined`,
    # preserving the other 3 untouched callers — Skill/Toolkits/Credentials
    # controls) so `ApplicationControls.jsx` can supply
    # `key: 'pipeline-actions-pin-to-top'` for this call site only.
    pin_to_top_menuitem = LocatorDescriptor(
        testid="pipeline-actions-pin-to-top-menuitem",
        description='Three-dot menu — PIPELINE-group "Pin to top" item.',
    )

    # Shared Modal.DeleteEntityModal component (same testid family already
    # wired by artifacts_page.py/secrets_page.py/chat_page.py/etc. for
    # THEIR OWN delete flows) — new fields here for the pipeline-version
    # delete flow, per the project's one-class-per-file convention.
    delete_confirm_dialog = LocatorDescriptor(
        testid="delete-confirm-dialog",
        description="Delete-version confirmation dialog.",
    )
    delete_confirm_message = LocatorDescriptor(
        testid="delete-confirm-message",
        description="Delete-version confirmation dialog — message text.",
    )
    delete_confirm_button = LocatorDescriptor(
        testid="delete-confirm-button",
        description="Delete-version confirmation dialog — confirm (Delete) button.",
    )

    # --- Fork wizard (ELITEA-2051) — shares the ImportWizardModal dialog
    # family with AgentDetailPage's own Fork fields (ELITEA-1893) and
    # PipelinesListPage's Import fields (ELITEA-2012): same shared component
    # tree, same testids, all confirmed live for the Pipeline entity by the
    # ELITEA-2051 AFS. Re-declared here (not inherited) because Fork is
    # triggered from THIS page's actions menu. The dialog container swaps
    # its own testid in place from "agent-import-preview-dialog" (pre-fork)
    # to "agent-import-complete-dialog" (post-fork) — do not assert a single
    # fixed testid persisting across the fork action. ---
    fork_wizard_dialog = LocatorDescriptor(
        testid="agent-import-preview-dialog",
        description="Fork wizard 'Fork parameters' dialog (pre-fork state)",
    )
    fork_complete_dialog = LocatorDescriptor(
        testid="agent-import-complete-dialog",
        description="Fork wizard 'Fork Complete' dialog (post-fork state — "
                     "same container as fork_wizard_dialog, testid swaps)",
    )
    fork_main_entity_name = LocatorDescriptor(
        testid="agent-import-preview-name",
        description="Fork wizard — Main entity card's name",
    )
    # Every rendered entity-preview card (Main entity + each nested
    # dependency, if any) carries this SAME toggle testid — count() is a
    # direct, testid-based proxy for "how many entity cards are showing",
    # used to confirm no "Nested entities" section renders for a
    # dependency-free source pipeline (AFS Axis 2).
    fork_entity_card_toggle = LocatorDescriptor(
        testid="agent-import-preview-card-toggle",
        description="Fork wizard — 'Show details' toggle, one per rendered "
                     "entity-preview card",
    )
    # Same shared ProjectSelect DOM node AgentDetailPage.fork_project_select_trigger
    # resolves (see that field's comment for the full state-conditional-testid
    # history) — confirmed live resolving on the Pipeline Fork wizard too
    # (ELITEA-2051 AFS Concrete Handles).
    fork_project_select_trigger = LocatorDescriptor(
        testid="agent-import-wizard-project-select",
        description="Fork wizard — target Project selector trigger (shared "
                     "with the Import wizard's own use of the same "
                     "ProjectSelect DOM node)",
    )
    fork_confirm_button = LocatorDescriptor(
        testid="agent-fork-confirm-button",
        description="Fork wizard — 'Fork' confirm button (shared "
                     "IWModalForkButton.jsx component/testid — literal "
                     "'agent-' prefix is naming tech debt, not entity-scoped)",
    )
    # The PIPELINES variant of the shared `agent-import-complete-list-{entityKey}`
    # family — matches PipelinesListPage.import_complete_pipelines_list's
    # existing testid exactly (same shared component reused by both Import
    # and Fork).
    fork_complete_pipelines_list = LocatorDescriptor(
        testid="agent-import-complete-list-pipelines",
        description="Fork Complete dialog — forked Pipelines name list",
    )
    fork_complete_got_it_button = LocatorDescriptor(
        testid="agent-import-complete-got-it-button",
        description="Fork Complete dialog — 'Got it' confirm/navigate button",
    )

    flow_view_button = LocatorDescriptor(
        testid="pipeline-flow-view",
        fallback=lambda page: page.locator('button[value="flow"]'),
        description="Switch to Flow view button"
    )

    yaml_view_button = LocatorDescriptor(
        testid="pipeline-yaml-view",
        fallback=lambda page: page.locator('button[value="yaml"]'),
        description="Switch to YAML view button"
    )

    canvas_wrapper = LocatorDescriptor(
        testid="rf__wrapper",
        fallback=lambda page: page.locator('[data-testid="rf__wrapper"]'),
        description="ReactFlow canvas wrapper"
    )

    canvas_controls = LocatorDescriptor(
        testid="pipeline-canvas-controls",
        description="Pipeline canvas control panel (bottom-left overlay)",
    )

    canvas_zoom_in_button = LocatorDescriptor(
        testid="pipeline-canvas-zoom-in",
        description="Canvas control panel — Zoom in",
    )

    canvas_zoom_out_button = LocatorDescriptor(
        testid="pipeline-canvas-zoom-out",
        description="Canvas control panel — Zoom out",
    )

    canvas_fit_view_button = LocatorDescriptor(
        testid="pipeline-canvas-fit-view",
        description="Canvas control panel — Fit view",
    )

    canvas_lock_button = LocatorDescriptor(
        testid="pipeline-canvas-lock",
        description="Canvas control panel — Lock/Unlock canvas (node dragging); aria-pressed when locked",
    )

    canvas_arrange_button = LocatorDescriptor(
        testid="pipeline-canvas-arrange",
        description="Canvas control panel — Arrange (opens the orientation menu; aria-label 'Auto-arrange')",
    )

    canvas_arrange_top_to_bottom_item = LocatorDescriptor(
        testid="pipeline-canvas-arrange-tb",
        description="Arrange menu — 'Arrange top to bottom'; data-current='true' on the active orientation",
    )

    canvas_arrange_left_to_right_item = LocatorDescriptor(
        testid="pipeline-canvas-arrange-lr",
        description="Arrange menu — 'Arrange left to right'; data-current='true' on the active orientation",
    )

    canvas_minimap_toggle_button = LocatorDescriptor(
        testid="pipeline-canvas-minimap-toggle",
        description="Canvas control panel — Show/Hide minimap; aria-pressed when the minimap is shown",
    )

    canvas_minimap = LocatorDescriptor(
        testid="rf__minimap",
        description="ReactFlow minimap panel (bottom-right overlay); rendered only while shown",
    )

    yaml_editor = LocatorDescriptor(
        testid="pipeline-yaml-editor",
        fallback=lambda page: page.locator("div.cm-editor div.cm-content"),
        description="YAML CodeMirror editor content"
    )

    yaml_lines = LocatorDescriptor(
        testid="pipeline-yaml-lines",
        fallback=lambda page: page.locator("div.cm-editor div.cm-content .cm-line"),
        description="YAML CodeMirror editor lines (for preserving line breaks). "
        "DEAD FIELD as of ELITEA-2079: the 'pipeline-yaml-lines' testid was never "
        "added to EliteaUI (confirmed absent on both main and automation/testids, "
        "2026-08-03) — count() always resolves to 0 and the fallback= is never "
        "invoked (LocatorDescriptor never calls fallback when a testid is set), so "
        "get_yaml_content() below no longer reads through this field. Kept "
        "un-deleted (shared-caller conservatism) rather than removed outright."
    )

    # Sanctioned #579 exception (third-party editor library internal render
    # nodes): CodeMirror's per-line <div class="cm-line"> nodes are
    # library-internal, not app JSX — no testid can be placed on them. Scoped
    # raw selector under the testid-anchored yaml_editor parent, same shape
    # already used by edit_yaml_line()'s get_by_text() call below. This is
    # what get_yaml_content() actually reads lines through (ELITEA-2079 fix —
    # yaml_lines above never resolved any elements).
    YAML_LINE_SELECTOR = ".cm-line"

    # Sanctioned #579 exception (third-party editor library internal render
    # nodes), sibling to YAML_LINE_SELECTOR above: CodeMirror's line-number
    # gutter (".cm-gutters .cm-lineNumbers .cm-gutterElement") has no
    # data-testid anywhere in the DOM (confirmed live via
    # document.querySelector('.cm-gutters') -> data-testid: null,
    # ELITEA-2026 exploration) — library-internal render, not app JSX.
    # Scoped raw selector under the testid-anchored yaml_editor parent
    # (confirmed live: editorTestidEl.contains(gutter) === true).
    #
    # ":visible" is REQUIRED (confirmed live, ELITEA-2026): CodeMirror
    # renders a hidden, zero-height "spacer" gutterElement FIRST in DOM
    # order (style="height: 0px; visibility: hidden; pointer-events: none;")
    # whose text is a measurement placeholder (e.g. "99" — sized to reserve
    # gutter width for the largest expected line-number digit count), NOT
    # line 1's actual number. Without the visibility filter, .nth(0) reads
    # that spacer instead of the first real line-number element.
    YAML_GUTTER_LINE_SELECTOR = ".cm-gutters .cm-lineNumbers .cm-gutterElement:visible"

    # "Copy yaml code to clipboard" icon button, above the editor next to the
    # Flow/Yaml toggle group (EditorPanel.jsx). New testid added for
    # ELITEA-2026 — the button previously carried only an
    # aria-label/tooltip title, no data-testid.
    copy_yaml_button = LocatorDescriptor(
        testid="pipeline-yaml-copy-button",
        description="Copy yaml code to clipboard icon button (visible only in YAML view)",
    )

    # App-wide toast (Toast.jsx, src/components/Toast.jsx) — shared component,
    # testids pre-exist and need no EliteaUI change (confirmed live, ELITEA-2068).
    # Each page object declares its own field for this shared component per
    # existing repo precedent (ChatPage.toast_alert / ArtifactsPage.
    # success_toast_message / SkillDetailPage.version_toast_message, etc.).
    toast_alert = LocatorDescriptor(
        testid="toast-alert",
        description="App-wide toast Alert root; carries data-severity (info/warning/error/success).",
    )

    toast_message = LocatorDescriptor(
        testid="toast-message",
        description="App-wide toast message text body.",
    )

    # Severity-scoped toast alert selector — testid identity + data-severity
    # state filter, the compliant shape for a state-dependent assertion
    # (mirrors ChatPage.TOAST_ALERT_SEVERITY).
    TOAST_ALERT_SEVERITY = '[data-testid="toast-alert"][data-severity="{}"]'

    chat_input = LocatorDescriptor(
        testid="chat-message-input",
        fallback=lambda page: page.locator('textarea#standard-multiline-static'),
        description="Embedded chat input field"
    )

    chat_send_button = LocatorDescriptor(
        testid="chat-send-button",
        fallback=lambda page: page.get_by_role("button", name="send your question"),
        description="Embedded chat send button"
    )

    # ELITEA-2016: pre-existing `data-testid="chat-clear-button"` on
    # ClearChatButton.jsx (EliteaAI/EliteaUI@2d98830a, already on `main` —
    # confirmed via `git grep` before this AFS's exploration), rendered by
    # ChatPanel.jsx (the pipeline embedded chat) via the shared
    # `ChatButton.ClearChatButton` component. No add-data-testid work
    # needed — the AFS's Concrete Handles table flagged this as "no
    # existing page-object method", not "no existing testid".
    chat_clear_button = LocatorDescriptor(
        testid="chat-clear-button",
        description="Embedded chat 'Clear the chat' button — starts a fresh conversation in place"
    )

    # Pipelines 2.0 "Test Pipeline" side panel (EliteaUI EL-7155, ELITEA-2059
    # adjust #2574): the pipeline's embedded chat lives in this panel, which
    # stays mounted but display:none until the toolbar button opens it.
    test_pipeline_button = LocatorDescriptor(
        testid="pipeline-test-button",
        description="Toolbar 'Test Pipeline' button (TestPipelineButton.jsx) — opens the embedded-chat TestPanel"
    )

    test_pipeline_panel = LocatorDescriptor(
        testid="pipeline-test-panel",
        description="Test Pipeline side panel (TestPanel) hosting the embedded chat; hidden until opened"
    )

    # Test panel controls (ELITEA-4720)
    test_panel_controls = LocatorDescriptor(
        testid="pipeline-test-panel-controls",
        description="Control strip inside the Test Pipeline panel (history, clear, close)"
    )
    test_panel_close_button = LocatorDescriptor(
        testid="pipeline-test-panel-close",
        description="Close (X) button of the Test Pipeline panel"
    )
    test_panel_resize_handle = LocatorDescriptor(
        testid="pipeline-test-panel-resize-handle",
        description="Drag handle between the canvas and the Test Pipeline panel"
    )
    context_budget_pill = LocatorDescriptor(
        testid="context-budget-pill",
        description="Context percentage pill in the Test panel controls (present once a conversation exists)"
    )
    context_budget_popover = LocatorDescriptor(
        testid="context-budget-popover",
        description="Popover opened by the context pill"
    )
    context_budget_tokens = LocatorDescriptor(
        testid="context-budget-tokens",
        description="Tokens line of the context popover"
    )
    context_budget_messages_count = LocatorDescriptor(
        testid="context-budget-messages-count",
        description="Messages count in the context popover"
    )
    context_budget_summaries_count = LocatorDescriptor(
        testid="context-budget-summaries-count",
        description="Summaries count in the context popover"
    )
    context_budget_edit_button = LocatorDescriptor(
        testid="context-budget-edit-button",
        description="Icon-only 'Edit' action in the context popover"
    )
    chat_answer_model_chip = LocatorDescriptor(
        testid="chat-answer-model-chip",
        description="Model/duration chip on an answer message"
    )
    # Node card that currently carries the running state (NodeCard.jsx sets data-status="running" during a run)
    NODE_CARD_RUNNING = '[data-testid="pipeline-node-card-{}"][data-status="running"]'

    # File attachments (ELITEA-2059). Bare icon-only `AttachmentButton`
    # instance rendered directly by `NewChatInput.jsx`'s
    # `!hideAttachments && !fromTheChat` branch — a DIFFERENT call site than
    # `ChatPage.attach_files_button` (the `showLabel` Popper-menu instance
    # reached via `chat-attach-menuitem-button`, ELITEA-2197/2200). No
    # plus-menu hop here; the pipeline/agent embedded chat renders this
    # button unconditionally. `chat-attach-button` added via `add-data-testid`
    # (`NewChatInput.jsx:273`'s `testId` prop, EliteaAI/EliteaUI@2a4aab23 on
    # `automation/testids`).
    chat_attach_button = LocatorDescriptor(
        testid="chat-attach-button",
        description="Bare icon-only Attach Files button (pipeline/agent embedded chat, no plus-menu)"
    )

    # `chat-attach-button`'s own `aria-label` stays the STATIC string "attach
    # files" — it does NOT reflect the dynamic "Attach Files (N left)" counter
    # (live-confirmed, ELITEA-2059 implementer Phase 2 exploration). That
    # counter text only exists in this Tooltip's popper content, added via
    # `slotProps={{ tooltip: { 'data-testid': ... } }}` (EliteaAI/EliteaUI@a926573d
    # on `automation/testids`) — the compliant testid-only path, since a raw
    # `[role="tooltip"]` selector is not a sanctioned #579 exception (this is
    # our own MUI usage, not a third-party widget).
    chat_attach_button_tooltip = LocatorDescriptor(
        testid="chat-attach-button-tooltip",
        description="Attach button's Tooltip popper content — carries the dynamic 'Attach Files (N left)' text"
    )

    # FileList.jsx per-item chip, dynamic by render index (0-based, stable
    # within one attach sequence). SAME shared component/testid as
    # `ChatPage.CHAT_ATTACHMENT_CHIP` — ported here rather than inherited
    # (no common ancestor between `PipelineDetailPage` and `ChatPage`; same
    # cross-hierarchy duplication precedent as this file's `answer_model_chip`
    # field, which mirrors `ChatPage.answer_model_chip`).
    CHAT_ATTACHMENT_CHIP = '[data-testid="chat-attachment-chip-{}"]'
    CHAT_ATTACHMENT_CHIP_PREFIX = '[data-testid^="chat-attachment-chip-"]'

    # Testid-scoped embedded-chat message inventory (ELITEA-2052). All
    # testids are pre-existing on `main` via the shared
    # `ChatMessageList.jsx`/`ApplicationAnswer.jsx`/`UserMessage.jsx` FSD
    # components (confirmed via source read this AFS) — mirrors
    # `AgentDetailPage`'s equivalent fields (agent_detail_page.py:239-248)
    # exactly, since the pipeline embedded chat renders through the same
    # components. Distinct from the legacy CSS-based
    # `_embedded_chat_messages()` below (tech debt, additive-only — not
    # modified here); these back the agent-code-path assertions in
    # `get_last_embedded_chat_message_agent_markers()`.
    #
    # Only the two testids this test's executed path binds directly as
    # `LocatorDescriptor` fields — `chat_message_list` (the scoping parent)
    # and `skill_test_last_response` (read directly in
    # `get_last_embedded_chat_message_text()`). The remaining three testids
    # this test touches (`chat-message-item`, `chat-read-out-button`,
    # `chat-answer-content`) are only ever used as *scoped sub-selectors*
    # inside `last_item.locator(...)` / `chat_message_list.locator(...)` —
    # never as a bare `self.<field>` locator — so per the locator-policy
    # scope discipline (`.agents/role-overrides.md` — "touches" = the method
    # this test actually calls) they live ONLY as the UPPER_CASE
    # `[data-testid=...]` string constants below, not as a duplicate
    # `LocatorDescriptor` field nobody calls. `chat-message-delete-button`
    # is asserted as ABSENT on this test's path
    # (`get_last_embedded_chat_message_agent_markers()` returns
    # `has_delete_button`) via `CHAT_MESSAGE_DELETE_SELECTOR` the same way —
    # an absence assertion is still a reference (canon ruling #511
    # extension), so it stays.
    chat_message_list = LocatorDescriptor(
        testid="chat-message-list",
        description="Embedded chat message list container"
    )
    skill_test_last_response = LocatorDescriptor(
        testid="skill-test-last-response",
        description="Agent-answer body testid used when the message is the last/only one in the list"
    )

    # Scoped selectors (inside a single chat-message-item) for the
    # agent-vs-user code-path markers above — same idiom as
    # `AgentDetailPage.CHAT_MESSAGE_ITEM_SELECTOR`/`CHAT_READ_OUT_BUTTON_SELECTOR`
    # (ELITEA-2052).
    CHAT_MESSAGE_ITEM_SELECTOR = '[data-testid="chat-message-item"]'
    CHAT_READ_OUT_BUTTON_SELECTOR = '[data-testid="chat-read-out-button"]'
    SKILL_TEST_LAST_RESPONSE_SELECTOR = '[data-testid="skill-test-last-response"]'
    CHAT_ANSWER_CONTENT_SELECTOR = '[data-testid="chat-answer-content"]'
    CHAT_MESSAGE_DELETE_SELECTOR = '[data-testid="chat-message-delete-button"]'

    # Attachment card rendered INSIDE a message bubble (ELITEA-2059 fix
    # round). Pre-existing testid — same one `AgentDetailPage` already reads
    # via `get_chat_artifact_file_names()` for AI-created artifact files
    # (`NormalAttachment.jsx:147`, `data-testid="chat-artifact-file-card"`,
    # `data-name={attachmentName}`). Confirmed via source read
    # (`EliteaUI/src/components/Chat/NormalAttachment.jsx`) that the SAME
    # component renders a user's OWN sent attachment inside
    # `UserMessage.jsx`'s `MessageAttachmentList` — no wrapping
    # `chat-artifact-file-list` container on that path (that wrapper is
    # `ApplicationAnswer.jsx`-only), so the card is scoped directly off the
    # message `<li>` here, not off a list container.
    CHAT_ARTIFACT_FILE_CARD_SELECTOR = '[data-testid="chat-artifact-file-card"]'

    # Embedded-chat conversation-starter tile (ELITEA-2053) — this page's own
    # call site of the shared `ChatBox` component (`ChatPanel.jsx` mounts the
    # exact same `ChatBox` the Agent Detail page mounts, which renders
    # `ChatConversationStarters.jsx`). Same literal as
    # `AgentDetailPage.CHAT_STARTER_TILE`/`ChatPage.CHAT_STARTER_TILE` by
    # deliberate reuse (ELITEA-1886/ELITEA-2369 precedent) — the three call
    # sites never render on the same page simultaneously. Pre-existing on
    # `automation/testids` only (added by ELITEA-1886, `EliteaAI/EliteaUI@afb48435`)
    # — no new add-data-testid work needed for this element (AFS Concrete
    # Handles). Select a specific tile via `.filter(has_text=...)`, same
    # idiom as `AgentDetailPage.click_chat_starter_tile()`.
    CHAT_STARTER_TILE = '[data-testid="chat-conversation-starter-tile"]'

    # LLM model selector (embedded chat panel, ELITEA-2017). Mirrors
    # AgentDetailPage's EXACT existing pattern (agent_detail_page.py:284-286)
    # rather than ChatPage.model_selector's (which carries a forbidden
    # `fallback=` param — pre-existing tech debt, not copied here; AFS
    # l2_pipeline-execution-long-response-streaming_ELITEA-2017.md §
    # Concrete Handles). Both `model-selector-button`/`model-selector-name`
    # are confirmed on `main`; the dynamic `model-selector-option-{name}`
    # testid this class constant matches is confirmed on `automation/testids`
    # only (not yet cherry-picked to `main` as of this AFS's exploration —
    # AFS amended accordingly).
    model_selector_button = LocatorDescriptor(testid="model-selector-button")
    model_selector_name = LocatorDescriptor(testid="model-selector-name")
    MODEL_SELECTOR_OPTION_ANY_SELECTOR = '[data-testid^="model-selector-option-"]'
    # One menu row per model, in rendered order. The ANY selector above also
    # matches each row's ``model-selector-option-description-{name}`` child;
    # the ``role="option"`` filter keeps only the rows themselves
    # (EliteaUI ``widgets/llm-model-selector/ui/ModelRow.jsx`` on main).
    MODEL_SELECTOR_OPTION_ROW_SELECTOR = '[data-testid^="model-selector-option-"][role="option"]'
    MODEL_SELECTOR_OPTION_TEMPLATE = '[data-testid="model-selector-option-{}"][role="option"]'

    # AI response's model-attribution chip (ELITEA-2058) — mirrors
    # ChatPage.answer_model_chip (chat_page.py:620) exactly; renders through
    # the identical shared component chain (ApplicationAnswer.jsx/
    # ActionView.jsx) in the embedded chat panel. Confirmed on
    # `automation/testids` only as of this AFS's exploration (same
    # pending-promotion set ELITEA-2017 already flagged) — no new
    # add-data-testid work required.
    answer_model_chip = LocatorDescriptor(testid="chat-answer-model-chip")

    # MCP node inline config fields (ELITEA-1954). Testid-only, added via
    # add-data-testid — BaseToolNode.jsx only sets these when nodeType is
    # "mcp" (untested node types stay untagged, .agents/testing.md §
    # Locator policy). Page-wide (not scoped to a specific node container):
    # correct as long as a test only has a single MCP node on canvas.
    mcp_node_toolkit_select = LocatorDescriptor(
        testid="pipeline-mcp-node-toolkit-select",
        description="MCP node's Toolkit select (inline on the ReactFlow canvas card)"
    )

    mcp_node_toolkit_select_clear = LocatorDescriptor(
        testid="pipeline-mcp-node-toolkit-select-clear",
        description="MCP node's Toolkit select clear 'X' button (PickerTrigger, shown only when a value is set)"
    )

    mcp_node_tool_select = LocatorDescriptor(
        testid="pipeline-mcp-node-tool-select",
        description="MCP node's Tool select (inline on the ReactFlow canvas card)"
    )

    mcp_node_input_select = LocatorDescriptor(
        testid="pipeline-mcp-node-input-select",
        description="MCP node's tool-agnostic Input state-variable select"
    )

    mcp_node_output_select = LocatorDescriptor(
        testid="pipeline-mcp-node-output-select",
        description="MCP node's tool-agnostic Output state-variable select"
    )

    mcp_node_input_mapping_required_heading = LocatorDescriptor(
        testid="pipeline-mcp-node-input-mapping-heading",
        description=(
            "MCP node's 'Input mapping (required N)' accordion heading "
            "(BasicAccordion.jsx summary, gated to nodeType==mcp in "
            "BaseToolNode.jsx — added via add-data-testid for ELITEA-1954 "
            "review fix pass; case steps 4 and 6)"
        )
    )

    # Added via add-data-testid for ELITEA-2037 (widened BaseToolNode.jsx's
    # interruptAfterTestId/structuredOutputTestId from Toolkit-only to every
    # node type in TEST_ID_PREFIX_BY_NODE_TYPE — EliteaAI/EliteaUI@00768a44).
    mcp_node_structured_output_toggle = LocatorDescriptor(
        testid="pipeline-mcp-node-structured-output-toggle",
        description="MCP node's 'Structured output' switch (CommonInterruptSettings.jsx)"
    )

    # Agent node inline config fields (ELITEA-2038). Testid-only, added via
    # add-data-testid — AgentNode.jsx is its own component (not a
    # BaseToolNode.jsx caller), so these carry a local
    # AGENT_NODE_TESTID_PREFIX constant rather than a shared
    # TEST_ID_PREFIX_BY_NODE_TYPE map entry. No `optionalHeadingTestId`/
    # `structuredOutputTestId` were wired — the Agent node's INPUT MAPPING
    # only ever renders ONE required field (TASK), never an optional
    # section, and CommonInterruptSettings.jsx never renders Structured
    # output here at all (AgentNode.jsx passes showStructuredOutput=false)
    # — confirmed live, ELITEA-2038 analysis session. Page-wide (not scoped
    # to a specific node container): correct as long as a test only has a
    # single Agent node on canvas.
    agent_node_agent_select = LocatorDescriptor(
        testid="pipeline-agent-node-agent-select",
        description="Agent node's Agent select (in the node config side panel, EL-7157)"
    )
    agent_node_not_found = LocatorDescriptor(
        testid="pipeline-agent-node-not-found",
        description="Agent node panel's 'Agent not found' marker (YAML tool: not resolved to an attached relation)"
    )
    agent_node_agent_select_clear = LocatorDescriptor(
        testid="pipeline-agent-node-agent-select-clear",
        description="Agent node panel's 'Clear Agents & Pipelines' button"
    )
    agent_node_input_select = LocatorDescriptor(
        testid="pipeline-agent-node-input-select",
        description="Agent node's tool-agnostic Input state-variable select"
    )
    agent_node_output_select = LocatorDescriptor(
        testid="pipeline-agent-node-output-select",
        description="Agent node's tool-agnostic Output state-variable select"
    )
    agent_node_input_mapping_required_heading = LocatorDescriptor(
        testid="pipeline-agent-node-input-mapping-heading",
        description="Agent node's 'Input mapping (required 1)' accordion heading (always TASK)"
    )

    # LLM node inline config (ELITEA-2004). Testid-only, added via
    # add-data-testid — LLMNode.jsx call sites only (SimpleLLMInputs is
    # shared with Code/Printer nodes, which stay untagged — untested node
    # types stay untagged, .agents/testing.md § Locator policy). Page-wide
    # (not scoped to a specific node container): correct as long as a test
    # only has a single LLM node on canvas.
    # Node side-panel "Advanced" accordion (NodeConfigSection.jsx, defaultExpanded
    # only for Basic). Holds the LLM node's CHAT HISTORY, Input, Output and
    # Structured output; collapsed by default (ELITEA-2004 adjust, class A).
    node_panel_advanced_toggle = LocatorDescriptor(
        testid="pipeline-node-panel-advanced-section-toggle",
        description="Node side panel's 'Advanced' accordion header (aria-expanded reflects state)"
    )
    node_panel_name_input = LocatorDescriptor(
        testid="pipeline-node-panel-name-input",
        description="Node side panel's Name input (NodeConfigPanel; node cards are view-only since EL-7157)"
    )
    node_panel_delete_button = LocatorDescriptor(
        testid="pipeline-node-panel-delete",
        description="Node side panel footer's 'Delete node' icon button (NodeConfigFooter.jsx)"
    )
    node_panel_make_entrypoint_button = LocatorDescriptor(
        testid="pipeline-node-panel-make-entrypoint",
        description="Node side panel footer's 'Make Entrypoint' button (NodeConfigFooter.jsx)"
    )
    node_panel_close_button = LocatorDescriptor(
        testid="pipeline-node-panel-close",
        description="Node side panel header's close (X) button (NodeConfigPanelHeader.jsx)"
    )
    llm_node_system_type_select = LocatorDescriptor(
        testid="pipeline-llm-node-system-type-select",
        description="LLM node's SYSTEM section Type select (inline on canvas card)"
    )
    llm_node_system_value = LocatorDescriptor(
        testid="pipeline-llm-node-system-value",
        description="LLM node's SYSTEM section Value field"
    )
    llm_node_task_type_select = LocatorDescriptor(
        testid="pipeline-llm-node-task-type-select",
        description="LLM node's TASK section Type select"
    )
    llm_node_task_value = LocatorDescriptor(
        testid="pipeline-llm-node-task-value",
        description="LLM node's TASK section Value field"
    )
    llm_node_chat_history_type_select = LocatorDescriptor(
        testid="pipeline-llm-node-chat-history-type-select",
        description="LLM node's CHAT HISTORY section Type select"
    )
    llm_node_chat_history_value = LocatorDescriptor(
        testid="pipeline-llm-node-chat-history-value",
        description="LLM node's CHAT HISTORY section Value field"
    )
    llm_node_input_select = LocatorDescriptor(
        testid="pipeline-llm-node-input-select",
        description="LLM node's tool-agnostic Input state-variable select"
    )
    llm_node_output_select = LocatorDescriptor(
        testid="pipeline-llm-node-output-select",
        description="LLM node's tool-agnostic Output state-variable select"
    )
    llm_node_toolkits_select = LocatorDescriptor(
        testid="pipeline-llm-node-toolkits-select",
        description="LLM node's Toolkits multi-select (ToolkitsSelect.jsx, LLM-only call site)"
    )
    llm_node_structured_output_toggle = LocatorDescriptor(
        testid="pipeline-llm-node-structured-output-toggle",
        description="LLM node's 'Structured output' switch (CommonInterruptSettings.jsx)"
    )

    # Code node inline config (ELITEA-2009). Testid-only, added via
    # add-data-testid — CodeNode.jsx call sites only (SimpleLLMInputs is
    # shared with LLM/Printer nodes, which stay untagged — untested node
    # types stay untagged, .agents/testing.md § Locator policy). Page-wide
    # (not scoped to a specific node container): correct as long as a test
    # only has a single Code node on canvas.
    code_node_type_select = LocatorDescriptor(
        testid="pipeline-code-node-type-select",
        description="Code node's CODE section Type select (inline on canvas card)"
    )
    code_node_value = LocatorDescriptor(
        testid="pipeline-code-node-value",
        description="Code node's CODE section Value field (Python code textarea)"
    )
    code_node_input_select = LocatorDescriptor(
        testid="pipeline-code-node-input-select",
        description="Code node's tool-agnostic Input state-variable select"
    )
    code_node_output_select = LocatorDescriptor(
        testid="pipeline-code-node-output-select",
        description="Code node's tool-agnostic Output state-variable select"
    )
    code_node_structured_output_toggle = LocatorDescriptor(
        testid="pipeline-code-node-structured-output-toggle",
        description="Code node's 'Structured output' switch (CommonInterruptSettings.jsx)"
    )

    # Printer node inline config (ELITEA-2039). Testid-only, added via
    # add-data-testid — PrinterNode.jsx call sites only (SimpleLLMInputs is
    # shared with LLM/Code nodes, which stay untagged — untested node types
    # stay untagged, .agents/testing.md § Locator policy). Page-wide (not
    # scoped to a specific node container): correct as long as a test only
    # has a single Printer node on canvas. Unlike Code/LLM, the Printer node
    # has NO Input/Output state-var selects and NO Interrupt/Structured-
    # output controls at all — confirmed via source (`PrinterNode.jsx`
    # renders only SimpleLLMInputs + the Final Message AIAssistantInput,
    # plus the two ReactFlow target/source connection handles).
    printer_node_type_select = LocatorDescriptor(
        testid="pipeline-printer-node-type-select",
        description="Printer node's PRINTER section Type select (inline on canvas card)"
    )
    printer_node_value = LocatorDescriptor(
        testid="pipeline-printer-node-value",
        description="Printer node's PRINTER section Value field (f-string/text textarea)"
    )

    printer_node_final_message_input = LocatorDescriptor(
        testid="pipeline-printer-node-final-message-input",
        description="Printer node's Final Message field"
    )
    # Fix round 1 (ELITEA-2039 review): these two testids are NEVER rendered by
    # PrinterNode.jsx — confirmed via source, it renders no
    # `FlowEditorSelect.InputSelect`/`OutputSelect` at all (unlike Code/LLM/
    # State-modifier, which pass `dataTestId="pipeline-<type>-node-input-select"`
    # / `-output-select` to those components — see e.g. `code_node_input_select`
    # above). Declared here ONLY as the absence-assertion handle, same pattern
    # as `chat_hitl_edit_button`/`toolkit_card` elsewhere in this file: a
    # testid-scoped `LocatorDescriptor` whose `.count()` proves the element
    # doesn't render, replacing a raw `#simple-select-Input`/`#simple-select-
    # Output` DOM query (MUI auto-generated ids on an app-owned component —
    # NOT a #579 exception; `add-data-testid`'s own convention names what a
    # real Input/Output select on this node type WOULD carry if one existed).
    printer_node_input_select = LocatorDescriptor(
        testid="pipeline-printer-node-input-select",
        description="Printer node's would-be Input state-variable select — not rendered; absence-only handle"
    )
    printer_node_output_select = LocatorDescriptor(
        testid="pipeline-printer-node-output-select",
        description="Printer node's would-be Output state-variable select — not rendered; absence-only handle"
    )

    # Fix round 2 (ELITEA-2039 review): the Printer node's two ReactFlow
    # connection handles ARE app-owned — `CustomHandle.jsx` forwards a
    # `testId` prop straight to `data-testid` on the underlying `<Handle>`
    # (EliteaAI/EliteaUI `src/[fsd]/features/pipelines/flow-editor/ui/nodes/
    # CustomHandle.jsx:104-111`), so a testid CAN be placed — NOT a #579
    # library-internal-DOM exception (that class only covers nodes a library
    # renders with no app hook at all, e.g. ReactFlow's own `rf__wrapper`
    # internals). `PrinterNode.jsx`'s two `CustomHandle` call sites now pass
    # `testId="pipeline-printer-node-target-handle"` /
    # `testId="pipeline-printer-node-source-handle"` (EliteaAI/EliteaUI@b65756af
    # on `automation/testids`, awaiting human promotion to `main`) — same
    # `testId` mechanism `pipeline-decision-node-output-handle` already uses
    # on `NormalDecisionNode.jsx`. Page-wide, same "single Printer node on
    # canvas" assumption as `printer_node_type_select` et al. above.
    printer_node_target_handle = LocatorDescriptor(
        testid="pipeline-printer-node-target-handle",
        description="Printer node's target (Input) ReactFlow connection handle"
    )
    printer_node_source_handle = LocatorDescriptor(
        testid="pipeline-printer-node-source-handle",
        description="Printer node's source (Output) ReactFlow connection handle"
    )

    # State modifier node inline config (ELITEA-2035). Testid-only, added via
    # add-data-testid — StateModifierNode.jsx call sites only. Unlike Code/LLM,
    # this node type has NO Interrupt/Structured-output controls (confirmed via
    # source — StateModifierNode.jsx renders only Jinja Template + Variables to
    # clean + Input + Output). Page-wide (not scoped to a specific node
    # container): correct as long as a test only has a single State modifier
    # node on canvas.
    state_modifier_node_template = LocatorDescriptor(
        testid="pipeline-state-modifier-node-template-input",
        description="State modifier node's Jinja Template field (plain textarea, not CodeMirror)"
    )
    state_modifier_node_variables_to_clean_select = LocatorDescriptor(
        testid="pipeline-state-modifier-node-variables-to-clean-select",
        description="State modifier node's 'Variables to clean' tool-agnostic state-variable select"
    )
    state_modifier_node_input_select = LocatorDescriptor(
        testid="pipeline-state-modifier-node-input-select",
        description="State modifier node's tool-agnostic Input state-variable select"
    )
    state_modifier_node_output_select = LocatorDescriptor(
        testid="pipeline-state-modifier-node-output-select",
        description="State modifier node's tool-agnostic Output state-variable select"
    )

    # Entry-point Trigger select (ELITEA-2005/06/07/08 testid prep, first
    # consumed here) — TriggerTypeSelector.jsx renders this unconditionally
    # for whichever node is the pipeline's current entry point, regardless of
    # node type; a fresh empty pipeline's first added node becomes the entry
    # point automatically (FlowEditor.jsx), so it's visible for both the LLM
    # node (ELITEA-2004) and the Toolkit node (ELITEA-2010) cases.
    entry_point_trigger_select = LocatorDescriptor(
        testid="pipeline-entry-point-trigger-select",
        description="Entry-point node's Trigger type select (Chat Message/Schedule/Webhook)"
    )

    # Toolkit node inline config (ELITEA-2010). Testid-only, added via
    # add-data-testid — BaseToolNode.jsx's node-type -> testid-prefix map now
    # covers both "mcp" (unchanged, pipeline-mcp-node-*) and "toolkit" (new,
    # pipeline-toolkit-node-*). Page-wide (not scoped to a specific node
    # container): correct as long as a test only has a single Toolkit node
    # on canvas.
    toolkit_node_toolkit_select = LocatorDescriptor(
        testid="pipeline-toolkit-node-toolkit-select",
        description="Toolkit node's Toolkit select (inline on the ReactFlow canvas card)"
    )
    toolkit_node_tool_select = LocatorDescriptor(
        testid="pipeline-toolkit-node-tool-select",
        description=(
            "Toolkit node's Tool select — conditionally rendered, absent from "
            "the DOM entirely until a Toolkit with >=1 selected_tools is chosen"
        )
    )
    toolkit_node_input_select = LocatorDescriptor(
        testid="pipeline-toolkit-node-input-select",
        description="Toolkit node's tool-agnostic Input state-variable select"
    )
    toolkit_node_output_select = LocatorDescriptor(
        testid="pipeline-toolkit-node-output-select",
        description="Toolkit node's tool-agnostic Output state-variable select"
    )
    toolkit_node_input_mapping_required_heading = LocatorDescriptor(
        testid="pipeline-toolkit-node-input-mapping-heading",
        description="Toolkit node's 'Input mapping (required N)' accordion heading"
    )
    toolkit_node_input_mapping_optional_heading = LocatorDescriptor(
        testid="pipeline-toolkit-node-input-mapping-optional-heading",
        description="Toolkit node's 'Input mapping (optional N)' accordion heading"
    )
    toolkit_node_structured_output_toggle = LocatorDescriptor(
        testid="pipeline-toolkit-node-structured-output-toggle",
        description="Toolkit node's 'Structured output' switch (CommonInterruptSettings.jsx)"
    )

    # Custom node inline config (ELITEA-2036). Testid-only, added via
    # add-data-testid — DefaultNode.jsx's own TEST_ID_PREFIX_BY_NODE_TYPE map
    # (mirrors BaseToolNode.jsx's map used by the Toolkit/MCP nodes) covers
    # only 'custom' (the 'defaultType' node type sharing this same component
    # stays untagged, .agents/testing.md § Locator policy). Page-wide (not
    # scoped to a specific node container): correct as long as a test only
    # has a single Custom node on canvas.
    custom_node_toolkit_select = LocatorDescriptor(
        testid="pipeline-custom-node-toolkit-select",
        description="Custom node's Toolkit select (inline on the ReactFlow canvas card)"
    )
    custom_node_tool_select = LocatorDescriptor(
        testid="pipeline-custom-node-tool-select",
        description=(
            "Custom node's Tool select — conditionally rendered, absent from "
            "the DOM entirely until a Toolkit with >=1 selected_tools is chosen"
        )
    )
    custom_node_input_select = LocatorDescriptor(
        testid="pipeline-custom-node-input-select",
        description="Custom node's tool-agnostic Input state-variable select"
    )
    custom_node_output_select = LocatorDescriptor(
        testid="pipeline-custom-node-output-select",
        description="Custom node's tool-agnostic Output state-variable select"
    )
    custom_node_input_mapping_required_heading = LocatorDescriptor(
        testid="pipeline-custom-node-input-mapping-heading",
        description="Custom node's 'Input mapping (required N)' accordion heading"
    )
    custom_node_input_mapping_optional_heading = LocatorDescriptor(
        testid="pipeline-custom-node-input-mapping-optional-heading",
        description="Custom node's 'Input mapping (optional N)' accordion heading"
    )
    custom_node_structured_output_toggle = LocatorDescriptor(
        testid="pipeline-custom-node-structured-output-toggle",
        description="Custom node's 'Structured output' switch (CommonInterruptSettings.jsx)"
    )
    custom_node_json_editor_content = LocatorDescriptor(
        testid="pipeline-custom-node-json-editor-content",
        description=(
            "Custom node's raw-JSON CodeMirror editor content (.cm-content) — "
            "CustomNodeInput.jsx, the node's full YAML body (id/type/description/"
            "settings/input_mapping/...) as editable JSON. Read via text_content(), "
            "not input_value() (CodeMirror is not a native <input>/<textarea>)."
        )
    )

    # HITL node inline config (ELITEA-2014). Testid-only, added via
    # add-data-testid — HITLNode.jsx call sites only (untested node types
    # stay untagged, .agents/testing.md § Locator policy). Page-wide (not
    # scoped to a specific node container): correct as long as a test only
    # has a single HITL node on canvas.
    hitl_node_input_select = LocatorDescriptor(
        testid="pipeline-hitl-node-input-select",
        description="HITL node's tool-agnostic Input state-variable select (node side panel, Advanced section)"
    )

    hitl_node_user_message_type_select = LocatorDescriptor(
        testid="pipeline-hitl-node-user-message-type-select",
        description="HITL node's USER MESSAGE Type select"
    )

    hitl_node_user_message_value_input = LocatorDescriptor(
        testid="pipeline-hitl-node-user-message-value-input",
        description="HITL node's USER MESSAGE Value field (textarea when Type is Fixed/F-String)"
    )

    hitl_node_router_mapping_section = LocatorDescriptor(
        testid="pipeline-hitl-node-router-mapping-section",
        description="HITL node's ROUTER MAPPING accordion container"
    )

    hitl_node_edit_state_key_select = LocatorDescriptor(
        testid="pipeline-hitl-node-edit-state-key-select",
        description="HITL node's EDIT STATE KEY Value select"
    )

    # Router node inline config (ELITEA-2033). Testid-only, added via
    # add-data-testid — RouterNode.jsx call sites only (untested node types
    # stay untagged, .agents/testing.md § Locator policy). Page-wide (not
    # scoped to a specific node container): correct as long as a test only
    # has a single Router node on canvas.
    router_node_condition_input = LocatorDescriptor(
        testid="pipeline-router-node-condition-input",
        description="Router node's Condition Jinja textarea (inline on canvas card)"
    )

    router_node_routes_select = LocatorDescriptor(
        testid="pipeline-router-node-routes-select",
        description="Router node's Routes multi-select (existing pipeline node ids + END)"
    )

    router_node_input_select = LocatorDescriptor(
        testid="pipeline-router-node-input-select",
        description="Router node's tool-agnostic Input state-variable select"
    )

    router_node_default_output_select = LocatorDescriptor(
        testid="pipeline-router-node-default-output-select",
        description="Router node's Default output single-select"
    )

    # Decision node inline config (ELITEA-2034). Testid-only, added via
    # add-data-testid — NormalDecisionNode.jsx / DecisionNodeShared.jsx call
    # sites only (untested node types stay untagged, .agents/testing.md §
    # Locator policy). Page-wide (not scoped to a specific node container):
    # correct as long as a test only has a single Decision node on canvas.
    decision_node_input_select = LocatorDescriptor(
        testid="pipeline-decision-node-input-select",
        description="Decision node's tool-agnostic Input state-variable multi-select"
    )

    decision_node_description_input = LocatorDescriptor(
        testid="pipeline-decision-node-description-input",
        description="Decision node's Description textarea (classification prompt)"
    )

    decision_node_outputs_container = LocatorDescriptor(
        testid="pipeline-decision-node-outputs-select",
        description="Decision node side panel's Decision outputs multi-select (EL-7157: replaced the card chip list)"
    )


    decision_node_outputs_combobox = LocatorDescriptor(
        testid="pipeline-decision-node-outputs-select-combobox",
        description="Combobox element of the Decision outputs multi-select (keyboard-openable)"
    )

    decision_node_output_handle = LocatorDescriptor(
        testid="pipeline-decision-node-output-handle",
        description="Decision node's Output (DECISION OUTPUTS wiring) source handle — visible label reads 'Output'"
    )

    decision_node_default_output_handle = LocatorDescriptor(
        testid="pipeline-decision-node-default-output-handle",
        description="Decision node's Default output source handle — visible label reads 'Default output'"
    )

    # STATE side panel — add-custom-variable flow (ELITEA-2034). Page-wide.
    state_drawer_toggle_button = LocatorDescriptor(
        testid="pipeline-state-drawer-toggle-button",
        description="Collapsed-state 'State' button that opens the STATE side panel"
    )

    state_add_variable_button = LocatorDescriptor(
        testid="pipeline-state-add-variable-button",
        description="STATE panel's '+ Context' button (starts a new custom state variable row)"
    )

    state_add_variable_name_input = LocatorDescriptor(
        testid="pipeline-state-add-variable-name-input",
        description="STATE panel's new-variable name textbox (create mode only)"
    )

    state_drawer_close_button = LocatorDescriptor(
        testid="pipeline-state-drawer-close-button",
        description="STATE panel's close ('x') button"
    )

    # Dynamic (runtime-parameterized) testids — one per STATE panel row,
    # keyed by variable name (ELITEA-2042). Class-level template constants
    # per .agents/testing.md § Locator policy, formatted with test-generated
    # data only at the call site. Added via add-data-testid,
    # EliteaAI/EliteaUI@d120871f (StateVariableItem.jsx / StateVariableItemActions.jsx
    # / StateTypeSelector.jsx / StateVariableIconButton.jsx).
    STATE_VARIABLE_NAME = '[data-testid="pipeline-state-variable-name-{}"]'
    STATE_VARIABLE_TOGGLE = '[data-testid="pipeline-state-variable-toggle-{}"]'
    STATE_VARIABLE_DELETE = '[data-testid="pipeline-state-variable-delete-{}"]'
    STATE_VARIABLE_TYPE_SELECT = '[data-testid="pipeline-state-variable-type-select-{}"]'

    # Static per INTERNAL type value (StateTypeSelector.jsx's Menu items) —
    # NOT the display label. `flowEditor.constants.js`'s `StateVariableTypes`
    # maps String->str, Number->number, List->list, Json->dict (the 4th
    # option's display label "Json" != its internal/YAML value "dict").
    STATE_TYPE_OPTION = '[data-testid="pipeline-state-type-option-{}"]'

    # Dynamic (runtime-parameterized) testid — one chip per DECISION OUTPUTS
    # entry. Class-level template constants per .agents/testing.md § Locator
    # policy: an exact-match template for a known value, and a prefix
    # selector (same convention as SELECT_OPTION / SELECT_OPTION_PREFIX
    # below) for enumerating every rendered chip regardless of value.
    # Options of the OPEN Decision-outputs multi-select that are currently selected (aria-selected state filter).
    SELECT_OPTION_SELECTED = '[data-testid^="select-option-"][aria-selected="true"]'
    DECISION_NODE_OUTPUT_CHIP = '[data-testid="pipeline-decision-node-output-chip-{}"]'
    DECISION_NODE_OUTPUT_CHIP_PREFIX = '[data-testid^="pipeline-decision-node-output-chip-"]'

    # Dynamic (runtime-parameterized) testid — one Route select per HITL
    # action (approve/edit/reject). Class-level template constant per
    # .agents/testing.md § Locator policy, formatted with test-generated
    # data only at the call site.
    HITL_NODE_ROUTE_SELECT = '[data-testid="pipeline-hitl-node-route-select-{}"]'

    # SingleSelect.jsx auto-derives `${data-testid}-combobox` on its inner
    # role="combobox" display div (SelectDisplayProps) whenever a top-level
    # `data-testid` is passed — same mechanism already relied on by
    # mcp_node_toolkit_select_combobox. `aria-disabled`/`aria-expanded` land
    # on THIS inner element, not on the outer `pipeline-hitl-node-route-
    # select-{action}` testid (which lands on MUI's MuiInputBase-root wrapper).
    HITL_NODE_ROUTE_SELECT_COMBOBOX = '[data-testid="pipeline-hitl-node-route-select-{}-combobox"]'

    # Chat HITL runtime actions (ELITEA-2015). Testid-only, added via
    # add-data-testid — ChatHitlActions.jsx's non-sensitive-tool branch +
    # EditControl.jsx's toggle button.
    chat_hitl_actions_panel = LocatorDescriptor(
        testid="chat-hitl-actions-panel",
        description="Chat card container for a paused HITL node's Approve/Edit/Reject actions"
    )

    chat_hitl_approve_button = LocatorDescriptor(
        testid="chat-hitl-approve-button",
        description="Chat HITL card's Approve button"
    )

    chat_hitl_reject_button = LocatorDescriptor(
        testid="chat-hitl-reject-button",
        description="Chat HITL card's Reject button"
    )

    chat_hitl_edit_button = LocatorDescriptor(
        testid="chat-hitl-edit-button",
        description="Chat HITL card's Edit toggle button"
    )

    # Entry-point node — Trigger select & Webhook/Schedule settings modals
    # (ELITEA-2005/2006/2007/2008). Rendered inline on whichever node card IS
    # the pipeline's entry point (NodeCard.jsx: `isEntrypoint &&
    # <TriggerTypeSelector>`) — page-wide (not scoped to a specific node
    # container), same convention as the MCP/HITL node fields above: correct
    # as long as a test only has a single entry-point node on canvas at a
    # time. Added via add-data-testid, EliteaAI/EliteaUI@b43fbce0.
    trigger_select = LocatorDescriptor(
        testid="pipeline-entry-point-trigger-select",
        description="Entry-point node's Trigger select (Chat Message/Schedule/Webhook)"
    )

    # Scoped sub-selector for the SAME "pipeline-entry-point-trigger-select"
    # testid, used by is_trigger_visible_for_node() (ELITEA-2041) — needed to
    # assert the Trigger control's ABSENCE on a specific non-entry node while
    # multiple nodes coexist on canvas, since the field above is page-wide by
    # design (see docstring above). Class-level string constant per
    # .agents/testing.md § Locator policy scoped-selector convention —
    # chained off RF_NODE_TESTID, same mechanism as other RF_NODE_TESTID-scoped helpers.
    TRIGGER_SELECT_TESTID = '[data-testid="pipeline-entry-point-trigger-select"]'

    # The three trigger types the entry-point Trigger select offers, by their
    # INTERNAL value (FlowEditorConstants.TRIGGER_TYPES) — the suffix of each
    # option's `select-option-{value}` testid, not the display label.
    TRIGGER_OPTION_VALUES = ("chat_message", "schedule", "webhook")

    # Per-value ENABLED/DISABLED state filters for a Trigger option, keyed off
    # the existing `select-option-{value}` testid (ELITEA-2008, EL-6128).
    #
    # Since EliteaAI/EliteaUI@cb70a64e a restricted trigger is GREYED OUT IN
    # PLACE rather than hidden, so the option's presence no longer carries the
    # restriction — its state does. MUI's `MenuItem` emits that state as
    # `aria-disabled="true"`; on an ENABLED option the attribute is ABSENT
    # (never `"false"`), hence the `:not(...)` form — `to_have_attribute(
    # "aria-disabled", "false")` would never match.
    #
    # DECLARED IMPROVISATION (.agents/role-overrides.md § Declared-improvisation
    # protocol; canon-gap card #1805): .agents/testing.md § Locator policy (PR
    # #581) names a `data-*` attribute as the state filter. MUI exposes this
    # state only as `aria-disabled`, and mirroring it as `data-disabled` would
    # mean editing the shared SingleSelectMenuItem component for one case AND
    # would land on `automation/testids` only — green on localhost, red on
    # dev.elitea.ai, i.e. re-creating the promotion gap this repair exists to
    # close. `aria-disabled` is already on `origin/main`. The testid stays the
    # identity; the attribute is only the state filter.
    # How long ONE open attempt in open_trigger_select() waits for the menu
    # before re-evaluating the Select's state and (if still closed) clicking
    # again. Short on purpose: a click that actually landed renders the menu
    # in 1-2 ms (measured on dev.elitea.ai), so a longer probe only delays the
    # next attempt. The OVERALL budget is the caller's `timeout`, not this.
    TRIGGER_SELECT_OPEN_PROBE_TIMEOUT = 3000

    # State filters on the Trigger Select's own MUI SelectDisplay node, which
    # carries `data-testid="<select testid>-combobox"` — SingleSelect.jsx wires
    # it via `SelectDisplayProps={{'data-testid': `${dataTestId}-combobox`}}`.
    # Already on EliteaAI/EliteaUI `main` and confirmed RENDERED on
    # dev.elitea.ai (2026-08-28 probe, count=1), so this needs no new testid —
    # which matters: a new one would ship on `automation/testids` only and
    # re-create the very promotion gap issue #1895 exists to close.
    # MUI's SelectInput puts both states on that same node —
    # `aria-disabled="true"` (ABSENT, not "false", when enabled) and
    # `aria-expanded="true"|"false"` — see
    # node_modules/@mui/material/Select/SelectInput.js:474-475.
    #
    # DECLARED IMPROVISATION (.agents/role-overrides.md § Declared-improvisation
    # protocol; same canon-gap card #1805 as TRIGGER_OPTION_DISABLED below):
    # .agents/testing.md § Locator policy (PR #581) names a `data-*` attribute
    # as the state filter. MUI exposes these two states only as `aria-*`, and
    # mirroring them as `data-*` would mean editing the SHARED SingleSelect
    # component for one case and would again land on `automation/testids` only.
    # The testid stays the identity; the attribute is only the state filter.
    # Budget for the wait-for-ENABLED leg of open_trigger_select() ONLY.
    # Deliberately NOT the caller's `timeout`: what gates this leg is a remote
    # ROUND-TRIP completing (`useGetPipelineTriggerQuery`'s GET, or
    # `useUpdatePipelineTriggerMutation` right after a trigger change), while
    # every caller passes UI_ELEMENT_TIMEOUT — a 10s default sized for a local
    # DOM interaction. Letting a network wait inherit an interaction budget is
    # what let a slow dev.elitea.ai GET eat the whole allowance the click/retry
    # loop needed afterwards (issue #1895 lead gate: "select present=1,
    # enabled=0, expanded=0, options=0" after the full 10s). Sized to the order
    # of this repo's other NETWORK budgets (SAVE_RESPONSE_TIMEOUT 15s,
    # Page.goto 15-30s), not to a click.
    #
    # This is a budget for a PRECONDITION CONTROL BECOMING READY — never a
    # softening of what the test verifies. The click/expand retry loop below
    # deliberately keeps the caller's tighter `timeout`, and when this budget
    # genuinely expires the state-naming error still fires.
    TRIGGER_SELECT_READY_TIMEOUT = 30000

    TRIGGER_SELECT_COMBOBOX = '[data-testid="pipeline-entry-point-trigger-select-combobox"]'
    TRIGGER_SELECT_ENABLED = '[data-testid="pipeline-entry-point-trigger-select-combobox"]:not([aria-disabled="true"])'
    TRIGGER_SELECT_EXPANDED = '[data-testid="pipeline-entry-point-trigger-select-combobox"][aria-expanded="true"]'

    TRIGGER_OPTION_DISABLED = '[data-testid="select-option-{}"][aria-disabled="true"]'
    TRIGGER_OPTION_ENABLED = '[data-testid="select-option-{}"]:not([aria-disabled="true"])'

    trigger_schedule_edit_button = LocatorDescriptor(
        testid="pipeline-entry-point-trigger-schedule-edit-button",
        description='"Edit schedule" clock-icon button next to the Trigger select, '
                     "rendered only while currentTriggerType === 'schedule'"
    )

    webhook_modal = LocatorDescriptor(
        testid="pipeline-webhook-settings-modal",
        description="Webhook settings modal (dialog root)"
    )
    webhook_type_radio_github = LocatorDescriptor(
        testid="pipeline-webhook-type-radio-github",
        description="Webhook Type radio — GitHub option"
    )
    webhook_type_radio_gitlab = LocatorDescriptor(
        testid="pipeline-webhook-type-radio-gitlab",
        description="Webhook Type radio — GitLab option"
    )
    webhook_type_radio_custom = LocatorDescriptor(
        testid="pipeline-webhook-type-radio-custom",
        description="Webhook Type radio — Custom option"
    )
    webhook_type_description = LocatorDescriptor(
        testid="pipeline-webhook-type-description",
        description="Webhook Type description text (changes per selected type)"
    )
    webhook_url_input = LocatorDescriptor(
        testid="pipeline-webhook-url-input",
        description="Webhook URL read-only field — testid wired via FormInput's "
                     "inputProps, lands directly on the native <input>"
    )
    webhook_url_copy_button = LocatorDescriptor(
        testid="pipeline-webhook-url-copy-button",
        description="Webhook URL copy button"
    )
    webhook_secret_input = LocatorDescriptor(
        testid="pipeline-webhook-secret-input",
        description="Secret Value masked/revealed field — same inputProps wiring as "
                     "webhook_url_input"
    )
    webhook_secret_toggle_button = LocatorDescriptor(
        testid="pipeline-webhook-secret-toggle-button",
        description="Secret Value eye (show/hide) button"
    )
    webhook_secret_copy_button = LocatorDescriptor(
        testid="pipeline-webhook-secret-copy-button",
        description="Secret Value copy button"
    )
    webhook_secret_regenerate_button = LocatorDescriptor(
        testid="pipeline-webhook-secret-regenerate-button",
        description="Secret Value regenerate (refresh) button"
    )
    webhook_secret_helper_text = LocatorDescriptor(
        testid="pipeline-webhook-secret-helper-text",
        description="Secret Value helper text"
    )
    webhook_payload_format_description = LocatorDescriptor(
        testid="pipeline-webhook-payload-format-description",
        description="Payload Format description (static text)"
    )
    webhook_example_request_block = LocatorDescriptor(
        testid="pipeline-webhook-example-request-block",
        description="Example Request code block"
    )
    webhook_example_request_copy_button = LocatorDescriptor(
        testid="pipeline-webhook-example-request-copy-button",
        description="Example Request copy button"
    )
    webhook_modal_cancel_button = LocatorDescriptor(
        testid="pipeline-webhook-modal-cancel-button",
        description="Webhook settings modal Cancel button"
    )
    webhook_modal_apply_button = LocatorDescriptor(
        testid="pipeline-webhook-modal-apply-button",
        description="Webhook settings modal Apply button"
    )

    # Testids added 2026-08-26 in EliteaUI automation/testids (commit aea8503f)
    # TODO: Uncomment testid params once testids are deployed to target environment
    # Current: using fallback only because LocatorDescriptor tries testid FIRST
    # and doesn't fall back if testid doesn't exist
    schedule_modal = LocatorDescriptor(
        # testid="pipeline-schedule-settings-modal",  # Temporarily commented - see TODO above
        fallback=lambda page: page.locator('[role="dialog"]').filter(has_text="Schedule Settings").first,
        description="Schedule settings modal (dialog root)"
    )
    schedule_summary_text = LocatorDescriptor(
        # testid="pipeline-schedule-summary-text",  # Temporarily commented - see TODO above
        fallback=lambda page: page.locator('[role="dialog"]').filter(has_text="Schedule Settings").locator('text=/At \\d+:\\d+|Every |Daily|Weekly|Monthly/').first,
        description='Schedule modal cron summary text (e.g. "At 00:00, only on Saturday")'
    )
    schedule_modal_cancel_button = LocatorDescriptor(
        # testid="pipeline-schedule-modal-cancel-button",  # Temporarily commented - see TODO above
        fallback=lambda page: page.locator('[role="dialog"]').filter(has_text="Schedule Settings").locator('button:has-text("Cancel")').first,
        description="Schedule settings modal Cancel button"
    )
    schedule_modal_apply_button = LocatorDescriptor(
        # testid="pipeline-schedule-modal-save-button",  # Temporarily commented - see TODO above (Button text is "Save" not "Apply")
        fallback=lambda page: page.locator('[role="dialog"]').filter(has_text="Schedule Settings").locator('button:has-text("Save")').first,
        description="Schedule settings modal Save button"
    )
    schedule_cron_input = LocatorDescriptor(
        # testid="pipeline-schedule-cron-input",  # Temporarily commented - see TODO above
        fallback=lambda page: page.locator('[role="dialog"]').filter(has_text="Schedule Settings").locator('input[type="text"]').first,
        description="Advanced-mode raw cron expression text input"
    )

    # NOTE: The modal uses Tab.TabGroupButton, not radio buttons
    # Tab labels are "Builder" (default/visual mode) and "Cron Expression" (advanced mode)
    # Tests reference "Default"/"Advanced" but actual UI labels are different
    schedule_mode_radio_default = LocatorDescriptor(
        # testid="pipeline-schedule-mode-tabs",  # Temporarily commented - see TODO above (Tab group testid - target Builder button)
        fallback=lambda page: page.locator('[role="dialog"]').filter(has_text="Schedule Settings").locator('button:has-text("Builder")').first,
        description="Schedule modal Mode — Builder (Default) tab button"
    )
    schedule_mode_radio_advanced = LocatorDescriptor(
        # testid="pipeline-schedule-mode-tabs",  # Temporarily commented - see TODO above (Same tab group - target Cron Expression button)
        fallback=lambda page: page.locator('[role="dialog"]').filter(has_text="Schedule Settings").locator('button:has-text("Cron Expression")').first,
        description="Schedule modal Mode — Cron Expression (Advanced) tab button"
    )

    # CronSelect widgets — MUI Autocomplete components
    # Tests use SCHEDULE_CRON_SELECT directly to locate individual selects
    # TODO: Once testids deployed, change to testid pattern: '[data-testid^="schedule-cron-"]'
    SCHEDULE_CRON_SELECT = ".MuiAutocomplete-root"  # MUI Autocomplete root class (fallback)

    # SCHEDULES section (EL-7011 redesign: schedules live in their own section + New Schedule page)
    schedules_add_button = LocatorDescriptor(
        testid="pipeline-schedules-section-add",
        description='"+ Schedule" button of the pipeline SCHEDULES section',
    )
    unsaved_leave_button = LocatorDescriptor(
        role="button",
        name="Leave",
        suggested_testid="unsaved-changes-leave-button",
        description='"Leave" button of the unsaved-changes warning shown when "+ Schedule" is clicked with a dirty canvas',
    )
    # Schedule card rule line (`At 09:30`) / state chip (`Active`); scope arg = the schedule id.
    SCHEDULE_CARD_RULE = ScopedLocator(
        testid="pipeline-schedule-card-rule-{}",
        description="Schedule card rule line; {} = schedule id (EntityScheduleCard)",
    )
    SCHEDULE_CARD_STATE = ScopedLocator(
        testid="pipeline-schedule-card-state-{}",
        description="Schedule card state chip; {} = schedule id (EntityScheduleCard)",
    )

    # TOOLS section (ELITEA-1955). ApplicationTools.jsx / ToolMenu.jsx is a
    # shared component reused by both Agent and Pipeline detail forms
    # (confirmed via PipelineConfigurationForm.jsx import) — same testids as
    # AgentDetailPage's Toolkits-section fields, ported here since
    # PipelineFormPage/PipelineDetailPage had no TOOLS-section locators yet.
    toolkits_section = LocatorDescriptor(
        testid="pipeline-tools-section",
        description=(
            "Pipeline TOOLS section container (PipelineToolsSection.jsx, EL-7159: read-only list of "
            "what the nodes use + MODULES; replaced the shared agent-toolkits-section)"
        ),
    )
    add_mcp_button = LocatorDescriptor(
        testid="agent-add-mcp-button",
        description='"+ MCP" button in the TOOLS section (ToolMenu.jsx)'
    )
    toolkit_card = LocatorDescriptor(
        testid="pipeline-tool-card",
        description=(
            "An attached toolkit/MCP card in the pipeline TOOLS section "
            "(PipelineToolCard.jsx; replaced the shared agent-toolkit-card)"
        ),
    )

    # Scoped sub-selectors for a specific attached card (ELITEA-2065) — each
    # is a raw testid selector, chained off a `toolkit_card`-scoped Locator
    # at the call site, never a free-floating page-level handle, per
    # `.agents/testing.md` § Locator policy's dynamic/scoped-selector
    # convention. `TOOLKIT_CARD_DELETE_BUTTON` is on-main (`ToolCard.jsx`,
    # already used by `AgentDetailPage.remove_toolkit`); the other two were
    # added this session (`BaseCardBody.jsx`/`EnhancedCardToolActions.jsx`,
    # on-`automation/testids` only — `EliteaAI/EliteaUI@c45f1611`).
    TOOLKIT_CARD_DELETE_BUTTON = '[data-testid="pipeline-tool-card-remove"]'
    TOOLKIT_CARD_TOOLS_TOGGLE = '[data-testid="pipeline-tool-card-show-tools"]'
    TOOLKIT_CARD_TOOL_ITEM = '[data-testid="toolkit-card-tool-item-{}"]'
    TOOLKIT_CARD_USED_BY = '[data-testid="pipeline-tool-card-used-by"]'

    # "+ Toolkit" button (ELITEA-2021). Testid already exists in the DOM on
    # `main` (ToolMenu.jsx) and is already a field on AgentDetailPage — only
    # missing here since PipelineDetailPage previously had no Toolkit-attach
    # field (only the sibling "+ MCP" button above).
    add_toolkit_button = LocatorDescriptor(
        testid="agent-add-toolkit-button",
        description='"+ Toolkit" button in the TOOLS section (ToolMenu.jsx)'
    )

    # "+ Agent" button (ELITEA-2038). Testid already exists in the DOM on
    # `main` (ToolMenu.jsx, same shared component — ported from
    # AgentDetailPage.add_agent_button) — only missing here since
    # PipelineDetailPage previously had no Agent-attach field.
    add_agent_button = LocatorDescriptor(
        testid="agent-add-agent-button",
        description='"+ Agent" button in the TOOLS section (ToolMenu.jsx)'
    )

    # "+ Pipeline" button (ELITEA-2064). Testid did NOT exist anywhere on this
    # element before this session (ToolMenu.jsx's Pipeline BaseBtn had zero
    # attributes beyond variant/startIcon/disabled/onClick) — added it this
    # session, naming mirrors the sibling agent-add-agent-button/
    # agent-add-toolkit-button/agent-add-mcp-button (same shared ToolMenu.jsx
    # component, same "agent-" prefix convention) —
    # EliteaAI/EliteaUI@e2130cf4 on `automation/testids`.
    add_pipeline_button = LocatorDescriptor(
        testid="agent-add-pipeline-button",
        description='"+ Pipeline" button in the TOOLS section (ToolMenu.jsx)'
    )

    # TOOLS section MODULES toggle switches (ELITEA-2059) — dynamic per module
    # key (e.g. "attachments", "data_analysis", "image_creation"). Same
    # `AgentInternalToolSwitch.jsx` testid/mechanism as
    # `AgentParticipantCanvasPage.TOOLS_TOGGLE` — ported here rather than
    # inherited since `PipelineDetailPage` has no common ancestor with
    # `AgentCanvasPage` (different route/hierarchy; same shared-component
    # duplication precedent as `toolkits_section`/`add_agent_button` above,
    # confirmed live: `ApplicationTools.jsx` renders it for pipelines too when
    # `isPipeline=true`, filtering `pipelineVisibleTools` to only the
    # `attachments` tool for this call site). Templated class-level constant
    # per .agents/testing.md's dynamic-testid convention.
    TOOLS_MODULE_TOGGLE = '[data-testid="agent-canvas-tools-toggle-{}"]'

    # General/Welcome/Chat-starters fields (ELITEA-2021). These testids exist
    # in the DOM on `main` already (shared AgentInput/ConversationStarters
    # components, confirmed via ELITEA-2021 AFS provenance check) but had no
    # LocatorDescriptor field on PipelineFormPage/PipelineDetailPage yet.
    welcome_message_input = LocatorDescriptor(
        testid="agent-welcome-message-input",
        description="Welcome message textarea (shared AgentInput.WelcomeMessageInput)"
    )

    conversation_starter_add_button = LocatorDescriptor(
        testid="agent-conversation-starter-add",
        description='"+ Starter" button (shared ConversationStarters component)'
    )

    conversation_starter_inputs = LocatorDescriptor(
        testid="agent-conversation-starter-input",
        description="Conversation starter textarea field(s)"
    )

    # "delete starter" button (ELITEA-2053). Testid added via add-data-testid
    # onto the shared ConversationStarters.jsx's delete BaseBtn
    # (EliteaAI/EliteaUI@63c96dd7) — reuses the `agent-` prefix convention
    # already established by every other testid on this same shared
    # component (`agent-conversation-starter-add`/`-input`/`-counter`/
    # `-expand`/`-dialog`), per the shared-component ruling
    # (`.agents/testing.md` § Locator policy).
    conversation_starter_delete_button = LocatorDescriptor(
        testid="agent-conversation-starter-delete",
        description='"delete starter" button next to each starter row (shared ConversationStarters component)'
    )

    # ADVANCED section Step limit (ELITEA-2021). Testid added via
    # add-data-testid onto ApplicationAdvanceSettings.jsx's optional
    # `stepLimitTestId` prop, wired only at PipelineConfigurationForm.jsx's
    # call site (canon #511 scope discipline — no Agent case exercises it).
    step_limit_input = LocatorDescriptor(
        testid="pipeline-step-limit-input",
        description="ADVANCED section Step limit numeric input"
    )

    # EDITOR NOTES section (ELITEA-2021). Testids added via add-data-testid
    # onto ApplicationEditorNotes.jsx's optional `sectionTestId`/
    # `notesInputTestId` props, wired only at PipelineConfigurationForm.jsx's
    # call site (same scope discipline as step_limit_input above).
    editor_notes_section = LocatorDescriptor(
        testid="pipeline-editor-notes-section",
        description="EDITOR NOTES accordion header"
    )

    editor_notes_input = LocatorDescriptor(
        testid="pipeline-editor-notes-input",
        description="EDITOR NOTES textarea"
    )

    # Scoped selector (inside the '+ MCP' popper) — same testid family as
    # AgentDetailPage.toolkit_search_input, per .agents/testing.md § Locator
    # policy (class-level constant for selectors used inside a parent locator).
    TOOLKIT_SEARCH_INPUT_SELECTOR = '[data-testid="toolkit-search-input"]'

    # Scoped selector (inside the '+ MCP' popper) — same `toolkit-menu-item`
    # testid every UnifiedDropdown popper row shares (see
    # components/mui.py Popper.select_menuitem_by_testid), per
    # .agents/testing.md § Locator policy (class-level constant for
    # selectors used inside a parent locator).
    TOOLKIT_MENU_ITEM_SELECTOR = '[data-testid="toolkit-menu-item"]'

    # Dynamic (runtime-parameterized) testid — the Input-mapping "Value"
    # field is one per tool parameter (e.g. RepoName, Question). Class-level
    # template constant per .agents/testing.md § Locator policy, formatted
    # with test-generated data only at the call site.
    MCP_NODE_INPUT_MAPPING_VALUE = '[data-testid="pipeline-mcp-node-input-mapping-value-{}"]'

    # Node-level project pickers (EL-7159, EliteaUI 359dcdb2): toolkits / MCPs /
    # agents / pipelines are now picked inside the node config panel
    # (ProjectToolkitPicker / ProjectAgentPicker). Menu rows carry
    # `{node-select-testid}-option`, the menu's search field `-menu-search`.
    AGENT_NODE_PICKER_OPTION = '[data-testid="pipeline-agent-node-agent-select-option"]'
    AGENT_NODE_PICKER_SEARCH = '[data-testid="pipeline-agent-node-agent-select-menu-search"]'
    MCP_NODE_PICKER_OPTION = '[data-testid="pipeline-mcp-node-toolkit-select-option"]'
    MCP_NODE_PICKER_SEARCH = '[data-testid="pipeline-mcp-node-toolkit-select-menu-search"]'
    MCP_NODE_PICKER_CREATE_NEW = '[data-testid="pipeline-mcp-node-toolkit-select-create-new"]'
    TOOLKIT_NODE_PICKER_OPTION = '[data-testid="pipeline-toolkit-node-toolkit-select-option"]'
    TOOLKIT_NODE_PICKER_SEARCH = '[data-testid="pipeline-toolkit-node-toolkit-select-menu-search"]'
    # Required input-mapping Value fields inside the node panel's Basic section
    # (ELITEA-1954 adjust: the 'Input mapping (required N)' heading no longer
    # renders in the panel layout; required params are listed directly under Basic).
    MCP_NODE_PANEL_BASIC_INPUT_MAPPING_VALUES = (
        '[data-testid="pipeline-node-panel-basic-section"] '
        '[data-testid^="pipeline-mcp-node-input-mapping-value-"]'
    )

    # Dynamic (runtime-parameterized) testids — one Value/Type select pair per
    # tool parameter (e.g. search_query, repo_name, max_count). Class-level
    # template constants per .agents/testing.md § Locator policy, formatted
    # with test-generated data only at the call site. Same mechanism as
    # MCP_NODE_INPUT_MAPPING_VALUE above, gated to nodeType==toolkit in
    # BaseToolNode.jsx (ELITEA-2010).
    TOOLKIT_NODE_INPUT_MAPPING_VALUE = '[data-testid="pipeline-toolkit-node-input-mapping-value-{}"]'
    # Panel layout (EL-7157/EL-7159, BaseToolNode.jsx): required params are listed under
    # Basic; optional ones are offered by the Advanced section's "add optional parameter" menu.
    TOOLKIT_NODE_PANEL_BASIC_INPUT_MAPPING_VALUES = (
        '[data-testid="pipeline-node-panel-basic-section"] '
        '[data-testid^="pipeline-toolkit-node-input-mapping-value-"]'
    )
    TOOLKIT_NODE_INPUT_MAPPING_VALUE_PREFIXED = '[data-testid^="pipeline-toolkit-node-input-mapping-value-"]'
    TOOLKIT_NODE_ADD_OPTIONAL_PARAMETER = '[data-testid="pipeline-toolkit-node-add-optional-parameter"]'
    TOOLKIT_NODE_OPTIONAL_PARAMETER_OPTIONS = '[data-testid^="pipeline-toolkit-node-optional-parameter-"]'
    TOOLKIT_NODE_INPUT_MAPPING_TYPE = '[data-testid="pipeline-toolkit-node-input-mapping-type-{}"]'

    NODE_PANEL_BASIC_SECTION = '[data-testid="pipeline-node-panel-basic-section"]'
    CHAT_ANSWER_TOOL_CHIP = '[data-testid="chat-answer-tool-chip"]'
    CHAT_ANSWER_THOUGHT_ACCORDION = '[data-testid="chat-answer-thought-accordion"]'

    # MCP node Input-mapping row Type select / Variable-mode Value select (ELITEA-2037 ext).
    # BaseToolNode.jsx gates typeTestIdPrefix to Toolkit nodes only, so DEV serves no testid
    # here. Row = the smallest div holding the parameter's display label AND exactly one Type
    # select; resolved inside the panel Basic section (see mcp_node_input_mapping_row_scope()).
    MCP_NODE_INPUT_MAPPING_TYPE_SELECT = ScopedLocator(
        xpath=(
            ".//div[.//span[normalize-space(text())='{}'] and count(.//*[@id='simple-select-Type'])=1]"
            "//*[@id='simple-select-Type']"
        ),
        suggested_testid="pipeline-mcp-node-input-mapping-type-{}",
        description=(
            "rungs 1-4 failed: MCP nodeType gets no typeTestIdPrefix on DEV and the MUI id "
            "simple-select-Type is duplicated per row; row scoped by its parameter label"
        ),
    )
    MCP_NODE_INPUT_MAPPING_VARIABLE_VALUE_SELECT = ScopedLocator(
        xpath=(
            ".//div[.//span[normalize-space(text())='{}'] and count(.//*[@id='simple-select-Type'])=1]"
            "//*[@role='combobox' and @id!='simple-select-Type']"
        ),
        suggested_testid="pipeline-mcp-node-input-mapping-value-select-{}",
        description=(
            "rungs 1-4 failed: Variable-mode Value select has no testid on DEV (id is "
            "'simple-select-[object Object]'); row scoped by its parameter label"
        ),
    )

    # Same mechanism, gated to nodeType==custom in DefaultNode.jsx (ELITEA-2036).
    CUSTOM_NODE_INPUT_MAPPING_VALUE = '[data-testid="pipeline-custom-node-input-mapping-value-{}"]'
    CUSTOM_NODE_INPUT_MAPPING_TYPE = '[data-testid="pipeline-custom-node-input-mapping-type-{}"]'

    # Same mechanism (ELITEA-2038) — Agent node's INPUT MAPPING only ever has
    # ONE key ("task"), but the class-level template constant is kept for
    # consistency with every other node type's Input-mapping fields and to
    # stay greppable by the coverage tooling.
    AGENT_NODE_INPUT_MAPPING_VALUE = '[data-testid="pipeline-agent-node-input-mapping-value-{}"]'
    # TASK text seeded by the parent/child state pipeline fixtures (data_fixtures.py, AGENT1 input_mapping).
    AGENT_NODE_FIXTURE_TASK = "Run the child pipeline and share state."
    AGENT_NODE_INPUT_MAPPING_TYPE = '[data-testid="pipeline-agent-node-input-mapping-type-{}"]'

    # Select-dropdown option pattern shared by Toolkit/Tool/Input/Output
    # selects (SingleSelectMenuItem.jsx: `select-option-{value}`) — confirmed
    # present and reliable per ELITEA-1954 AFS Concrete Handles.
    SELECT_OPTION = '[data-testid="select-option-{}"]'

    # Prefix-match variant of SELECT_OPTION for enumerating every option
    # currently rendered in an open Toolkit/Tool listbox — same testid
    # family (`select-option-{value}`), no value known up front. Still
    # testid-keyed, not a raw role/CSS selector.
    SELECT_OPTION_PREFIX = '[data-testid^="select-option-"]'

    # Canvas "+" Add Node trigger and its popup menu (ELITEA-2030). Testids
    # added via add-data-testid onto AddNodeMenu.jsx's IconButton and Menu —
    # this is app JSX we own, not a #579 third-party exception.
    add_node_button = LocatorDescriptor(
        testid="pipeline-add-node-button",
        description="Canvas '+' Add Node trigger button"
    )

    add_node_menu = LocatorDescriptor(
        testid="pipeline-add-node-menu",
        description="Add Node menu popup listing every node type"
    )

    # Empty-canvas state of a pipeline with no user node (FlowEmptyState.jsx) —
    # ELITEA-4714. END also vanishes from the canvas while it is shown.
    empty_state = LocatorDescriptor(
        testid="pipeline-empty-state",
        description="Empty-canvas card 'Start by adding your first node to the canvas!' (shown only while no node exists)"
    )

    empty_state_add_node_button = LocatorDescriptor(
        testid="pipeline-empty-state-add-node-button",
        description="'Add Node' button on the empty-canvas card — opens the node-type selector"
    )

    node_type_selector = LocatorDescriptor(
        testid="pipeline-node-type-selector",
        description="Node-type selector popup opened from the empty-state card's Add Node button"
    )

    connection_dropdown_menu = LocatorDescriptor(
        testid="pipeline-connection-dropdown-menu",
        description="Dropdown shown when an output-handle drag is released on empty canvas (ConnectionDropdown.jsx)"
    )

    connection_dropdown_create = LocatorDescriptor(
        testid="pipeline-connection-dropdown-create",
        description="'+ Create new node' entry of the connection dropdown"
    )

    # MUI Tooltip popper (no testid on DEV): `role=tooltip` is unique while a single hover is active.
    tooltip = LocatorDescriptor(
        role="tooltip",
        suggested_testid="pipeline-test-button-tooltip",
        description="Currently shown MUI tooltip (the Test Pipeline gate reason after hovering the disabled button)"
    )

    # Copy icons under an AI response in the embedded Test Pipeline chat (ELITEA-4756; same testids as
    # AgentDetailPage / ChatPage). Several messages may carry them; callers use the last (= latest response).
    chat_copy_markdown_button = LocatorDescriptor(
        testid="chat-copy-markdown-button",
        description="Copy-markdown icon under an AI response in the embedded chat.",
    )
    chat_copy_text_button = LocatorDescriptor(
        testid="chat-copy-text-button",
        description="Copy-text icon under an AI response in the embedded chat.",
    )

    # Per-node templated testid constants, scoped to one ReactFlow node wrapper (`rf__node-{id}`).
    NODE_ENTRYPOINT_BADGE = '[data-testid="rf__node-{}"] [data-testid="pipeline-node-entrypoint-badge"]'
    NODE_SUMMARY = '[data-testid="rf__node-{}"] [data-testid="pipeline-node-summary"]'
    NODE_SUMMARY_PRIMARY = '[data-testid="rf__node-{}"] [data-testid="pipeline-node-summary-primary"]'
    NODE_SUMMARY_SECONDARY = '[data-testid="rf__node-{}"] [data-testid="pipeline-node-summary-secondary"]'
    NODE_OUTPUT_HANDLE = '[data-testid="pipeline-node-add-from-output-{}-source"]'

    # View-only node cards (ELITEA-4715). Card testid is `pipeline-node-card-{id}`; END renders `pipeline-end-node`.
    NODE_CARD = '[data-testid="pipeline-node-card-{}"]'
    NODE_CARD_ANY = '[data-testid^="pipeline-node-card-"]'
    END_NODE = '[data-testid="pipeline-end-node"]'
    NODE_CARD_NAME = '[data-testid="rf__node-{}"] [data-testid="pipeline-node-name"]'
    NODE_CARD_TYPE = '[data-testid="rf__node-{}"] [data-testid="pipeline-node-type"]'
    NODE_PANEL = '[data-testid="pipeline-node-panel"]'
    NODE_ENTRYPOINT_BADGE_ANY = '[data-testid="pipeline-node-entrypoint-badge"]'
    NODE_PANEL_ENTRYPOINT_STATE = '[data-testid="pipeline-node-panel-entrypoint-state"]'

    # Node-panel YAML tab (ELITEA-4716 / ELITEA-4717) — all testids served by DEV.
    node_yaml_copied_message = LocatorDescriptor(
        xpath="//*[normalize-space(text())='Copied']",
        suggested_testid="pipeline-node-panel-yaml-copied-toast",
        description="rungs 1-4 failed: the 'Copied' confirmation after the node YAML copy has no testid/role",
    )
    NODE_PANEL_VIEW_FLOW = '[data-testid="pipeline-node-panel-view-flow"]'
    NODE_PANEL_VIEW_YAML = '[data-testid="pipeline-node-panel-view-yaml"]'
    NODE_PANEL_YAML = '[data-testid="pipeline-node-panel-yaml"]'
    NODE_PANEL_YAML_CONTENT = '[data-testid="pipeline-node-panel-yaml-content"]'
    NODE_PANEL_YAML_ERROR = '[data-testid="pipeline-node-panel-yaml-error"]'
    NODE_PANEL_YAML_COPY = '[data-testid="pipeline-node-panel-yaml-copy"]'
    NODE_YAML_LEAVE_DIALOG = '[data-testid="pipeline-node-yaml-leave-dialog"]'
    NODE_YAML_LEAVE_FIX = '[data-testid="pipeline-node-yaml-leave-fix"]'
    NODE_YAML_LEAVE_DISCARD = '[data-testid="pipeline-node-yaml-leave-discard"]'
    # Sanctioned #579 exception (third-party CodeMirror internals, scoped under the testid-bearing
    # `pipeline-node-panel-yaml` parent): search panel, its match highlights and replace buttons.
    CM_SEARCH_PANEL = ScopedLocator(
        css=".cm-search",
        suggested_testid="pipeline-node-yaml-search-panel",
        description="CodeMirror search panel (third-party internals, #579 exception); scope = node YAML editor",
    )
    CM_SEARCH_MATCH = ScopedLocator(
        css=".cm-searchMatch",
        suggested_testid="pipeline-node-yaml-search-match",
        description="CodeMirror match highlight (third-party internals, #579 exception); scope = node YAML editor",
    )
    CM_REPLACE_BUTTON = ScopedLocator(
        css='.cm-search button[name="replace"]',
        suggested_testid="pipeline-node-yaml-replace-button",
        description="CodeMirror replace button (third-party internals, #579 exception); scope = node YAML editor",
    )
    CM_REPLACE_ALL_BUTTON = ScopedLocator(
        css='.cm-search button[name="replaceAll"]',
        suggested_testid="pipeline-node-yaml-replace-all-button",
        description="CodeMirror replace-all button (third-party internals, #579 exception); scope = node YAML editor",
    )
    NODE_YAML_LINE_ITEM = ScopedLocator(
        css=".cm-line",
        suggested_testid="pipeline-node-yaml-line-item",
        description="CodeMirror line (third-party internals, #579 exception); scope = node YAML content",
    )
    NODE_YAML_LINE = ScopedLocator(
        css='.cm-line:has-text("{}")',
        suggested_testid="pipeline-node-yaml-line-{}",
        description="One CodeMirror line by text (has-text: lines are split into styled spans so text-is never matches; strict mode rejects ambiguity) — third-party internals, #579 exception; scope = YAML content",
    )
    # Any editable control inside one canvas node wrapper (scope = `rf__node-{id}` locator via .within()).
    NODE_EDITABLE_CONTROL = ScopedLocator(
        css='input, select, textarea, [contenteditable="true"]',
        suggested_testid="pipeline-node-editable-control",
        description="Any editable control; cards are view-only so the count inside a node wrapper must be 0",
    )
    # MUI FormHelperText of the panel Name field: no testid, generated id, MUI structural classes are banned.
    NODE_PANEL_NAME_ERROR = ScopedLocator(
        xpath=".//p[normalize-space(text())='Name is required']",
        suggested_testid="pipeline-node-panel-name-error",
        description="rungs 1-4 failed: MUI FormHelperText has no testid and only a generated id; scoped to the panel",
    )

    # Dynamic (runtime-parameterized) testid — one per node type rendered in
    # the Add Node menu, keyed by the INTERNAL type (FlowEditorConstants.
    # PipelineNodeTypes value, e.g. "llm", "hitl", "state_modifier"), not the
    # display label ("LLM", "Human-in-the-loop", "State modifier"). Class-
    # level template constant per .agents/testing.md § Locator policy.
    ADD_NODE_MENU_ITEM_BY_TYPE = '[data-testid="pipeline-add-node-menu-item-{}"]'

    # Per-node three-dot header menu button (NodeHeaderMenu -> DotMenu
    # id="node-menu" => `node-menu-menu-button`), scoped to one node via its
    # ReactFlow wrapper testid `rf__node-{id}` (same form as RF_NODE_TESTID).
    NODE_HEADER_MENU_BUTTON = '[data-testid="rf__node-{}"] [data-testid="node-menu-menu-button"]'

    # Prefix-match variant for enumerating every item currently rendered in
    # an open Add Node menu, in DOM order — same testid family, no type
    # known up front.
    ADD_NODE_MENU_ITEM_PREFIX = '[data-testid^="pipeline-add-node-menu-item-"]'

    # Display label (as ``add_node()`` callers pass it) -> internal type key.
    ADD_NODE_TYPE_BY_LABEL = {
        "Human-in-the-loop": "hitl",
        "State modifier": "state_modifier",
    }

    # The item's label <span>, resolved inside one menu item. DEV items render
    # the label plus a one-line description <span> (bodySmall) beneath it, so
    # an item's whole text_content() is "<label><description>" — read the label
    # span only (ELITEA-2030 / #2568). `MuiTypography-bodyMedium` is the design
    # system's typography VARIANT class (the description uses bodySmall), not a
    # generated `css-*` hash or a `Mui*-root` structural class.
    ADD_NODE_MENU_ITEM_LABEL = ScopedLocator(
        css="span.MuiTypography-bodyMedium",
        suggested_testid="pipeline-add-node-menu-item-label",
        description="Label span inside an Add Node menu item; sibling bodySmall span holds the description",
    )

    # ReactFlow edge groups — third-party library output (ELITEA-4714/4719). Declared at class level on the css
    # rung; the hint is the closest honest name should DEV ever render a testid on the edge group.
    canvas_edges = LocatorDescriptor(
        css=".react-flow__edge",
        suggested_testid="pipeline-canvas-edge",
        description="ReactFlow edge group <g class=react-flow__edge>; carries its own data-testid rf__edge-...",
    )

    # Generic "any canvas popup menu" check — shared DOM shape across two
    # distinct app components, each with its own real testid (not a raw
    # role/class selector): the Add Node menu above, and the ReactFlow
    # "create new node" context menu that can appear when a canvas
    # drag-connect misses its target handle (`pipeline-connection-dropdown
    # -menu`, ConnectionDropdown.jsx — testid added alongside the Add Node
    # menu's for the same ELITEA-2030/2031 pair of cases).
    POPUP_MENU_TESTIDS = (
        '[data-testid="pipeline-add-node-menu"], '
        '[data-testid="pipeline-connection-dropdown-menu"]'
    )

    # A "Type" select's (SYSTEM/TASK/CHAT HISTORY on the LLM node; each
    # Input-mapping row on the MCP/Toolkit node) option testid is
    # `select-option-{value}`, but `value` is NOT the display label —
    # FlowEditorConstants.agentTaskTypeOptions defines the raw lowercase
    # type ("fixed"/"fstring"/"variable"), not "Fixed"/"F-String"/"Variable".
    # Confirmed live (ELITEA-2004/ELITEA-2010 exploration) — reusing
    # SELECT_OPTION with the display label 404s. Callers pass the display
    # label (matching what get_*_type() reads back); this map translates.
    TYPE_OPTION_VALUE_BY_LABEL = {"Fixed": "fixed", "F-String": "fstring", "Variable": "variable"}

    # Run Details panel (RunStateNode/RunStateDialog — ELITEA-2450). Testids
    # added via add-data-testid onto app JSX we own, not a #579 exception.
    # The run node's clickable label above the Flow canvas — its accessible
    # name is the tooltip text ("View details"), NOT the visible label
    # ("Run N details"); locate by testid only, never by role/name.
    run_node_label = LocatorDescriptor(
        testid="pipeline-run-node-label",
        description="Run node's clickable label above the Flow canvas (opens Run Details panel)"
    )

    run_details_panel = LocatorDescriptor(
        testid="pipeline-run-details-panel",
        description="Run Details panel root (RunStateDialog content) — scope anchor for panel-internal locators"
    )

    run_details_header = LocatorDescriptor(
        testid="pipeline-run-details-header",
        description='Run Details panel header text ("Run N details")'
    )

    # Status badge: testid = stable identity, state read via the `data-status`
    # attribute mirroring RunStateDialog's `data.status` prop
    # (.agents/testing.md "testid = stable identity; state via data-*" ruling).
    run_details_status_badge = LocatorDescriptor(
        testid="pipeline-run-details-status-badge",
        description='Run Details panel status badge ("Completed"/etc.) — filter by data-status for state'
    )

    # Same-element conditional pair (Stop vs Delete IconButton, mutually
    # exclusive branches) — this AFS only exercises the Completed -> Delete
    # path, so only the Delete branch carries the testid (canon ruling #277
    # shape (a): only the used branch is named).
    run_details_delete_button = LocatorDescriptor(
        testid="pipeline-run-details-delete-button",
        description="Run Details panel delete-run icon button (Completed-status branch)"
    )

    run_details_close_button = LocatorDescriptor(
        testid="pipeline-run-details-close-button",
        description="Run Details panel close icon button"
    )

    # TEMPORARY FIX: testid removed in EliteaUI commit a638b586 (Aug 11)
    # Using CSS locator to target the parent Box that contains the label + node name
    # This matches the <Box sx={styles.timelineHeader}> element
    run_details_timeline_section = LocatorDescriptor(
        locator='[data-testid="pipeline-run-details-panel"] >> text="Timeline step:" >> xpath=..',
        description='Run Details panel "Timeline step" section (label + node id + stepper)'
    )

    # TEMPORARY FIX removed - now building locator directly in get_run_details_states_section_text()
    # Keeping this comment as placeholder for when testid is added
    # run_details_states_section = LocatorDescriptor(
    #     testid="pipeline-run-details-states-section",
    #     description='Run Details panel "States" section (per-variable accordion list)'
    # )

    # Multi-run history toggle (RunStateNodeGroup — ELITEA-2454). Renders
    # only when >1 run exists (`nodes.length > 1`), immediately before the
    # visible run-node label. Testid added via add-data-testid,
    # EliteaAI/EliteaUI@89282f5e (app JSX we own, not a #579 exception).
    run_node_history_button = LocatorDescriptor(
        testid="pipeline-run-node-history-button",
        description=(
            "Clock-icon toggle above the Flow canvas that opens the "
            "run-history menu (RunStateNodeGroup) — present only when >1 run exists"
        )
    )

    # Run Details panel — State Before/After per node (ELITEA-2452). Testids
    # added via add-data-testid, EliteaAI/EliteaUI@2b40e5a6 (app JSX we own,
    # not a #579 exception).

    # Dynamic (runtime-parameterized) testid — one per timeline stepper dot,
    # keyed by list INDEX (not node id — a looped pipeline could revisit the
    # same node id more than once in one timeline). Class-level template
    # constant per .agents/testing.md § Locator policy.
    RUN_DETAILS_TIMELINE_STEP = '[data-testid="pipeline-run-details-timeline-step-{}"]'

    # Visible node-name label rendered next to each timeline dot (EliteaUI PR #1585,
    # TimeLineStepName.jsx: Text.EllipsisTypography). Scoped to the dot; the label
    # container is the dot's preceding sibling inside the same MUI Step.
    RUN_DETAILS_TIMELINE_STEP_NAME = ScopedLocator(
        xpath="./preceding-sibling::*//div[normalize-space(text())!='']",
        suggested_testid="pipeline-run-details-timeline-step-name-{}",
        description=(
            "rungs 1-4 failed: step name text has no testid/role/label on DEV; "
            "scoped from the per-index dot testid to its preceding-sibling name container"
        ),
    )

    # Dynamic (runtime-parameterized) testid — one accordion-row header per
    # state variable in the STATES section.
    RUN_DETAILS_STATE_ROW = '[data-testid="pipeline-run-details-state-row-{}"]'

    # Dynamic (runtime-parameterized) testids — Before/After value boxes and
    # their fullscreen/expand icon buttons, one pair per state variable.
    RUN_DETAILS_STATE_VALUE_BEFORE = '[data-testid="pipeline-run-details-state-value-before-{}"]'
    RUN_DETAILS_STATE_VALUE_AFTER = '[data-testid="pipeline-run-details-state-value-after-{}"]'
    RUN_DETAILS_STATE_EXPAND_BEFORE = '[data-testid="pipeline-run-details-state-expand-before-{}"]'
    RUN_DETAILS_STATE_EXPAND_AFTER = '[data-testid="pipeline-run-details-state-expand-after-{}"]'

    # Run Details panel — Timeline Steps Display (ELITEA-2451). Testid added
    # via add-data-testid, EliteaAI/EliteaUI@95b1eada (app JSX we own, not a
    # #579 exception): the per-step HH:mm:ss Typography had no handle before.
    RUN_DETAILS_TIMELINE_TIMESTAMP = '[data-testid="pipeline-run-details-timeline-timestamp-{}"]'

    # No new testid needed for the entry count — a prefix-selector constant
    # over the ALREADY-EXISTING per-index dot testid (same mechanism as the
    # pre-existing CHAT_ATTACHMENT_CHIP_PREFIX precedent).
    RUN_DETAILS_TIMELINE_STEP_PREFIX = '[data-testid^="pipeline-run-details-timeline-step-"]'

    # Embedded-chat "Thought for N secs" trace: a nested child pipeline/agent renders as ONE
    # collapsible accordion keyed by its exact name (existing testids, shared SubAgentAccordion.jsx
    # -- same literals as AgentDetailPage, whose embedded chat is a distinct DOM scope).
    NESTED_AGENT_ACCORDION_SUMMARY = '[data-testid="chat-answer-nested-agent-accordion-summary-{}"]'
    NESTED_AGENT_ACCORDION_DETAILS = '[data-testid="chat-answer-nested-agent-accordion-details-{}"]'

    # Fullscreen value modal (PipelineStateViewModal.jsx) — feature-scoped
    # literal testids (single consumer, RunStateDialog.jsx).
    run_details_value_modal = LocatorDescriptor(
        testid="pipeline-run-details-value-modal",
        description="Fullscreen value modal root (opened by a Before/After expand icon)"
    )
    run_details_value_modal_header = LocatorDescriptor(
        testid="pipeline-run-details-value-modal-header",
        description="Fullscreen value modal heading (shows the variable name only, not Before/After)"
    )
    run_details_value_modal_close_button = LocatorDescriptor(
        testid="pipeline-run-details-value-modal-close-button",
        description="Fullscreen value modal close (X) button"
    )
    run_details_value_modal_content = LocatorDescriptor(
        testid="pipeline-run-details-value-modal-content",
        description="Fullscreen value modal body — the complete, unclipped JSON.stringify'd value"
    )

    def __init__(self, page: Page):
        super().__init__(page)

    # ------------------------------------------------------------------
    # Wait helpers
    # ------------------------------------------------------------------

    def wait_for_network(self, timeout: int = 15000) -> None:
        """Wait for network activity to settle.

        Overrides BasePage.wait_for_network to handle the pipeline detail page,
        which has persistent WebSocket connections (Vite HMR and app socket.io)
        that prevent networkidle from ever being reached.  The timeout is
        treated as a best-effort ceiling: if networkidle is not reached we log
        a debug message and continue, matching the strategy used by
        BasePage.navigate().

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        try:
            self.page.wait_for_load_state("networkidle", timeout=timeout)
        except Exception:
            logger.debug(
                "networkidle not reached on pipeline detail page "
                "(persistent WebSocket connections) — continuing"
            )

    # ------------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------------

    def navigate(self, pipeline_id: int):
        """Navigate to pipeline detail page and wait for load.

        Args:
            pipeline_id: The numeric pipeline ID.
        """
        super().navigate(f"/pipelines/all/{pipeline_id}?viewMode=owner")
        self.wait_for_detail_page_load()
        logger.info("Navigated to pipeline %d detail page", pipeline_id)

    # ------------------------------------------------------------------
    # Wait methods
    # ------------------------------------------------------------------

    def wait_for_detail_page_load(self, timeout: int = 15000):
        """Wait for the pipeline detail/edit page to fully load.

        Waits for URL to contain /pipelines/all/ (not /create), then
        waits for the Name input to have a non-empty value.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        # Wait for URL to move away from the create page to the detail page.
        # The create form's input#name already has a value after fill_form(),
        # so checking the input alone would false-positive on the create page.
        self.page.wait_for_function(
            """() => window.location.pathname.includes('/pipelines/all/')""",
            timeout=timeout,
        )
        # Wait for the Name input to have a non-empty value
        self.page.wait_for_function(
            """() => {
                const input = document.querySelector('input#name');
                return input && input.value.length > 0;
            }""",
            timeout=timeout,
        )
        logger.info("Pipeline detail page loaded")

    # ------------------------------------------------------------------
    # Pipeline info
    # ------------------------------------------------------------------

    def _reveal_information_section(self, timeout: int = 10000) -> None:
        """Make the left-column Information rows (Pipeline ID / Version ID) readable.

        Adjust (class A, UI drift): an open node side panel collapses the left
        configuration column (which hosts the Information accordion) and closing
        the panel leaves it collapsed. Close the node panel, then expand the
        left column if the Information section is still not rendered.
        Idempotent: a no-op when the section is already visible.
        """
        try:
            # Normal path: the accordion is (or is about to be) rendered.
            self.information_section.wait_for(state="visible", timeout=3000)
            return
        except PlaywrightTimeoutError:
            pass
        self.close_node_panel(timeout=timeout)
        # Closing the panel can leave the left column collapsed (the form is
        # unmounted, so the section never renders). Re-check with a short wait
        # first; click the bidirectional toggle only if it is still absent.
        try:
            self.information_section.wait_for(state="visible", timeout=2000)
            return
        except PlaywrightTimeoutError:
            self.config_panel_collapse_button.click(timeout=timeout)
        self.information_section.wait_for(state="visible", timeout=timeout)

    def get_pipeline_id(self) -> str:
        """Read the Pipeline ID from the Information section.

        Returns:
            Pipeline ID as string.
        """
        self._reveal_information_section()
        return self.copy_id_button.text_content().strip()

    def get_version_display(self) -> str:
        """Read the VERSION selector's currently displayed version name.

        Returns:
            Version name text (e.g. ``"base"``) as shown in the entity tab
            bar's VERSION combobox.
        """
        return (self.version_selector.text_content() or "").strip()

    # ------------------------------------------------------------------
    # Version management (Save As Version / VERSION selector, ELITEA-2002)
    #
    # Ports AgentDetailPage's proven method shapes onto the pipeline detail
    # page — same shared components (SaveNewVersionButton.jsx,
    # ApplicationVersionSelect.jsx, version.helpers.jsx's `version-option-{}`
    # mechanism), confirmed live end-to-end this session (2026-08-07).
    #
    # URL shape (confirmed live, differs slightly from the Agent case this
    # was ported from): navigating directly to a pipeline's detail page
    # (``navigate()``) resolves the "base" version WITHOUT a version-id path
    # segment (``/pipelines/all/{pipeline_id}?viewMode=owner``) — the app's
    # own default, not something a test can rely on reproducing after an
    # explicit switch. Creating a new version, or explicitly selecting ANY
    # version (including "base") from the open dropdown, always appends the
    # version-id path segment (``/pipelines/all/{pipeline_id}/{version_id}``).
    # So the durable cross-check is the version-ID VALUE (read via
    # ``copy_version_id_button``/``get_version_id()``), not the presence of
    # a path segment.
    # ------------------------------------------------------------------

    def get_version_id(self) -> str:
        """Read the Version ID from the Information section.

        Returns:
            Version ID as string (e.g. ``"8311"``).
        """
        self._reveal_information_section()
        return self.copy_version_id_button.text_content().strip()

    @action("Click the Information section's 'Show' link")
    def click_information_show_link(self, timeout: int = 10000) -> None:
        """Click the "Pipeline: Show" link and wait for its preview modal.

        Opens ``StyledShowContextModal`` (NOT a navigation — confirmed live,
        ELITEA-2056 exploration) rendering the pipeline's YAML as a Mermaid
        diagram via ``show_context_diagram_container``. Waits for the modal's
        diagram container only. The "diagram actually rendered" condition is
        deliberately NOT waited for here any more (#2366 repair, 2026-09-18):
        it is the case's own Step-9 observable, and product defect #2367
        (``DiagramOutput.jsx`` ``initialize({startOnLoad: true})`` +
        ``contentLoaded()`` → ``mermaid.run()`` re-scans this very container
        and, on a cold page, wipes the freshly rendered SVG and leaves
        Mermaid's "Syntax error in text" bomb) makes it fail on ~1 in 4 cold
        opens. Waiting for it inside this action surfaced that defect as a raw
        ``Locator.wait_for`` TimeoutError naming ".node" — an
        "element-not-found" that mis-attributed the failure (card #2366's own
        title). Callers assert the render via :meth:`get_diagram_nodes` /
        :meth:`get_diagram_error_icons` with retrying ``expect`` assertions
        that name the defect.

        Args:
            timeout: Maximum wait time in milliseconds for the diagram
                container to become visible.
        """
        self.information_show_link.click()
        self.show_context_diagram_container.wait_for(state="visible", timeout=timeout)
        logger.info("Information section 'Show' link opened the diagram preview modal")

    def get_diagram_nodes(self) -> Locator:
        """Return the Locator of Mermaid node elements (``<g class="node">``)
        rendered inside the Show-link preview modal — for retrying ``expect``
        assertions (``.first`` visible ⇔ at least one node rendered).

        Sanctioned #579 scoped raw handle (Mermaid.js-rendered SVG subtree
        under the ``chat-mermaid-diagram-svg-container`` testid parent), same
        shape as :meth:`get_diagram_node_count`.
        """
        return self.show_context_diagram_container.locator(self.MERMAID_NODE)

    def get_diagram_error_icons(self) -> Locator:
        """Return the Locator of Mermaid's error-diagram icon paths
        (``<path class="error-icon">``) inside the Show-link preview modal.

        Mermaid draws its "Syntax error in text" bomb into the SAME container
        the diagram renders into, so ``expect(...).to_have_count(0)`` on this
        Locator is the terminal "the diagram was not replaced by the bomb"
        check (product defect #2367). Sanctioned #579 scoped raw handle —
        third-party render node, scoped under the testid parent, cannot carry
        a testid.
        """
        return self.show_context_diagram_container.locator(self.MERMAID_ERROR_ICON)

    def get_diagram_node_count(self) -> int:
        """Return the number of Mermaid diagram node elements currently rendered
        inside the Show-link preview modal (mirrors ChatPage.get_diagram_node_count)."""
        return self.get_diagram_nodes().count()

    @action("Open the Create version dialog")
    def open_save_as_version_dialog(self, timeout: int = 10000):
        """Click "Save As Version" and wait for the "Create version" dialog.

        Uses ``save_as_version_button`` (inherited from PipelineFormPage).
        Split from :meth:`confirm_new_version` so callers can assert on
        the dialog's just-opened state (e.g. Save disabled while Name is
        empty) before typing a name.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Opening the Create version dialog")
        self.save_as_version_button.click()
        Dialog.wait_for(self.page, timeout=timeout)

    @action("Confirm the new pipeline version")
    def confirm_new_version(self, version_name: str, timeout: int = 10000):
        """Type the version name into the open "Create version" dialog and confirm.

        Call after :meth:`open_save_as_version_dialog`. Types via
        ``press_sequentially`` (MUI/React onChange requirement —
        `.claude/rules/mui-patterns.md`), clicks the dialog's Save button,
        waits for the dialog to close, and then waits for the page to
        CONVERGE on the new version via :data:`VERSION_CONVERGED_JS`: the
        VERSION trigger's text equals ``version_name`` AND the Information
        panel's ``copy-version-id`` is non-empty AND the URL's last path
        segment equals that id. The app also appends a transient
        ``isFromCreation=true`` query param that self-strips once the new
        version has loaded; this method does not assert on it directly.

        Why the Information-panel id has to be in the wait (issue #1893):
        neither the VERSION trigger nor the URL is backed by
        ``version_details``. ``ApplicationVersionSelect.jsx``'s
        ``isFromCreation`` branch takes the trigger's selected id straight
        from the route's version path param, synchronously; rendering its
        visible NAME then needs only Formik's ``versions`` array — a
        DIFFERENT field from ``version_details``, landing at a different
        time. Only ``copy-version-id`` is rendered from ``version_details``.
        So the trigger can already show the new name while the Information
        panel still renders the PREVIOUS version's id — measured ~660 ms.
        Waiting on the trigger text alone therefore returned inside that
        window, and the caller's next :meth:`get_version_id` read a stale
        value, so an ``old != new`` assertion compared an id with itself.

        Args:
            version_name: Name for the new version (e.g. ``"v1_test"``).
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Confirming new pipeline version: %r", version_name)

        self.create_version_name_input.click()
        self.create_version_name_input.press_sequentially(version_name, delay=50)

        self.create_version_save_button.click()
        Dialog.wait_for_hidden(self.page, timeout=timeout)

        self.page.wait_for_function(
            self.VERSION_CONVERGED_JS, arg=version_name, timeout=timeout
        )
        logger.info(
            "New pipeline version %r created — URL: %s", version_name, self.page.url
        )

    @action("Save current edits as a new pipeline version")
    def save_as_version(self, version_name: str, timeout: int = 10000):
        """Click "Save As Version", fill the Name field, and confirm.

        Convenience wrapper combining :meth:`open_save_as_version_dialog`
        and :meth:`confirm_new_version` for callers that don't need to
        assert on the dialog's intermediate state.

        Args:
            version_name: Name for the new version (e.g. ``"v1_test"``).
            timeout: Maximum wait time in milliseconds.
        """
        self.open_save_as_version_dialog(timeout=timeout)
        self.confirm_new_version(version_name, timeout=timeout)

    def open_version_selector(self, timeout: int = 10000):
        """Ensure the VERSION dropdown is OPEN, and confirm that it is.

        LOCATOR: clicks the ``agent-version-selector-trigger``
        ``LocatorDescriptor`` field, then waits on
        :attr:`VERSION_SELECTOR_COMBOBOX_EXPANDED` — the trigger's own
        ``aria-expanded="true"``.

        Two deliberate properties, both from the ELITEA-2063 repair
        (issue #2077; the pipelines half of the Agent-side #2052 fix, PR
        #2058):

        * **Post-condition, not fire-and-forget.** The click used to return
          with nothing checked, so "the dropdown did not open" surfaced
          later as an unrelated missing-option timeout. Now it fails here,
          naming the dropdown.
        * **Idempotent.** The trigger is clicked only while the dropdown is
          collapsed. Clicking it while the menu is already open cannot work
          by construction: MUI renders an invisible full-viewport
          ``MuiBackdrop-root`` over the page which intercepts the pointer
          event, so Playwright retries the click until it times out
          (``"<div class=MuiBackdrop-root …> from <div id=menu- …> subtree
          intercepts pointer events"``) — the exact signature of the GHA
          run 34331579791 failure. Re-using an already-open menu is the
          correct behaviour for a method whose contract is "the dropdown is
          open when I return", and it hides nothing:
          :meth:`close_versions_menu` — the method that closes THIS
          dropdown — now raises when it cannot close it.

        Args:
            timeout: Maximum wait time in milliseconds for the dropdown to
                report itself expanded.
        """
        expanded = self.page.locator(self.VERSION_SELECTOR_COMBOBOX_EXPANDED)
        if expanded.count() == 0:
            self.version_selector.click()
        expanded.wait_for(state="attached", timeout=timeout)

    def is_version_option_visible(self, version_name: str, timeout: int = 5000) -> bool:
        """Check whether a version is present in the open VERSION dropdown.

        LOCATOR: dynamic ``version-option-{version_name}`` testid (see
        ``VERSION_OPTION`` above) — call after ``open_version_selector()``.

        Args:
            version_name: Exact version name (e.g. ``"base"``).
            timeout: Maximum wait time in milliseconds.
        """
        option = self.page.locator(self.VERSION_OPTION.format(version_name))
        try:
            option.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False

    def close_versions_menu(self, timeout: int = 5000, attempts: int = 3):
        """Close the pipeline's VERSION dropdown and CONFIRM that it closed.

        LOCATOR: presses Escape on the first :attr:`VERSION_OPTION_ANY`
        option, then waits on BOTH
        :attr:`VERSION_SELECTOR_COMBOBOX_COLLAPSED` (the trigger's own
        ``aria-expanded="false"``) **and** zero :attr:`VERSION_OPTION_ANY`
        options remaining. The second term is not redundant:
        ``aria-expanded`` tracks React ``open`` state and flips BEFORE the
        ``MuiBackdrop-root`` unmounts at the end of the ``Grow`` exit
        transition, so on its own it is a leading indicator that leaves a
        ~200-300 ms window in which the backdrop still intercepts clicks.
        The options unmount with the Menu subtree, so their absence is what
        proves the backdrop is actually gone.

        This method used to be a bare ``page.keyboard.press("Escape")`` with
        nothing checked afterwards. That is issue #2077 / ELITEA-2063 — the
        pipelines half of the Agent-side #2052 defect, repaired here with
        the shape PR #2058 proved on
        :meth:`AgentDetailPage.close_version_selector`. The VERSION dropdown
        (``ApplicationVersionSelect.jsx:230``, ``testId=
        "agent-version-selector-trigger"``, shared by Pipelines / Agents /
        Skills) renders a search field:
        ``src/[fsd]/shared/ui/select/SingleSelectDropdown.jsx:40`` mounts it
        as ``<SimpleSearchBar onKeyDown={e => e.stopPropagation()} />``, and
        ``SimpleSearchBar`` autofocuses itself (``autoFocus = true`` plus a
        100 ms ``setTimeout`` re-focus) while its own handler turns Escape
        into "clear the search box" **before** calling that external
        ``onKeyDown``. So whenever focus sits in that search field the
        keydown is consumed and stopped: MUI's ``Modal`` never sees it and
        the menu stays open indefinitely. Verified live 2026-09-09 on the
        PIPELINE detail page (`/pipelines/all/9421`) — from that state two
        consecutive page-level Escapes left ``aria-expanded="true"`` with
        every option still rendered, so *retrying* a page-level Escape fixes
        nothing.

        Pressing Escape on an OPTION does work: ``Locator.press()`` focuses
        the element first, so the keydown originates on the ``MenuItem``
        inside the ``MenuList`` and reaches the ``Modal``'s handler
        (verified live in the same session, from the stuck state above —
        one press, menu closed, URL unchanged, no version selected). It is
        also what a real user does: keyboard focus is in the option list,
        not in a search box they never clicked.

        Failing to close is reported, never absorbed — and that holds on
        every path, because there is no early return: a successful exit
        always requires BOTH terms of the conjunction, whatever state the
        dropdown was in on entry. After *attempts* cycles this raises with
        the trigger's live ``aria-expanded`` value and the number of options
        still rendered, so a genuine "this menu can no longer be dismissed"
        product defect fails loudly here instead of resurfacing as an
        intercepted-click timeout in whatever the next step happens to be —
        which is exactly how it reached the nightly (GHA run 34331579791).

        All three call sites of this method drive this same VERSION dropdown
        (``test_pipeline_create_version.py:140``,
        ``test_pipeline_delete_version.py:93,156``), so the fix lands in
        place; both new arguments are defaulted and no caller changes.

        Args:
            timeout: Maximum wait time in milliseconds, per attempt, for the
                dropdown to report itself collapsed.
            attempts: Number of Escape cycles before giving up.

        Raises:
            AssertionError: if the VERSION dropdown is still expanded after
                *attempts* cycles.
        """
        from playwright.sync_api import expect

        collapsed = self.page.locator(self.VERSION_SELECTOR_COMBOBOX_COLLAPSED)
        options = self.page.locator(self.VERSION_OPTION_ANY)

        for attempt in range(1, attempts + 1):
            # Press ONLY while the dropdown still reports itself expanded.
            # There is deliberately no early `return` here: every path out of
            # this method goes through BOTH waits below, so the exit
            # condition is always the full conjunction and can never be
            # satisfied by `aria-expanded` alone.
            if collapsed.count() == 0:
                if options.count() > 0:
                    options.first.press("Escape")
                else:
                    # No option rendered to aim at (an empty or fully
                    # filtered list). Fall back to the page-level press
                    # rather than skip the close: it is the weaker signal,
                    # but the waits below are what decide whether it worked.
                    self.page.keyboard.press("Escape")
            # `aria-expanded` already "false" => the menu is closing or
            # closed. Do NOT press again: the option we would aim at is in a
            # detaching subtree, and `Locator.press()` on it either races the
            # unmount or blocks re-resolving a node on its way out. The
            # correct action in that window is to WAIT it out, which is what
            # the `to_have_count(0)` term below does.

            try:
                collapsed.wait_for(state="attached", timeout=timeout)
                expect(options).to_have_count(0, timeout=timeout)
                return
            except (PlaywrightTimeoutError, AssertionError):
                # `expect(...).to_have_count()` raises AssertionError on
                # timeout, `wait_for` raises PlaywrightTimeoutError; nothing
                # else in this block raises either.
                logger.warning(
                    "close_versions_menu: VERSION dropdown still open after "
                    "Escape (attempt %d/%d) — retrying",
                    attempt, attempts,
                )

        trigger_state = self.page.locator(
            self.VERSION_SELECTOR_COMBOBOX
        ).get_attribute("aria-expanded")
        raise AssertionError(
            f"close_versions_menu: the VERSION dropdown did not close after "
            f"{attempts} Escape attempts — its trigger still reports "
            f"aria-expanded={trigger_state!r} with {options.count()} "
            f"option(s) still rendered. While it stays open MUI's invisible "
            f"backdrop intercepts every pointer event on the page, so this "
            f"is reported here rather than left to surface as an unrelated "
            f"click timeout (issue #2077 / ELITEA-2063)."
        )

    @action("Select a version by name from the VERSION dropdown")
    def select_version_by_name(
        self, version_name: str, timeout: int = 10000, attempts: int = 2
    ) -> str:
        """Open the VERSION dropdown, click the named option, and wait for
        the VERSION trigger text, the Information panel's version-id, and
        the URL's version-id path segment to all converge on that version,
        returning its numeric id.

        Each attempt is a full select+reload CYCLE — mirrors
        ``AgentDetailPage.select_version_by_name()``'s proven shape (issue
        #614-style staleness workaround), NOT a simplified single-poll.
        Confirmed live (ELITEA-2002 implementation, 2026-08-07) that a
        single DOM-only poll is NOT sufficient here even though the wait
        condition checks THREE signals together: the VERSION trigger's text
        can flip to the target name a beat before the Information panel's
        version-id / URL catch up, and — critically — that panel/URL pair
        can be transiently self-consistent (equal to EACH OTHER) while both
        still show the PREVIOUS version's id, satisfying a same-value check
        without actually being on the target version yet. A single browser
        reload forces the Information panel and URL routing to both refetch
        fresh from the server, clearing that staleness (same reasoning as
        the Agent sibling, just triggered by a different flow — Save As
        Version / dropdown switch here, Publish there).

        Args:
            version_name: Exact version name to select, e.g. ``"base"``.
            timeout: Maximum wait time in milliseconds, per wait condition.
            attempts: Number of full select+reload cycles to try.

        Returns:
            The selected version's numeric id, read from the Information
            panel once trigger text / Information-panel id / URL agree
            AND survive a reload.

        Raises:
            AssertionError: if the three signals never converge (and stay
                converged post-reload) after ``attempts`` full cycles.
        """
        logger.info("Selecting pipeline version %r from the VERSION dropdown", version_name)

        # Shared with confirm_new_version() — see VERSION_CONVERGED_JS.
        version_id_matches_js = self.VERSION_CONVERGED_JS

        last_exc: Exception | None = None
        for attempt in range(1, attempts + 1):
            self.open_version_selector()
            option = self.page.locator(self.VERSION_OPTION.format(version_name))
            option.wait_for(state="visible", timeout=timeout)
            option.click()

            try:
                self.page.wait_for_function(
                    version_id_matches_js, arg=version_name, timeout=timeout
                )
            except Exception as exc:  # noqa: BLE001 - retried below, re-raised with context above
                last_exc = exc
                logger.warning(
                    "select_version_by_name: VERSION trigger/id/URL never "
                    "agreed on %r pre-reload (attempt %d/%d) — retrying",
                    version_name, attempt, attempts,
                )
                continue

            # Belt-and-braces: force a fresh server refetch — clears the
            # transient self-consistent-but-stale state described above.
            self.page.reload(wait_until="domcontentloaded")
            try:
                self.page.wait_for_function(
                    version_id_matches_js, arg=version_name, timeout=timeout
                )
            except Exception as exc:  # noqa: BLE001 - retried below, re-raised with context above
                last_exc = exc
                logger.warning(
                    "select_version_by_name: VERSION trigger/id/URL never "
                    "agreed on %r post-reload (attempt %d/%d) — retrying "
                    "the full select+reload cycle",
                    version_name, attempt, attempts,
                )
                continue

            selected_version_id = self.get_version_id()
            logger.info(
                "Pipeline version %r selected — id=%s (URL: %s)",
                version_name, selected_version_id, self.page.url,
            )
            return selected_version_id

        raise AssertionError(
            f"select_version_by_name: VERSION trigger/Information-panel id/"
            f"URL never converged on {version_name!r} after {attempts} full "
            f"select+reload attempts — last error: {last_exc}"
        )

    def get_version_option_count(self, version_name: str) -> int:
        """Count matching options for ``version_name`` in the open VERSION
        dropdown.

        Uses the same ``VERSION_OPTION`` dynamic-testid template as
        :meth:`is_version_option_visible` — call after
        :meth:`open_version_selector`. Distinct from
        ``is_version_option_visible`` (which WAITS for presence, i.e. is
        for asserting an option IS there): this reads the current count
        immediately, for asserting ABSENCE after a deletion — a deleted
        option never becomes visible, so waiting for it would just burn
        the whole timeout instead of failing fast.

        Args:
            version_name: Exact version name (e.g. ``"ver_to_delete"``).

        Returns:
            Number of matching options currently in the DOM (0 or 1).
        """
        return self.page.locator(self.VERSION_OPTION.format(version_name)).count()

    # ------------------------------------------------------------------
    # Version deletion (ELITEA-2003)
    # ------------------------------------------------------------------

    @action("Open the delete-version confirmation dialog via the three-dot menu")
    def open_delete_version_dialog(self, timeout: int = 10000):
        """Open the three-dot actions menu and click the VERSION-group
        "Delete" item, waiting for the confirmation dialog to appear.

        Split from :meth:`confirm_delete_version` so callers can assert on
        the dialog's just-opened state (e.g. the message text) before
        confirming — same split shape as
        :meth:`open_save_as_version_dialog`/:meth:`confirm_new_version`.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Opening the delete-version confirmation dialog")
        self.dismiss_banner_if_present()
        self.actions_menu_button.click()
        self.delete_version_menuitem.wait_for(state="visible", timeout=timeout)
        self.delete_version_menuitem.click()
        self.delete_confirm_dialog.wait_for(state="visible", timeout=timeout)

    @action("Confirm the pending pipeline version deletion")
    def confirm_delete_version(self, timeout: int = 10000):
        """Click the delete-confirm dialog's confirm button and wait for
        it to close.

        Call after :meth:`open_delete_version_dialog`. Note: confirming
        triggers a stale refetch of the just-deleted version's own
        endpoint (a transient, visible 400 — tracked as a known,
        non-blocking defect: EliteaAI/elitea-testing-public#1330) before
        the pipeline settles on "base" — see
        :meth:`wait_for_fallback_to_base`, which callers should use to
        wait out that settle rather than asserting immediately here.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Confirming pipeline version deletion")
        self.delete_confirm_button.click()
        self.delete_confirm_dialog.wait_for(state="hidden", timeout=timeout)
        logger.info("Pipeline version deletion confirmed")

    def wait_for_fallback_to_base(self, timeout: int = 10000) -> str:
        """Wait for the pipeline to fall back to displaying "base" after
        its currently open (non-base) version is deleted, then return
        base's version id.

        The fallback is asynchronous (see the known-defect note on
        :meth:`confirm_delete_version`). What this method actually does,
        in order: waits on an inline predicate for the VERSION selector
        trigger's text to become ``"base"`` — trigger text ONLY, NOT
        :data:`VERSION_CONVERGED_JS` — then calls :meth:`wait_for_network`,
        then performs a single :meth:`get_version_id` read of the
        Information panel.

        CAVEAT — this retains the PRE-FIX pattern that issue #1893 removed
        from :meth:`confirm_new_version`; it does NOT mirror that method's
        wait strategy any more. Both of its waits are structurally weak
        here:

        * the trigger text is not backed by ``version_details`` (see the
          :data:`VERSION_CONVERGED_JS` comment), so it can flip before the
          version data has loaded — precisely the signal #1893 proved
          insufficient; and
        * this class's :meth:`wait_for_network` override SWALLOWS its own
          timeout (best-effort ``networkidle``, logged at debug and
          ignored), and ``networkidle`` can in any case resolve in the dead
          gap between the delete request completing and the follow-up
          version GET being issued.

        So the :meth:`get_version_id` read below is structurally exposed to
        the same stale-read race #1893 fixed — it may return the DELETED
        version's id rather than base's.

        Left unfixed DELIBERATELY, not overlooked. Whether
        :data:`VERSION_CONVERGED_JS` transfers to the post-DELETION flow is
        not statically knowable: that predicate requires the URL's last
        path segment to equal the Formik-backed ``copy-version-id``, and
        nobody has verified live what the route becomes after a version is
        deleted — does it rewrite to base's version id, or drop the version
        segment entirely and leave a bare pipeline-id URL? Under the second
        shape the predicate could never be satisfied, trading a race for a
        hard hang. This needs live verification and is left for a follow-up
        card; an unverified behavioural change to a deletion flow would be
        worse than this note.

        Args:
            timeout: Maximum wait time in milliseconds.

        Returns:
            The version id read from the Information panel after the
            trigger flips to "base" — intended to be base's id, subject to
            the race described above.
        """
        self.page.wait_for_function(
            """() => {
                const el = document.querySelector('[data-testid="agent-version-selector-trigger"]');
                return !!el && el.innerText.trim() === 'base';
            }""",
            timeout=timeout,
        )
        self.wait_for_network(timeout=5000)
        logger.info("Pipeline fell back to 'base' — URL: %s", self.page.url)
        return self.get_version_id()

    # ------------------------------------------------------------------
    # Tabs
    # ------------------------------------------------------------------

    def click_configuration_tab(self, timeout: int = 10000):
        """Click the Configuration tab.

        Args:
            timeout: Maximum wait time for tab content to load.
        """
        logger.info("Clicking Configuration tab")
        self.dismiss_banner_if_present()
        self.configuration_tab.click()
        self.page.wait_for_timeout(1000)
        self.wait_for_network(timeout=timeout)
        logger.info("Configuration tab opened")

    def toggle_config_panel_collapse(self, timeout: int = 5000):
        """Click the left configuration panel's collapse/expand toggle button.

        One button, both directions (ELITEA-2072) — clicking it collapses
        the panel to a thin 28px strip if expanded, or restores it to 320px
        if collapsed.

        Args:
            timeout: Maximum wait time for the button to be actionable.
        """
        logger.info("Toggling configuration panel collapse state")
        self.config_panel_collapse_button.click(timeout=timeout)

    def get_config_panel_width(self, timeout: int = 5000) -> float:
        """Return the left configuration panel's current rendered width in px.

        Confirmed live (`GeneralFormPanel.jsx`): 320px expanded, 28px
        collapsed — a static (not layout-dependent) pair of values, but the
        test asserts the before/after relationship rather than hardcoding
        them, per the project's relative-assertion convention.

        Args:
            timeout: Maximum wait time for the panel to be actionable.
        """
        box = self.configuration_tab.bounding_box(timeout=timeout)
        return box["width"]

    def click_history_tab(self, timeout: int = 10000):
        """Click the History tab.

        Args:
            timeout: Maximum wait time for tab content to load.
        """
        logger.info("Clicking History tab")
        self.dismiss_banner_if_present()
        self.history_tab.click()
        self.page.wait_for_timeout(1000)
        self.wait_for_network(timeout=timeout)
        logger.info("History tab opened")

    def get_history_entries(self) -> list[str]:
        """Return the list of version entries visible on the History tab.

        History entries are typically shown as rows or cards with version
        names/timestamps.

        Returns:
            List of history entry text content.
        """
        entries = []

        # Try table rows first
        rows = self.page.locator("table tbody tr")
        if rows.count() > 0:
            for i in range(rows.count()):
                entries.append(rows.nth(i).text_content() or "")
            return entries

        # Try list items
        items = self.page.locator('[class*="version"], [class*="history"]')
        if items.count() > 0:
            for i in range(items.count()):
                entries.append(items.nth(i).text_content() or "")
            return entries

        return entries

    # ------------------------------------------------------------------
    # Actions menu
    # ------------------------------------------------------------------

    def open_actions_menu(self):
        """Open the three-dot actions menu on the pipeline detail page.

        Dismisses any banner overlay first, then clicks the three-dot menu
        button in the header bar. The three-dot button is the rightmost
        aria-haspopup button in the top header bar (y < 45px).

        LOCATOR: Pipeline page has a green + button in the flow editor
        that also has aria-haspopup="true", so we must find the correct
        button by position (rightmost in top 45px).
        """
        logger.info("Opening actions menu")
        self.dismiss_banner_if_present()
        self.page.wait_for_timeout(300)
        # The three-dot button is the rightmost button with
        # aria-haspopup in the top 45px of the page.
        self.page.evaluate("""() => {
            const buttons = document.querySelectorAll('button[aria-haspopup="true"]');
            let target = null;
            let maxX = -1;
            for (const btn of buttons) {
                const rect = btn.getBoundingClientRect();
                if (rect.y < 45 && rect.x > maxX) {
                    maxX = rect.x;
                    target = btn;
                }
            }
            if (target) target.click();
        }""")
        self.page.locator('[role="menu"]').wait_for(state="visible", timeout=5000)

    def delete_pipeline_via_menu(self, timeout: int = 10000):
        """Delete the current pipeline via the three-dot menu.

        Opens the menu, clicks "Delete pipeline", types the pipeline name
        into the confirmation dialog, and clicks Delete.

        Does NOT wait for the post-delete dashboard redirect — that redirect
        depends on the caller's ARRIVAL PATH, which this method does not
        control. EliteaUI redirects with `navigate(-1)` (React Router
        history-back, fired from the success toast's close), so it fires
        normally when the detail page was reached in-app (dashboard card
        click, or landing there after Save), and no-ops when the page was
        reached by a `page.goto()` deep link with no prior history entry
        (EliteaAI/elitea-testing-public#1332 — still OPEN). Callers choose
        their arrival path deliberately and assert/react to the redirect
        themselves (see `test_delete_pipeline_via_ui_menu`, ELITEA-2022,
        which arrives in-app and asserts the redirect hard).

        Args:
            timeout: Maximum wait time for delete operation.
        """
        logger.info("Deleting pipeline via menu")
        pipeline_name = self.get_name()

        self.open_actions_menu()
        # Wait for menu to fully render then click Delete pipeline
        self.page.get_by_role("menuitem", name="Delete pipeline").click()

        # Handle type-to-confirm dialog
        dialog = Dialog.wait_for(self.page, timeout=timeout)
        Dialog.type_to_confirm(dialog, pipeline_name)
        self.page.wait_for_timeout(300)
        Dialog.click_button(dialog, "Delete")
        # After the delete API response, networkidle fires. The SPA then
        # processes the response asynchronously and may start a client-side
        # navigation. A small wait here lets that navigation begin before
        # wait_for_network() so the latter catches it and waits for completion.
        self.page.wait_for_timeout(800)
        self.wait_for_network(timeout=timeout)
        logger.info("Pipeline deleted via menu")

    def export_pipeline_via_menu(self, timeout: int = 10000) -> bool:
        """Export the pipeline via the three-dot menu.

        Args:
            timeout: Maximum wait time for export action.

        Returns:
            True if the Export menu item was found and clicked.
        """
        logger.info("Exporting pipeline via menu")
        self.open_actions_menu()

        export_item = self.page.get_by_role("menuitem", name="Export")
        if export_item.count() == 0:
            logger.warning("Export menu item not found")
            return False

        export_item.click()
        self.page.wait_for_timeout(1000)
        self.wait_for_network(timeout=timeout)
        logger.info("Pipeline exported via menu")
        return True

    @action("Export pipeline via menu and capture the download")
    def export_pipeline_via_menu_and_download(self, timeout: int = 15000):
        """Export the current pipeline via the three-dot menu and return the download.

        Testid-based (``actions_menu_button``/``export_menuitem`` — both
        real, on-main testids, ELITEA-2012 AFS Concrete Handles), and
        captures the triggered download via ``page.expect_download()`` —
        unlike the pre-existing ``export_pipeline_via_menu`` (raw
        ``get_by_role("menuitem", name="Export")``, no download capture),
        which is left unmodified for its own caller
        (``test_pipeline_advanced.py``) per the additive-only contract.

        Args:
            timeout: Maximum wait time in milliseconds.

        Returns:
            The Playwright ``Download`` object for the exported
            ``.pipeline.md`` file.
        """
        logger.info("Exporting pipeline via menu (testid-based, download capture)")
        self.dismiss_banner_if_present()
        self.actions_menu_button.click()
        self.export_menuitem.wait_for(state="visible", timeout=timeout)
        with self.page.expect_download(timeout=timeout) as download_info:
            self.export_menuitem.click()
        download = download_info.value
        logger.info(
            "Pipeline exported — download suggested_filename=%s", download.suggested_filename,
        )
        return download

    # ------------------------------------------------------------------
    # Fork wizard (ELITEA-2051) — testid-based flow. Distinct from the
    # legacy `fork_pipeline_via_menu()` below (role/text-based, no wizard
    # support) — that method is left unmodified for its own callers per
    # the additive-only contract; these are the new testid-anchored methods
    # mirroring AgentDetailPage's Fork wizard methods (ELITEA-1893).
    # ------------------------------------------------------------------

    @action("Open Fork wizard menu")
    def open_fork_wizard_menu(self, timeout: int = 10000):
        """Open the three-dot actions menu (testid-based click) and wait
        for the VERSION-group "Fork" menuitem to become visible.

        Split from :meth:`confirm_fork` (mirrors AgentDetailPage's
        open_actions_menu()/fork_menuitem split) so callers can assert on
        the menu's just-opened state before clicking Fork.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Opening actions menu (testid-based) to reach Fork")
        self.dismiss_banner_if_present()
        self.actions_menu_button.click()
        self.actions_menu.wait_for(state="visible", timeout=timeout)
        self.fork_menuitem.wait_for(state="visible", timeout=timeout)

    @action("Open Fork wizard")
    def open_fork_wizard(self, timeout: int = 10000):
        """Click the VERSION-group "Fork" menuitem and wait for the Fork
        wizard's "Fork parameters" dialog to open.

        Call after :meth:`open_fork_wizard_menu`.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Clicking Fork menuitem")
        self.fork_menuitem.click()
        self.fork_wizard_dialog.wait_for(state="visible", timeout=timeout)
        logger.info("Fork wizard dialog visible")

    @action("Select Fork target project")
    def select_fork_target_project(self, project_id: int, timeout: int = 10000):
        """Open the Fork wizard's Project selector and pick a target project.

        LOCATOR: ``fork_project_select_trigger`` opens the dropdown; the
        option is resolved via the shared dynamic ``select-option-{id}``
        testid (``SELECT_OPTION`` — same template already used throughout
        this page for MUI single-select dropdowns).

        Args:
            project_id: Numeric id of the target project.
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Selecting Fork target project id=%d", project_id)
        self.fork_project_select_trigger.click()
        option = self.page.locator(self.SELECT_OPTION.format(project_id))
        option.wait_for(state="visible", timeout=timeout)
        option.click()
        logger.info("Fork target project id=%d selected", project_id)

    @action("Confirm Fork")
    def confirm_fork(self, timeout: int = 15000):
        """Click the Fork wizard's "Fork" confirm button.

        Waits for the dialog to re-render in place as the "Fork Complete"
        dialog (same ``ImportWizardModal`` container — its testid swaps
        once the fork operation succeeds; see class-level note on
        ``fork_wizard_dialog``/``fork_complete_dialog``).

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Confirming Fork")
        self.fork_confirm_button.click()
        self.fork_complete_dialog.wait_for(state="visible", timeout=timeout)
        logger.info("Fork Complete dialog visible")

    @action("Confirm Fork complete (Got it)")
    def confirm_fork_complete(self, timeout: int = 15000) -> int:
        """Click "Got it" on the Fork Complete dialog.

        Auto-navigates to the newly forked Pipeline's own detail page
        (inside the target project). Parses and returns the forked
        Pipeline's numeric ID from the resulting URL, then waits for the
        Information section's own Pipeline ID display to catch up — the
        "Got it" transition is a client-side SPA navigation (component
        stays mounted), so the ``copy-id`` testid can briefly still show
        the PREVIOUSLY-viewed pipeline's id/other stale text after the URL
        has already changed; callers reading ``get_pipeline_id()``
        immediately after this method would otherwise race that refetch
        (confirmed live, ELITEA-2051 implementer Phase 4).

        Args:
            timeout: Maximum wait time in milliseconds.

        Returns:
            The forked Pipeline's numeric ID.
        """
        self.fork_complete_got_it_button.click()
        self.page.wait_for_url(re.compile(r".*/pipelines/all/\d+"), timeout=timeout)
        self.wait_for_network(timeout=5000)

        match = re.search(r"/pipelines/all/(\d+)", self.page.url)
        if not match:
            raise ValueError(
                f"Could not parse forked Pipeline ID from URL: {self.page.url}"
            )
        forked_pipeline_id = int(match.group(1))
        from playwright.sync_api import expect

        expect(self.copy_id_button).to_have_text(
            str(forked_pipeline_id), timeout=timeout
        )
        logger.info(
            "Fork complete — navigated to forked pipeline id=%d (%s)",
            forked_pipeline_id, self.page.url,
        )
        return forked_pipeline_id

    def fork_pipeline_via_menu(self, timeout: int = 10000) -> bool:
        """Fork (duplicate) the pipeline via the three-dot menu.

        Args:
            timeout: Maximum wait time for fork action.

        Returns:
            True if the Fork menu item was found and clicked.
        """
        logger.info("Forking pipeline via menu")
        self.open_actions_menu()

        # May be "Fork", "Duplicate", or "Clone"
        for label in ("Fork", "Duplicate", "Clone"):
            item = self.page.get_by_role("menuitem", name=label)
            if item.count() > 0:
                item.click()
                self.page.wait_for_timeout(1000)
                self.wait_for_network(timeout=timeout)
                logger.info("Pipeline forked via menu (%s)", label)
                return True

        logger.warning("Fork/Duplicate menu item not found")
        return False

    def get_actions_menu_items(self) -> list[str]:
        """Open the three-dot menu and return all menu item labels.

        Returns:
            List of visible menu item text labels.
        """
        self.open_actions_menu()
        items = self.page.locator('[role="menuitem"]')
        labels = []
        for i in range(items.count()):
            text = items.nth(i).text_content() or ""
            if text.strip():
                labels.append(text.strip())
        # Close menu by pressing Escape
        self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(300)
        return labels

    # ------------------------------------------------------------------
    # YAML / Flow view toggle
    # ------------------------------------------------------------------

    def switch_to_flow_view(self):
        """Switch the pipeline editor to the visual Flow view."""
        if self.flow_view_button.is_visible():
            self.flow_view_button.click()
            self.page.wait_for_timeout(1000)

    def switch_to_yaml_view(self):
        """Switch the pipeline editor to the YAML text view."""
        if self.yaml_view_button.is_visible():
            self.yaml_view_button.click()
            self.page.wait_for_timeout(1000)

    def is_yaml_view_active(self) -> bool:
        """Check if the YAML editor view is currently active.

        The YAML view uses a CodeMirror editor (div.cm-editor).

        Returns:
            True if YAML view is active, False otherwise.
        """
        return self.page.locator("div.cm-editor").count() > 0

    def is_flow_view_active(self, timeout: int = 10000) -> bool:
        """Check if the Flow (ReactFlow canvas) view is currently active.

        Waits up to *timeout* ms for the ReactFlow canvas wrapper to appear
        before returning.  The FlowWrapper component is lazy-loaded, so it
        may not be mounted immediately after navigation.

        Args:
            timeout: Maximum time in milliseconds to wait for the canvas.

        Returns:
            True if Flow view is active, False otherwise.
        """
        try:
            self.canvas_wrapper.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return self.canvas_wrapper.count() > 0 and self.canvas_wrapper.is_visible()

    def get_yaml_content(self) -> str:
        """Read the YAML content from the CodeMirror editor.

        CodeMirror renders each line in a separate div.cm-line element.
        Using text_content() on the parent concatenates lines without
        newlines (and interleaves the gutter's line-number nodes before
        each line's actual text in DOM order — confirmed live, ELITEA-2079),
        so lines are read via YAML_LINE_SELECTOR (".cm-line"), scoped under
        the testid-anchored yaml_editor parent (sanctioned #579 exception —
        CodeMirror's per-line nodes are library-internal, not app JSX; see
        YAML_LINE_SELECTOR's docstring), and joined with newlines.

        Returns:
            The text content of the YAML editor with preserved line breaks.
        """
        self.yaml_editor.wait_for(state="visible", timeout=5000)
        lines = self.yaml_editor.locator(self.YAML_LINE_SELECTOR)
        line_count = lines.count()
        if line_count == 0:
            return self.yaml_editor.text_content() or ""
        return "\n".join(lines.nth(i).text_content() or "" for i in range(line_count))

    def get_yaml_gutter_line_numbers(self):
        """Return the CodeMirror line-number gutter locator.

        Scoped under the testid-anchored ``yaml_editor`` parent via
        ``YAML_GUTTER_LINE_SELECTOR`` (sanctioned #579 exception — see that
        constant's docstring). Callers use ``.count()`` / ``.nth(i)``.
        """
        return self.yaml_editor.locator(self.YAML_GUTTER_LINE_SELECTOR)

    def click_copy_yaml_button(self) -> None:
        """Click the "Copy yaml code to clipboard" icon button (YAML view only)."""
        self.copy_yaml_button.click()

    def edit_yaml_line(self, current_line_text: str, new_line_text: str) -> None:
        """Replace one line of the YAML CodeMirror editor with *new_line_text*.

        DECLARED IMPROVISATION (AFS ELITEA-2028, closely mirrors the
        lead-approved 2026-07-16 pattern in
        ``McpFormPage.fill_raw_json_line``, ``automation/pages/
        mcp_form_page.py:597``): the YAML editor's per-line
        ``<div class="cm-line">`` nodes are CodeMirror-internal render
        nodes, not app JSX — no testid can be placed on them (sanctioned
        #579 "third-party editor library internal render nodes"
        exception, ``.agents/testing.md`` § Locator policy). ``get_by_text
        ()`` scoped inside the testid-anchored ``yaml_editor`` parent
        ``LocatorDescriptor`` field is the sanctioned shape for this
        canon-gap; do not extend it to any handle that COULD carry a
        testid.

        Ambiguity caveat (confirmed live, AFS Concrete Handles):
        ``get_by_text(exact=True)`` matches by DOM/document order, not by
        node association. If more than one line in the document has
        identical (trimmed) text, ``.first`` resolves to whichever occurs
        earliest in the document — this method is not disambiguation-safe
        for a caller with multiple identical target lines in
        unpredictable order; know your document's ordering before relying
        on ``.first``.

        Args:
            current_line_text: Exact current (trimmed) text of the target
                line — no leading indentation, matching
                ``fill_raw_json_line``'s calling convention — used to
                locate the line's div via ``get_by_text(..., exact=True)``
                scoped inside the editor.
            new_line_text: Replacement text for the line, again without
                leading indentation — ``Home`` moves to the first
                non-whitespace character (confirmed live), so the line's
                existing indentation is preserved automatically.
        """
        line = self.yaml_editor.get_by_text(current_line_text, exact=True).first
        line.click()
        self.page.keyboard.press("Home")
        self.page.keyboard.press("Shift+End")
        self._wait_for_yaml_line_selection_applied(line)
        self.page.keyboard.type(new_line_text)
        self._wait_for_yaml_content_stable()

    def _wait_for_yaml_line_selection_applied(self, line_locator: Locator, timeout_ms: int = 10_000) -> None:
        """Wait until *line_locator*'s content is selected via ``Home``/``Shift+End``.

        Mirrors ``McpFormPage._wait_for_line_selection_applied`` (same
        CodeMirror per-line selection mechanics). Not extracted to a
        shared base — the two page objects share no common ancestor and
        this is only the second occurrence, below Hard Rule 7's
        third-repetition extraction threshold.
        """
        handle = line_locator.element_handle()
        self.page.wait_for_function(
            """(el) => {
                const trimmedLen = el.textContent.trim().length;
                const sel = window.getSelection();
                return trimmedLen === 0 || (sel && sel.toString().length === trimmedLen);
            }""",
            arg=handle,
            timeout=timeout_ms,
        )

    def _wait_for_yaml_content_stable(self, stable_duration_ms: int = 150, timeout_ms: int = 10_000) -> None:
        """Poll the YAML editor's ``text_content()`` until it stops changing.

        Mirrors ``McpFormPage._wait_for_text_content_stable`` — waits for
        the editor's rendered text to converge (typing + any CodeMirror
        formatting/re-render) rather than a fixed delay.
        """
        deadline = time.monotonic() + timeout_ms / 1000.0
        stable_duration = stable_duration_ms / 1000.0
        last_text = None
        stable_since = time.monotonic()
        while time.monotonic() < deadline:
            current_text = self.yaml_editor.text_content() or ""
            if current_text != last_text:
                last_text = current_text
                stable_since = time.monotonic()
            elif time.monotonic() - stable_since >= stable_duration:
                return
            time.sleep(0.05)
        raise TimeoutError(f"YAML editor text did not stabilise within {timeout_ms}ms (last: {last_text!r})")

    # ------------------------------------------------------------------
    # ReactFlow canvas — node management
    # ------------------------------------------------------------------

    def wait_for_canvas(self, timeout: int = 30000):
        """Wait for the ReactFlow canvas to be visible.

        The FlowWrapper component is lazy-loaded via React.lazy/Suspense, so
        it shows "Preparing the flow editor..." while the JS chunk is loading.
        This method first waits for that Suspense fallback to disappear, then
        waits for the ReactFlow wrapper element to become visible.

        Args:
            timeout: Maximum wait time in milliseconds. Default raised to
                30000ms to accommodate lazy-chunk loading time.
        """
        # Wait for the Suspense fallback text to disappear before checking
        # for the canvas, so we don't consume the full timeout on the spinner.
        try:
            self.page.locator('text="Preparing the flow editor..."').wait_for(
                state="hidden", timeout=timeout
            )
        except Exception:
            pass  # Fallback text was never shown or already gone

        self.canvas_wrapper.wait_for(state="visible", timeout=timeout)
        logger.info("ReactFlow canvas visible")

    def fit_canvas_view(self, timeout: int = 5000) -> None:
        """Click ReactFlow's own "Fit View" control to recenter/rescale the canvas.

        A node's lower rows (e.g. a Toolkit node's Input-mapping parameters,
        once expanded) can end up positioned directly under the canvas's own
        pinned bottom-left controls panel (live-confirmed, ELITEA-2010: a
        coordinate-based click on the intercepted Type select silently
        landed on the "Fit View" button instead of opening the target's
        dropdown — neither ``force=True`` nor ``evaluate("el => el.click()")``
        reach the real target once another element is genuinely on top of it
        on screen). Fit View reliably clears the overlap by
        repositioning/rescaling the flow to fit all nodes.

        #579 sanctioned exception (third-party widget subtree): the
        individual button is ReactFlow's own internal render
        (``react-flow__controls-fitview``, no app testid can be placed on
        it) — scoped to the real app testid ``canvas_controls`` parent per
        the discipline in ``.agents/testing.md`` § Locator policy.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        self.canvas_fit_view_button.click(timeout=timeout)
        self.page.wait_for_timeout(500)  # pan/zoom transition settle

    def zoom_in_canvas(self, timeout: int = 5000) -> None:
        """Click ReactFlow's own "Zoom In" control (canvas scale increases).

        Added for ELITEA-2019. Same #579 sanctioned exception and same
        ``canvas_controls``-scoped pattern as :meth:`fit_canvas_view` — the
        individual button is ReactFlow's own internal render
        (``@xyflow/react``'s ``Controls`` component, rendered directly by
        ``FlowEditor.jsx``; no app testid can be placed on it) — scoped to
        the real app testid ``canvas_controls`` parent.

        Deliberately NOT the same as the pre-existing raw ``zoom_in()``
        method near the bottom of this class (``self.page.locator(...)``,
        page-level, unscoped) — that method is tracked tech debt, not a
        pattern to extend.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        self.canvas_zoom_in_button.click(timeout=timeout)
        self.page.wait_for_timeout(300)  # zoom transition settle

    def zoom_out_canvas(self, timeout: int = 5000) -> None:
        """Click ReactFlow's own "Zoom Out" control (canvas scale decreases).

        Added for ELITEA-2019. Same #579 sanctioned exception and
        ``canvas_controls``-scoped pattern as :meth:`zoom_in_canvas` /
        :meth:`fit_canvas_view`. Confirmed live: this button becomes
        ``disabled`` once ReactFlow's default ``minZoom`` (``scale(0.1)``)
        is reached.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        self.canvas_zoom_out_button.click(timeout=timeout)
        self.page.wait_for_timeout(300)  # zoom transition settle

    def is_control_panel_fully_visible(self, timeout: int = 5000) -> bool:
        """Return True iff all 6 canvas control-panel buttons are visible.

        The panel (Pipelines Editor 2.0, EliteaAI/elitea_issues#7093/#7160) holds
        exactly: Zoom in, Zoom out, Fit view, Lock/Unlock canvas, Arrange and
        Minimap toggle — each a button with its own ``pipeline-canvas-*`` testid.
        (The former "Toggle cards size" control no longer exists.)

        Args:
            timeout: Maximum wait time per button, in milliseconds.

        Returns:
            True if every one of the 6 buttons is visible, False otherwise.
        """
        buttons = [
            self.canvas_zoom_in_button,
            self.canvas_zoom_out_button,
            self.canvas_fit_view_button,
            self.canvas_lock_button,
            self.canvas_arrange_button,
            self.canvas_minimap_toggle_button,
        ]
        for button in buttons:
            try:
                button.wait_for(state="visible", timeout=timeout)
            except Exception:
                return False
        return True

    def toggle_canvas_lock(self, timeout: int = 5000) -> None:
        """Click the canvas control panel's Lock/Unlock button.

        Locked ("Unlock canvas" tooltip, ``aria-pressed="true"``): nodes cannot
        be dragged or connected; pan/zoom still work. Unlocked ("Lock canvas",
        ``aria-pressed="false"``): normal editing. Fires zero network requests
        and zero console errors, same as the other canvas-viewport controls.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        self.canvas_lock_button.click(timeout=timeout)
        self.page.wait_for_timeout(300)  # state settle

    def is_canvas_locked(self) -> bool:
        """Return True while the canvas is locked (Lock button ``aria-pressed="true"``)."""
        return self.canvas_lock_button.get_attribute("aria-pressed") == "true"

    def get_node_canvas_position(self, node_id: str) -> dict:
        """Return the node's position in canvas space: on-screen bbox origin minus the viewport translate.

        Unlike :meth:`get_node_bounding_box` (screen space), this is unchanged by
        panning the viewport — it moves only when the node itself is repositioned.
        Needed for the Lock check: on a locked canvas ReactFlow drops the node's
        ``draggable``/``nopan`` classes, so a drag that starts on a node pans the
        viewport instead (screen position changes, canvas position does not).

        Returns:
            ``{"x": float, "y": float}`` in screen px at the current zoom.
        """
        box = self.get_node_bounding_box(node_id)
        transform = self.get_canvas_viewport_transform()
        return {"x": box["x"] - transform["tx"], "y": box["y"] - transform["ty"]}

    def arrange_canvas(self, orientation: str = "top_to_bottom", timeout: int = 5000) -> None:
        """Open the Arrange menu and pick an orientation.

        The Arrange control is a menu (not a single action): "Arrange top to
        bottom" / "Arrange left to right", with ``data-current="true"`` on the
        active orientation. Picking one recomputes node positions
        deterministically and re-fits the view.

        Args:
            orientation: ``"top_to_bottom"`` (DEV default) or ``"left_to_right"``.
            timeout: Maximum wait time in milliseconds.
        """
        items = {
            "top_to_bottom": self.canvas_arrange_top_to_bottom_item,
            "left_to_right": self.canvas_arrange_left_to_right_item,
        }
        if orientation not in items:
            raise ValueError(f"orientation must be one of {sorted(items)}, got {orientation!r}")
        self.canvas_arrange_button.click(timeout=timeout)
        items[orientation].click(timeout=timeout)
        self.page.wait_for_timeout(700)  # re-layout + fit-view transition settle

    def get_current_arrange_orientation(self, timeout: int = 5000) -> str:
        """Open the Arrange menu, read which orientation is marked current, close it.

        Returns:
            ``"top_to_bottom"`` or ``"left_to_right"`` (the item with ``data-current="true"``).
        """
        self.canvas_arrange_button.click(timeout=timeout)
        self.canvas_arrange_top_to_bottom_item.wait_for(state="visible", timeout=timeout)
        current = (
            "top_to_bottom"
            if self.canvas_arrange_top_to_bottom_item.get_attribute("data-current") == "true"
            else "left_to_right"
        )
        self.page.keyboard.press("Escape")
        self.canvas_arrange_top_to_bottom_item.wait_for(state="hidden", timeout=timeout)
        return current

    def toggle_canvas_minimap(self, timeout: int = 5000) -> None:
        """Click the Show/Hide minimap button in the canvas control panel."""
        self.canvas_minimap_toggle_button.click(timeout=timeout)

    def is_canvas_minimap_visible(self, timeout: int = 3000) -> bool:
        """Return True iff the minimap panel (``rf__minimap``) is currently rendered and visible."""
        try:
            self.canvas_minimap.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False

    def get_canvas_viewport_transform(self) -> dict:
        """Read the ReactFlow viewport's current CSS transform (translate + scale).

        Added for ELITEA-2019 — the ground-truth signal for both zoom and
        pan. #579 sanctioned exception (third-party widget subtree): reads
        the inline ``style`` attribute ReactFlow itself writes onto
        ``.react-flow__viewport`` (no app testid possible on a CSS transform
        value) — scoped under the real app testid ``canvas_wrapper``
        (``rf__wrapper``) parent, per the discipline in
        ``.agents/testing.md`` § Locator policy.

        Confirmed live shape (two independent sessions, two different
        viewport sizes): ``translate(<tx>px, <ty>px) scale(<s>)``.

        Returns:
            Dict with float keys ``tx``, ``ty``, ``scale``.

        Raises:
            ValueError: if the transform string doesn't match the expected
                ReactFlow shape (would indicate a library upgrade changed
                the inline-style format).
        """
        viewport = self.canvas_wrapper.locator(".react-flow__viewport")
        transform = viewport.get_attribute("style") or ""
        match = re.search(
            r"translate\(([-\d.]+)px,\s*([-\d.]+)px\)\s*scale\(([-\d.]+)\)", transform
        )
        if not match:
            raise ValueError(f"Unexpected ReactFlow viewport transform shape: {transform!r}")
        tx, ty, scale = match.groups()
        return {"tx": float(tx), "ty": float(ty), "scale": float(scale)}

    def ensure_full_cards(self, min_scale: float = 0.6) -> bool:
        """Zoom in to full cards ONLY if the canvas currently renders mini cards.

        ELITEA-2016: below ``MINI_CARD_ZOOM`` (0.6) card bodies are
        ``display:none``. When the scale is already >= *min_scale* this is a
        strict no-op (the view is left exactly as the caller arranged it, so
        specs that already fit the graph are unaffected).

        Returns:
            True if the view was changed (caller should :meth:`fit_canvas_view`
            afterwards to restore the whole-graph view), else False.
        """
        if self.get_canvas_viewport_transform()["scale"] >= min_scale:
            return False
        self.fit_canvas_view()
        self.zoom_in_until_full_cards(min_scale=min_scale)
        return True

    def restore_graph_view(self, changed: bool) -> None:
        """Re-fit the whole graph if :meth:`ensure_full_cards` changed the view."""
        if changed:
            self.fit_canvas_view()

    def zoom_in_until_full_cards(self, min_scale: float = 0.6, max_clicks: int = 10, timeout: int = 5000) -> dict:
        """Zoom In until the viewport scale reaches *min_scale* (cards render full size).

        Added for ELITEA-2057 (class D robustness). ``FlowEditor`` renders
        every card as a MINI card whenever the viewport zoom is below
        ``MINI_CARD_ZOOM`` (0.6, ``nodeCard.helpers.js isMiniCardZoom``)
        regardless of the expand-all state, and Fit View / Arrange
        all re-fit the view — on a small viewport that can
        land below 0.6, making an "expanded" card measure as mini. Reaching a
        scale >= *min_scale* is the precondition for measuring real card
        heights. Condition-driven: clicks only while the scale is short.

        Returns:
            The viewport transform dict (``tx``, ``ty``, ``scale``) reached.

        Raises:
            AssertionError: if *min_scale* is still not reached after *max_clicks*.
        """
        transform = self.get_canvas_viewport_transform()
        for _ in range(max_clicks):
            if transform["scale"] >= min_scale:
                break
            self.zoom_in_canvas(timeout=timeout)
            transform = self.get_canvas_viewport_transform()
        if transform["scale"] < min_scale:
            raise AssertionError(
                f"Zoom In x{max_clicks} left viewport scale at {transform['scale']:.3f}, below the required "
                f"{min_scale} — cards would still render as mini cards"
            )
        return transform

    def get_node_layout_height(self, node_id: str, timeout: int = 5000) -> float:
        """Return the node's height in unscaled (layout) px: on-screen height / viewport scale.

        Added for ELITEA-2057 so card heights measured at different zoom
        levels (the card-size toggle re-fits the view) are comparable.
        """
        box = self.get_node_bounding_box(node_id, timeout=timeout)
        return box["height"] / self.get_canvas_viewport_transform()["scale"]

    def get_node_bounding_box(self, node_id: str, timeout: int = 5000) -> dict:
        """Return the on-screen bounding box of the node with *node_id*.

        Added for ELITEA-2019 (public getter for zoom/pan proof — previously
        only used internally by :meth:`move_node`). Locates via the exact
        ``rf__node-{id}`` testid (:data:`RF_NODE_TESTID`, same #579-sanctioned
        ReactFlow-injected provenance already documented for
        :meth:`move_node`).

        Args:
            node_id: Internal id of the node (e.g. "Decision 1").
            timeout: Maximum wait time for the node to be visible.

        Returns:
            Dict with float keys ``x``, ``y``, ``width``, ``height``.

        Raises:
            ValueError: if the node's bounding box can't be resolved (e.g.
                the node isn't currently rendered).
        """
        node = self.page.locator(self.RF_NODE_TESTID.format(node_id))
        node.wait_for(state="visible", timeout=timeout)
        box = node.bounding_box()
        if not box:
            raise ValueError(f"Could not get bounding box for node {node_id!r}")
        return box

    def all_nodes_within_viewport(self, tolerance: float = 1.0) -> bool:
        """Return True iff every canvas node's bounding box is fully contained
        within the ``canvas_wrapper`` (``rf__wrapper``) bounding box.

        Added for ELITEA-2019 — the "all nodes visible" proof for Fit View,
        built entirely from existing/new testid-scoped handles
        (:meth:`get_node_ids`, :meth:`get_node_bounding_box`,
        ``canvas_wrapper``). *tolerance* absorbs sub-pixel rounding from
        ReactFlow's own fit computation (confirmed live: exact containment
        without tolerance already held on the pipelines probed this
        session, but a fixed tolerance keeps this robust for other layouts).

        Args:
            tolerance: Pixels of slack allowed on each edge.

        Returns:
            True if every node is fully contained, False otherwise.
        """
        wrapper_box = self.canvas_wrapper.bounding_box()
        if not wrapper_box:
            raise ValueError("Could not get bounding box for canvas_wrapper")
        wrapper_left = wrapper_box["x"] - tolerance
        wrapper_top = wrapper_box["y"] - tolerance
        wrapper_right = wrapper_box["x"] + wrapper_box["width"] + tolerance
        wrapper_bottom = wrapper_box["y"] + wrapper_box["height"] + tolerance

        for node_id in self.get_node_ids():
            node_box = self.get_node_bounding_box(node_id)
            if (
                node_box["x"] < wrapper_left
                or node_box["y"] < wrapper_top
                or node_box["x"] + node_box["width"] > wrapper_right
                or node_box["y"] + node_box["height"] > wrapper_bottom
            ):
                return False
        return True

    def pan_canvas(self, dx: int, dy: int, timeout: int = 5000) -> None:
        """Drag the empty canvas pane by (*dx*, *dy*) screen pixels to pan the viewport.

        Added for ELITEA-2019. #579 sanctioned exception (third-party widget
        subtree): drags via ``.react-flow__pane`` (ReactFlow's own internal
        pan-drag target, no app testid can be placed on it) — scoped under
        the real app testid ``canvas_wrapper`` (``rf__wrapper``) parent, per
        the discipline in ``.agents/testing.md`` § Locator policy. This is a
        NEW method, distinct from the pre-existing raw ``_deselect_all()``
        (which also uses ``.react-flow__pane`` but unscoped, page-level, and
        for a click, not a drag) — tracked tech debt, not extended here.

        Starts the drag 15% inset from the pane's top-left corner — empty of
        nodes after a Fit View (ReactFlow's own fit computation leaves
        margin at the edges; confirmed live on a 5-node pipeline). Uses REAL
        ``page.mouse`` events (same technique as the existing
        :meth:`move_node`/:meth:`connect_nodes`) — confirmed live that
        JS-dispatched synthetic ``PointerEvent``s do NOT pan the canvas at
        all (untrusted events, ReactFlow's drag handler ignores them); only
        genuine mouse input works.

        Args:
            dx: Horizontal pan offset in pixels (positive = drag right).
            dy: Vertical pan offset in pixels (positive = drag down).
            timeout: Maximum wait time for the pane to be visible.

        Raises:
            ValueError: if the pane's bounding box can't be resolved.
        """
        pane = self.canvas_wrapper.locator(".react-flow__pane")
        pane.wait_for(state="visible", timeout=timeout)
        box = pane.bounding_box()
        if not box:
            raise ValueError("Could not get bounding box for canvas pane")
        sx = box["x"] + box["width"] * 0.15
        sy = box["y"] + box["height"] * 0.15

        self.page.mouse.move(sx, sy)
        self.page.wait_for_timeout(100)
        self.page.mouse.down()
        self.page.wait_for_timeout(100)

        steps = 15
        for i in range(1, steps + 1):
            self.page.mouse.move(sx + dx * i / steps, sy + dy * i / steps)
            self.page.wait_for_timeout(30)

        self.page.mouse.up()
        self.page.wait_for_timeout(300)
        logger.info("Panned canvas by (%d, %d)", dx, dy)

    def add_node(self, node_type: str, timeout: int = 5000):
        """Add a node to the canvas via the + button menu.

        Available node types: Agent, Code, Custom, Decision, Human-in-the-loop,
        LLM, MCP, Printer, Router, State modifier, Toolkit.

        Note: For wait_for_node_on_canvas, use the internal type name:
        - "Human-in-the-loop" → pass "hitl" to wait_for_node_on_canvas
        - All other types: lowercase display name (e.g. "llm", "code")

        Args:
            node_type: Display name of the node type to add.
            timeout: Maximum wait time for menu to appear.
        """
        logger.info("Adding node: %s", node_type)
        # Display label -> internal type key rendered in the item's testid.
        type_key = self.ADD_NODE_TYPE_BY_LABEL.get(node_type, node_type.lower())
        menu_item = self.page.locator(self.ADD_NODE_MENU_ITEM_BY_TYPE.format(type_key))
        # Open the menu with a bounded retry: right after a save the canvas
        # re-renders and can swallow the click or close the menu again.
        for attempt in range(3):
            self.add_node_button.click()
            try:
                menu_item.wait_for(state="visible", timeout=3000)
                break
            except PlaywrightTimeoutError:
                if attempt == 2:
                    raise
                self.page.wait_for_timeout(500)
        try:
            menu_item.click(timeout=timeout)
        except PlaywrightTimeoutError:
            # The canvas re-rendered mid-click and detached the menu item (flake
            # also seen on base). Reopen the menu if it closed, then click again.
            if not menu_item.is_visible():
                self.add_node_button.click()
                menu_item.wait_for(state="visible", timeout=timeout)
            menu_item.click(timeout=timeout)
        self.page.wait_for_timeout(1000)
        logger.info("Added node: %s", node_type)

    def get_add_node_menu_items(self, timeout: int = 5000) -> list[str]:
        """Open the Add Node menu and return every item's visible label.

        Leaves the menu OPEN for the caller to either select an item (via
        :meth:`select_add_node_menu_item`) or dismiss it (Escape / click
        outside) — this is an inspect-then-decide flow that ``add_node()``
        itself can't serve since that method opens AND selects in one call.

        Duplicates ``add_node()``'s own "+ button click, wait 300ms" open
        sequence rather than extracting a shared private helper — this is
        only the second occurrence, below the third-repetition extraction
        threshold this codebase already applies elsewhere (see
        ``_wait_for_yaml_line_selection_applied``'s docstring).

        Testid-based (ELITEA-2030): ``add_node_button``/``add_node_menu``
        LocatorDescriptor fields plus the ``ADD_NODE_MENU_ITEM_PREFIX``
        template constant, added to AddNodeMenu.jsx via ``add-data-testid``
        — replaces the earlier ``button.MuiIconButton-colorPrimary`` /
        ``get_by_role("menuitem")`` raw handles this test's AFS had flagged
        as a "testid gap, not blocking"; the gap is closed, not waived.

        Args:
            timeout: Maximum wait time for the menu items to be visible.

        Returns:
            List of menu item label texts, in DOM order.
        """
        self.add_node_button.click()
        self.page.wait_for_timeout(300)

        items = self.page.locator(self.ADD_NODE_MENU_ITEM_PREFIX)
        items.first.wait_for(state="visible", timeout=timeout)
        count = items.count()
        return [
            (self.ADD_NODE_MENU_ITEM_LABEL.within(items.nth(i)).text_content() or "").strip() for i in range(count)
        ]

    def select_add_node_menu_item(self, node_type: str, timeout: int = 5000) -> None:
        """Click a node type in an ALREADY-OPEN Add Node menu.

        Companion to :meth:`get_add_node_menu_items` — use when the menu was
        opened via that method (to inspect labels first). For the common
        "just add this node type" case, prefer :meth:`add_node`.

        Testid-based (ELITEA-2030): uses ``ADD_NODE_MENU_ITEM_BY_TYPE``,
        keyed by the item's INTERNAL type (e.g. "llm", "hitl",
        "state_modifier" — FlowEditorConstants.PipelineNodeTypes value),
        NOT the display label ``add_node()`` takes ("LLM",
        "Human-in-the-loop", "State modifier"). Deliberately different
        contract from :meth:`add_node` — the testid AddNodeMenu.jsx renders
        is keyed by the internal type, not the label.

        Args:
            node_type: Internal node-type key of the item to click (e.g.
                "llm", not "LLM").
            timeout: Maximum wait time for the item to be clickable.
        """
        menu_item = self.page.locator(self.ADD_NODE_MENU_ITEM_BY_TYPE.format(node_type))
        menu_item.wait_for(state="visible", timeout=timeout)
        menu_item.click()
        self.page.wait_for_timeout(1000)

    def expect_add_node_menu_item_absent(self, node_type: str, timeout: int = 5000) -> None:
        """Assert a node type is NOT offered in an ALREADY-OPEN Add Node menu.

        Exists for the EL-6616 deprecation absence check (ELITEA-2030,
        #2317): EliteaAI/EliteaUI@0cd5e792 hides the ``Custom`` node from the
        picker by adding it to ``DeprecatedNodes``, so the case now asserts
        the ``pipeline-add-node-menu-item-custom`` item renders zero times —
        a first-class, test-enforced observable that goes red if the UI team
        ever restores the item.

        Ordering contract (load-bearing, mirrors ``test_agent_back_navigation``
        / `.agents/testing.md` § EL-6460): call this only AFTER a positive
        check has proven the menu is open (e.g. after
        :meth:`get_add_node_menu_items` returned the expected list) —
        ``to_have_count(0)`` on its own is satisfied by a menu that has not
        rendered yet.

        Locator: the existing class-level ``ADD_NODE_MENU_ITEM_BY_TYPE``
        templated-testid constant, per `.agents/testing.md` § Locator policy
        (dynamic testids) — no new LocatorDescriptor field, no new testid.

        Args:
            node_type: Internal node-type key that must be absent (e.g.
                "custom" — FlowEditorConstants.PipelineNodeTypes value, not
                the display label).
            timeout: Maximum wait time for the count-0 assertion to settle.
        """
        from playwright.sync_api import expect

        expect(self.page.locator(self.ADD_NODE_MENU_ITEM_BY_TYPE.format(node_type))).to_have_count(
            0, timeout=timeout
        )

    def is_popup_menu_visible(self) -> bool:
        """Return whether either canvas popup menu is currently rendered.

        Generic check — shared DOM shape for both the Add Node menu (ELITEA-
        2030's Escape-dismiss assertion) and the ReactFlow "create new node"
        context menu that can appear when a canvas drag-connect misses its
        target handle (ELITEA-2031's post-drag assertion, mirroring the
        same check :meth:`connect_nodes` already uses internally to
        auto-dismiss it). Testid-based via ``POPUP_MENU_TESTIDS`` (both
        ``pipeline-add-node-menu`` and ``pipeline-connection-dropdown-menu``
        real app testids), not a raw ``[role="menu"]`` selector.

        Returns:
            True if either popup menu's testid is present in the DOM.
        """
        return self.page.locator(self.POPUP_MENU_TESTIDS).count() > 0

    def wait_for_popup_menu_hidden(self, timeout: int = 5000) -> None:
        """Wait (polling) until neither canvas popup menu remains in the DOM.

        Use after dismissing a menu (Escape / click-outside) instead of an
        instant :meth:`is_popup_menu_visible` check — the menu's close
        animation can leave it mounted-but-fading for a short window, so an
        instant check can false-negative by firing before the unmount
        completes. Testid-based via ``POPUP_MENU_TESTIDS`` — see
        :meth:`is_popup_menu_visible`.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        from playwright.sync_api import expect

        expect(self.page.locator(self.POPUP_MENU_TESTIDS)).to_have_count(0, timeout=timeout)

    def get_node_count(self) -> int:
        """Return the number of nodes on the canvas.

        Returns:
            Count of .react-flow__node elements.
        """
        return self.page.locator(".react-flow__node").count()

    def wait_for_node_count(self, expected_count: int, timeout: int = 10000) -> None:
        """Poll (not an instant read) until the canvas has exactly *expected_count* nodes.

        Added for ELITEA-2033 (adding two same-type nodes in a row, where
        ``wait_for_node_on_canvas()``'s ``.first`` match can't distinguish
        "still just the first one" from "the second one arrived"). Keeps the
        raw ``.react-flow__node`` handle inside the page object — same
        sanctioned ReactFlow-internal handle :meth:`get_node_count` already
        uses — rather than a spec file constructing its own locator.

        Args:
            expected_count: The exact node count to wait for.
            timeout: Maximum wait time in milliseconds.
        """
        from playwright.sync_api import expect

        expect(self.page.locator(".react-flow__node")).to_have_count(expected_count, timeout=timeout)

    # ReactFlow assigns each node's default display-name prefix per node TYPE
    # (e.g. an LLM node is labelled "LLM 1", "LLM 2", ...), and that label is
    # what its `rf__node-{label}` testid is built from (ReactFlow's own testid
    # convention — sanctioned #579 third-party-widget exception, library-
    # injected, not app-authored). Casing is app-assigned and NOT a mechanical
    # transform of `node_type` (acronym types are upper-cased, word types are
    # title-cased) — confirmed live across this suite's per-node-type AFS's:
    # LLM (ELITEA-2004/2002), HITL (ELITEA-2014), MCP (ELITEA-1954/2037),
    # Router (ELITEA-2033), Decision (ELITEA-2034), Toolkit (ELITEA-2010).
    NODE_TYPE_DISPLAY_PREFIX = {
        "llm": "LLM",
        "code": "Code",
        "hitl": "HITL",
        "mcp": "MCP",
        "router": "Router",
        "decision": "Decision",
        "toolkit": "Toolkit",
        "printer": "Printer",
        "state_modifier": "StateModifier",
    }
    RF_NODE_TESTID_PREFIX = '[data-testid^="rf__node-{}"]'
    # Exact-id sibling of RF_NODE_TESTID_PREFIX — for callers that already
    # hold a specific node's internal id (e.g. from wait_for_node_on_canvas())
    # and need to re-locate that SAME node, not "any node of this type".
    # Same ReactFlow-injected `rf__node-{id}` testid, same #579 provenance.
    RF_NODE_TESTID = '[data-testid="rf__node-{}"]'
    # Node header name label (double-click to rename). Rung 1: DEV serves this testid
    # (NodeCardHeader.jsx). Replaces the `.MuiTypography-labelMedium` `.first` pick, which
    # on Printer cards now matches a different label before the name.
    NODE_NAME_TESTID = '[data-testid="pipeline-node-name"]'

    def wait_for_node_type_count(
        self, node_type: str, expected_count: int, timeout: int = 10000
    ) -> None:
        """Poll until the canvas has exactly *expected_count* nodes of *node_type*.

        Added for ELITEA-2002. Unlike :meth:`wait_for_node_count` (which
        counts EVERY ``.react-flow__node``), this scopes to a single node
        TYPE — the correct handle for "how many nodes of THIS type are on
        canvas", needed because ReactFlow always renders a synthetic END node
        (confirmed live: a fresh zero-configured-node pipeline from
        ``PipelineAPI.create_pipeline()`` shows one ``.react-flow__node``
        for END before any node is ever added), so
        :meth:`wait_for_node_count`'s total would be off-by-one for any
        type-specific "how many LLM nodes" check.

        Locates via the ``rf__node-{display_prefix}`` testid PREFIX
        (:data:`RF_NODE_TESTID_PREFIX`, ``starts_with`` match — the AFS's
        recommended handle, ``[data-testid^="rf__node-LLM"]`` for LLM), not
        the ``.react-flow__node-{css_type}`` CSS class: the testid is
        available (sanctioned #579 exception — library-injected DOM, not
        app-authored, but still exposed as ``data-testid``) and a raw CSS
        class is not the correct rung when a testid can be used. Scoped
        under the testid-anchored ``canvas_wrapper`` (``rf__wrapper``)
        parent, per the exception's discipline — not a free-floating
        page-level handle. A numeric suffix (``LLM 1`` vs ``LLM 2``) is
        assigned by the app, hence the prefix match rather than an exact id.

        Args:
            node_type: The node type name (case-insensitive), e.g. "llm".
                Must be a key of :data:`NODE_TYPE_DISPLAY_PREFIX` — raises
                ``ValueError`` for an unconfirmed type rather than guessing
                a display-name casing that could silently locate nothing.
            expected_count: The exact count to wait for.
            timeout: Maximum wait time in milliseconds.
        """
        from playwright.sync_api import expect

        display_prefix = self.NODE_TYPE_DISPLAY_PREFIX.get(node_type.lower())
        if display_prefix is None:
            raise ValueError(
                f"wait_for_node_type_count: no confirmed rf__node-* testid "
                f"display-name prefix for node_type={node_type!r}. Confirm it "
                f"live (see ELITEA-2002 AFS's Concrete Handles table for the "
                f"pattern) and add it to NODE_TYPE_DISPLAY_PREFIX."
            )
        selector = self.RF_NODE_TESTID_PREFIX.format(display_prefix)
        expect(self.canvas_wrapper.locator(selector)).to_have_count(expected_count, timeout=timeout)

    def get_node_ids(self) -> list[str]:
        """Return the data-id values of all nodes on the canvas.

        Returns:
            List of node IDs.
        """
        nodes = self.page.locator(".react-flow__node")
        ids = []
        for i in range(nodes.count()):
            nid = nodes.nth(i).get_attribute("data-id")
            if nid:
                ids.append(nid)
        return ids

    def get_node_handle_count(self, node_id: str) -> int:
        """Return the number of ReactFlow connection handles on the Printer node with *node_id*.

        Fix round 2 (ELITEA-2039 review): counts via the Printer node's two
        dedicated handle testids (:attr:`printer_node_target_handle` /
        :attr:`printer_node_source_handle`) instead of a raw
        ``.react-flow__handle`` DOM query. ``CustomHandle.jsx`` forwards a
        ``testId`` prop straight to ``data-testid`` — the element is
        app-owned, not library-internal DOM, so it does NOT qualify for the
        #579 sanctioned exception; a real testid belongs here, same as every
        other testid-scoped connection handle in this suite
        (``pipeline-decision-node-output-handle``).

        Currently confirms the Printer node's connection-point inventory
        (target+source pair) specifically — this method has no callers
        outside the Printer node test. Extending it to other node types
        requires wiring a ``testId`` on their ``CustomHandle`` calls first
        (none carry one yet).

        Args:
            node_id: The data-id of the node (e.g. ``"Printer 1"``) — kept in
                the signature for call-site clarity even though the testid
                locators below are page-wide (single-Printer-node-on-canvas
                assumption, same as :attr:`printer_node_type_select` et al.).
        """
        return self.printer_node_target_handle.count() + self.printer_node_source_handle.count()

    def wait_for_node_on_canvas(
        self, node_type: str, *, timeout: int = 10000,
    ) -> str:
        """Wait for a node of *node_type* to appear on the canvas.

        ReactFlow node CSS class is .react-flow__node-{lowercase_type}.

        Args:
            node_type: The node type name (case-insensitive).
            timeout: Maximum wait time in milliseconds.

        Returns:
            The data-id of the first matching node.
        """
        css_type = node_type.lower().replace(" ", "_")
        selector = f".react-flow__node-{css_type}"
        node = self.page.locator(selector).first
        node.wait_for(state="visible", timeout=timeout)
        node_id = node.get_attribute("data-id") or ""
        logger.info("Node '%s' visible on canvas (id=%s)", node_type, node_id)
        return node_id

    def _open_node_header_menu(self, node_id: str) -> None:
        """Open a node's three-dot header menu.

        DEV renders a single header icon button per node
        (``DotMenu id="node-menu"`` -> ``node-menu-menu-button``); the old
        "second MuiIconButton-colorTertiary" no longer exists. The click is
        dispatched (not pointer-driven) to avoid interception by overlapping
        nodes, as the legacy JS click did.
        """
        self.page.locator(self.NODE_HEADER_MENU_BUTTON.format(node_id)).dispatch_event("click")

    def delete_node(self, node_id: str, timeout: int = 5000):
        """Delete a node from the canvas via its config side panel.

        Canvas cards are view-only (no header menu). Clicking a node opens its
        config panel whose footer carries the "Delete node" button
        (``NodeConfigFooter.jsx`` -> ``pipeline-node-panel-delete``); it opens
        the "Are you sure to delete this node" confirmation dialog.

        Args:
            node_id: The data-id of the node to delete.
            timeout: Maximum wait time for the panel / dialog to appear.
        """
        logger.info("Deleting node: %s", node_id)

        # Always select the target node: a panel left open for ANOTHER node (e.g. the
        # entry-point node after a Trigger read) would otherwise make "Delete node"
        # remove that node instead of ``node_id``.
        if self.node_panel_close_button.is_visible():
            self.node_panel_close_button.click()
            self.node_panel_close_button.wait_for(state="detached", timeout=timeout)
        self.page.locator(self.RF_NODE_TESTID.format(node_id)).click(force=True)
        # The panel re-binds asynchronously; wait until it shows THIS node's name
        # (node data-id == node name) before touching "Delete node".
        expect(self.node_panel_name_input).to_have_value(node_id, timeout=timeout)
        self.node_panel_delete_button.wait_for(state="visible", timeout=timeout)
        self.node_panel_delete_button.click(timeout=timeout)

        # Confirm the "Are you sure to delete this node?" dialog
        dialog = Dialog.wait_for(self.page, timeout=timeout)
        Dialog.click_button(dialog, "Delete")
        self.node_panel_delete_button.wait_for(state="detached", timeout=timeout)
        logger.info("Deleted node: %s", node_id)

    def make_node_entrypoint(self, node_id: str, timeout: int = 5000):
        """Set a node as the pipeline entrypoint via its side panel's "Make Entrypoint" button.

        Args:
            node_id: The data-id of the node.
            timeout: Maximum wait time for the menu to appear.
        """
        logger.info("Making node '%s' the entrypoint", node_id)

        # Node cards are view-only (EL-7157): the entrypoint is set from the node
        # side panel footer. Bind the panel to THIS node first (a panel left open
        # for another node would make the wrong node the entrypoint).
        if not (
            self.node_panel_name_input.count() > 0
            and self.node_panel_name_input.input_value() == node_id
        ):
            if self.node_panel_close_button.count() > 0:
                self.close_node_panel()
            self._select_node(node_id)
        expect(self.node_panel_name_input).to_have_value(node_id, timeout=timeout)
        self.node_panel_make_entrypoint_button.click(timeout=timeout)
        self.node_panel_make_entrypoint_button.wait_for(state="detached", timeout=timeout)
        logger.info("Node '%s' set as entrypoint", node_id)

    def get_entrypoint_node_id(self) -> str | None:
        """Find the node that is currently marked as entrypoint.

        Reads the entry_point field from YAML content.

        Returns:
            The node ID of the entrypoint, or None if not determinable.
        """
        # Switch to YAML to read entry_point field
        current_is_flow = self.is_flow_view_active()
        self.switch_to_yaml_view()
        yaml_text = self.get_yaml_content()
        if current_is_flow:
            self.switch_to_flow_view()

        # Use regex to extract the entry_point value robustly.
        # When CodeMirror yaml_lines selector returns 0 matches, the fallback
        # yaml_editor.text_content() returns a concatenated single-line string
        # such as:
        #   "...entry_point: LLM 2nodes:  - id: LLM 1..."
        # A naive split("\n") would produce one element and
        # split("entry_point:")[-1].strip() would return "LLM 2nodes:..."
        # instead of the bare node ID "LLM 2".
        #
        # YAML keys are always lowercase (e.g. "nodes", "id", "type").
        # Node IDs are Title-Case or ALL-CAPS (e.g. "LLM 2", "Code 1").
        # The lookahead (?=\s*[a-z_]+:) terminates the capture at the first
        # lowercase YAML key that immediately follows the value, whether or
        # not a newline separates them.
        match = re.search(r"entry_point:\s*(.+?)(?=\s*[a-z_]+:|\n|$)", yaml_text, re.DOTALL)
        if match:
            return match.group(1).strip()
        return None

    # ------------------------------------------------------------------
    # Entry-point node — Trigger select & Webhook/Schedule settings modals
    # (ELITEA-2005/2006/2007/2008)
    # ------------------------------------------------------------------

    _WEBHOOK_TYPE_RADIOS = {
        "github": "webhook_type_radio_github",
        "gitlab": "webhook_type_radio_gitlab",
        "custom": "webhook_type_radio_custom",
    }

    def get_trigger_type_value(self, timeout: int = 5000) -> str:
        """Read the Trigger select's currently-displayed value text.

        Args:
            timeout: Maximum wait time for the select to be visible.
        """
        self.trigger_select.wait_for(state="visible", timeout=timeout)
        return (self.trigger_select.text_content() or "").strip()

    def open_node_panel(self, node_id: str, timeout: int = 10000) -> None:
        """Open *node_id*'s config side panel and wait until it is bound to THAT node.

        Canvas cards are view-only since EL-7157; the per-node config (incl. the
        entry point's Trigger control) lives only in the side panel. Closes a
        panel left open for ANOTHER node first (it docks over the canvas and
        would swallow the click / show the wrong node), clicks the node, then
        waits STATE-driven until the panel's Name input shows ``node_id``
        (node data-id == node name).

        Args:
            node_id: The data-id of the node whose panel to open.
            timeout: Maximum wait for the previous panel to close and the new
                one to bind.
        """
        if self.node_panel_close_button.is_visible():
            self.node_panel_close_button.click()
            self.node_panel_close_button.wait_for(state="detached", timeout=timeout)
        self.page.locator(self.RF_NODE_TESTID.format(node_id)).click(force=True)
        expect(self.node_panel_name_input).to_have_value(node_id, timeout=timeout)

    def get_trigger_control_count_for_node(self, node_id: str) -> int:
        """Count the Trigger control(s) rendered in a SPECIFIC node's config side panel.

        EL-7157 made canvas cards view-only: ``TriggerTypeSelector`` is rendered
        ONLY inside the node side panel's Basic section, and only for the
        entry-point node (``NodeConfigSection.jsx``:
        ``showTrigger = isBasic && panelContext?.isEntrypoint``). Only one panel
        is open at a time, so this opens *node_id*'s panel
        (:meth:`open_node_panel`) and counts :data:`TRIGGER_SELECT_TESTID` on the
        page — which, with that node's panel bound, is exactly that node's
        Trigger control (canvas cards no longer carry any).

        Args:
            node_id: The data-id of the node to check.

        Returns:
            0 if the node is not the entry point (no Trigger control in its
            panel); 1 if it is.
        """
        self.open_node_panel(node_id)
        return self.page.locator(self.TRIGGER_SELECT_TESTID).count()

    def get_trigger_type_value_for_node(self, node_id: str, timeout: int = 5000) -> str:
        """Open *node_id*'s (entry-point) side panel, read its Trigger select's value, close the panel.

        The panel is closed afterwards and the Information section re-revealed
        (:meth:`_reveal_information_section`): while open the panel collapses the
        left column hosting ``information-trigger-row``, and closing it leaves
        that column collapsed — callers read the Information row next.

        Args:
            node_id: The data-id of the entry-point node.
            timeout: Maximum wait for the Trigger select to be visible.
        """
        self.open_node_panel(node_id)
        value = self.get_trigger_type_value(timeout=timeout)
        self._reveal_information_section()
        return value

    def _trigger_select_state(self) -> str:
        """One-line Trigger-select state summary for open_trigger_select's failures.

        Names WHICH precondition failed instead of leaving an opaque locator
        wait: whether the Select rendered at all, whether it ever left the
        disabled state, whether it reports itself open, and how many options
        exist. This message is load-bearing evidence — it is what identified
        the `enabled=0` (never-enabled) case as distinct from the original
        never-opened one (issue #1895).
        """
        return (
            f"select present={self.page.locator(self.TRIGGER_SELECT_COMBOBOX).count()}, "
            f"enabled={self.page.locator(self.TRIGGER_SELECT_ENABLED).count()}, "
            f"expanded={self.page.locator(self.TRIGGER_SELECT_EXPANDED).count()}, "
            f"options={self.page.locator(self.SELECT_OPTION_PREFIX).count()}"
        )

    def open_trigger_select(self, timeout: int = 10000, entry_point_node_id: str | None = None) -> None:
        """Open the entry-point node's Trigger dropdown.

        ``force=True`` — an unconnected sibling node dropped near the entry
        point (ELITEA-2008's Printer/HITL/Code nodes) can overlap the entry
        point's own card on the ReactFlow canvas, intercepting the click
        (MUI overlay interception, `.claude/rules/mui-patterns.md`). When an
        overlapping sibling is a real risk (multi-node canvases), pass
        *entry_point_node_id* to re-select the entry point node first,
        raising its z-order above any sibling that landed on top of it.

        Opening is STATE-driven, not duration-driven (issue #1895 repair —
        this method previously clicked once, waited a fixed 3s, then re-clicked
        exactly once, and its comment attributed the swallowed click to the
        Select element being REPLACED by a config-panel remount. Measurement
        contradicted that: the element is present and simply DISABLED):

        * **Never click a disabled Select.** TriggerTypeSelector.jsx renders
          ``disabled={disabled || isLoading}`` where
          ``isLoading = isFetching || isUpdating`` — ``isFetching`` being
          ``useGetPipelineTriggerQuery``'s own ``isLoading`` (aliased at the
          destructure) and ``isUpdating`` the
          ``useUpdatePipelineTriggerMutation`` mutation's. So while EITHER
          round-trip is in flight the Select is genuinely disabled and MUI's
          SelectInput ignores the mousedown. ``force=True`` SKIPS Playwright's
          own enabled-actionability check, so the click IS dispatched, silently
          does nothing, and the caller then waits out the whole timeout on a
          menu nothing ever asked to open. Measured against dev.elitea.ai
          2026-08-28: clicking while ``aria-disabled="true"`` was swallowed
          3/3; waiting for the enabled state first opened the menu in 1-2 ms,
          5/5. The disabled window ranged 0.002s-1.076s across a 15-reload
          sample and has been observed as high as **19.99s** on a degraded
          dev.elitea.ai (2026-08-28 gate, captured by the ready-leg warning
          below) — which is exactly how the old fixed 3s retry could fire while
          the Select was STILL disabled, waste its one retry, and hang the full
          10s (GHA dev-stable failure, issue #1895).
        * **Never click a Select that is already expanded.** MUI's Menu mounts
          a full-viewport Modal backdrop, so a forced coordinate click while
          the menu is opening lands on that backdrop and toggles the menu shut.
          ``aria-expanded`` is re-read immediately before every click rather
          than inferring "no menu open" from an option count.
        * **Retry until *timeout*, not exactly once**, so a click that lands
          but does nothing still recovers on a later attempt. Scope, precisely:
          only ``PlaywrightTimeoutError`` is retried. A NON-timeout Playwright
          error — the element detached by a genuine remount, say — propagates
          immediately, and deliberately: that is a different failure and should
          be seen, not silently re-attempted until the budget runs out.

        **Two budgets, because two different things are being waited on.**
        Waiting for the control to become ENABLED is a wait on a remote
        round-trip; clicking it and seeing the menu expand is a local DOM
        interaction. They are split (`TRIGGER_SELECT_READY_TIMEOUT` vs the
        caller's `timeout`) because every caller passes UI_ELEMENT_TIMEOUT,
        so before the split the network wait silently inherited an
        interaction-sized budget and could consume the whole allowance the
        retry loop needed afterwards — reproduced on the lead's independent
        DEV gate as `select present=1, enabled=0, expanded=0, options=0`.

        **What is NOT proven.** On THIS surface the enabled state has exactly
        one live source, established by reading the product rather than
        inferred: `NodeCard.jsx:42` passes `disabled={isRunningPipeline ||
        disabled}`, but `ConfigurationTab.jsx:378` renders `EditorPanel` with
        NO `disabled` prop (the `viewMode === Public` binding exists only on
        the chat-embedded PipelineEditor, a different surface), and
        `isRunningPipeline` comes from `useRunEvent` — true only while a
        pipeline run is in flight, which these cases never trigger. That
        leaves `isLoading` — i.e. the trigger GET **or** the update mutation,
        both remote round-trips — as the only live contributor, which is why
        this budget is sized as a network wait.
        The MAGNITUDE is no longer an inference either: the `logger.warning`
        on the ready leg was added for exactly that purpose and fired on its
        second gate, recording a **19.99s** disabled window on a degraded
        dev.elitea.ai (a 4.34s one followed on a later run). That is >10s
        measured directly, so the pre-split budget was provably insufficient
        and 30s is a sized figure rather than a guess — though 19.99s consumes
        two thirds of it, so the headroom is real but not lavish.

        What rests on inference is now only the ATTRIBUTION of that specific
        19.99s occurrence: the warning measures the disabled window, not the
        round-trip behind it, so no GET timing was captured on that run. It is
        attributed to the trigger round-trip on the strength of the source
        elimination above plus the 46ms correlation, not a direct observation
        of that one event.

        Both states are read off the Select's own MUI SelectDisplay node via
        :data:`TRIGGER_SELECT_ENABLED` / :data:`TRIGGER_SELECT_EXPANDED` —
        testid-keyed with an attribute state filter, no new testid needed (see
        those constants for the declared `aria-*`-instead-of-`data-*` note).

        Args:
            timeout: Budget for the click/expand retry loop only (Leg 2) — the
                whole loop, not one attempt, and bounded to it (every wait is
                capped by the time actually remaining). The wait for the
                control to become enabled (Leg 1) is budgeted separately by
                :data:`TRIGGER_SELECT_READY_TIMEOUT`.
            entry_point_node_id: Optional data-id of the entry point node to
                bring to the front before opening the dropdown. When omitted and exactly one Trigger select
                exists, the current entry-point node is resolved and used (ELITEA-2005).

        Raises:
            PlaywrightTimeoutError: the Select never became enabled within
                :data:`TRIGGER_SELECT_READY_TIMEOUT`, or the menu never opened
                within *timeout*. Either message names the observed state.
        """
        if not entry_point_node_id and self.trigger_select.count() == 1:
            # ELITEA-2005 (CI #2708): a caller that did not name the node still
            # needs the entry-point card brought on-canvas at full size (a
            # promoted node can sit outside the viewport / render as a mini
            # card -> "Element is outside of the viewport").
            entry_point_node_id = self.get_entrypoint_node_id()
            # Fit first so the node is on-screen when it is clicked (a prior
            # zoom/pan can leave it outside the viewport).
            self.fit_view()
        if entry_point_node_id:
            # A side panel left open for another node (EL-7157 panel docks over the
            # right of the canvas) can cover the entry-point card and swallow the click.
            if self.node_panel_close_button.is_visible():
                self.node_panel_close_button.click()
                self.node_panel_close_button.wait_for(state="detached", timeout=timeout)
            self._select_node(entry_point_node_id)
            # With several nodes on the canvas, Fit View settles below
            # MINI_CARD_ZOOM (0.6, EliteaUI nodeCard.helpers.js isMiniCardZoom),
            # and FlowEditor then renders every card as a MINI card: the body
            # holding the Trigger select is display:none, so the click fails
            # with "Element is outside of the viewport" / "not visible"
            # (CI #2655, ELITEA-2008). Zoom back in until cards render full
            # size, then bring the entry-point node into view.
            self.fit_view()
            self.zoom_in_until_full_cards()
            self.trigger_select.scroll_into_view_if_needed(timeout=timeout)

        enabled = self.page.locator(self.TRIGGER_SELECT_ENABLED)
        expanded = self.page.locator(self.TRIGGER_SELECT_EXPANDED)
        options = self.page.locator(self.SELECT_OPTION_PREFIX)

        # ---- Leg 1: PRECONDITION — the control must be ready. Network budget.
        # Gated by a remote round-trip, so it gets TRIGGER_SELECT_READY_TIMEOUT
        # rather than the caller's interaction-sized `timeout`. Nothing is
        # asserted or weakened here; if it expires, we still fail loudly with
        # the state named.
        if expanded.count() == 0:
            ready_started = time.monotonic()
            try:
                # `attached`, NOT `visible`: `force=True` never required
                # visibility, so gating on it would add a precondition this
                # method never had and could hang on a Select scrolled out of
                # the ReactFlow viewport.
                enabled.first.wait_for(state="attached", timeout=self.TRIGGER_SELECT_READY_TIMEOUT)
            except PlaywrightTimeoutError:
                raise PlaywrightTimeoutError(
                    f"Trigger select never became enabled within "
                    f"{self.TRIGGER_SELECT_READY_TIMEOUT}ms — {self._trigger_select_state()}"
                ) from None
            waited = time.monotonic() - ready_started
            if waited * 1000 > self.TRIGGER_SELECT_OPEN_PROBE_TIMEOUT:
                # Captures the magnitude for whoever sees this next: the only
                # live source of the disabled state on this surface is a
                # network round-trip (see docstring), so an outlier here is
                # environment evidence, not a code smell.
                logger.warning(
                    "Trigger select stayed disabled for %.2fs after the canvas was ready "
                    "(budget %dms) — slow pipeline_trigger round-trip",
                    waited, self.TRIGGER_SELECT_READY_TIMEOUT,
                )

        # ---- Leg 2: INTERACTION — click/expand retry, on the caller's budget.
        deadline = time.monotonic() + timeout / 1000

        def probe_left() -> int:
            """Budget for ONE wait: never more than a probe, never past the deadline.

            Recomputed per wait rather than once per iteration. An iteration
            performs up to four sequential waits, so a fixed per-wait probe let
            the loop overshoot the caller's `timeout` by up to 4x the probe
            (~12s on the defaults) — the deadline was only tested at the loop
            head. Capping each wait by what is actually left holds the total to
            `timeout` plus a few ms, which is what this method documents.
            """
            return max(1, min(self.TRIGGER_SELECT_OPEN_PROBE_TIMEOUT,
                              int((deadline - time.monotonic()) * 1000)))

        while True:
            if time.monotonic() >= deadline:
                # State-naming failure: distinguishes "the Select never
                # rendered" from "it rendered but stayed disabled" from "it
                # opened but rendered no option" — three very different causes
                # that the pre-#1895 code all reported as one opaque wait.
                raise PlaywrightTimeoutError(
                    f"Trigger dropdown did not open within {timeout}ms — {self._trigger_select_state()}"
                )

            try:
                if expanded.count() == 0:
                    # Re-checked defensively: a trigger MUTATION landing mid-loop
                    # can re-disable the Select. Probe-bounded so the retry loop
                    # stays tight — the network-sized budget belongs to Leg 1.
                    enabled.first.wait_for(state="attached", timeout=probe_left())
                    # Re-read the open state immediately before clicking — the
                    # menu may have opened while we waited for the enabled
                    # state, and a click now would toggle it shut.
                    if expanded.count() == 0:
                        self.trigger_select.click(timeout=probe_left(), force=True)

                # `aria-expanded="true"` is the Select's OWN open state, so a
                # menu still fading out from a previous open (options briefly
                # still in the DOM, aria-expanded already "false") cannot be
                # mistaken for a fresh one. Options are then waited on because
                # aria-expanded flips one commit before they are paintable.
                expanded.first.wait_for(state="attached", timeout=probe_left())
                options.first.wait_for(state="visible", timeout=probe_left())
                return
            except PlaywrightTimeoutError:
                # Deadline-bounded by the loop head, which raises the
                # state-naming error above rather than an opaque locator wait.
                continue

    def get_trigger_options(self, timeout: int = 10000, entry_point_node_id: str | None = None) -> list[str]:
        """Open the Trigger dropdown, read the visible option names, close via Escape.

        Args:
            timeout: Maximum wait time in milliseconds.
            entry_point_node_id: Optional data-id of the entry point node to
                bring to the front before opening the dropdown (see
                :meth:`open_trigger_select`).
        """
        self.open_trigger_select(timeout=timeout, entry_point_node_id=entry_point_node_id)
        options = self.get_open_listbox_option_names()
        self.page.keyboard.press("Escape")
        return options

    def get_trigger_option_states(
        self, timeout: int = 10000, entry_point_node_id: str | None = None
    ) -> dict[str, bool]:
        """Open the Trigger dropdown, read each option's presence AND enabled state, close via Escape.

        One dropdown open serves both halves of the EL-6128 contract
        (EliteaAI/EliteaUI@cb70a64e): a restricted trigger is greyed out IN
        PLACE, so the option *list* is identical whether the pipeline is
        restricted or not and only the per-option enabled/disabled split
        discriminates.

        Reads **per value** via :data:`TRIGGER_OPTION_ENABLED` /
        :data:`TRIGGER_OPTION_DISABLED` rather than enumerating the
        ``select-option-*`` family with :data:`SELECT_OPTION_PREFIX`, which is
        deliberate: that prefix also matches the selected option's
        ``select-option-selected-icon`` check mark (issue #1806), so family
        enumeration yields a spurious empty entry on any build carrying that
        testid. Per-value handles are immune on every environment.

        Args:
            timeout: Maximum wait time in milliseconds.
            entry_point_node_id: Optional data-id of the entry point node to
                bring to the front before opening the dropdown (see
                :meth:`open_trigger_select`).

        Returns:
            ``{trigger_value: is_enabled}`` for every value of
            :data:`TRIGGER_OPTION_VALUES` actually rendered in the dropdown.
            An option that is NOT rendered is simply absent from the mapping,
            so one dict comparison in the caller covers both which options are
            offered and which of them are selectable.
        """
        self.open_trigger_select(timeout=timeout, entry_point_node_id=entry_point_node_id)
        states: dict[str, bool] = {}
        for value in self.TRIGGER_OPTION_VALUES:
            if self.page.locator(self.SELECT_OPTION.format(value)).count() == 0:
                continue
            # `aria-disabled` is absent (not "false") on an enabled MenuItem,
            # so the two filters are exact complements over a rendered option.
            if self.page.locator(self.TRIGGER_OPTION_DISABLED.format(value)).count() > 0:
                states[value] = False
            else:
                states[value] = self.page.locator(self.TRIGGER_OPTION_ENABLED.format(value)).count() > 0
        self.page.keyboard.press("Escape")
        return states

    def set_interrupt_before_via_yaml(self, node_id: str) -> None:
        """Set the pipeline's top-level ``interrupt_before`` list to ``[node_id]`` via the YAML view.

        The per-node "Interrupt before" switch was removed from node cards
        (EliteaAI/EliteaUI@d16f8caf, EL-3872 phase 1 of static-interrupt
        deprecation); ``interrupt_before`` stays a supported YAML key, so the
        YAML editor is the only UI route to a saved non-empty interrupt list.
        Edits the first YAML line (``entry_point: ...``, unique in the doc) by
        appending the key, then returns to the Flow view. Does NOT save.

        Args:
            node_id: The data-id of the node to interrupt before.
        """
        self.switch_to_yaml_view()
        entry_line = next(
            line.strip() for line in self.get_yaml_content().splitlines() if line.startswith("entry_point:")
        )
        self.edit_yaml_line(entry_line, f"{entry_line}\ninterrupt_before: [{node_id}]")
        self.switch_to_flow_view()

    def clear_interrupt_before_via_yaml(self) -> None:
        """Reset the pipeline's ``interrupt_before`` list to ``[]`` via the YAML view. Does NOT save."""
        self.switch_to_yaml_view()
        current = next(
            line.strip() for line in self.get_yaml_content().splitlines() if line.startswith("interrupt_before:")
        )
        self.edit_yaml_line(current, "interrupt_before: []")
        self.switch_to_flow_view()

    def select_trigger_type(self, value: str, timeout: int = 10000) -> dict | None:
        """Open the entry-point node's Trigger select and choose *value*.

        Selecting ``"webhook"`` or ``"chat_message"`` fires a
        `PUT .../pipeline_trigger/.../trigger` immediately (source-confirmed
        `handleTriggerTypeChange`, `TriggerTypeSelector.jsx`) — this waits on
        that response, not a fixed timeout. Selecting ``"webhook"``
        additionally opens the Webhook settings modal once the response
        resolves; callers wait on ``webhook_modal`` separately after this
        returns.

        Selecting ``"schedule"`` is DIFFERENT: `handleTriggerTypeChange` only
        calls `setIsScheduleModalOpen(true)` — a synchronous local-state
        update, no awaited mutation — so no PUT fires until the Schedule
        modal's own Apply. This method returns ``None`` for ``"schedule"``
        rather than waiting on a response that will never arrive; callers
        wait on ``schedule_modal`` separately.

        Args:
            value: One of ``"chat_message"``, ``"schedule"``, ``"webhook"``.
            timeout: Maximum wait time in milliseconds.

        Returns:
            Parsed JSON body of the trigger-update PUT response, or ``None``
            when *value* is ``"schedule"``.
        """
        # ELITEA-2007 (class A): the Trigger select lives in the node side panel,
        # which exists only while the node is selected (closed after a reload).
        if not self.trigger_select.is_visible():
            self.ensure_llm_node_panel_open(timeout=timeout)
        self.trigger_select.click(timeout=timeout, force=True)
        option = self.page.locator(self.SELECT_OPTION.format(value))
        option.wait_for(state="visible", timeout=timeout)

        if value == "schedule":
            option.click(timeout=timeout)
            return None

        with self.page.expect_response(
            lambda r: "/pipeline_trigger/" in r.url and r.request.method == "PUT",
            timeout=timeout,
        ) as response_info:
            option.click(timeout=timeout)

        return response_info.value.json()

    def wait_for_webhook_settings_loaded(self, timeout: int = 10000) -> None:
        """Wait for the Webhook settings modal AND its data-dependent fields.

        The URL/Secret sections render only once `triggerData` is populated
        (`PipelineWebhookModal.jsx`: `{webhookUrl && (...)}` / `{secretValue
        && (...)}`), sourced from the SAME RTK-Query tag the trigger-mutating
        PUT invalidates — whose refetch can resolve slightly AFTER the PUT
        response itself, so the modal can become visible before its fields
        do (confirmed live, ~1.5-4.5s gap). Waits on the Webhook URL field
        specifically rather than a fixed sleep.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        self.webhook_modal.wait_for(state="visible", timeout=timeout)
        self.webhook_url_input.wait_for(state="visible", timeout=timeout)

    def select_webhook_type(self, webhook_type: str, timeout: int = 5000) -> None:
        """Click the Webhook Type radio matching *webhook_type* in the open modal.

        Pure client-side derivation of the URL/description/example request
        off ``selectedWebhookType`` — no network wait needed (source-
        confirmed `PipelineWebhookModal.jsx`).

        Args:
            webhook_type: One of ``"github"``, ``"gitlab"``, ``"custom"``.
            timeout: Maximum wait time in milliseconds.
        """
        radio = getattr(self, self._WEBHOOK_TYPE_RADIOS[webhook_type])
        radio.click(timeout=timeout)

    def get_selected_webhook_type(self) -> str | None:
        """Return which Webhook Type radio is currently checked, or None.

        The testid lands on the MUI ``FormControlLabel`` wrapping the native
        ``<input type="radio">`` (RadioButtonGroup.jsx) — Playwright's
        ``is_checked()`` resolves correctly through the associated
        ``<label>`` wrapper.
        """
        for webhook_type, attr_name in self._WEBHOOK_TYPE_RADIOS.items():
            if getattr(self, attr_name).is_checked():
                return webhook_type
        return None

    def get_webhook_url(self, timeout: int = 5000) -> str:
        """Read the Webhook URL field's current value."""
        self.webhook_url_input.wait_for(state="visible", timeout=timeout)
        return self.webhook_url_input.input_value()

    def reveal_webhook_secret(self, timeout: int = 5000) -> None:
        """Click the Secret Value eye (show/hide) toggle button."""
        self.webhook_secret_toggle_button.click(timeout=timeout)

    def get_webhook_secret(self, timeout: int = 5000) -> str:
        """Read the Secret Value field's current value (masked or revealed)."""
        self.webhook_secret_input.wait_for(state="visible", timeout=timeout)
        return self.webhook_secret_input.input_value()

    def apply_webhook_settings(self, timeout: int = 10000) -> dict:
        """Click Apply in the Webhook settings modal; wait for the trigger PUT.

        Waits on the actual `PUT .../pipeline_trigger/.../trigger` network
        response rather than the modal merely closing — `applyChanges` calls
        `onSubmit(...)` (a Promise, NOT awaited) then `onClose()`
        synchronously (source-confirmed `PipelineWebhookModal.jsx`), so the
        modal-hidden state can be reached before the mutation resolves.

        Returns:
            Parsed JSON body of the trigger-update PUT response.
        """
        with self.page.expect_response(
            lambda r: "/pipeline_trigger/" in r.url and r.request.method == "PUT",
            timeout=timeout,
        ) as response_info:
            self.webhook_modal_apply_button.click(timeout=timeout)
        self.webhook_modal.wait_for(state="hidden", timeout=timeout)
        return response_info.value.json()

    def wait_for_schedule_settings_loaded(self, timeout: int = 10000) -> None:
        """Wait for the Schedule settings modal to be visible.

        Unlike the Webhook modal, the Schedule modal's content is pure local
        component state — nothing here waits on a network refetch.
        """
        self.schedule_modal.wait_for(state="visible", timeout=timeout)

    def get_schedule_summary_text(self, timeout: int = 5000) -> str:
        """Read the Schedule modal's cron summary text."""
        self.schedule_summary_text.wait_for(state="visible", timeout=timeout)
        return (self.schedule_summary_text.text_content() or "").strip()

    def apply_schedule_settings(self, timeout: int = 10000) -> dict:
        """Click Apply in the Schedule settings modal; wait for the trigger PUT.

        `applyChanges` calls `onSubmit(cronExpression)` (a Promise, NOT
        awaited) then `onClose()` synchronously — same close-before-mutation-
        resolves shape as :meth:`apply_webhook_settings`, so this waits on
        the actual PUT response rather than the modal merely closing.

        Returns:
            Parsed JSON body of the trigger-update PUT response.
        """
        with self.page.expect_response(
            lambda r: "/pipeline_trigger/" in r.url and r.request.method == "PUT",
            timeout=timeout,
        ) as response_info:
            self.schedule_modal_apply_button.click(timeout=timeout)
        self.schedule_modal.wait_for(state="hidden", timeout=timeout)
        return response_info.value.json()

    def get_schedule_cron_select_count(self) -> int:
        """Count the visible CronSelect widgets (MUI Autocomplete) in the open Schedule modal.

        Returns count of selects currently visible:
        - 4 when week period: period + weekdays + hour + minute
        - 5 when month period: period + monthdays + weekdays + hour + minute
        - 3 when day/year/minute period: period + hour + minute

        Uses MUI Autocomplete class selector until testids are deployed.
        """
        return self.schedule_modal.locator(self.SCHEDULE_CRON_SELECT).count()

    # react-js-cron's hour/minute "at HH:MM" popovers render as antd
    # `.ant-select-dropdown` panels (same `.ant-select-item-option` item
    # class the Every/on selects use — confirmed live via DOM dump, 2026-08-03
    # ELITEA-2007 implementation) — a MULTI-SELECT checkbox grid, not a
    # single-value dropdown: clicking a new option ADDS to the current
    # selection rather than replacing it. Sanctioned #579 third-party
    # exception, scoped off the page (the dropdown portals to <body>, not
    # inside the testid'd schedule_modal root) since only one such dropdown
    # is ever open at a time.
    # `:visible` is a Playwright CSS-engine extension (not standard CSS) —
    # antd leaves a CLOSED dropdown's DOM node in place (hidden, not
    # removed), so an unfiltered `.ant-select-dropdown` count includes stale
    # closed instances from an earlier field (e.g. the "Every" select) and
    # makes a same-class-family open/closed distinction impossible without it.
    # Updated 2026-08-26: Now using MUI Autocomplete instead of ant-design
    CRON_DROPDOWN = ".MuiAutocomplete-popper:visible"
    # Sub-selectors, scoped off a single open CRON_DROPDOWN instance at the
    # call site (never queried page-wide — see set_schedule_hour_minute).
    # MUI Autocomplete uses role="option" with text content for options
    CRON_DROPDOWN_OPTION = 'li[role="option"]:has-text("{}")'
    CRON_DROPDOWN_SELECTED_OPTION = 'li[role="option"][aria-selected="true"]'
    CRON_DROPDOWN_VIRTUAL_LIST = ".MuiAutocomplete-listbox"

    def set_schedule_hour_minute(self, hour: str, minute: str, timeout: int = 5000) -> None:
        """Set the Schedule modal's hour/minute "at HH:MM" pickers to a single value.

        Updated 2026-08-26: Now uses MUI Autocomplete (CronSelect) instead of
        react-js-cron. Uses MUI class selector (.MuiAutocomplete-root) to find
        hour/minute selects, since testids may not be deployed yet.

        The hour and minute are the last two Autocompletes in the modal's
        Builder mode (after period and optional weekdays/monthdays selects).

        Args:
            hour: Target hour, zero-padded (e.g. ``"09"``).
            minute: Target minute, zero-padded (e.g. ``"30"``).
            timeout: Maximum wait time in milliseconds.
        """
        from playwright.sync_api import expect

        # MUI Autocomplete dropdowns (.MuiAutocomplete-popper)
        dropdown = self.page.locator(self.CRON_DROPDOWN)

        # Wait for modal to be visible
        self.schedule_modal.wait_for(state="visible", timeout=timeout)

        # Find all MUI Autocomplete components in the modal
        # In Builder mode, the last two are always hour and minute
        autocompletes = self.schedule_modal.locator(self.SCHEDULE_CRON_SELECT)
        total_count = autocompletes.count()

        # Hour is second-to-last, minute is last
        for target, index_from_end in ((hour, 2), (minute, 1)):
            # Get the correct Autocomplete (counting from the end)
            autocomplete_index = total_count - index_from_end
            autocomplete = autocompletes.nth(autocomplete_index)

            # Click the input to open dropdown
            autocomplete_input = autocomplete.locator('input').first
            autocomplete_input.click(timeout=timeout)

            # Wait for exactly one dropdown to be open
            expect(dropdown).to_have_count(1, timeout=timeout)
            open_dropdown = dropdown.last

            # Wait for options to be visible
            open_dropdown.wait_for(state="visible", timeout=timeout)

            # Find and click the target option by text
            # MUI Autocomplete options are li[role="option"] with text content
            target_option = open_dropdown.locator(f'li[role="option"]:has-text("{target}")')
            target_option.wait_for(state="visible", timeout=timeout)
            target_option.click(timeout=timeout)

            # Wait for dropdown to close after selection
            expect(dropdown).to_have_count(0, timeout=timeout)

    def edit_node_name(self, node_id: str, new_name: str) -> str:
        """Edit a node's name by double-clicking on its name label.

        Double-clicking the node name span makes the first input inside
        the node become editable and focused.

        NOTE: Renaming a node changes its data-id. Live-confirmed (ELITEA-2033
        exploration) the new data-id is the new name VERBATIM, with no
        retained type prefix — renaming "Printer 1" to "approve" sets the
        data-id to exactly "approve", not "Printer approve". (This corrects
        an earlier, incorrect claim here that the type prefix stayed.)
        The method returns the new data-id so callers can track it.

        Args:
            node_id: The data-id of the node.
            new_name: New name for the node.

        Returns:
            The node's new data-id after the rename.
        """
        logger.info("Editing node %s name to '%s'", node_id, new_name)
        # EL-7157 (class A, UI drift): node cards are view-only; the name is edited in the
        # node side panel's Name input, which exists only while the node is selected.
        self._select_node(node_id)
        name_input = self.node_panel_name_input
        name_input.wait_for(state="visible", timeout=10000)
        name_input.click()
        # select_text + Backspace clears reliably (Control+a does not select-all here)
        name_input.select_text()
        self._wait_for_field_selection_applied(name_input)
        name_input.press("Backspace")
        name_input.type(new_name)
        # Commit on blur, then close the panel so it does not cover the canvas
        name_input.press("Tab")
        self.page.wait_for_timeout(300)
        self.close_node_panel()

        # Find the node's new data-id (renaming changes it). Prefer an exact
        # verbatim match on new_name first — live-confirmed (ELITEA-2033)
        # this is what the product actually sets, no type prefix retained.
        # A prefix-based fallback is kept for any call site that predates
        # this fix and still expects a prefix-retaining rename.
        new_node_id = self.page.evaluate(
            """([oldId, newName]) => {
                const nodes = document.querySelectorAll('.react-flow__node');
                for (const n of nodes) {
                    const nid = n.getAttribute('data-id');
                    if (nid === newName) return nid;
                }
                const prefix = oldId.split(' ')[0];
                for (const n of nodes) {
                    const nid = n.getAttribute('data-id');
                    if (nid && nid !== 'END' && nid.startsWith(prefix) && nid !== oldId) {
                        return nid;
                    }
                }
                // Fallback: return the first non-END node with the prefix
                for (const n of nodes) {
                    const nid = n.getAttribute('data-id');
                    if (nid && nid !== 'END' && nid.startsWith(prefix)) {
                        return nid;
                    }
                }
                return oldId;
            }""",
            [node_id, new_name],
        )
        logger.info("Node %s renamed to '%s' (new id: %s)", node_id, new_name, new_node_id)
        return new_node_id

    def get_node_name(self, node_id: str) -> str:
        """Read the display name of a node.

        The name is shown in the node header's ``pipeline-node-name`` label
        (NODE_NAME_TESTID); the former ``.MuiTypography-labelMedium`` ``.first``
        pick now matches a "Chat Message" label on LLM cards.

        Args:
            node_id: The data-id of the node.

        Returns:
            The node's display name text.
        """
        node = self.page.locator(f'[data-id="{node_id}"]')
        return node.locator(self.NODE_NAME_TESTID).text_content().strip()

    # ------------------------------------------------------------------
    # MCP node inline config (ELITEA-1954)
    # ------------------------------------------------------------------

    def ensure_mcp_node_panel_open(self, timeout: int = 10000) -> None:
        """Make sure the MCP node's config side panel is open (select the node if not).

        ELITEA-1954 (class A, UI drift): canvas node cards are compact view-only
        summaries; the Toolkit/Tool selects and Input mapping render in the node
        side panel that exists only while a node is selected (closed after a
        page reload). No-op when the panel is already open.
        """
        if self.mcp_node_toolkit_select.is_visible():
            return
        node_id = self.wait_for_node_on_canvas("mcp", timeout=timeout)
        self._select_node(node_id)
        self.mcp_node_toolkit_select.wait_for(state="visible", timeout=timeout)

    def expand_mcp_node_advanced_section(self, timeout: int = 10000) -> None:
        """Open the MCP node's panel and expand its "Advanced" accordion (Input/Output/Structured output).

        EL-7157 (class A, UI drift): in the node config panel those fields sit in a
        collapsed-by-default "Advanced" section. Idempotent.
        """
        self.ensure_mcp_node_panel_open(timeout=timeout)
        toggle = self.node_panel_advanced_toggle
        toggle.wait_for(state="visible", timeout=timeout)
        if toggle.get_attribute("aria-expanded") != "true":
            toggle.click(timeout=timeout)
            expect(toggle).to_have_attribute("aria-expanded", "true", timeout=timeout)

    def get_mcp_node_toolkit_value(self, timeout: int = 5000) -> str:
        """Read the MCP node's currently-selected Toolkit display text.

        Args:
            timeout: Maximum wait time for the select to be visible.

        Returns:
            The Toolkit select's current display text (empty string if unset).
        """
        self.mcp_node_toolkit_select.wait_for(state="visible", timeout=timeout)
        # MUI's empty-select rendering is a zero-width space (U+200B), not
        # an empty string — confirmed live during ELITEA-1954 exploration
        # (same gotcha as user_profile_settings_page.get_current_voice).
        text = (self.mcp_node_toolkit_select.text_content() or "").replace("​", "")
        return text.strip()

    def get_mcp_node_tool_value(self, timeout: int = 5000) -> str:
        """Read the MCP node's currently-selected Tool display text.

        Returns empty string both when no tool is selected AND when the Tool
        select isn't rendered at all yet (``BaseToolNode`` only renders it
        once ``functionOptions.length > 0`` — see AFS step 6, the "Tool
        field visibly reset to empty" moment right after a Toolkit change).

        Args:
            timeout: Maximum wait time for the select to be visible (not
                applied when the element never appears — see above).
        """
        try:
            self.mcp_node_tool_select.wait_for(state="visible", timeout=timeout)
        except Exception:
            return ""
        # MUI's empty-select rendering is a zero-width space (U+200B), not
        # an empty string — see get_mcp_node_toolkit_value.
        text = (self.mcp_node_tool_select.text_content() or "").replace("​", "")
        return text.strip()

    def open_mcp_node_toolkit_select(self, timeout: int = 5000) -> None:
        """Open the MCP node's Toolkit dropdown."""
        self.mcp_node_toolkit_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(
            state="visible", timeout=timeout
        )

    def open_mcp_node_tool_select(self, timeout: int = 5000) -> None:
        """Open the MCP node's Tool dropdown."""
        self.mcp_node_tool_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(
            state="visible", timeout=timeout
        )

    def get_open_listbox_option_names(self) -> list[str]:
        """Return the visible text of every option in the currently-open listbox.

        Call after ``open_mcp_node_toolkit_select`` / ``open_mcp_node_tool_select``.

        Returns:
            List of option display texts, in DOM order.
        """
        # Each option carries `data-testid="select-option-{value}"`
        # (SingleSelectMenuItem.jsx) — the same testid family already used
        # by select_mcp_node_toolkit/select_mcp_node_tool via SELECT_OPTION.
        # Only one listbox is open at a time (MUI portals it to <body>), so
        # a prefix match across the whole page enumerates exactly this
        # listbox's options.
        options = self.page.locator(self.SELECT_OPTION_PREFIX)
        count = options.count()
        return [(options.nth(i).text_content() or "").strip() for i in range(count)]

    def get_open_listbox_option_testids(self) -> list[str]:
        """Return the ``data-testid`` of every option in the currently-open listbox.

        Same enumeration mechanism as ``get_open_listbox_option_names`` (a
        single open MUI-portaled listbox, matched by ``SELECT_OPTION_PREFIX``),
        reading each option's ``data-testid`` instead of its display text —
        used to assert the exact ``select-option-{value}`` set a Type/Value
        select offers, in DOM order.

        Returns:
            List of option testids, in DOM order.
        """
        options = self.page.locator(self.SELECT_OPTION_PREFIX)
        count = options.count()
        return [options.nth(i).get_attribute("data-testid") or "" for i in range(count)]

    def select_open_listbox_option(self, option_value: str, timeout: int = 5000) -> None:
        """Click an option in the currently-open Toolkit/Tool listbox.

        Use this when the caller needs to inspect the open option list (e.g.
        via ``get_open_listbox_option_names``) before choosing one — the
        dropdown is already open, so this only performs the click. When no
        prior inspection is needed, prefer ``select_mcp_node_toolkit`` /
        ``select_mcp_node_tool``, which open the dropdown and select in one
        call.

        Args:
            option_value: The option's value (matches ``select-option-{value}``).
            timeout: Maximum wait time for the option to be clickable.
        """
        option = self.page.locator(self.SELECT_OPTION.format(option_value))
        option.click(timeout=timeout)

    def select_mcp_node_toolkit(self, toolkit_name: str, timeout: int = 5000) -> None:
        """Open the Toolkit dropdown and select *toolkit_name*.

        Args:
            toolkit_name: The toolkit's display value (matches
                ``select-option-{toolkit_name}``, e.g. the toolkit's
                cleaned display name as rendered in the option list).
            timeout: Maximum wait time for the dropdown / option.
        """
        # EL-7159 (class A, UI drift): the node's MCP select is now the project picker
        # (ProjectToolkitPicker) — rows are `...-toolkit-select-option`, and picking one
        # attaches the MCP to the pipeline (persisted on Save).
        if self.page.locator(self.MCP_NODE_PICKER_OPTION).count() == 0:
            self.open_mcp_node_picker(timeout=timeout)
        self._click_node_picker_option(
            self.page.locator(self.MCP_NODE_PICKER_OPTION),
            self.page.locator(self.MCP_NODE_PICKER_SEARCH),
            toolkit_name,
            timeout=timeout,
        )

    def clear_mcp_node_toolkit(self, timeout: int = 10000) -> None:
        """Clear the MCP node's toolkit selection via the select's clear 'X' button (EL-7159).

        Opens the node config panel if needed; clearing detaches the MCP from the TOOLS section.
        """
        self.ensure_mcp_node_panel_open(timeout=timeout)
        self.mcp_node_toolkit_select_clear.click(timeout=timeout)

    def open_mcp_node_picker(self, timeout: int = 10000) -> None:
        """Open the MCP node's project MCP picker and wait for its rows (EL-7159)."""
        self.ensure_mcp_node_panel_open(timeout=timeout)
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.mcp_node_toolkit_select.click(timeout=timeout)
        self.page.locator(self.MCP_NODE_PICKER_OPTION).first.wait_for(state="visible", timeout=timeout)

    def get_mcp_node_picker_create_new_count(self) -> int:
        """Count of the "Create new" action in the open MCP node picker menu (EL-7159)."""
        return self.page.locator(self.MCP_NODE_PICKER_CREATE_NEW).count()

    def search_mcp_node_picker(self, name: str, timeout: int = 10000) -> None:
        """Type *name* into the open MCP node picker's search field and wait for a matching row."""
        search = self.page.locator(self.MCP_NODE_PICKER_SEARCH).first
        search.wait_for(state="visible", timeout=timeout)
        search.fill(name)
        self.page.locator(self.MCP_NODE_PICKER_OPTION).filter(has_text=name).first.wait_for(
            state="visible", timeout=timeout
        )

    def select_mcp_node_picker_result(self, name: str, timeout: int = 10000) -> None:
        """Click the (filtered) picker row whose text contains *name*."""
        self.page.locator(self.MCP_NODE_PICKER_OPTION).filter(has_text=name).first.click(timeout=timeout)

    def get_mcp_node_picker_search_count(self) -> int:
        """Count of the search field in the open MCP node picker menu."""
        return self.page.locator(self.MCP_NODE_PICKER_SEARCH).count()

    def is_mcp_node_picker_listing(self, name: str, timeout: int = 10000) -> bool:
        """Whether the open MCP node picker lists a row containing *name* (EL-7159).

        The picker is a lazily loaded project-wide list, so the row is looked up through the
        picker's own search field and waited for rather than read from a point-in-time snapshot.
        """
        search = self.page.locator(self.MCP_NODE_PICKER_SEARCH)
        if search.count() > 0 and search.first.is_visible():
            search.first.fill(name)
        try:
            self.page.locator(self.MCP_NODE_PICKER_OPTION).filter(has_text=name).first.wait_for(
                state="visible", timeout=timeout
            )
        except Exception:
            return False
        return True

    def get_mcp_node_picker_option_count(self) -> int:
        """Count of rows currently listed in the open MCP node picker menu."""
        return self.page.locator(self.MCP_NODE_PICKER_OPTION).count()

    def _click_node_picker_option(
        self, options: Locator, search: Locator, name: str, timeout: int = 10000
    ) -> None:
        """Pick the row whose text contains *name* in an open node project picker menu."""
        options.first.wait_for(state="visible", timeout=timeout)
        if search.count() > 0 and search.first.is_visible():
            search.first.fill(name)
        match = options.filter(has_text=name).first
        match.wait_for(state="visible", timeout=timeout)
        match.click(timeout=timeout)
        logger.info("Picked '%s' in node picker", name)

    def _ensure_node_panel_open(self, select_locator, node_type: str, timeout: int = 10000) -> None:
        """Select the first *node_type* node if its config panel field is not visible yet."""
        if select_locator.is_visible():
            return
        node_id = self.wait_for_node_on_canvas(node_type, timeout=timeout)
        self._select_node(node_id)
        select_locator.wait_for(state="visible", timeout=timeout)

    def ensure_agent_node_panel_open(self, timeout: int = 10000) -> None:
        """Make sure the Agent node's config side panel is open (EL-7157/EL-7159)."""
        self._ensure_node_panel_open(self.agent_node_agent_select, "agent", timeout=timeout)

    def ensure_toolkit_node_panel_open(self, timeout: int = 10000) -> None:
        """Make sure the Toolkit node's config side panel is open (EL-7157/EL-7159)."""
        self._ensure_node_panel_open(self.toolkit_node_toolkit_select, "toolkit", timeout=timeout)

    def open_agent_node_picker(self, timeout: int = 10000) -> None:
        """Open the Agent node's "Agents & Pipelines" project picker and wait for its rows (EL-7159)."""
        self.ensure_agent_node_panel_open(timeout=timeout)
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.agent_node_agent_select.click(timeout=timeout)
        self.page.locator(self.AGENT_NODE_PICKER_OPTION).first.wait_for(state="visible", timeout=timeout)

    def expand_agent_node_advanced_section(self, timeout: int = 10000) -> None:
        """Open the Agent node's panel and expand its "Advanced" accordion (Input/Output/extra mappings).

        EL-7159 (class A, UI drift): Input/Output sit in the node panel's collapsed-by-default
        "Advanced" section. Idempotent.
        """
        self.ensure_agent_node_panel_open(timeout=timeout)
        toggle = self.node_panel_advanced_toggle
        toggle.wait_for(state="visible", timeout=timeout)
        if toggle.get_attribute("aria-expanded") != "true":
            toggle.click(timeout=timeout)
            expect(toggle).to_have_attribute("aria-expanded", "true", timeout=timeout)

    def open_new_schedule_page(self, timeout: int = 15000) -> None:
        """Click "+ Schedule" in the SCHEDULES section and wait for the create URL.

        Dismisses the platform banners first (the corner banner intercepts clicks),
        closes the node panel and, if the left column is collapsed, expands it.
        """
        while self.platform_banner_close.count() > 0:
            self.platform_banner_close.first.click(timeout=timeout)
        self.close_node_panel(timeout=timeout)
        if self.schedules_add_button.count() == 0:
            self.config_panel_collapse_button.click(timeout=timeout)
        self.schedules_add_button.click(timeout=timeout)
        # A dirty (unsaved) canvas raises "There are unsaved changes" - leaving discards them.
        self._leave_if_prompted()
        self.page.wait_for_url(re.compile(r"/schedules/create"), timeout=timeout)

    def _leave_if_prompted(self, timeout: int = 3000) -> bool:
        """Confirm the unsaved-changes warning if it appears; True when it did."""
        try:
            self.unsaved_leave_button.wait_for(state="visible", timeout=timeout)
        except PlaywrightTimeoutError:
            return False
        self.unsaved_leave_button.click(timeout=timeout)
        return True

    def wait_for_schedule_card_rule(self, schedule_id, timeout: int = 20000) -> str:
        """Wait for the schedule card to render (the section populates ~3-6s after load); return its rule line."""
        rule = self.SCHEDULE_CARD_RULE.within(self.page, schedule_id)
        expect(rule).to_have_count(1, timeout=timeout)
        return (rule.text_content() or "").strip()

    def expect_schedule_card_state(self, schedule_id, text: str, timeout: int = 10000) -> None:
        """Assert the schedule card's state chip reads `text` (e.g. "Active")."""
        expect(self.SCHEDULE_CARD_STATE.within(self.page, schedule_id)).to_have_text(text, timeout=timeout)

    def close_node_panel(self, timeout: int = 10000) -> None:
        """Close the node config side panel if open and wait until it is gone (restores the left TOOLS column)."""
        if self.node_panel_close_button.count() > 0:
            self.node_panel_close_button.click(timeout=timeout)
        self.node_panel_close_button.wait_for(state="detached", timeout=timeout)

    def wait_for_agent_node_agent_value(self, expected: str, timeout: int = 10000) -> str:
        """Wait until the Agent node's picker shows *expected* (the pick resolves the agent details async)."""
        self.agent_node_agent_select.wait_for(state="visible", timeout=timeout)
        expect(self.agent_node_agent_select).to_contain_text(expected, timeout=timeout)
        return self.get_agent_node_agent_value(timeout=timeout)

    def pick_agent_node_application(self, name: str, timeout: int = 10000) -> None:
        """Pick an agent or pipeline in the Agent node's project picker (EL-7159).

        The row is attached to the pipeline's TOOLS list immediately, but it is
        persisted (``application_relation`` PATCH) only on Save.
        """
        if self.page.locator(self.AGENT_NODE_PICKER_OPTION).count() == 0:
            self.open_agent_node_picker(timeout=timeout)
        self._click_node_picker_option(
            self.page.locator(self.AGENT_NODE_PICKER_OPTION),
            self.page.locator(self.AGENT_NODE_PICKER_SEARCH),
            name,
            timeout=timeout,
        )

    def save_and_wait_for_attach(
        self, attach_path: str, project_id: str, pipeline_id: int, timeout: int = 15000
    ) -> dict:
        """Click Save; wait for BOTH the deferred attach PATCH and the pipeline PUT (201).

        EL-7159: picking a toolkit/MCP/agent/pipeline in a node attaches it on Save.

        Args:
            attach_path: URL fragment of the attach endpoint, e.g.
                ``/tool/prompt_lib/`` (toolkit/MCP) or ``/application_relation/prompt_lib/``
                (agent/pipeline).
            project_id: Project id scoping the URL match.
            pipeline_id: The pipeline's numeric id.
            timeout: Maximum wait per response in milliseconds.

        Returns:
            Parsed JSON body of the attach PATCH's ``201`` response.
        """
        with self.page.expect_response(
            lambda r: f"{attach_path}{project_id}/" in r.url
            and r.request.method == "PATCH"
            and r.status == 201,
            timeout=timeout,
        ) as attach_info:
            with self.page.expect_response(
                lambda r: f"/application/prompt_lib/{project_id}/{pipeline_id}" in r.url
                and r.request.method == "PUT"
                and r.status == 201,
                timeout=timeout,
            ):
                self.save_button.evaluate("el => el.click()")
        return attach_info.value.json()

    def select_mcp_node_tool(self, tool_name: str, timeout: int = 5000) -> None:
        """Open the Tool dropdown and select *tool_name*.

        Args:
            tool_name: The tool's value (matches ``select-option-{tool_name}``).
            timeout: Maximum wait time for the dropdown / option.
        """
        self.open_mcp_node_tool_select(timeout=timeout)
        option = self.page.locator(self.SELECT_OPTION.format(tool_name))
        option.click(timeout=timeout)

    def get_mcp_node_input_mapping_value(self, param_name: str, timeout: int = 5000) -> str:
        """Read the current value of an Input-mapping "Value" field.

        Args:
            param_name: The tool parameter name (e.g. ``"repoName"``).
            timeout: Maximum wait time for the field to be visible.

        Returns:
            The field's current input value.
        """
        field = self.page.locator(self.MCP_NODE_INPUT_MAPPING_VALUE.format(param_name))
        field.wait_for(state="visible", timeout=timeout)
        return field.input_value()

    def fill_mcp_node_input_mapping_value(self, param_name: str, value: str, timeout: int = 5000) -> None:
        """Fill an Input-mapping "Value" field for a fixed-type tool parameter.

        Uses click + press_sequentially — MUI/React fields need real keyboard
        events for onChange to fire (.claude/rules/mui-patterns.md).

        Args:
            param_name: The tool parameter name (e.g. ``"repoName"``).
            value: The text to type.
            timeout: Maximum wait time for the field to be visible.
        """
        field = self.page.locator(self.MCP_NODE_INPUT_MAPPING_VALUE.format(param_name))
        field.wait_for(state="visible", timeout=timeout)
        field.click()
        field.press("Control+a")
        field.press("Delete")
        field.press_sequentially(value, delay=20)

    def _mcp_node_mapping_row_label(self, param_name: str) -> str:
        """Display label the panel renders for a raw schema key (first letter capitalised)."""
        return param_name[:1].upper() + param_name[1:]

    def get_mcp_node_input_mapping_type(self, param_name: str, timeout: int = 5000) -> str:
        """Read the Type select text (Fixed/F-String/Variable) of an MCP node Input-mapping row."""
        scope = self.page.locator(self.NODE_PANEL_BASIC_SECTION)
        select = self.MCP_NODE_INPUT_MAPPING_TYPE_SELECT.within(
            scope, self._mcp_node_mapping_row_label(param_name)
        )
        select.wait_for(state="visible", timeout=timeout)
        return (select.text_content() or "").replace("\u200b", "").strip()

    def select_mcp_node_input_mapping_type(self, param_name: str, type_value: str, timeout: int = 5000) -> None:
        """Open an MCP node Input-mapping row's Type select and choose *type_value*."""
        scope = self.page.locator(self.NODE_PANEL_BASIC_SECTION)
        select = self.MCP_NODE_INPUT_MAPPING_TYPE_SELECT.within(
            scope, self._mcp_node_mapping_row_label(param_name)
        )
        self._wait_for_open_popovers_closed(timeout=timeout)
        select.scroll_into_view_if_needed(timeout=timeout)
        select.click(timeout=timeout)
        option_value = self.TYPE_OPTION_VALUE_BY_LABEL.get(type_value, type_value)
        option = self.page.locator(self.SELECT_OPTION.format(option_value))
        option.wait_for(state="visible", timeout=timeout)
        option.click(timeout=timeout)

    def _mcp_node_variable_value_select(self, param_name: str) -> Locator:
        scope = self.page.locator(self.NODE_PANEL_BASIC_SECTION)
        return self.MCP_NODE_INPUT_MAPPING_VARIABLE_VALUE_SELECT.within(
            scope, self._mcp_node_mapping_row_label(param_name)
        )

    def select_mcp_node_input_mapping_variable_value(
        self, param_name: str, variable_name: str, timeout: int = 5000
    ) -> None:
        """Pick a state variable in a Variable-mode Value select of an MCP node row."""
        select = self._mcp_node_variable_value_select(param_name)
        select.wait_for(state="visible", timeout=timeout)
        self._wait_for_open_popovers_closed(timeout=timeout)
        select.click(timeout=timeout)
        self.select_open_listbox_option(variable_name, timeout=timeout)

    def get_mcp_node_input_mapping_variable_value(self, param_name: str, timeout: int = 5000) -> str:
        """Read the Variable-mode Value select text of an MCP node row."""
        select = self._mcp_node_variable_value_select(param_name)
        select.wait_for(state="visible", timeout=timeout)
        return (select.text_content() or "").replace("\u200b", "").strip()

    def is_mcp_node_input_mapping_value_input_absent(self, param_name: str, timeout: int = 5000) -> bool:
        """True once the text Value input of *param_name* is gone (row switched to Variable mode)."""
        from playwright.sync_api import expect

        try:
            expect(self.page.locator(self.MCP_NODE_INPUT_MAPPING_VALUE.format(param_name))).to_have_count(
                0, timeout=timeout
            )
            return True
        except Exception:
            return False

    def is_mcp_node_input_mapping_value_visible(self, param_name: str, timeout: int = 5000) -> bool:
        """Check whether an Input-mapping "Value" field is visible for *param_name*.

        Used right after a Tool selection to confirm the mapping section
        rendered a Value field for each of the new tool's parameters — a
        pure visibility/rendering check, distinct from reading its content
        (see ``get_mcp_node_input_mapping_value``).

        Args:
            param_name: The tool parameter name (e.g. ``"repoName"``).
            timeout: Maximum wait time for the field to appear.

        Returns:
            True if the field is visible within *timeout*, False otherwise.
        """
        field = self.page.locator(self.MCP_NODE_INPUT_MAPPING_VALUE.format(param_name))
        try:
            field.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False

    def has_mcp_node_required_input_mapping_count(self, required_count: int, timeout: int = 5000) -> bool:
        """Check the node panel's Basic section lists exactly *required_count* required Value fields.

        ELITEA-1954 (class A): replaces the retired 'Input mapping (required N)'
        heading check — the panel layout has no such heading; required params
        are rendered directly under Basic (optional ones only when set, under
        Advanced).
        """
        from playwright.sync_api import expect

        fields = self.page.locator(self.MCP_NODE_PANEL_BASIC_INPUT_MAPPING_VALUES)
        try:
            expect(fields).to_have_count(required_count, timeout=timeout)
            return True
        except AssertionError:
            return False

    def is_input_mapping_section_visible(self, required_count: int, timeout: int = 5000) -> bool:
        """Check whether the "Input mapping (required N)" accordion is visible.

        Args:
            required_count: Expected N in the accordion title.
            timeout: Maximum wait time.

        Returns:
            True if the section with the exact required count is visible.
        """
        heading = self.mcp_node_input_mapping_required_heading
        try:
            heading.wait_for(state="visible", timeout=timeout)
        except Exception:
            return False
        text = (heading.text_content() or "").strip()
        return text == f"Input mapping (required {required_count})"

    def open_mcp_node_input_select(self, timeout: int = 5000) -> None:
        """Open the MCP node's tool-agnostic Input dropdown.

        Mirrors ``open_toolkit_node_input_select`` / ``open_llm_node_input_select``
        — same underlying multi-select component (ELITEA-2037).
        """
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.mcp_node_input_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_mcp_node_input_variable(self, variable_name: str, timeout: int = 5000) -> None:
        """Open the MCP node's Input dropdown and select *variable_name*.

        The underlying control is ``role="listbox" aria-multiselectable="true"``
        (AFS step 10 note) — selecting doesn't auto-close the popover, so this
        closes it via Escape same as the sibling LLM/Toolkit node methods.
        """
        self.open_mcp_node_input_select(timeout=timeout)
        self._select_multi_select_option_and_close(variable_name, timeout=timeout)

    def get_mcp_node_input_value(self) -> str:
        """Read the MCP node's currently-selected Input display text."""
        text = (self.mcp_node_input_select.text_content() or "").replace("​", "")
        return text.strip()

    def open_mcp_node_output_select(self, timeout: int = 5000) -> None:
        """Open the MCP node's tool-agnostic Output dropdown."""
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.mcp_node_output_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_mcp_node_output_variable(self, variable_name: str, timeout: int = 5000) -> None:
        """Open the MCP node's Output dropdown and select *variable_name*."""
        self.open_mcp_node_output_select(timeout=timeout)
        self._select_multi_select_option_and_close(variable_name, timeout=timeout)

    def get_mcp_node_output_value(self) -> str:
        """Read the MCP node's currently-selected Output display text."""
        text = (self.mcp_node_output_select.text_content() or "").replace("​", "")
        return text.strip()

    # ------------------------------------------------------------------
    # Agent node inline config (ELITEA-2038)
    # ------------------------------------------------------------------

    def get_agent_node_agent_value(self, timeout: int = 5000) -> str:
        """Read the Agent node's currently-selected Agent display text.

        Pipelines Editor 2.0 (EL-7157, class A UI drift): the Agent select no longer sits on the
        canvas card (cards are view-only); it lives in the node's config side panel, so the panel
        is opened first. Both the select and the card's ``pipeline-node-summary-primary`` echo the
        YAML ``tool:`` name even while the relation is NOT attached; in that state DEV also shows
        the panel's "Agent not found" marker. An unresolved reference reads as "" (the pre-EL-7157
        select was empty in exactly that state), otherwise the select's text is returned.
        """
        opened_here = not self.agent_node_agent_select.is_visible()
        self.ensure_agent_node_panel_open(timeout=max(timeout, 10000))
        self.agent_node_agent_select.wait_for(state="visible", timeout=timeout)
        if self.agent_node_not_found.count() > 0 and self.agent_node_not_found.is_visible():
            text = ""
        else:
            text = (self.agent_node_agent_select.text_content() or "").replace("​", "").strip()
        if opened_here:
            # The open panel hides the left TOOLS column; restore it for the caller's next step.
            self.close_node_panel(timeout=max(timeout, 10000))
        return text

    def select_agent_node_agent(self, agent_name: str, timeout: int = 5000) -> None:
        """Open the Agent node's Agent dropdown and select *agent_name*.

        Args:
            agent_name: The attached agent's display name (matches
                ``select-option-{agent_name}``).
            timeout: Maximum wait time for the dropdown / option.
        """
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.agent_node_agent_select.click(timeout=timeout)
        option = self.page.locator(self.SELECT_OPTION.format(agent_name))
        option.wait_for(state="visible", timeout=timeout)
        option.click(timeout=timeout)

    def open_agent_node_input_select(self, timeout: int = 5000) -> None:
        """Open the Agent node's tool-agnostic Input dropdown."""
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.agent_node_input_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_agent_node_input_variable(self, variable_name: str, timeout: int = 5000) -> None:
        """Open the Agent node's Input dropdown and select *variable_name*.

        Multi-select (``role="listbox" aria-multiselectable="true"``, same as
        the sibling LLM/MCP/Toolkit node Input fields) — doesn't auto-close,
        so this closes it via Escape same as the sibling node methods.
        """
        self.open_agent_node_input_select(timeout=timeout)
        self._select_multi_select_option_and_close(variable_name, timeout=timeout)

    def get_agent_node_input_value(self) -> str:
        """Read the Agent node's currently-selected Input display text."""
        text = (self.agent_node_input_select.text_content() or "").replace("​", "")
        return text.strip()

    def open_agent_node_output_select(self, timeout: int = 5000) -> None:
        """Open the Agent node's tool-agnostic Output dropdown."""
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.agent_node_output_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_agent_node_output_variable(self, variable_name: str, timeout: int = 5000) -> None:
        """Open the Agent node's Output dropdown and select *variable_name*."""
        self.open_agent_node_output_select(timeout=timeout)
        self._select_multi_select_option_and_close(variable_name, timeout=timeout)

    def get_agent_node_output_value(self) -> str:
        """Read the Agent node's currently-selected Output display text."""
        text = (self.agent_node_output_select.text_content() or "").replace("​", "")
        return text.strip()

    def is_agent_node_input_mapping_section_visible(self, required_count: int, timeout: int = 5000) -> bool:
        """Check whether the Agent node's required Input-mapping field (TASK) is rendered.

        EL-7159 (class A, UI drift): the "Input mapping (required N)" accordion was replaced by the
        TASK field rendered directly in the node panel (``InputMappingFields``); it exists only
        once an Agent is bound to the node. The Agent node's schema has exactly one required key.

        Args:
            required_count: Expected number of required keys (always 1 — TASK).
            timeout: Maximum wait time.
        """
        if required_count != 1:
            return False
        field = self.page.locator(self.AGENT_NODE_INPUT_MAPPING_VALUE.format("task"))
        try:
            field.wait_for(state="visible", timeout=timeout)
        except Exception:
            return False
        return True

    def get_agent_node_input_mapping_type(self, param_name: str = "task", timeout: int = 5000) -> str:
        """Read the current Type select display value of the TASK Input-mapping row.

        Args:
            param_name: The mapping key's raw schema name — always ``"task"``
                for the Agent node (default provided for readability at call
                sites; kept parameterized for consistency with the sibling
                node-type methods rather than hardcoded).
            timeout: Maximum wait time for the select to be visible.
        """
        type_select = self.page.locator(self.AGENT_NODE_INPUT_MAPPING_TYPE.format(param_name))
        type_select.wait_for(state="visible", timeout=timeout)
        text = (type_select.text_content() or "").replace("​", "")
        return text.strip()

    def get_agent_node_input_mapping_value(self, param_name: str = "task", timeout: int = 5000) -> str:
        """Read the current value of the TASK Input-mapping "Value" field.

        Args:
            param_name: The mapping key's raw schema name — always ``"task"``.
            timeout: Maximum wait time for the field to be visible.
        """
        field = self.page.locator(self.AGENT_NODE_INPUT_MAPPING_VALUE.format(param_name))
        field.wait_for(state="visible", timeout=timeout)
        return field.input_value()

    def fill_agent_node_input_mapping_value(
        self, value: str, param_name: str = "task", timeout: int = 5000
    ) -> None:
        """Fill the TASK Input-mapping "Value" field.

        Uses click + press_sequentially — MUI/React fields need real keyboard
        events for onChange to fire (.claude/rules/mui-patterns.md).

        Args:
            value: The F-String text to type (e.g. containing ``{normalized_issue}``).
            param_name: The mapping key's raw schema name — always ``"task"``.
            timeout: Maximum wait time for the field to be visible.
        """
        field = self.page.locator(self.AGENT_NODE_INPUT_MAPPING_VALUE.format(param_name))
        field.wait_for(state="visible", timeout=timeout)
        field.click()
        field.press("Control+a")
        field.press("Delete")
        field.press_sequentially(value, delay=20)

    # ------------------------------------------------------------------
    # LLM node inline config (ELITEA-2004)
    # ------------------------------------------------------------------

    _LLM_NODE_SECTIONS = ("system", "task", "chat_history")
    # Sections rendered inside the node panel's collapsed-by-default "Advanced" accordion.
    _LLM_NODE_ADVANCED_SECTIONS = ("chat_history",)

    def ensure_node_panel_open(self, node_type: str = "llm", timeout: int = 5000) -> None:
        """Make sure the side panel of the *node_type* node is open (select the node if not).

        ELITEA-2004 / ELITEA-2014 (class A): node config renders in a side panel that
        exists only while a node is selected (it is open right after adding a node,
        closed after a page reload). No-op when the panel is already open.
        """
        if self.node_panel_advanced_toggle.is_visible():
            return
        node_id = self.wait_for_node_on_canvas(node_type, timeout=timeout)
        self._select_node(node_id)
        self.node_panel_advanced_toggle.wait_for(state="visible", timeout=timeout)

    def ensure_llm_node_panel_open(self, timeout: int = 5000) -> None:
        """Make sure the LLM node's side panel is open (see ``ensure_node_panel_open``)."""
        self.ensure_node_panel_open("llm", timeout=timeout)

    def expand_node_panel_advanced_section(self, timeout: int = 5000, node_type: str = "llm") -> None:
        """Expand the selected node's side-panel "Advanced" accordion if it is collapsed.

        ELITEA-2004 / ELITEA-2014 (class A, UI drift): node config moved from the
        canvas card into a node side panel whose "Advanced" section (LLM: CHAT
        HISTORY, Input, Output, Structured output; HITL: Input) is collapsed until
        opened (``NodeConfigSection.jsx``: ``defaultExpanded={isBasic}``).
        Idempotent: a strict no-op when already expanded.
        """
        self.ensure_node_panel_open(node_type, timeout=timeout)
        toggle = self.node_panel_advanced_toggle
        toggle.wait_for(state="visible", timeout=timeout)
        if toggle.get_attribute("aria-expanded") != "true":
            toggle.click(timeout=timeout)
            expect(toggle).to_have_attribute("aria-expanded", "true", timeout=timeout)
            if node_type == "llm":
                self.llm_node_chat_history_type_select.wait_for(state="visible", timeout=timeout)
            elif node_type == "hitl":
                self.hitl_node_input_select.wait_for(state="visible", timeout=timeout)

    def _llm_node_type_select_locator(self, section: str) -> Locator:
        """Return the class-level Type-select LocatorDescriptor for *section*."""
        if section not in self._LLM_NODE_SECTIONS:
            raise ValueError(f"Unknown LLM node section: {section!r}, expected one of {self._LLM_NODE_SECTIONS}")
        self.ensure_llm_node_panel_open()
        if section in self._LLM_NODE_ADVANCED_SECTIONS:
            self.expand_node_panel_advanced_section()
        return getattr(self, f"llm_node_{section}_type_select")

    def _llm_node_value_locator(self, section: str) -> Locator:
        """Return the class-level Value-field LocatorDescriptor for *section*."""
        if section not in self._LLM_NODE_SECTIONS:
            raise ValueError(f"Unknown LLM node section: {section!r}, expected one of {self._LLM_NODE_SECTIONS}")
        self.ensure_llm_node_panel_open()
        if section in self._LLM_NODE_ADVANCED_SECTIONS:
            self.expand_node_panel_advanced_section()
        return getattr(self, f"llm_node_{section}_value")

    # Variable-mode Value select's role="combobox" display element carries a
    # SEPARATE, "-combobox"-suffixed testid from the field's normal one
    # (SingleSelect.jsx's SelectDisplayProps={{'data-testid': `${dataTestId}-combobox`}}) —
    # the field's own testid (e.g. "pipeline-llm-node-system-value") lands on
    # the outer FormControl/Select root instead, which has no role attribute.
    # Same class-level template-constant mechanism as SELECT_OPTION for a
    # dynamic (base-testid-parameterized) selector.
    LLM_NODE_VALUE_COMBOBOX = '[data-testid="{}-combobox"]'

    def _llm_node_value_field_testid(self, section: str) -> str:
        """Return the base ``data-testid`` string of *section*'s Value-field LocatorDescriptor."""
        if section not in self._LLM_NODE_SECTIONS:
            raise ValueError(f"Unknown LLM node section: {section!r}, expected one of {self._LLM_NODE_SECTIONS}")
        descriptor = getattr(type(self), f"llm_node_{section}_value")
        return descriptor.testid

    def get_llm_node_section_value_combobox_locator(self, section: str) -> Locator:
        """Return the Variable-mode Value select's ``role="combobox"`` display element for *section*.

        Only present/visible when *section*'s current Type is ``"Variable"``
        — proves the Value field is specifically a MUI Select combobox, not
        just "some non-textarea element" (see ``get_llm_node_section_value_field_shape``).

        Args:
            section: One of ``"system"``, ``"task"``, ``"chat_history"``.
        """
        base_testid = self._llm_node_value_field_testid(section)
        return self.page.locator(self.LLM_NODE_VALUE_COMBOBOX.format(base_testid))

    def _wait_for_field_selection_applied(self, field: Locator, timeout: int = 5000) -> None:
        """Wait until *field*'s full value is selected, or it has nothing to select.

        ``Locator.select_text()`` performs the browser selection
        synchronously, but a MUI controlled-input re-render can reset
        ``selectionStart``/``selectionEnd`` on the next tick — poll the real
        DOM selection state (not a fixed delay) before sending Backspace, so
        Backspace can't race a not-yet-applied selection. Same pattern as
        ``McpFormPage._wait_for_selection_applied``.
        """
        handle = field.element_handle()
        self.page.wait_for_function(
            """(el) => el.value.length === 0 ||
               (el.selectionStart === 0 && el.selectionEnd === el.value.length)""",
            arg=handle,
            timeout=timeout,
        )

    def _fill_node_field_value(self, field: Locator, value: str, timeout: int = 5000) -> None:
        """Replace *field*'s content with *value*, robust against pre-populated MUI fields.

        ``press("Control+a")`` does not reliably select-all on a
        pre-populated MUI field — live-confirmed for the LLM node's CHAT
        HISTORY Value field (default ``"[]"``): the caret landed at the end
        instead of selecting, so subsequent typing appended
        (``"[]"`` + ``"[]"`` -> ``"[][]"``) rather than replacing. Uses
        ``select_text()`` + ``Backspace`` instead — the same reliable-clear
        pattern already used by ``McpFormPage._fill_text_input`` /
        ``SkillFormPage.fill_instructions``. MUI/React fields need real
        keyboard events for onChange to fire (.claude/rules/mui-patterns.md),
        so this never uses ``fill()``.

        Args:
            field: The value-field Locator (LLM node section or Toolkit
                node Input-mapping row).
            value: The text to type.
            timeout: Maximum wait time in milliseconds.
        """
        field.wait_for(state="visible", timeout=timeout)
        field.click()
        field.select_text()
        self._wait_for_field_selection_applied(field, timeout=timeout)
        field.press("Backspace")
        field.press_sequentially(value, delay=20)

    def get_llm_node_section_type(self, section: str, timeout: int = 5000) -> str:
        """Read the current Type select value for *section* (system/task/chat_history).

        Args:
            section: One of ``"system"``, ``"task"``, ``"chat_history"``.
            timeout: Maximum wait time for the select to be visible.
        """
        type_select = self._llm_node_type_select_locator(section)
        type_select.wait_for(state="visible", timeout=timeout)
        # MUI's empty-select rendering is a zero-width space (U+200B), not
        # an empty string — same gotcha as get_mcp_node_toolkit_value.
        text = (type_select.text_content() or "").replace("​", "")
        return text.strip()

    def select_llm_node_section_type(self, section: str, type_value: str, timeout: int = 5000) -> None:
        """Open *section*'s Type select and choose *type_value* (Fixed/F-String/Variable).

        Args:
            section: One of ``"system"``, ``"task"``, ``"chat_history"``.
            type_value: Option display text, e.g. ``"F-String"``.
            timeout: Maximum wait time for the dropdown / option.
        """
        type_select = self._llm_node_type_select_locator(section)
        self._wait_for_open_popovers_closed(timeout=timeout)
        type_select.click(timeout=timeout)
        option_value = self.TYPE_OPTION_VALUE_BY_LABEL.get(type_value, type_value)
        option = self.page.locator(self.SELECT_OPTION.format(option_value))
        option.wait_for(state="visible", timeout=timeout)
        option.click(timeout=timeout)

    def fill_llm_node_section_value(self, section: str, value: str, timeout: int = 5000) -> None:
        """Fill *section*'s Value field.

        Uses click + press_sequentially — MUI/React fields need real keyboard
        events for onChange to fire (.claude/rules/mui-patterns.md).

        Args:
            section: One of ``"system"``, ``"task"``, ``"chat_history"``.
            value: The text to type.
            timeout: Maximum wait time for the field to be visible.
        """
        value_field = self._llm_node_value_locator(section)
        self._fill_node_field_value(value_field, value, timeout=timeout)

    def get_llm_node_section_value(self, section: str) -> str:
        """Read *section*'s current Value field content.

        Args:
            section: One of ``"system"``, ``"task"``, ``"chat_history"``.
        """
        return self._llm_node_value_locator(section).input_value()

    def get_llm_node_section_value_field_shape(self, section: str, timeout: int = 5000) -> dict:
        """Return the DOM element identity of *section*'s Value field.

        Distinguishes the Fixed/F-String ``<textarea>`` from the
        Variable-mode MUI ``Select`` (``role="combobox"``) by DOM element
        identity, not just displayed text — a regression that left the old
        textarea mounted (with a stale leftover value) instead of swapping
        to the new Select would otherwise look like a pass if only text
        content were checked.

        Args:
            section: One of ``"system"``, ``"task"``, ``"chat_history"``.
            timeout: Maximum wait time for the field to be visible.

        Returns:
            ``{"tag_name": <UPPERCASE tag>, "role": <role attribute or None>}``
        """
        value_field = self._llm_node_value_locator(section)
        value_field.wait_for(state="visible", timeout=timeout)
        tag_name = value_field.evaluate("el => el.tagName")
        role = value_field.get_attribute("role")
        return {"tag_name": tag_name, "role": role}

    def get_llm_node_section_variable_value(self, section: str, timeout: int = 5000) -> str:
        """Read *section*'s Value field when its Type is ``"Variable"``.

        In Variable mode the Value field renders as a MUI ``Select``
        (``role="combobox"``), not a text input — ``input_value()`` (used by
        ``get_llm_node_section_value`` for Fixed/F-String) throws on this
        element. Reads ``text_content()`` with the same zero-width-space
        strip as ``get_llm_node_section_type`` (MUI's empty-select rendering
        is U+200B, not an empty string).

        Args:
            section: One of ``"system"``, ``"task"``, ``"chat_history"``.
            timeout: Maximum wait time for the field to be visible.
        """
        value_field = self._llm_node_value_locator(section)
        value_field.wait_for(state="visible", timeout=timeout)
        text = (value_field.text_content() or "").replace("​", "")
        return text.strip()

    def open_llm_node_section_type_select(self, section: str, timeout: int = 5000) -> None:
        """Open *section*'s Type select without choosing an option.

        Use when the caller needs to inspect the open option list (e.g. via
        ``get_open_listbox_option_testids``) before selecting one — mirrors
        ``open_llm_node_input_select``. When no prior inspection is needed,
        prefer ``select_llm_node_section_type``, which opens and selects in
        one call.

        Args:
            section: One of ``"system"``, ``"task"``, ``"chat_history"``.
            timeout: Maximum wait time for the select / popover.
        """
        type_select = self._llm_node_type_select_locator(section)
        self._wait_for_open_popovers_closed(timeout=timeout)
        type_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def open_llm_node_section_variable_value_select(self, section: str, timeout: int = 5000) -> None:
        """Open *section*'s Value select without choosing an option.

        Only valid when *section*'s current Type is ``"Variable"`` — at any
        other Type the Value field is a text input, not a select. Use when
        the caller needs to inspect the open option list (e.g. via
        ``get_open_listbox_option_testids``) before selecting one.

        Args:
            section: One of ``"system"``, ``"task"``, ``"chat_history"``.
            timeout: Maximum wait time for the select / popover.
        """
        value_field = self._llm_node_value_locator(section)
        self._wait_for_open_popovers_closed(timeout=timeout)
        value_field.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_llm_node_section_variable_value(
        self, section: str, variable_name: str, timeout: int = 5000
    ) -> None:
        """Open *section*'s Value select (Variable mode) and choose *variable_name*.

        Against the same ``_llm_node_value_locator`` field
        ``fill_llm_node_section_value``/``get_llm_node_section_value`` use for
        Fixed/F-String — only the read/write mechanism differs by the widget
        the current Type renders.

        Args:
            section: One of ``"system"``, ``"task"``, ``"chat_history"``.
            variable_name: The state variable's option value (e.g. ``"input"``).
            timeout: Maximum wait time for the select / option.
        """
        self.open_llm_node_section_variable_value_select(section, timeout=timeout)
        self.select_open_listbox_option(variable_name, timeout=timeout)

    def _wait_for_open_popovers_closed(self, timeout: int = 5000) -> None:
        """Wait until no select-option-* row is visible anywhere on the page.

        Selecting an option normally closes its own popover synchronously,
        but the close animation/unmount can still be in flight when the very
        next call opens a DIFFERENT select immediately after (e.g. the LLM/
        Toolkit node's consecutive Input -> Output selects) — the
        still-closing popover's backdrop then intercepts the next select's
        click (live-confirmed: "element ... intercepts pointer events").
        Testid-based (``SELECT_OPTION_PREFIX`` — the same
        ``select-option-{value}`` family every dropdown option carries,
        SingleSelectMenuItem.jsx) rather than a raw MUI popover class, per
        .agents/testing.md § Locator policy. Best-effort — if nothing is
        open this returns immediately.
        """
        from playwright.sync_api import expect

        try:
            expect(self.page.locator(self.SELECT_OPTION_PREFIX)).to_have_count(0, timeout=timeout)
        except Exception:
            pass

    def open_llm_node_input_select(self, timeout: int = 5000) -> None:
        """Open the LLM node's Input dropdown."""
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.expand_node_panel_advanced_section(timeout=timeout)
        self.llm_node_input_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def _select_multi_select_option_and_close(self, variable_name: str, timeout: int = 5000) -> None:
        """Select *variable_name* in the currently-open multi-select listbox, then close it.

        The Input/Output state-variable selects (LLM and Toolkit node) are
        MUI multi-selects (``InputSelect``/``OutputSelect``: ``multiple``) —
        selecting an option does NOT auto-close the popover, unlike a
        single-select (Toolkit/Tool). Left open, the still-visible popover
        intercepts the next select's click (live-confirmed: "intercepts
        pointer events" when opening a second select right after). Closes
        via Escape and waits for the popover to actually leave the DOM.
        """
        self.select_open_listbox_option(variable_name, timeout=timeout)
        self.page.keyboard.press("Escape")
        self._wait_for_open_popovers_closed(timeout=timeout)

    def select_llm_node_input_variable(self, variable_name: str, timeout: int = 5000) -> None:
        """Open the Input dropdown and select *variable_name*."""
        self.open_llm_node_input_select(timeout=timeout)
        self._select_multi_select_option_and_close(variable_name, timeout=timeout)

    def get_llm_node_input_value(self) -> str:
        """Read the LLM node's currently-selected Input display text."""
        text = (self.llm_node_input_select.text_content() or "").replace("​", "")
        return text.strip()

    def open_llm_node_output_select(self, timeout: int = 5000) -> None:
        """Open the LLM node's Output dropdown.

        Clicks near the field's right edge (where the dropdown arrow icon
        renders) rather than its geometric center. A plain center click is
        fine while the field is empty or holds 0-1 chips, but once 3+
        variables are selected the rendered chips occupy enough width that
        the bounding box's center point can land ON a chip's own delete
        ("x") icon instead of the field background — clicking there removes
        that chip instead of opening the dropdown (confirmed live,
        ELITEA-2045: selecting a 3rd/4th Output variable via a center click
        silently failed to open the popover at all, with the chip count
        frozen at 2). The right-edge offset is safe for any chip count —
        chips are left-aligned and the arrow icon area is never covered.
        """
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.expand_node_panel_advanced_section(timeout=timeout)
        self.llm_node_output_select.wait_for(state="visible", timeout=timeout)
        self.llm_node_output_select.scroll_into_view_if_needed(timeout=timeout)
        box = self.llm_node_output_select.bounding_box()
        if box:
            self.llm_node_output_select.click(
                position={"x": max(box["width"] - 20, 1), "y": box["height"] / 2}, timeout=timeout
            )
        else:
            self.llm_node_output_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_llm_node_output_variable(self, variable_name: str, timeout: int = 5000) -> None:
        """Open the Output dropdown and select *variable_name*."""
        self.open_llm_node_output_select(timeout=timeout)
        self._select_multi_select_option_and_close(variable_name, timeout=timeout)

    def get_llm_node_output_value(self) -> str:
        """Read the LLM node's currently-selected Output display text.

        Adjust (class A, UI drift): the Output field lives in the node side
        panel's collapsed "Advanced" section — open/expand it before reading.
        """
        self.expand_node_panel_advanced_section()
        text = (self.llm_node_output_select.text_content() or "").replace("​", "")
        return text.strip()

    def get_llm_node_toolkits_value(self) -> str:
        """Read the LLM node's currently-selected Toolkits display text (chip text).

        Mirrors :meth:`get_llm_node_output_value` — reads the testid-anchored
        field's own ``text_content()`` directly, no need to open the
        dropdown first (ELITEA-2059 adjust round: this case's pipeline wires
        the toolkit into ``tool_names`` at creation time via the API — AFS §
        Automation Hints' recommended fixture shape — so the test only ever
        READS the resulting chip, never opens the select to change it).
        """
        # ELITEA-2059 (class A, UI drift): canvas node cards are view-only
        # summaries; the Toolkits select renders in the node config side panel,
        # which exists only while the node is selected (see ELITEA-1954).
        opened_here = False
        if not self.llm_node_toolkits_select.is_visible():
            node_id = self.wait_for_node_on_canvas("llm")
            self._select_node(node_id)
            self.llm_node_toolkits_select.wait_for(state="visible", timeout=10000)
            opened_here = True
        text = (self.llm_node_toolkits_select.text_content() or "").replace("​", "")
        if opened_here:
            # An open node panel collapses the left config column (TOOLS/MODULES);
            # close it so later steps can reach the Attachments switch.
            self.node_panel_close_button.click(timeout=10000)
            self.node_panel_close_button.wait_for(state="detached", timeout=10000)
        return text.strip()

    # ------------------------------------------------------------------
    # Code node inline config (ELITEA-2009)
    # ------------------------------------------------------------------
    #
    # Single CODE section (variableName="code" on the shared
    # SimpleLLMInputItem component) — unlike the LLM node's 3-section
    # SYSTEM/TASK/CHAT HISTORY dispatch, no section-name parameter is
    # needed here. Reuses the same generic helpers
    # (``_fill_node_field_value``, ``_select_multi_select_option_and_close``,
    # ``_wait_for_open_popovers_closed``) the LLM node methods above use.

    def ensure_code_node_panel_open(self, timeout: int = 10000) -> None:
        """Make sure the Code node's config side panel is open (select the node if not).

        ELITEA-2009 (class A, UI drift): node config renders in a side panel that
        exists only while a node is selected (open right after adding a node,
        closed after a page reload). No-op when the panel is already open.
        """
        self._ensure_node_panel_open(self.code_node_type_select, "code", timeout=timeout)

    def expand_code_node_advanced_section(self, timeout: int = 10000) -> None:
        """Open the Code node's panel and expand its collapsed "Advanced" accordion (Input/Output/Structured output).

        ELITEA-2009 (class A, UI drift; NodeConfigSection.jsx ``defaultExpanded={isBasic}``).
        Idempotent.
        """
        self.ensure_code_node_panel_open(timeout=timeout)
        toggle = self.node_panel_advanced_toggle
        toggle.wait_for(state="visible", timeout=timeout)
        if toggle.get_attribute("aria-expanded") != "true":
            toggle.click(timeout=timeout)
            expect(toggle).to_have_attribute("aria-expanded", "true", timeout=timeout)

    def get_code_node_type(self, timeout: int = 5000) -> str:
        """Read the Code node's CODE section Type select current value."""
        self.ensure_code_node_panel_open(timeout=timeout)
        self.code_node_type_select.wait_for(state="visible", timeout=timeout)
        # MUI's empty-select rendering is a zero-width space (U+200B), not
        # an empty string — same gotcha as get_llm_node_section_type.
        text = (self.code_node_type_select.text_content() or "").replace("​", "")
        return text.strip()

    def select_code_node_type(self, type_value: str, timeout: int = 5000) -> None:
        """Open the CODE section's Type select and choose *type_value* (Fixed/F-String/Variable).

        Args:
            type_value: Option display text, e.g. ``"Fixed"``.
            timeout: Maximum wait time for the dropdown / option.
        """
        self.ensure_code_node_panel_open(timeout=timeout)
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.code_node_type_select.click(timeout=timeout)
        option_value = self.TYPE_OPTION_VALUE_BY_LABEL.get(type_value, type_value)
        option = self.page.locator(self.SELECT_OPTION.format(option_value))
        option.wait_for(state="visible", timeout=timeout)
        option.click(timeout=timeout)

    def fill_code_node_value(self, value: str, timeout: int = 5000) -> None:
        """Fill the CODE section's Value field (Python code textarea).

        Plain MUI textarea (``Input.InputBase``/``AIAssistantInput``) — NOT
        CodeMirror/Monaco despite the component receiving ``language="python"``
        internally, which only affects the SEPARATE full-screen AI Assistant
        modal (confirmed live, ELITEA-2009, same pattern as the Router node's
        ``language="jinja"`` Condition field). Uses click + press_sequentially
        — MUI/React fields need real keyboard events for onChange to fire
        (.claude/rules/mui-patterns.md). Multi-line text (embedded ``\\n``)
        is typed correctly via ``press_sequentially``, confirmed live.

        Args:
            value: The Python code to type (may be multi-line).
            timeout: Maximum wait time for the field to be visible.
        """
        self.ensure_code_node_panel_open(timeout=timeout)
        self._fill_node_field_value(self.code_node_value, value, timeout=timeout)

    def get_code_node_value(self) -> str:
        """Read the CODE section's Value field current content."""
        self.ensure_code_node_panel_open()
        return self.code_node_value.input_value()

    def open_code_node_input_select(self, timeout: int = 5000) -> None:
        """Open the Code node's Input dropdown (expands the panel's Advanced section first)."""
        self.expand_code_node_advanced_section(timeout=timeout)
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.code_node_input_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_code_node_input_variable(self, variable_name: str, timeout: int = 5000) -> None:
        """Open the Input dropdown and select *variable_name*."""
        self.open_code_node_input_select(timeout=timeout)
        self._select_multi_select_option_and_close(variable_name, timeout=timeout)

    def get_code_node_input_value(self) -> str:
        """Read the Code node's currently-selected Input display text."""
        self.expand_code_node_advanced_section()
        text = (self.code_node_input_select.text_content() or "").replace("​", "")
        return text.strip()

    def open_code_node_output_select(self, timeout: int = 5000) -> None:
        """Open the Code node's Output dropdown (expands the panel's Advanced section first)."""
        self.expand_code_node_advanced_section(timeout=timeout)
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.code_node_output_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_code_node_output_variable(self, variable_name: str, timeout: int = 5000) -> None:
        """Open the Output dropdown and select *variable_name*.

        Args:
            variable_name: Must already be a pipeline state variable (Output,
                like Input, only lists EXISTING state vars — it is not a
                freeform/creatable field; add a custom variable via
                :meth:`add_state_variable` first if *variable_name* isn't
                one of the built-in ``input``/``messages`` vars — confirmed
                live, ELITEA-2009).
        """
        self.open_code_node_output_select(timeout=timeout)
        self._select_multi_select_option_and_close(variable_name, timeout=timeout)

    def get_code_node_output_value(self) -> str:
        """Read the Code node's currently-selected Output display text."""
        self.expand_code_node_advanced_section()
        text = (self.code_node_output_select.text_content() or "").replace("​", "")
        return text.strip()

    # ------------------------------------------------------------------
    # Printer node inline config (ELITEA-2039)
    # ------------------------------------------------------------------
    #
    # Single PRINTER section (variableName="printer" on the shared
    # SimpleLLMInputItem component) plus a standalone Final Message field
    # (AIAssistantInput, NOT part of SimpleLLMInputs). No Input/Output
    # state-var selects and no Interrupt/Structured-output controls exist
    # on this node type (confirmed via source + live DOM — see class-level
    # docstring above). Reuses the same generic helpers
    # (``_fill_node_field_value``, ``_wait_for_open_popovers_closed``) the
    # LLM/Code node methods above use.

    def ensure_printer_node_panel_open(self, timeout: int = 10000) -> None:
        """Make sure the Printer node's config side panel is open (select the node if not).

        ELITEA-2039 (class A, UI drift; EL-7157): canvas cards are view-only, the
        PRINTER Type/Value and Final Message fields live in the node side panel,
        which is open right after adding a node and closed after a page reload.
        No-op when the panel is already open.
        """
        self._ensure_node_panel_open(self.printer_node_type_select, "printer", timeout=timeout)

    def get_printer_node_type(self, timeout: int = 5000) -> str:
        """Read the Printer node's PRINTER section Type select current value."""
        self.ensure_printer_node_panel_open()
        self.printer_node_type_select.wait_for(state="visible", timeout=timeout)
        # MUI's empty-select rendering is a zero-width space (U+200B), not
        # an empty string — same gotcha as get_code_node_type.
        text = (self.printer_node_type_select.text_content() or "").replace("​", "")
        return text.strip()

    def select_printer_node_type(self, type_value: str, timeout: int = 5000) -> None:
        """Open the PRINTER section's Type select and choose *type_value* (Fixed/F-String/Variable).

        Args:
            type_value: Option display text, e.g. ``"F-String"``.
            timeout: Maximum wait time for the dropdown / option.
        """
        self.ensure_printer_node_panel_open()
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.printer_node_type_select.click(timeout=timeout)
        option_value = self.TYPE_OPTION_VALUE_BY_LABEL.get(type_value, type_value)
        option = self.page.locator(self.SELECT_OPTION.format(option_value))
        option.wait_for(state="visible", timeout=timeout)
        option.click(timeout=timeout)

    def fill_printer_node_value(self, value: str, timeout: int = 5000) -> None:
        """Fill the PRINTER section's Value field.

        Plain MUI textarea (``Input.InputBase``/``AIAssistantInput``) — same
        shape as the Code node's CODE Value field. Uses click +
        press_sequentially — MUI/React fields need real keyboard events for
        onChange to fire (.claude/rules/mui-patterns.md). Embedded literal
        ``\\n`` characters (as opposed to real newlines) are typed and read
        back correctly, confirmed live.

        Args:
            value: The f-string/text value to type.
            timeout: Maximum wait time for the field to be visible.
        """
        self.ensure_printer_node_panel_open()
        self._fill_node_field_value(self.printer_node_value, value, timeout=timeout)

    def get_printer_node_value(self) -> str:
        """Read the PRINTER section's Value field current content."""
        self.ensure_printer_node_panel_open()
        return self.printer_node_value.input_value()

    def fill_printer_node_value_for_node(self, node_id: str, value: str, timeout: int = 5000) -> None:
        """Fill the Value field of the SPECIFIC Printer node *node_id*.

        Since EL-7157 canvas cards are view-only: the PRINTER Value textarea
        renders only in the node's side config panel. Opens *node_id*'s panel
        (:meth:`open_node_panel` — bound to that node via its Name input, so
        the page-wide :attr:`printer_node_value` is unambiguous), fills it, and
        closes the panel so later canvas drags/connects are not covered.

        Args:
            node_id: The data-id of the target Printer node (e.g. the
                renamed id from :meth:`edit_node_name`).
            value: The f-string/text value to type.
            timeout: Maximum wait time for the field to be visible.
        """
        self.open_node_panel(node_id, timeout=max(timeout, 10000))
        self._fill_node_field_value(self.printer_node_value, value, timeout=timeout)
        self._close_node_panel_if_open(timeout=max(timeout, 10000))

    def get_printer_node_value_for_node(self, node_id: str) -> str:
        """Read the Value field content of the SPECIFIC Printer node *node_id*.

        Sibling of :meth:`fill_printer_node_value_for_node` — opens the node's
        side panel, reads the field, closes the panel.
        """
        self.open_node_panel(node_id)
        self.printer_node_value.wait_for(state="visible", timeout=10000)
        value = self.printer_node_value.input_value()
        self._close_node_panel_if_open()
        return value

    def _close_node_panel_if_open(self, timeout: int = 10000) -> None:
        """Close the node side panel if one is open (state-driven wait)."""
        if self.node_panel_close_button.is_visible():
            self.node_panel_close_button.click()
            self.node_panel_close_button.wait_for(state="detached", timeout=timeout)

    def fill_printer_node_final_message(self, value: str, timeout: int = 5000) -> None:
        """Fill the Printer node's Final Message field.

        Plain MUI textarea (``Input.InputBase``/``AIAssistantInput``), a
        standalone field outside ``SimpleLLMInputs`` — confirmed live.

        Args:
            value: The final-message text to type.
            timeout: Maximum wait time for the field to be visible.
        """
        self.ensure_printer_node_panel_open()
        self._fill_node_field_value(self.printer_node_final_message_input, value, timeout=timeout)

    def get_printer_node_final_message(self) -> str:
        """Read the Printer node's Final Message field current content."""
        self.ensure_printer_node_panel_open()
        return self.printer_node_final_message_input.input_value()

    def ensure_state_modifier_node_panel_open(self, timeout: int = 10000) -> None:
        """Make sure the State modifier node's config side panel is open (select the node if not).

        ELITEA-2035 (class A, UI drift; EL-7157): canvas cards are view-only; the Jinja
        Template / Variables to clean fields live in the node side panel, which is open
        right after adding a node and closed after a page reload. No-op when already open.
        """
        self._ensure_node_panel_open(self.state_modifier_node_template, "state_modifier", timeout=timeout)

    def expand_state_modifier_node_advanced_section(self, timeout: int = 10000) -> None:
        """Open the State modifier panel and expand its collapsed-by-default "Advanced" accordion.

        ELITEA-2035 (class A, UI drift): Input / Output sit in the panel's "Advanced"
        section. Idempotent.
        """
        self.ensure_state_modifier_node_panel_open(timeout=timeout)
        toggle = self.node_panel_advanced_toggle
        toggle.wait_for(state="visible", timeout=timeout)
        if toggle.get_attribute("aria-expanded") != "true":
            toggle.click(timeout=timeout)
            expect(toggle).to_have_attribute("aria-expanded", "true", timeout=timeout)
        self.state_modifier_node_input_select.wait_for(state="visible", timeout=timeout)

    def fill_state_modifier_node_template(self, value: str, timeout: int = 5000) -> None:
        """Fill the State modifier node's Jinja Template field.

        Plain MUI textarea (``Input.InputBase``/``AIAssistantInput``, ``onInput``
        handler) — NOT CodeMirror/Monaco despite the component receiving
        ``language="jinja"`` internally, which only affects the SEPARATE
        full-screen AI Assistant modal (confirmed live, ELITEA-2035, same
        pattern already documented for the Router/Decision/Code node Jinja/
        AIAssistantInput fields). Uses click + press_sequentially — MUI/React
        fields need real keyboard events for onChange to fire
        (.claude/rules/mui-patterns.md). Multi-line text (embedded ``\\n``)
        types and reads back correctly, confirmed live.

        Args:
            value: The Jinja template text to type (may be multi-line).
            timeout: Maximum wait time for the field to be visible.
        """
        self.ensure_state_modifier_node_panel_open()
        self._fill_node_field_value(self.state_modifier_node_template, value, timeout=timeout)

    def get_state_modifier_node_template(self) -> str:
        """Read the State modifier node's Jinja Template field current content."""
        self.ensure_state_modifier_node_panel_open()
        return self.state_modifier_node_template.input_value()

    def open_state_modifier_node_variables_to_clean_select(self, timeout: int = 5000) -> None:
        """Open the State modifier node's 'Variables to clean' dropdown.

        Despite the case text describing this as an "expandable section", it
        is the SAME tool-agnostic multi-select component as Input/Output
        (``FlowEditorSelect.InputSelect``, ``inputFieldName="variables_to_clean"``)
        — confirmed live, ELITEA-2035: no accordion/expand affordance exists,
        it is a plain combobox that opens a dropdown like every other
        Input/Output select in this node family.
        """
        self.ensure_state_modifier_node_panel_open(timeout=timeout)
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.state_modifier_node_variables_to_clean_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_state_modifier_node_variables_to_clean_variable(self, variable_name: str, timeout: int = 5000) -> None:
        """Open the 'Variables to clean' dropdown and select *variable_name*."""
        self.open_state_modifier_node_variables_to_clean_select(timeout=timeout)
        self._select_multi_select_option_and_close(variable_name, timeout=timeout)

    def get_state_modifier_node_variables_to_clean_value(self) -> str:
        """Read the State modifier node's currently-selected 'Variables to clean' display text."""
        self.ensure_state_modifier_node_panel_open()
        text = (self.state_modifier_node_variables_to_clean_select.text_content() or "").replace("​", "")
        return text.strip()

    def open_state_modifier_node_input_select(self, timeout: int = 5000) -> None:
        """Open the State modifier node's Input dropdown."""
        self.expand_state_modifier_node_advanced_section(timeout=timeout)
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.state_modifier_node_input_select.scroll_into_view_if_needed(timeout=timeout)
        self.state_modifier_node_input_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_state_modifier_node_input_variable(self, variable_name: str, timeout: int = 5000) -> None:
        """Open the Input dropdown and select *variable_name*.

        Args:
            variable_name: Must already be a pipeline state variable — the
                built-in ``input``/``messages``, or a custom variable added
                via :meth:`add_state_variable` first (confirmed live,
                ELITEA-2035: this select, like Code/Decision's Input, only
                lists EXISTING state vars, it is not a freeform/creatable
                field).
        """
        self.open_state_modifier_node_input_select(timeout=timeout)
        self._select_multi_select_option_and_close(variable_name, timeout=timeout)

    def get_state_modifier_node_input_value(self) -> str:
        """Read the State modifier node's currently-selected Input display text."""
        self.expand_state_modifier_node_advanced_section()
        text = (self.state_modifier_node_input_select.text_content() or "").replace("​", "")
        return text.strip()

    def open_state_modifier_node_output_select(self, timeout: int = 5000) -> None:
        """Open the State modifier node's Output dropdown."""
        self.expand_state_modifier_node_advanced_section(timeout=timeout)
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.state_modifier_node_output_select.scroll_into_view_if_needed(timeout=timeout)
        self.state_modifier_node_output_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_state_modifier_node_output_variable(self, variable_name: str, timeout: int = 5000) -> None:
        """Open the Output dropdown and select *variable_name*.

        Args:
            variable_name: Must already be a pipeline state variable (Output,
                like Input, only lists EXISTING state vars — it is not a
                freeform/creatable field; add a custom variable via
                :meth:`add_state_variable` first if *variable_name* isn't
                one of the built-in ``input``/``messages`` vars — confirmed
                live, ELITEA-2035).
        """
        self.open_state_modifier_node_output_select(timeout=timeout)
        self._select_multi_select_option_and_close(variable_name, timeout=timeout)

    def get_state_modifier_node_output_value(self) -> str:
        """Read the State modifier node's currently-selected Output display text."""
        self.expand_state_modifier_node_advanced_section()
        text = (self.state_modifier_node_output_select.text_content() or "").replace("​", "")
        return text.strip()

    # ------------------------------------------------------------------
    # Toolkit node inline config (ELITEA-2010)
    # ------------------------------------------------------------------

    def get_toolkit_node_toolkit_value(self, timeout: int = 5000) -> str:
        """Read the Toolkit node's currently-selected Toolkit display text."""
        self.toolkit_node_toolkit_select.wait_for(state="visible", timeout=timeout)
        text = (self.toolkit_node_toolkit_select.text_content() or "").replace("​", "")
        return text.strip()

    def get_toolkit_node_tool_value(self, timeout: int = 5000) -> str:
        """Read the Toolkit node's currently-selected Tool display text.

        Returns empty string both when no tool is selected AND when the Tool
        select isn't rendered at all yet (conditionally rendered — see
        ``toolkit_node_tool_select`` description).

        Args:
            timeout: Maximum wait time for the select to be visible (not
                applied when the element never appears — see above).
        """
        try:
            self.toolkit_node_tool_select.wait_for(state="visible", timeout=timeout)
        except Exception:
            return ""
        text = (self.toolkit_node_tool_select.text_content() or "").replace("​", "")
        return text.strip()

    def is_toolkit_node_tool_select_visible(self, timeout: int = 2000) -> bool:
        """Check whether the Toolkit node's Tool select is rendered at all.

        Used to assert the absence of the Tool select before a Toolkit is
        selected (AFS step 4 negative assertion — the two-stage reveal is a
        test-enforced contract, not a documented assumption).

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        try:
            self.toolkit_node_tool_select.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False

    def open_toolkit_node_toolkit_select(self, timeout: int = 5000) -> None:
        """Open the Toolkit node's Toolkit dropdown."""
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.toolkit_node_toolkit_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_toolkit_node_toolkit(self, toolkit_name: str, timeout: int = 5000) -> None:
        """Open the Toolkit dropdown and select *toolkit_name*.

        Args:
            toolkit_name: The toolkit's display value (matches
                ``select-option-{toolkit_name}``).
            timeout: Maximum wait time for the dropdown / option.
        """
        # EL-7159 (class A, UI drift): project picker (ProjectToolkitPicker) rows.
        if self.page.locator(self.TOOLKIT_NODE_PICKER_OPTION).count() == 0:
            self.open_toolkit_node_picker(timeout=timeout)
        self._click_node_picker_option(
            self.page.locator(self.TOOLKIT_NODE_PICKER_OPTION),
            self.page.locator(self.TOOLKIT_NODE_PICKER_SEARCH),
            toolkit_name,
            timeout=timeout,
        )

    def expand_toolkit_node_advanced_section(self, timeout: int = 10000) -> None:
        """Open the Toolkit node's panel and expand its "Advanced" accordion (Input/Output/optional params).

        EL-7157 (class A, UI drift): collapsed by default in the node config panel. Idempotent.
        """
        self.ensure_toolkit_node_panel_open(timeout=timeout)
        toggle = self.node_panel_advanced_toggle
        toggle.wait_for(state="visible", timeout=timeout)
        if toggle.get_attribute("aria-expanded") != "true":
            toggle.click(timeout=timeout)
            expect(toggle).to_have_attribute("aria-expanded", "true", timeout=timeout)

    def has_toolkit_node_required_input_mapping_count(self, required_count: int, timeout: int = 5000) -> bool:
        """Check the node panel's Basic section lists exactly *required_count* required Value fields.

        Replaces the retired 'Input mapping (required N)' heading check (panel layout has no heading).
        """
        fields = self.page.locator(self.TOOLKIT_NODE_PANEL_BASIC_INPUT_MAPPING_VALUES)
        try:
            expect(fields).to_have_count(required_count, timeout=timeout)
            return True
        except AssertionError:
            return False

    def get_toolkit_node_optional_parameters(self, timeout: int = 10000) -> list[str]:
        """Return every optional tool parameter the Toolkit node panel exposes (sorted raw keys).

        Replaces the retired 'Input mapping (optional N)' heading. Per BaseToolNode.jsx an optional
        key is either already rendered as a Value field under Advanced (it has a value/default in
        input_mapping) or offered by the "add optional parameter" menu
        (``addableOptionalParameters``) — the union of the two is the optional set. The menu part
        is tolerant: the button is not rendered at all when there is nothing to add.
        """
        self.expand_toolkit_node_advanced_section(timeout=timeout)
        value_prefix = "pipeline-toolkit-node-input-mapping-value-"
        all_values = self.page.locator(self.TOOLKIT_NODE_INPUT_MAPPING_VALUE_PREFIXED)
        basic_values = self.page.locator(self.TOOLKIT_NODE_PANEL_BASIC_INPUT_MAPPING_VALUES)

        def _keys(loc: Locator, prefix: str) -> set[str]:
            return {
                (loc.nth(i).get_attribute("data-testid") or "").removeprefix(prefix)
                for i in range(loc.count())
            }

        rendered_optional = _keys(all_values, value_prefix) - _keys(basic_values, value_prefix)

        offered: set[str] = set()
        button = self.page.locator(self.TOOLKIT_NODE_ADD_OPTIONAL_PARAMETER)
        try:
            button.wait_for(state="visible", timeout=3000)
        except PlaywrightTimeoutError:
            button = None
        if button is not None:
            button.click(timeout=timeout)
            options = self.page.locator(self.TOOLKIT_NODE_OPTIONAL_PARAMETER_OPTIONS)
            options.first.wait_for(state="visible", timeout=timeout)
            offered = _keys(options, "pipeline-toolkit-node-optional-parameter-")
            self.page.keyboard.press("Escape")
            options.first.wait_for(state="detached", timeout=timeout)
        return sorted(rendered_optional | offered)

    def open_toolkit_node_picker(self, timeout: int = 10000) -> None:
        """Open the Toolkit node's project toolkit picker and wait for its rows (EL-7159)."""
        self.ensure_toolkit_node_panel_open(timeout=timeout)
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.toolkit_node_toolkit_select.click(timeout=timeout)
        self.page.locator(self.TOOLKIT_NODE_PICKER_OPTION).first.wait_for(state="visible", timeout=timeout)

    def open_toolkit_node_tool_select(self, timeout: int = 5000) -> None:
        """Open the Toolkit node's Tool dropdown."""
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.toolkit_node_tool_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_toolkit_node_tool(self, tool_name: str, timeout: int = 5000) -> None:
        """Open the Tool dropdown and select *tool_name*.

        Args:
            tool_name: The tool's value (matches ``select-option-{tool_name}``).
            timeout: Maximum wait time for the dropdown / option.
        """
        self.open_toolkit_node_tool_select(timeout=timeout)
        option = self.page.locator(self.SELECT_OPTION.format(tool_name))
        option.click(timeout=timeout)

    def is_toolkit_node_input_mapping_section_visible(self, required_count: int, timeout: int = 5000) -> bool:
        """Check whether the Toolkit node's "Input mapping (required N)" accordion is visible.

        Args:
            required_count: Expected N in the accordion title.
            timeout: Maximum wait time.

        Returns:
            True if the section with the exact required count is visible.
        """
        heading = self.toolkit_node_input_mapping_required_heading
        try:
            heading.wait_for(state="visible", timeout=timeout)
        except Exception:
            return False
        text = (heading.text_content() or "").strip()
        return text == f"Input mapping (required {required_count})"

    def is_toolkit_node_input_mapping_optional_section_visible(self, optional_count: int, timeout: int = 5000) -> bool:
        """Check whether the Toolkit node's "Input mapping (optional N)" accordion is visible.

        Args:
            optional_count: Expected N in the accordion title.
            timeout: Maximum wait time.

        Returns:
            True if the section with the exact optional count is visible.
        """
        heading = self.toolkit_node_input_mapping_optional_heading
        try:
            heading.wait_for(state="visible", timeout=timeout)
        except Exception:
            return False
        text = (heading.text_content() or "").strip()
        return text == f"Input mapping (optional {optional_count})"

    def get_toolkit_node_input_mapping_type(self, param_name: str, timeout: int = 5000) -> str:
        """Read the current Type select value of an Input-mapping row.

        Args:
            param_name: The tool parameter's raw schema key (e.g. ``"search_query"``).
            timeout: Maximum wait time for the select to be visible.
        """
        type_select = self.page.locator(self.TOOLKIT_NODE_INPUT_MAPPING_TYPE.format(param_name))
        type_select.wait_for(state="visible", timeout=timeout)
        text = (type_select.text_content() or "").replace("​", "")
        return text.strip()

    def select_toolkit_node_input_mapping_type(self, param_name: str, type_value: str, timeout: int = 5000) -> None:
        """Open an Input-mapping row's Type select and choose *type_value*.

        Args:
            param_name: The tool parameter's raw schema key (e.g. ``"search_query"``).
            type_value: Option display text, e.g. ``"F-String"``.
            timeout: Maximum wait time for the dropdown / option.
        """
        type_select = self.page.locator(self.TOOLKIT_NODE_INPUT_MAPPING_TYPE.format(param_name))
        self._wait_for_open_popovers_closed(timeout=timeout)
        type_select.scroll_into_view_if_needed(timeout=timeout)
        type_select.click(timeout=timeout)
        option_value = self.TYPE_OPTION_VALUE_BY_LABEL.get(type_value, type_value)
        option = self.page.locator(self.SELECT_OPTION.format(option_value))
        option.wait_for(state="visible", timeout=timeout)
        option.click(timeout=timeout)

    def get_toolkit_node_input_mapping_value(self, param_name: str, timeout: int = 5000) -> str:
        """Read the current value of an Input-mapping "Value" field.

        Args:
            param_name: The tool parameter's raw schema key (e.g. ``"search_query"``).
            timeout: Maximum wait time for the field to be visible.
        """
        field = self.page.locator(self.TOOLKIT_NODE_INPUT_MAPPING_VALUE.format(param_name))
        field.wait_for(state="visible", timeout=timeout)
        return field.input_value()

    def fill_toolkit_node_input_mapping_value(self, param_name: str, value: str, timeout: int = 5000) -> None:
        """Fill an Input-mapping "Value" field for a fixed/f-string tool parameter.

        Args:
            param_name: The tool parameter's raw schema key (e.g. ``"search_query"``).
            value: The text to type.
            timeout: Maximum wait time for the field to be visible.
        """
        field = self.page.locator(self.TOOLKIT_NODE_INPUT_MAPPING_VALUE.format(param_name))
        self._fill_node_field_value(field, value, timeout=timeout)

    def open_toolkit_node_input_select(self, timeout: int = 5000) -> None:
        """Open the Toolkit node's Input dropdown."""
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.toolkit_node_input_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_toolkit_node_input_variable(self, variable_name: str, timeout: int = 5000) -> None:
        """Open the Input dropdown and select *variable_name*."""
        self.open_toolkit_node_input_select(timeout=timeout)
        self._select_multi_select_option_and_close(variable_name, timeout=timeout)

    def get_toolkit_node_input_value(self) -> str:
        """Read the Toolkit node's currently-selected Input display text."""
        text = (self.toolkit_node_input_select.text_content() or "").replace("​", "")
        return text.strip()

    def open_toolkit_node_output_select(self, timeout: int = 5000) -> None:
        """Open the Toolkit node's Output dropdown."""
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.toolkit_node_output_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_toolkit_node_output_variable(self, variable_name: str, timeout: int = 5000) -> None:
        """Open the Output dropdown and select *variable_name*."""
        self.open_toolkit_node_output_select(timeout=timeout)
        self._select_multi_select_option_and_close(variable_name, timeout=timeout)

    def get_toolkit_node_output_value(self) -> str:
        """Read the Toolkit node's currently-selected Output display text."""
        text = (self.toolkit_node_output_select.text_content() or "").replace("​", "")
        return text.strip()

    # ------------------------------------------------------------------
    # Custom node inline config (ELITEA-2036)
    #
    # Same shape as the Toolkit node's methods above — DefaultNode.jsx (the
    # Custom node's renderer) shares the exact Toolkit/Tool/Input/Output/
    # Input-mapping/CommonInterruptSettings component tree with
    # BaseToolNode.jsx (the Toolkit/MCP nodes' renderer), just gated to
    # nodeType==custom instead of ==toolkit. It additionally renders a raw
    # JSON view/editor of the node's own YAML body (CustomNodeInput.jsx),
    # covered separately below.
    # ------------------------------------------------------------------

    def get_custom_node_toolkit_value(self, timeout: int = 5000) -> str:
        """Read the Custom node's currently-selected Toolkit display text."""
        self.custom_node_toolkit_select.wait_for(state="visible", timeout=timeout)
        text = (self.custom_node_toolkit_select.text_content() or "").replace("​", "")
        return text.strip()

    def get_custom_node_tool_value(self, timeout: int = 5000) -> str:
        """Read the Custom node's currently-selected Tool display text.

        Returns empty string both when no tool is selected AND when the Tool
        select isn't rendered at all yet (conditionally rendered — see
        ``custom_node_tool_select``).
        """
        try:
            self.custom_node_tool_select.wait_for(state="visible", timeout=timeout)
        except Exception:
            return ""
        text = (self.custom_node_tool_select.text_content() or "").replace("​", "")
        return text.strip()

    def is_custom_node_tool_select_visible(self, timeout: int = 2000) -> bool:
        """Check whether the Custom node's Tool select is rendered at all.

        Used to assert the absence of the Tool select before a Toolkit is
        selected — same two-stage-reveal contract already enforced for the
        Toolkit node (ELITEA-2010).
        """
        try:
            self.custom_node_tool_select.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False

    def open_custom_node_toolkit_select(self, timeout: int = 5000) -> None:
        """Open the Custom node's Toolkit dropdown."""
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.custom_node_toolkit_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_custom_node_toolkit(self, toolkit_name: str, timeout: int = 5000) -> None:
        """Open the Toolkit dropdown and select *toolkit_name*."""
        self.open_custom_node_toolkit_select(timeout=timeout)
        option = self.page.locator(self.SELECT_OPTION.format(toolkit_name))
        option.click(timeout=timeout)

    def open_custom_node_tool_select(self, timeout: int = 5000) -> None:
        """Open the Custom node's Tool dropdown."""
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.custom_node_tool_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_custom_node_tool(self, tool_name: str, timeout: int = 5000) -> None:
        """Open the Tool dropdown and select *tool_name*."""
        self.open_custom_node_tool_select(timeout=timeout)
        option = self.page.locator(self.SELECT_OPTION.format(tool_name))
        option.click(timeout=timeout)

    def is_custom_node_input_mapping_section_visible(self, required_count: int, timeout: int = 5000) -> bool:
        """Check whether the Custom node's "Input mapping (required N)" accordion is visible."""
        heading = self.custom_node_input_mapping_required_heading
        try:
            heading.wait_for(state="visible", timeout=timeout)
        except Exception:
            return False
        text = (heading.text_content() or "").strip()
        return text == f"Input mapping (required {required_count})"

    def is_custom_node_input_mapping_optional_section_visible(self, optional_count: int, timeout: int = 5000) -> bool:
        """Check whether the Custom node's "Input mapping (optional N)" accordion is visible."""
        heading = self.custom_node_input_mapping_optional_heading
        try:
            heading.wait_for(state="visible", timeout=timeout)
        except Exception:
            return False
        text = (heading.text_content() or "").strip()
        return text == f"Input mapping (optional {optional_count})"

    def get_custom_node_input_mapping_type(self, param_name: str, timeout: int = 5000) -> str:
        """Read the current Type select value of an Input-mapping row."""
        type_select = self.page.locator(self.CUSTOM_NODE_INPUT_MAPPING_TYPE.format(param_name))
        type_select.wait_for(state="visible", timeout=timeout)
        text = (type_select.text_content() or "").replace("​", "")
        return text.strip()

    def select_custom_node_input_mapping_type(self, param_name: str, type_value: str, timeout: int = 5000) -> None:
        """Open an Input-mapping row's Type select and choose *type_value*."""
        type_select = self.page.locator(self.CUSTOM_NODE_INPUT_MAPPING_TYPE.format(param_name))
        self._wait_for_open_popovers_closed(timeout=timeout)
        type_select.scroll_into_view_if_needed(timeout=timeout)
        type_select.click(timeout=timeout)
        option_value = self.TYPE_OPTION_VALUE_BY_LABEL.get(type_value, type_value)
        option = self.page.locator(self.SELECT_OPTION.format(option_value))
        option.wait_for(state="visible", timeout=timeout)
        option.click(timeout=timeout)

    def get_custom_node_input_mapping_value(self, param_name: str, timeout: int = 5000) -> str:
        """Read the current value of an Input-mapping "Value" field."""
        field = self.page.locator(self.CUSTOM_NODE_INPUT_MAPPING_VALUE.format(param_name))
        field.wait_for(state="visible", timeout=timeout)
        return field.input_value()

    def fill_custom_node_input_mapping_value(self, param_name: str, value: str, timeout: int = 5000) -> None:
        """Fill an Input-mapping "Value" field for a fixed/f-string tool parameter."""
        field = self.page.locator(self.CUSTOM_NODE_INPUT_MAPPING_VALUE.format(param_name))
        self._fill_node_field_value(field, value, timeout=timeout)

    def open_custom_node_input_select(self, timeout: int = 5000) -> None:
        """Open the Custom node's Input dropdown."""
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.custom_node_input_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_custom_node_input_variable(self, variable_name: str, timeout: int = 5000) -> None:
        """Open the Input dropdown and select *variable_name*."""
        self.open_custom_node_input_select(timeout=timeout)
        self._select_multi_select_option_and_close(variable_name, timeout=timeout)

    def get_custom_node_input_value(self) -> str:
        """Read the Custom node's currently-selected Input display text."""
        text = (self.custom_node_input_select.text_content() or "").replace("​", "")
        return text.strip()

    def open_custom_node_output_select(self, timeout: int = 5000) -> None:
        """Open the Custom node's Output dropdown."""
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.custom_node_output_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_custom_node_output_variable(self, variable_name: str, timeout: int = 5000) -> None:
        """Open the Output dropdown and select *variable_name*."""
        self.open_custom_node_output_select(timeout=timeout)
        self._select_multi_select_option_and_close(variable_name, timeout=timeout)

    def get_custom_node_output_value(self) -> str:
        """Read the Custom node's currently-selected Output display text."""
        text = (self.custom_node_output_select.text_content() or "").replace("​", "")
        return text.strip()

    def get_custom_node_json_editor_text(self, timeout: int = 5000) -> str:
        """Read the Custom node's raw-JSON editor content as plain text.

        The field is a CodeMirror ``.cm-content`` div (not a native
        input/textarea), so ``text_content()`` is used — not
        ``input_value()`` (see ``custom_node_json_editor_content``
        docstring, same #579-adjacent discipline already documented for
        this project's other CodeMirror-backed fields).
        """
        self.custom_node_json_editor_content.wait_for(state="visible", timeout=timeout)
        return self.custom_node_json_editor_content.text_content() or ""

    # ------------------------------------------------------------------
    # TOOLS section — MCP attach (ELITEA-1955)
    # ------------------------------------------------------------------

    def ensure_toolkits_section_visible(self, timeout: int = 5000) -> None:
        """Scroll to the TOOLS section and wait for it to be visible.

        Ported from ``AgentDetailPage.ensure_toolkits_section_visible`` —
        same shared component, same testid (see ``toolkits_section``).

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        # EL-7159/EL-7157 (class A, UI drift): an open node config panel collapses the left
        # configuration column (unmounting TOOLS); close the panel and, if the column is still
        # collapsed, expand it again before looking for the section.
        if self.toolkits_section.count() == 0:
            self.close_node_panel(timeout=timeout)
            if self.toolkits_section.count() == 0:
                self.toggle_config_panel_collapse(timeout=timeout)
        self.toolkits_section.scroll_into_view_if_needed()
        self.toolkits_section.wait_for(state="visible", timeout=timeout)
        self.page.wait_for_timeout(500)  # Animation settle
        logger.debug("TOOLS section scrolled into view")

    def open_mcp_popper(self, timeout: int = 10000) -> Locator:
        """Open the TOOLS section's "+ MCP" popper without selecting anything.

        Ported from ``AgentDetailPage.add_mcp()`` (ELITEA-1950), split into
        an open/select pair — mirrors the existing
        ``open_mcp_node_toolkit_select()`` / ``get_open_listbox_option_names()``
        / ``select_open_listbox_option()`` three-step pattern already used
        for the node's own Toolkit/Tool selects, so callers can assert the
        popper's contents (AFS step 7) before selecting (AFS step 8).
        ApplicationTools.jsx/ToolMenu.jsx is a shared component reused by
        both Agent and Pipeline detail forms (confirmed via
        PipelineConfigurationForm.jsx import; ELITEA-1955 AFS Automation
        Hints), and the same testids apply.

        Args:
            timeout: Maximum wait time in milliseconds.

        Returns:
            Locator of the visible MUI popper (see ``components.mui.Popper``).
        """
        logger.info("Opening TOOLS section '+ MCP' popper")
        self.ensure_toolkits_section_visible(timeout=timeout)
        self.add_mcp_button.wait_for(state="visible", timeout=timeout)
        self.add_mcp_button.click(force=True)
        # `Popper.wait_for_dropdown` — NOT `Popper.wait_for` — because this
        # page renders an embedded chat panel whose model-selector button is
        # wrapped in a MUI `Tooltip`; a tooltip is a `.MuiPopper-root` too and
        # portals to <body>, so when it is open as this dropdown mounts, plain
        # `.first` returns the tooltip and the caller's popper assertions read
        # an empty node (#1891, ELITEA-2037 — reproduced live).
        return Popper.wait_for_dropdown(self.page, timeout=timeout)

    def get_mcp_popper_search_input_count(self, popper: Locator) -> int:
        """Count of the toolkit-search-input field inside an open "+ MCP" popper.

        Kept as a page-object method rather than a raw ``popper.locator(...)``
        call in the test, per the testid-only-as-class-field POM rule —
        callers assert the popper's contents (AFS step 7) via this count.

        Args:
            popper: The popper Locator returned by :meth:`open_mcp_popper`.

        Returns:
            Number of matching elements (0 or 1 in practice).
        """
        return popper.locator(self.TOOLKIT_SEARCH_INPUT_SELECTOR).count()

    def get_mcp_popper_menu_item_count(self, popper: Locator) -> int:
        """Count of toolkit-menu-item rows inside an open "+ MCP" popper.

        Same rationale as :meth:`get_mcp_popper_search_input_count` — keeps
        the ``toolkit-menu-item`` testid centralized on the page object
        instead of constructed inline in the test.

        Args:
            popper: The popper Locator returned by :meth:`open_mcp_popper`.

        Returns:
            Number of matching menu-item rows.
        """
        return popper.locator(self.TOOLKIT_MENU_ITEM_SELECTOR).count()

    def wait_for_mcp_popper_items(self, popper: Locator, timeout: int = 10000) -> None:
        """Wait until an open "+ MCP" popper has finished loading its result rows.

        Guards a first-open-only load race that was **introduced by a product
        change**, not by a flaw in the spec: EliteaAI/EliteaUI@94a61b81
        ("fix: [EL-6351] Lazy-load optional data on Agent and Pipeline detail
        pages", 2026-08-26), which landed one day before this spec first went
        red in CI. Before it, ``useLibraryToolkits`` gated its toolkit-list
        query on ``skip: !projectId`` alone, so the request fired on **mount**
        and the rows were already cached by the time Step 7 opened the popper —
        the spec was sound when written and passed its merge gate honestly.
        EL-6351 added a ``forceSkip`` parameter (``skip: !projectId ||
        forceSkip``) and ``ToolMenu.jsx`` now passes
        ``forceSkip = !mcpOpened.current``, so the toolkit-list request only
        *starts* when "+ MCP" is first clicked, while the popper still opens
        synchronously with an empty item list. The product is behaving
        correctly — deferring the fetch is the intended optimisation; what it
        left behind is a test sampling too early.
        ``UnifiedDropdown.jsx`` renders ``toolkit-search-input`` from the very
        first frame (which is why that assertion never flaked) but emits
        ``toolkit-menu-item`` rows only once the request resolves; its
        "Loading…" and "No mcps available" placeholders carry **no testid**, so
        "wait for the loading row to disappear" is not expressible with handles
        that exist on ``main``. And :meth:`get_mcp_popper_menu_item_count` is a
        bare ``.count()`` — Playwright's auto-waiting does **not** apply to
        ``.count()`` — so it samples zero unless the caller waits first.
        Measured first-open latency: ~0.56 s on dev.elitea.ai, ~1.9 s on
        localhost; a second open in the same browser context is instant (RTK
        Query serves the cached page).

        This is the same wait the *select* path already performs
        (``components.mui.Popper.select_menuitem_by_testid``), which is exactly
        why selecting a row never flaked while counting rows did.

        Deliberately kept separate from
        :meth:`get_mcp_popper_menu_item_count`: a ``get_*_count()`` that blocks
        for 10 s would silently change the semantics of its merged call sites
        and would hang on a legitimately empty popper (a project with no MCPs)
        instead of returning 0.

        Args:
            popper: The popper Locator returned by :meth:`open_mcp_popper`.
            timeout: Maximum wait time in milliseconds.
        """
        popper.locator(self.TOOLKIT_MENU_ITEM_SELECTOR).first.wait_for(
            state="visible", timeout=timeout
        )

    def select_mcp_in_popper(
        self, popper: Locator, mcp_name: str, project_id: str, timeout: int = 10000
    ) -> dict:
        """Select *mcp_name* in an already-open "+ MCP" popper.

        Waits on the attach PATCH response itself (not a fixed timeout) per
        AFS § Network Behavior, so a ``201`` is the only way this call
        returns — a non-201 or missing response times out here rather than
        being asserted after the fact. Uses the testid-anchored
        ``Popper.select_menuitem_by_testid`` helper (matches the
        ``toolkit-menu-item`` testid shared by every ``UnifiedDropdown``
        popper row, confirmed live for this popper — ELITEA-1955 AFS §
        Concrete Handles) rather than the older role-based
        ``Popper.select_menuitem`` that ``AgentDetailPage.add_mcp()`` uses.

        Args:
            popper: The popper Locator returned by :meth:`open_mcp_popper`.
            mcp_name: Exact name of the MCP to attach — MCP names are NOT
                space-stripped in this popper (unlike the Toolkit popper),
                per ``AgentDetailPage.add_mcp()``'s docstring.
            project_id: Project id, used to scope the attach response URL match.
            timeout: Maximum wait time in milliseconds.

        Returns:
            Parsed JSON body of the ``201 Created`` attach PATCH response.
        """
        logger.info("Selecting MCP '%s' in popper", mcp_name)
        search_input = popper.locator(self.TOOLKIT_SEARCH_INPUT_SELECTOR)
        if search_input.count() > 0 and search_input.first.is_visible():
            Popper.search(popper, mcp_name[:20], self.page)

        with self.page.expect_response(
            lambda r: f"/tool/prompt_lib/{project_id}/" in r.url
            and r.request.method == "PATCH"
            and r.status == 201,
            timeout=timeout,
        ) as response_info:
            Popper.select_menuitem_by_testid(popper, mcp_name, self.page, timeout=timeout)

        logger.info("MCP '%s' attached", mcp_name)
        return response_info.value.json()

    def open_toolkit_popper(self, timeout: int = 10000) -> Locator:
        """Open the TOOLS section's "+ Toolkit" popper without selecting anything.

        Mirrors :meth:`open_mcp_popper` (ELITEA-1955) but for the "+ Toolkit"
        button (``agent-add-toolkit-button``) — ``ApplicationTools.jsx``/
        ``ToolMenu.jsx`` shares the same ``UnifiedDropdown`` popper for both
        add affordances (ELITEA-2021 AFS § Concrete Handles).

        Args:
            timeout: Maximum wait time in milliseconds.

        Returns:
            Locator of the visible MUI popper (see ``components.mui.Popper``).
        """
        logger.info("Opening TOOLS section '+ Toolkit' popper")
        self.ensure_toolkits_section_visible(timeout=timeout)
        self.add_toolkit_button.wait_for(state="visible", timeout=timeout)
        self.add_toolkit_button.click(force=True)
        return Popper.wait_for(self.page, timeout=timeout)

    def select_toolkit_in_popper(self, popper: Locator, toolkit_name: str, timeout: int = 10000) -> None:
        """Select *toolkit_name* in an already-open "+ Toolkit" popper.

        Unlike :meth:`select_mcp_in_popper`, selecting a toolkit here does
        NOT immediately persist — confirmed live during ELITEA-2021
        analysis: the toolkit card appears locally and the actual
        persistence happens on the pipeline's next explicit Save (see
        :meth:`save_and_wait_for_update`). So this only performs the click;
        callers assert the card via :meth:`is_toolkit_attached` and persist
        separately.

        The popper's search input does not reliably narrow the row list
        (known quirk, ELITEA-2021 AFS § Concrete Handles) — select by exact
        visible text among the unfiltered rows via the testid-anchored
        helper instead of relying on search.

        Args:
            popper: The popper Locator returned by :meth:`open_toolkit_popper`.
            toolkit_name: Exact visible name of the toolkit to attach.
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Selecting toolkit '%s' in popper", toolkit_name)
        Popper.select_menuitem_by_testid(popper, toolkit_name, self.page, timeout=timeout)

    def open_agent_popper(self, timeout: int = 10000) -> Locator:
        """Open the TOOLS section's "+ Agent" popper without selecting anything.

        Mirrors :meth:`open_mcp_popper` (ELITEA-1955) / :meth:`open_toolkit_popper`
        (ELITEA-2021), ported from ``AgentDetailPage.open_agent_picker``
        (ELITEA-1887) — ``ApplicationTools.jsx``/``ToolMenu.jsx`` is the same
        shared component on both Agent and Pipeline detail forms, and the
        picker's rows carry the same ``toolkit-menu-item`` testid (confirmed
        live, ELITEA-2038 analysis session).

        Args:
            timeout: Maximum wait time in milliseconds.

        Returns:
            Locator of the visible MUI popper (see ``components.mui.Popper``).
        """
        logger.info("Opening TOOLS section '+ Agent' popper")
        self.ensure_toolkits_section_visible(timeout=timeout)
        self.add_agent_button.wait_for(state="visible", timeout=timeout)
        self.add_agent_button.click(force=True)
        return Popper.wait_for(self.page, timeout=timeout)

    def select_agent_in_popper(
        self, popper: Locator, agent_name: str, project_id: str, timeout: int = 10000
    ) -> dict:
        """Select *agent_name* in an already-open "+ Agent" popper.

        Unlike the Toolkit picker (:meth:`select_toolkit_in_popper`, defers to
        Save) and like the MCP picker (:meth:`select_mcp_in_popper`), the Agent
        attach auto-persists immediately on selection — but via a DIFFERENT
        endpoint (``useAgentPipelineAssociation.hooks.js``'s
        ``updateApplicationRelation`` mutation, not the ``/tool/prompt_lib/``
        PATCH the Toolkit/MCP pickers use). Confirmed live (ELITEA-2038 analysis
        session): selecting an agent fires
        ``PATCH .../application_relation/prompt_lib/{project}/{agent_id}/{agent_version_id}``,
        `201 Created`. Waits on that response itself (not a fixed timeout),
        same discipline as :meth:`select_mcp_in_popper`.

        Args:
            popper: The popper Locator returned by :meth:`open_agent_popper`.
            agent_name: Exact name of the Agent to attach.
            project_id: Project id, used to scope the attach response URL match.
            timeout: Maximum wait time in milliseconds.

        Returns:
            Parsed JSON body of the ``201 Created`` attach PATCH response.
        """
        logger.info("Selecting agent '%s' in popper", agent_name)
        with self.page.expect_response(
            lambda r: f"/application_relation/prompt_lib/{project_id}/" in r.url
            and r.request.method == "PATCH"
            and r.status == 201,
            timeout=timeout,
        ) as response_info:
            Popper.select_menuitem_by_testid(popper, agent_name, self.page, timeout=timeout)

        logger.info("Agent '%s' attached", agent_name)
        return response_info.value.json()

    def open_pipeline_popper(self, timeout: int = 10000) -> Locator:
        """Open the TOOLS section's "+ Pipeline" popper without selecting anything.

        Mirrors :meth:`open_agent_popper` (ELITEA-2038) — ``ApplicationTools.jsx``/
        ``ToolMenu.jsx`` is the same shared component, and the Pipeline picker's
        rows carry the same ``toolkit-menu-item`` testid (confirmed live,
        ELITEA-2064 analysis session).

        Args:
            timeout: Maximum wait time in milliseconds.

        Returns:
            Locator of the visible MUI popper (see ``components.mui.Popper``).
        """
        # EL-7157/EL-7159 (class A, UI drift): the TOOLS section is a read-only list now; a pipeline is
        # attached from the Agent node's "Agents & Pipelines" picker in the node panel. The returned
        # locator is the picker's option list (the equivalent of the old popper).
        logger.info("Opening the Agent node's Agents & Pipelines picker")
        self.open_agent_node_picker(timeout=timeout)
        return self.page.locator(self.AGENT_NODE_PICKER_OPTION).first

    def select_pipeline_in_popper(
        self, popper: Locator, pipeline_name: str, project_id: str, timeout: int = 10000
    ) -> dict:
        """Select *pipeline_name* in an already-open "+ Pipeline" popper.

        Same auto-persist mechanism and endpoint as :meth:`select_agent_in_popper`
        — confirmed live (ELITEA-2064 analysis session) via source read of
        ``ToolMenu.jsx``'s ``pipelineMenuItems``, which routes pipeline selection
        through the SAME ``handleAssociateAgent(pipeline, true)`` call
        (``useAgentPipelineAssociation.hooks.js``) the Agent picker uses — firing
        ``PATCH .../application_relation/prompt_lib/{project}/{pipeline_id}/{version_id}``,
        `201 Created`, NOT the Toolkit/MCP picker's ``/tool/prompt_lib/`` PATCH.
        Waits on that response itself (not a fixed timeout), same discipline as
        :meth:`select_agent_in_popper`/:meth:`select_mcp_in_popper`.

        Args:
            popper: The popper Locator returned by :meth:`open_pipeline_popper`.
            pipeline_name: Exact name of the Pipeline to attach.
            project_id: Project id, used to scope the attach response URL match.
            timeout: Maximum wait time in milliseconds.

        Returns:
            Parsed JSON body of the ``201 Created`` attach PATCH response.
        """
        # EL-7157/EL-7159: pick in the node picker, then Save -- the relation is persisted by Save
        # (PATCH application_relation 201 + pipeline PUT 201), no longer on pick.
        logger.info("Selecting pipeline '%s' in the Agent node picker", pipeline_name)
        if self.agent_node_not_found.count() > 0 and self.agent_node_not_found.is_visible():
            # The YAML `tool:` already names this pipeline but the relation is unresolved
            # ("Agent not found"): re-picking the same value does not dirty the form, so clear first.
            self.page.keyboard.press("Escape")
            self.agent_node_agent_select_clear.click(timeout=timeout)
            self.open_agent_node_picker(timeout=timeout)
        self.pick_agent_node_application(pipeline_name, timeout=timeout)
        # DEV (EL-7157): picking an agent resets the node's required TASK mapping to empty (the old
        # Tools-section attach left the YAML `input_mapping` untouched), which leaves the node
        # "Not configured" and Test Pipeline disabled. Restore the task text the fixtures seed.
        if not self.get_agent_node_input_mapping_value(timeout=timeout):
            self.fill_agent_node_input_mapping_value(self.AGENT_NODE_FIXTURE_TASK, timeout=timeout)
        attach = self.save_and_wait_for_attach(
            "/application_relation/prompt_lib/", project_id, int(self.get_pipeline_id()), timeout=max(timeout, 15000)
        )
        logger.info("Pipeline '%s' attached", pipeline_name)
        return attach

    def is_toolkit_attached(self, toolkit_name: str, timeout: int = 5000) -> bool:
        """Check whether a toolkit/MCP card is attached in the TOOLS section.

        Ported from ``AgentDetailPage.is_toolkit_attached`` — same shared
        ``ToolCard.jsx`` component, same ``agent-toolkit-card`` testid.

        Args:
            toolkit_name: Toolkit/MCP name to look for.
            timeout: How long to wait for it to appear.

        Returns:
            True if a matching card is attached, False otherwise.
        """
        try:
            self.toolkit_card.filter(has_text=toolkit_name).first.wait_for(
                state="visible", timeout=timeout
            )
            return True
        except Exception:
            return False

    @action("Expand a TOOLS-section card's attached-tools list")
    def open_toolkit_card_tools(self, toolkit_name: str, timeout: int = 10000) -> None:
        """Click a TOOLS-section card's "Show tools" toggle to reveal its tool list.

        Only rendered when the attached toolkit/MCP has a non-empty
        ``settings.selected_tools`` (``BaseCardBody.jsx`` — the card shows
        its plain description text instead when empty; ``mcp_toolkit_with_tools``
        always sets ``selected_tools`` at creation, so the toggle is present
        for every MCP that fixture provisions). ELITEA-2065: the case's
        "click the attached MCP entry to see its tools/details" step —
        `toolkit-card-tools-toggle` is on-``automation/testids`` only,
        added this session (``EliteaAI/EliteaUI@c45f1611``).

        Args:
            toolkit_name: Toolkit/MCP name identifying the card (scopes the
                click to that specific card among possibly several attached).
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Expanding tools list for TOOLS-section card '%s'", toolkit_name)
        card = self.toolkit_card.filter(has_text=toolkit_name).first
        card.wait_for(state="visible", timeout=timeout)
        toggle = card.locator(self.TOOLKIT_CARD_TOOLS_TOGGLE)
        toggle.wait_for(state="visible", timeout=timeout)
        toggle.click()

    def is_toolkit_card_tool_listed(
        self, toolkit_name: str, tool_name: str, timeout: int = 5000
    ) -> bool:
        """Check whether *tool_name* is listed in an EXPANDED TOOLS-section card.

        Call after :meth:`open_toolkit_card_tools`. `toolkit-card-tool-item-{tool}`
        is on-``automation/testids`` only, added this session
        (``EliteaAI/EliteaUI@c45f1611``, ``EnhancedCardToolActions.jsx``'s
        ``ToolView``).

        Args:
            toolkit_name: Toolkit/MCP name identifying the card.
            tool_name: Raw tool name (schema key, e.g. ``ask_wiki_question``).
            timeout: How long to wait for the item to appear.

        Returns:
            True if the tool item is visible in the expanded card, False otherwise.
        """
        card = self.toolkit_card.filter(has_text=toolkit_name).first
        item = card.locator(self.TOOLKIT_CARD_TOOL_ITEM.format(tool_name))
        try:
            item.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False

    def is_toolkit_card_used_by_node(
        self, toolkit_name: str, node_name: str, timeout: int = 5000
    ) -> bool:
        """Check that a TOOLS-section card's "Used by" chips include *node_name* (EL-7159).

        ``PipelineToolCard.jsx`` renders one ``pipeline-tool-card-used-by`` chip per
        node that references the attachment.

        Args:
            toolkit_name: Toolkit/MCP name identifying the card.
            node_name: Node display name expected in the "Used by" chips.
            timeout: How long to wait for the chip to appear.

        Returns:
            True if a matching chip is visible in that card, False otherwise.
        """
        card = self.toolkit_card.filter(has_text=toolkit_name).first
        chip = card.locator(self.TOOLKIT_CARD_USED_BY).filter(has_text=node_name).first
        try:
            chip.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False

    @action("Remove a toolkit/MCP from the TOOLS section")
    def remove_toolkit(self, toolkit_name: str, project_id: str, timeout: int = 10000) -> None:
        """Remove a toolkit/MCP card from the pipeline's TOOLS section.

        Ported from ``AgentDetailPage.remove_toolkit`` — same shared
        ``ToolCard.jsx``/``DeleteEntityModal.jsx`` components, same
        ``agent-toolkit-delete-button``/``delete-confirm-*`` testids
        (both already on-main). Unlike the Agent-page port, this method
        confirms via the page's own ``delete_confirm_button``/
        ``delete_confirm_dialog`` fields (already wired here for the
        pipeline-version-delete flow, ELITEA-2003) instead of the generic
        ``Dialog`` component helper, since the exact testids are already
        first-class fields on this page object. Also waits on the
        disassociate PATCH itself (``useDisassociateToolkit.hooks.js`` /
        ``api/toolkits.js``'s ``toolkitAssociate`` mutation, same
        ``.../tool/prompt_lib/{project}/{toolkit}`` endpoint attach uses,
        this time with ``has_relation: false``) rather than a fixed
        timeout — mirrors :meth:`select_mcp_in_popper`'s hard-block pattern
        so a future regression that stops firing this request fails the
        step loudly instead of silently passing on the DOM-only wait alone.

        Args:
            toolkit_name: Name of the toolkit/MCP to remove.
            project_id: Project id, used to scope the disassociate response URL match.
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Removing toolkit/MCP '%s' from pipeline TOOLS section", toolkit_name)
        card = self.toolkit_card.filter(has_text=toolkit_name).first
        card.wait_for(state="visible", timeout=timeout)
        card.scroll_into_view_if_needed()
        # The delete button's reveal is a CSS `&:hover` rule scoped to the
        # card's HEADER row only (`ToolCard.jsx` styles.cardHeader, fixed
        # ~60px height) — a plain `card.hover()` targets the geometric
        # center of the whole card, which lands OUTSIDE the header (and so
        # never reveals the button) once the card is taller than the header
        # alone, e.g. after :meth:`open_toolkit_card_tools` expanded its
        # tool list below it. Hover a fixed offset near the top-left corner
        # instead, so this works whether or not the card is expanded.
        card.hover(position={"x": 10, "y": 10})

        # No fixed sleep here: the CSS hover-reveal transition is covered by
        # this wait_for's own polling — `state="visible"` re-checks until the
        # transition completes (or fails loudly on a real regression) instead
        # of gambling on a fixed 300ms guess.
        delete_btn = card.locator(self.TOOLKIT_CARD_DELETE_BUTTON).first
        delete_btn.wait_for(state="visible", timeout=5000)
        # A coordinate-based force=True click can land on the (Tooltip-driven)
        # invisible overlay above this icon instead of the button itself —
        # confirmed live this session (the click reported success but no
        # dialog opened). `evaluate("el => el.click()")` dispatches directly
        # on the element, bypassing the overlay, per `.claude/rules/mui-
        # patterns.md`'s "Use evaluate() ... for critical actions" guidance.
        delete_btn.evaluate("el => el.click()")

        self.delete_confirm_dialog.wait_for(state="visible", timeout=timeout)
        with self.page.expect_response(
            lambda r: f"/tool/prompt_lib/{project_id}/" in r.url and r.request.method == "PATCH",
            timeout=timeout,
        ):
            self.delete_confirm_button.click()
        self.delete_confirm_dialog.wait_for(state="hidden", timeout=timeout)

        # Wait for the card itself to leave the DOM — React may defer the
        # Formik state update/re-render past the dialog's own close.
        card.wait_for(state="hidden", timeout=timeout)

    def save_and_wait_for_update(self, project_id: str, pipeline_id: int, timeout: int = 15000) -> dict:
        """Click Save and wait for the update PUT's 201 response.

        Waits on the network response itself, not a fixed timeout, per
        ELITEA-1954 AFS § Network Behavior / Automation Hints.

        Args:
            project_id: Project id, used to scope the response URL match.
            pipeline_id: The pipeline's numeric id.
            timeout: Maximum wait time in milliseconds.

        Returns:
            Parsed JSON body of the ``201 Created`` response.
        """
        with self.page.expect_response(
            lambda r: f"/application/prompt_lib/{project_id}/{pipeline_id}" in r.url
            and r.request.method == "PUT"
            and r.status == 201,
            timeout=timeout,
        ) as response_info:
            self.save_button.evaluate("el => el.click()")
        return response_info.value.json()

    def save_and_wait_for_saved(self, timeout: int = 20000) -> None:
        """Click Save and wait for the save request's successful response (no ids needed).

        Replaces the ``wait_for_network()`` (networkidle) wait after Save, which cannot settle
        while the app's Socket.IO polling stays open (#1847).
        """
        with self.page.expect_response(
            lambda r: "/application/prompt_lib/" in r.url
            and r.request.method in ("PUT", "POST", "PATCH")
            and r.ok,
            timeout=timeout,
        ):
            self.save_button.click()

    def save_and_wait_for_error_response(
        self, project_id: str, pipeline_id: int, timeout: int = 15000
    ) -> dict:
        """Click Save and wait for the update PUT's FAILING (4xx/5xx) response.

        Mirrors ``save_and_wait_for_update`` (ELITEA-1954) but matches on a
        failing status instead of ``201`` — for ELITEA-2068's invalid-YAML
        case, where clicking Save with unparseable YAML in the editor is
        expected to be rejected server-side rather than silently succeed.

        Args:
            project_id: Project id, used to scope the response URL match.
            pipeline_id: The pipeline's numeric id.
            timeout: Maximum wait time in milliseconds.

        Returns:
            dict with ``status`` (int) and ``body`` (str — raw response
            text, not assumed-JSON: the error body is a Pydantic-style
            validation error confirmed live, but reading it as text and
            letting the caller substring-match is more robust than
            assuming a fixed schema).
        """
        with self.page.expect_response(
            lambda r: f"/application/prompt_lib/{project_id}/{pipeline_id}" in r.url
            and r.request.method == "PUT"
            and r.status >= 400,
            timeout=timeout,
        ) as response_info:
            self.save_button.evaluate("el => el.click()")
        response = response_info.value
        return {"status": response.status, "body": response.text()}

    def get_toast_alert(self, severity: str):
        """Return the toast Alert locator scoped to a specific data-severity value.

        Testid identity (``toast-alert``) + a ``data-severity`` state filter
        — the compliant shape for a state-dependent assertion (state is
        never encoded in the testid itself). Mirrors
        ``ChatPage.get_toast_alert``.

        Args:
            severity: e.g. "warning", "info", "error", "success".
        """
        return self.page.locator(self.TOAST_ALERT_SEVERITY.format(severity))

    def get_toast_text(self, timeout: int = 10000) -> str:
        """Wait for the app-wide toast message to become visible and return its text."""
        self.toast_message.wait_for(state="visible", timeout=timeout)
        return (self.toast_message.text_content() or "").strip()

    # ------------------------------------------------------------------
    # General/Welcome/Chat-starters/Advanced/Editor-Notes fields (ELITEA-2021)
    # ------------------------------------------------------------------

    def fill_welcome_message(self, message: str, timeout: int = 5000):
        """Fill the Welcome message textarea.

        Uses click + press_sequentially — MUI/React fields need real
        keyboard events for onChange to fire (.claude/rules/mui-patterns.md).

        Args:
            message: Welcome message text.
            timeout: Maximum wait time for the field to be visible.
        """
        self.welcome_message_input.wait_for(state="visible", timeout=timeout)
        self.welcome_message_input.click()
        self.welcome_message_input.press("Control+a")
        self.welcome_message_input.press("Delete")
        self.welcome_message_input.press_sequentially(message, delay=20)
        self.page.wait_for_timeout(300)

    def get_welcome_message(self) -> str:
        """Read the current value of the Welcome message field."""
        return self.welcome_message_input.input_value()

    def add_conversation_starter(self, text: str = "", timeout: int = 5000):
        """Click "+ Starter" and fill the newly-added starter textarea.

        Args:
            text: Text to fill in the new starter field.
            timeout: Maximum wait time for the new field to appear.
        """
        logger.info("Adding conversation starter")
        self.conversation_starter_add_button.click()
        inputs = self.conversation_starter_inputs
        inputs.last.wait_for(state="visible", timeout=timeout)
        last_input = inputs.last
        last_input.click()
        if text:
            last_input.press_sequentially(text, delay=20)
            self.page.wait_for_timeout(300)

    def get_conversation_starter_value(self, index: int = 0) -> str:
        """Read the value of a conversation starter textarea by index.

        Args:
            index: Index of the conversation starter (0-based).
        """
        return self.conversation_starter_inputs.nth(index).input_value()

    def get_chat_starter_tiles(self):
        """Return the Locator matching ALL rendered embedded-chat conversation
        starter tiles (ELITEA-2053) — use ``.count()`` to verify the configured
        starter chips render before any message is sent. Mirrors
        :meth:`AgentDetailPage.get_chat_starter_tiles`.
        """
        return self.page.locator(self.CHAT_STARTER_TILE)

    @action("Click a conversation starter tile in the embedded chat")
    def click_chat_starter_tile(self, match_text: str, timeout: int = 10000) -> str:
        """Click the embedded-chat starter tile whose text CONTAINS *match_text*
        (ELITEA-2053) — resolves via ``CHAT_STARTER_TILE`` + ``.filter(has_text=...)``,
        same idiom as :meth:`AgentDetailPage.click_chat_starter_tile`. Returns the
        tile's own full (stripped) text at click time, so callers can assert
        the composer was populated with the SAME text actually clicked rather
        than a hardcoded literal.
        """
        tile = self.page.locator(self.CHAT_STARTER_TILE).filter(has_text=match_text)
        tile.first.wait_for(state="visible", timeout=timeout)
        starter_text = (tile.first.text_content() or "").strip()
        tile.first.click()
        return starter_text

    def fill_step_limit(self, value: str, timeout: int = 5000):
        """Fill the ADVANCED section's Step limit numeric input.

        Uses click + JS ``.select()`` + ``keyboard.type()`` — same pattern
        as ``PipelineFormPage.update_text_field`` (native select() reliably
        selects the field's existing default value, e.g. "25"; the first
        typed keystroke then replaces the selection, same as any real user
        typing over a selected value — real keyboard events so the
        digit-only ``handleKeyDown`` validator sees each key).

        Args:
            value: New step limit value (digits only).
            timeout: Maximum wait time for the field to be visible.
        """
        self.step_limit_input.wait_for(state="visible", timeout=timeout)
        self.step_limit_input.click()
        self.step_limit_input.evaluate("el => el.select()")
        self.page.keyboard.type(value)

    def get_step_limit(self) -> str:
        """Read the current value of the Step limit field."""
        return self.step_limit_input.input_value()

    def fill_editor_notes(self, text: str, timeout: int = 5000):
        """Scroll to and fill the EDITOR NOTES textarea.

        Args:
            text: Notes text.
            timeout: Maximum wait time for the field to be visible.
        """
        self.editor_notes_section.scroll_into_view_if_needed()
        self.editor_notes_input.wait_for(state="visible", timeout=timeout)
        self.editor_notes_input.click()
        self.editor_notes_input.press_sequentially(text, delay=20)
        self.page.wait_for_timeout(300)

    def get_editor_notes(self) -> str:
        """Read the current value of the EDITOR NOTES textarea."""
        return self.editor_notes_input.input_value()

    # ReactFlow auto-pans while a connection is dragged near the pane edge: keep both handles at
    # least this many px inside (Fit View leaves ~35px; the measured failure was 2px).
    _CONNECT_PANE_EDGE_MARGIN_PX = 20

    def _ensure_connection_handles_clear_of_pane_edges(
        self, source_node_id: str, target_node_id: str, source_handle: str | None
    ) -> None:
        """Fit the view if the source or target handle sits in the pane's auto-pan edge zone.

        ELITEA-2016 (issue #2835 reopened, 2026-11-18): intermittently the
        ``feature_responder -> END`` drag created no edge. Measured on the failing
        run: the source handle was at y=738.9 inside a flow pane ending at y=741, so
        the drag started inside ReactFlow's connection auto-pan zone; the viewport
        slid while the pointer moved and the End target handle left the drop point
        (the handle itself was hittable, so the existing hit test passed). The layout
        varies run to run, so this is checked (and cured with Fit View) before every
        drag rather than assumed from Step 2. Geometry measurement only -- the drag
        is still a real mouse gesture.

        The mechanism (auto-pan shifting the viewport) is INFERRED from the
        geometry; the viewport shift itself was not captured. Both the SOURCE
        and the TARGET handle are measured. The 20 px margin targets the
        observed edge case (2 px) only: xyflow's autoPanOnConnect band is
        probably wider (~40 px, unverified), so handles 20-40 px from the pane
        edge remain a known residual risk. The margin cannot simply be raised --
        Fit View leaves ~35 px and a 56 px margin never settles.
        """
        measure = """([srcId, tgtId, handleSuffix, margin]) => {
            const pane = document.querySelector('.react-flow');
            const srcNode = document.querySelector(`[data-id="${srcId}"]`);
            const tgtNode = document.querySelector(`[data-id="${tgtId}"]`);
            if (!pane || !srcNode || !tgtNode) return true;
            let sh = null;
            if (handleSuffix) {
                sh = srcNode.querySelector(`[data-handlepos="bottom"][data-handleid$="_${handleSuffix}"]`)
                  || srcNode.querySelector(`[data-handlepos="bottom"][data-handleid="${handleSuffix}"]`);
            }
            sh = sh || srcNode.querySelector('[data-handlepos="bottom"]');
            const th = tgtNode.querySelector('[data-handlepos="top"]');
            if (!sh || !th) return true;
            const p = pane.getBoundingClientRect();
            return [sh, th].every((h) => {
                const r = h.getBoundingClientRect();
                return r.left >= p.left + margin && r.right <= p.right - margin
                    && r.top >= p.top + margin && r.bottom <= p.bottom - margin;
            });
        }"""
        args = [source_node_id, target_node_id, source_handle, self._CONNECT_PANE_EDGE_MARGIN_PX]
        for _ in range(2):
            if self.page.evaluate(measure, args):
                return
            logger.info("Handle(s) of %s -> %s inside the pane auto-pan edge zone; fitting the view",
                        source_node_id, target_node_id)
            self.fit_view()

    def connect_nodes(
        self,
        source_node_id: str,
        target_node_id: str,
        *,
        source_handle: str | None = None,
        timeout: int = 5000,
    ):
        """Create a connection (edge) between two nodes by dragging.

        Drags from the source handle (bottom) of *source_node_id* to
        the target handle (top) of *target_node_id*.

        For nodes with multiple source handles (e.g., HITL with approve/edit/reject),
        specify which handle to use via the *source_handle* parameter.

        **Drag start is hit-tested (ELITEA-2016 fix).** The previous
        implementation started the drag at a fixed point in the handle's
        bottom 2px sliver (``sr.y + sr.height - 2``). At the zooms this
        suite actually runs at (a 403x621 flow pane settles ``fit_view()``
        around 0.19-0.33, making a source handle only ~4-8 px tall) that
        sliver is routinely covered by a neighbouring node's card: the
        ``mouse.down()`` then grabs the NEIGHBOUR and ReactFlow starts a
        node drag instead of a connection. No edge is created, nothing
        raises, and the caller's ``wait_for_edge_present()`` times out 10 s
        later with a bare ``Page.wait_for_function: Timeout`` (measured live
        2026-08-26: a 0.09 px horizontal overlap was enough; the neighbour
        was displaced by (-83, -152) px). The failure is layout- and
        zoom-dependent, so it reproduces on CI while passing locally.

        This version walks an ordered list of candidate points INSIDE the
        source handle's own rect and starts the drag at the first pixel
        whose top-most element really is that handle. If no candidate is
        hittable it raises immediately, naming the occluding element -- an
        occluded handle is a canvas-layout problem (nodes too close, side
        panels squeezing the pane), never something a longer timeout or a
        retry can fix.

        The hit test is POINT-IN-TIME, not held across the gesture: it
        resolves inside the ``evaluate``, and the drag then moves the pointer
        and waits before ``mouse.down()``, so the hovered DOM does change in
        between (``CustomHandle.jsx`` renders label / vertical-line /
        plus-circle children once the handle expands on hover). That is
        tolerated rather than guarded: those children render INSIDE the
        ``<Handle>``, so ``closest('[data-handleid]')`` still resolves to the
        same handle, and hovering cannot raise a neighbour's card above it.

        Fidelity note: ``page.evaluate`` here is GEOMETRY MEASUREMENT ONLY
        (handle rects + ``document.elementFromPoint`` hit-testing). It
        neither creates nor fakes the connection -- the edge is still drawn
        by a real ``mouse.down()/move()/up()`` drag the user could perform,
        and the resulting edge is produced entirely by the application.

        Args:
            source_node_id: data-id of the source node.
            target_node_id: data-id of the target node.
            source_handle: Optional handle ID suffix (e.g., "approve", "reject")
                for nodes with multiple output handles. If None, uses the first
                bottom handle found.
            timeout: Not currently used (reserved for future validation).

        Raises:
            ValueError: if either node or handle cannot be found.
            RuntimeError: if every candidate pixel inside the source handle is
                covered by another element (or the handle is off-viewport).
        """
        handle_desc = f" (handle={source_handle})" if source_handle else ""
        logger.info("Connecting %s%s -> %s", source_node_id, handle_desc, target_node_id)

        self._ensure_connection_handles_clear_of_pane_edges(source_node_id, target_node_id, source_handle)

        # Geometry measurement only -- handle rects and hit-testing. The drag
        # itself is performed below with real mouse events.
        positions = self.page.evaluate(
            """([srcId, tgtId, handleSuffix]) => {
                const srcNode = document.querySelector(`[data-id="${srcId}"]`);
                const tgtNode = document.querySelector(`[data-id="${tgtId}"]`);
                if (!srcNode || !tgtNode) return null;

                // Find source handle - by specific ID if provided, else first bottom
                let srcHandle;
                if (handleSuffix) {
                    // Look for handle with matching ID suffix
                    srcHandle = srcNode.querySelector(
                        `[data-handlepos="bottom"][data-handleid$="_${handleSuffix}"]`
                    );
                    if (!srcHandle) {
                        // Try exact match without underscore prefix
                        srcHandle = srcNode.querySelector(
                            `[data-handlepos="bottom"][data-handleid="${handleSuffix}"]`
                        );
                    }
                }
                if (!srcHandle) {
                    srcHandle = srcNode.querySelector('[data-handlepos="bottom"]');
                }
                const tgtHandle = tgtNode.querySelector('[data-handlepos="top"]');
                if (!srcHandle || !tgtHandle) return null;

                const sr = srcHandle.getBoundingClientRect();
                const tr = tgtHandle.getBoundingClientRect();

                // Candidate drag-start offsets inside the source handle's own
                // rect. The first one whose top-most element is this handle
                // wins -- anything else would start the drag on the element
                // that covers it (typically a neighbouring node card or an
                // open MUI popup). The set must span BOTH axes: a neighbour
                // overlapping horizontally hides the centre column while the
                // left/right insets stay clear, and a neighbour overlapping
                // vertically hides the middle while the bottom sliver -- which
                // for most node types hangs BELOW the card, and was this
                // method's original hard-coded start point -- stays clear.
                const cx = sr.width / 2, cy = sr.height / 2;
                const bot = Math.max(sr.height - 2, 1);   // the legacy start point
                const right = Math.max(sr.width - 1, 1);
                const offsets = [
                    [cx, cy], [cx, bot], [cx, sr.height * 0.75], [cx, sr.height * 0.25], [cx, 1],
                    [sr.width * 0.25, cy], [sr.width * 0.75, cy],
                    [sr.width * 0.25, bot], [sr.width * 0.75, bot],
                    [sr.width * 0.25, sr.height * 0.25], [sr.width * 0.75, sr.height * 0.25],
                    [1, cy], [right, cy],
                    [1, bot], [right, bot],
                ];
                const clamp = (v, lo, hi) => Math.min(Math.max(v, lo), hi);
                let start = null;
                let blocker = null;
                for (const [ox, oy] of offsets) {
                    const x = sr.x + clamp(ox, 0.5, Math.max(sr.width - 0.5, 0.5));
                    const y = sr.y + clamp(oy, 0.5, Math.max(sr.height - 0.5, 0.5));
                    const top = document.elementFromPoint(x, y);
                    if (top && top.closest('[data-handleid]') === srcHandle) {
                        start = {x: x, y: y, ox: +ox.toFixed(2), oy: +oy.toFixed(2)};
                        break;
                    }
                    if (!blocker) {
                        const ownerEl = top ? top.closest('[data-id]') : null;
                        blocker = {
                            x: +x.toFixed(2),
                            y: +y.toFixed(2),
                            owner: ownerEl ? ownerEl.getAttribute('data-id') : null,
                            role: top ? top.getAttribute('role') : null,
                            cls: top ? String(top.className).slice(0, 80) : '(no element at point)',
                        };
                    }
                }

                return {
                    start: start,
                    blocker: blocker,
                    handleRect: [
                        +sr.x.toFixed(2), +sr.y.toFixed(2),
                        +sr.width.toFixed(2), +sr.height.toFixed(2),
                    ],
                    tx: tr.x + tr.width / 2,
                    ty: tr.y + 2,
                    srcHandleId: srcHandle.getAttribute('data-handleid'),
                };
            }""",
            [source_node_id, target_node_id, source_handle],
        )

        if not positions:
            raise ValueError(
                f"Could not find handles for {source_node_id} -> {target_node_id}"
            )

        start = positions["start"]
        if not start:
            raise RuntimeError(
                f"connect_nodes: source handle {positions['srcHandleId']!r} of "
                f"{source_node_id!r} (rect x/y/w/h={positions['handleRect']}) is not "
                f"hittable at any point inside its own rect -- it is covered by another "
                f"element, or it lies outside the viewport. Top element at the first "
                f"candidate point: {positions['blocker']!r}. Dragging from here would "
                f"silently drag that element instead of drawing a "
                f"{source_node_id} -> {target_node_id} connection. This is a canvas "
                f"LAYOUT problem (nodes too close at the current zoom, or the flow pane "
                f"squeezed by side panels) -- space the nodes out or widen the pane; a "
                f"longer timeout or a retry cannot fix it."
            )

        sx, sy = start["x"], start["y"]
        tx, ty = positions["tx"], positions["ty"]
        logger.info(
            "Using source handle: %s (rect=%s, hit-tested start=(%.2f, %.2f), "
            "offset-in-rect %s)",
            positions.get("srcHandleId"), positions["handleRect"], sx, sy,
            (start["ox"], start["oy"]),
        )

        # Drag from source to target in small steps
        self.page.mouse.move(sx, sy)
        self.page.wait_for_timeout(100)
        self.page.mouse.down()
        self.page.wait_for_timeout(100)

        steps = 15
        for i in range(1, steps + 1):
            x = sx + (tx - sx) * i / steps
            y = sy + (ty - sy) * i / steps
            self.page.mouse.move(x, y)
            self.page.wait_for_timeout(30)

        self.page.mouse.up()
        self.page.wait_for_timeout(500)

        # Dismiss any stray popup the drag may have opened over the canvas.
        # Two shapes, both with real app testids -- no raw role/CSS selector:
        #   * ReactFlow's "create new node" connection dropdown, when the drop
        #     lands on empty canvas -- :meth:`is_popup_menu_visible` /
        #     :data:`POPUP_MENU_TESTIDS` (`pipeline-connection-dropdown-menu`,
        #     ConnectionDropdown.jsx). That helper's docstring already claimed
        #     this method used it; before ELITEA-2016 it did not, and the old
        #     probe here was a raw `[role="menu"]` locator.
        #   * an app select's listbox (SingleSelect / PopoverSelect / their
        #     menu items all render `select-option-{value}`), opened when the
        #     mousedown landed on a node card's Type control by mistake --
        #     :data:`SELECT_OPTION_PREFIX`. The pre-ELITEA-2016 probe matched
        #     `[role="menu"]` ONLY, so a listbox was never dismissed and stayed
        #     open over the canvas, poisoning every later interaction (visible
        #     on the ELITEA-2016 CI failure screenshot, still open after this
        #     method had returned).
        # Both constants are strictly narrower than a role selector, which is
        # the point: an unrelated `role="listbox"` mounted anywhere in the
        # document -- a side-panel select, a leftover popover -- would make
        # this fire Escape after every SUCCESSFUL connection. Escape also stays
        # CONDITIONAL: sending it unconditionally regressed
        # ``test_three_node_chain`` (confirmed against a pristine-HEAD control
        # run), so it goes out only when a popup is actually open.
        if self.is_popup_menu_visible() or self.page.locator(self.SELECT_OPTION_PREFIX).count() > 0:
            logger.info("Dismissing a stray popup left open over the canvas")
            self.page.keyboard.press("Escape")
            self.page.wait_for_timeout(200)

        logger.info("Connected %s -> %s", source_node_id, target_node_id)

    def move_node(self, node_id: str, dx: int, dy: int, timeout: int = 5000) -> None:
        """Drag *node_id* by (*dx*, *dy*) screen pixels to reposition it on the canvas.

        Added for ELITEA-2047: ReactFlow spawns newly-added nodes at the
        same default canvas position every time (confirmed live — two
        back-to-back ``add_node()`` calls with no drag in between placed
        the second node fully overlapping the first), so ``connect_nodes()``
        cannot compute a valid drag path between two nodes whose handles
        sit on top of each other. Drags from the node's own bounding-box
        header area (a few px below its top edge, clear of inner form
        fields) — ReactFlow's default node-drag interaction, not a
        connection-handle drag.

        Locates via the exact ``rf__node-{id}`` testid (:data:`RF_NODE_TESTID`
        — same ReactFlow-injected #579 provenance as
        :data:`RF_NODE_TESTID_PREFIX`, confirmed live to mirror the node's
        internal id 1:1, e.g. ``rf__node-Printer 1``), not the pre-existing
        ``[data-id="..."]`` raw-attribute pattern used elsewhere in this file
        (tracked tech debt — #25/#42, not precedent for new code).

        Args:
            node_id: Internal id of the node to move (e.g. "Printer 1").
            dx: Horizontal offset in pixels (positive = right).
            dy: Vertical offset in pixels (positive = down).
            timeout: Maximum wait time for the node to be visible.
        """
        node = self.page.locator(self.RF_NODE_TESTID.format(node_id))
        node.wait_for(state="visible", timeout=timeout)
        box = node.bounding_box()
        if not box:
            raise ValueError(f"Could not get bounding box for node {node_id!r}")
        sx, sy = box["x"] + box["width"] / 2, box["y"] + 12

        self.page.mouse.move(sx, sy)
        self.page.wait_for_timeout(100)
        self.page.mouse.down()
        self.page.wait_for_timeout(100)

        steps = 15
        for i in range(1, steps + 1):
            self.page.mouse.move(sx + dx * i / steps, sy + dy * i / steps)
            self.page.wait_for_timeout(30)

        self.page.mouse.up()
        self.page.wait_for_timeout(300)
        # A drag that starts on a connection handle (small/zoomed-out cards) or
        # ends on empty canvas leaves ReactFlow's "create new node" dropdown
        # open; its invisible backdrop then intercepts every later click
        # (ELITEA-2016 rename of the third Printer). Dismiss it, as
        # connect_nodes() does, only when it is actually open.
        if self.is_popup_menu_visible():
            logger.info("Dismissing a stray popup left open by the node drag")
            self.page.keyboard.press("Escape")
            self.wait_for_popup_menu_hidden()
        logger.info("Moved node %s by (%d, %d)", node_id, dx, dy)

    def move_node_by_flow_offset(
        self, node_id: str, dx: int, dy: int, timeout: int = 5000
    ) -> None:
        """Drag *node_id* by (*dx*, *dy*) FLOW-space units, at the current zoom.

        Added for ELITEA-2016. :meth:`move_node` displaces by SCREEN pixels,
        but the canvas zoom drifts while a test builds a graph (every
        ``add_node()`` re-fits the view, and the flow pane is only ~403 px
        wide with both side panels open), so the same screen delta produces a
        DIFFERENT flow-space layout on every run -- sometimes one where two
        node cards overlap to within a fraction of a pixel, which is exactly
        what makes a source handle unhittable for
        :meth:`connect_nodes`. Converting the intended offset through the live
        viewport scale (:meth:`get_canvas_viewport_transform`) fixes the
        flow-space result regardless of the zoom in force at drag time, so
        node spacing can be reasoned about against the node card's own
        flow-space size (~471 x 237 units, measured live 2026-08-26).

        Args:
            node_id: Internal id of the node to move (e.g. "Printer 1").
            dx: Horizontal offset in FLOW units (positive = right).
            dy: Vertical offset in FLOW units (positive = down).
            timeout: Maximum wait time for the node to be visible.
        """
        scale = self._zoom_out_until_drag_fits(dx, dy)
        logger.info(
            "Moving node %s by flow offset (%d, %d) at zoom %.4f", node_id, dx, dy, scale
        )
        self.move_node(node_id, round(dx * scale), round(dy * scale), timeout=timeout)

    # A node drag may not span more than this fraction of the flow pane in
    # either axis. Note what this does and does not buy: `autoPanOnNodeDrag`
    # fires on the pointer's ABSOLUTE proximity to a pane edge, not on the
    # size of the delta, so bounding the delta cannot rule auto-pan out. What
    # it rules out is the gross case -- a delta LONGER than the pane, which
    # cannot be performed without ending up at an edge (measured: an 800-unit
    # offset at zoom 0.75 became a 600 px drag in a 403 px pane, and nodes
    # were flung far enough apart that `fit_view()` settled at zoom 0.1 with
    # every handle ~2 px tall). Residual case, accepted: a node that already
    # sits near a pane edge can still auto-pan on a fully budget-compliant
    # drag. `connect_nodes()`'s hit test is what catches the consequence.
    _DRAG_PANE_FRACTION = 0.35

    # ReactFlow's zoom floor for this editor -- `minZoom={0.1}` in
    # FlowEditor.jsx. `zoom_out()` cannot go below it, so a loop that keeps
    # clicking past it makes no progress (and may block on a disabled
    # button's actionability check).
    _REACTFLOW_MIN_ZOOM = 0.1

    def _zoom_out_until_drag_fits(
        self, dx: int, dy: int, max_clicks: int = 14
    ) -> float:
        """Zoom out until a (*dx*, *dy*) FLOW-space drag fits inside the flow pane.

        Added for ELITEA-2016. The flow pane is only ~403 x 621 px with both
        side panels open, while a node card is ~471 x 237 FLOW units -- at the
        editor's default 0.75 zoom barely one card's width is on screen, so
        any layout worth building requires a drag longer than the pane. Such a
        drag triggers ReactFlow's drag auto-pan and the node lands somewhere
        arbitrary (measured live: nodes flung far enough apart that
        ``fit_view()`` settled at zoom 0.1 and every handle went ~2 px tall).
        Zooming out first shrinks the same flow-space delta into a drag the
        pane can contain.

        Stops as soon as zooming stops making progress, rather than clicking
        blindly *max_clicks* times: ``zoom_out()`` is a silent no-op when its
        control isn't found, and the editor pins ``minZoom={0.1}``
        (:data:`_REACTFLOW_MIN_ZOOM`), below which the button does nothing or
        is disabled -- and a click on a disabled button would sit in
        Playwright's actionability wait for 30 s per iteration. Whether the
        offset fits at the floor is pane-width-dependent, and headless CI is
        the narrow case: ``conftest.py`` pins ``viewport=1366x768`` headless
        while headed local runs use ``no_viewport=True``.

        Returns:
            The viewport scale in force once the drag fits.

        Raises:
            RuntimeError: if the drag does not fit even at the zoom floor (the
                requested offset is too large for this pane at any usable zoom).
        """
        pane = self.canvas_wrapper.bounding_box()
        if not pane:
            raise RuntimeError("Could not measure the ReactFlow pane's bounding box")
        budget_x = pane["width"] * self._DRAG_PANE_FRACTION
        budget_y = pane["height"] * self._DRAG_PANE_FRACTION
        previous_scale = None
        for _ in range(max_clicks):
            scale = self.get_canvas_viewport_transform()["scale"]
            if abs(dx) * scale <= budget_x and abs(dy) * scale <= budget_y:
                return scale
            if scale == previous_scale or scale <= self._REACTFLOW_MIN_ZOOM:
                break          # at the zoom floor (or zoom_out() is a no-op)
            previous_scale = scale
            self.zoom_out()
        scale = self.get_canvas_viewport_transform()["scale"]
        raise RuntimeError(
            f"A ({dx}, {dy}) flow-unit node drag does not fit the "
            f"{pane['width']:.0f}x{pane['height']:.0f} px flow pane (budget "
            f"{budget_x:.0f}x{budget_y:.0f} px) at zoom {scale:.4f}, and zooming out "
            f"further is not possible -- the editor pins minZoom="
            f"{self._REACTFLOW_MIN_ZOOM} (FlowEditor.jsx). This is a PANE-SIZE limit, "
            f"not an offset that merely needs a smaller number: at the floor this pane "
            f"can only absorb a {budget_x / self._REACTFLOW_MIN_ZOOM:.0f}x"
            f"{budget_y / self._REACTFLOW_MIN_ZOOM:.0f} flow-unit drag. Use a smaller "
            f"offset or widen the pane (collapse a side panel). Headless CI is the "
            f"narrow case -- conftest.py pins viewport 1366x768 there, while headed "
            f"local runs use no_viewport."
        )

    def get_edge_count(self) -> int:
        """Return the number of edges (connections) on the canvas.

        Returns:
            Count of .react-flow__edge elements.
        """
        return self.page.locator(".react-flow__edge").count()

    def edge_exists(self, source_id: str, target_id: str, handle_suffix: str | None = None) -> bool:
        """Check whether an edge from *source_id* to *target_id* exists.

        ReactFlow edge data-testid format (observed):
            rf__edge-xy-edge__{source_node_id}{source_handle}-{target_node_id}{target_handle}

        Examples:
            - LLM 1 -> END: rf__edge-xy-edge__LLM 1source-ENDtarget
            - LLM 1 -> Code 1: rf__edge-xy-edge__LLM 1source-Code 1target
            - HITL 1 reject -> END: rf__edge-xy-edge__HITL 1reject-ENDtarget

        Args:
            source_id: data-id of the source node.
            target_id: data-id of the target node.
            handle_suffix: Optional source handle suffix (e.g., "approve", "reject").
                If None, searches for any edge from source to target.

        Returns:
            True if the edge exists in the DOM.
        """
        edges = self.page.locator('.react-flow__edge')
        edge_count = edges.count()
        logger.debug("Looking for edge: %s -> %s (total edges: %d)", source_id, target_id, edge_count)

        all_testids = []
        for i in range(edge_count):
            testid = edges.nth(i).get_attribute('data-testid') or ""
            all_testids.append(testid)

            # Pattern: rf__edge-xy-edge__{source_id}{handle}-{target_id}target
            # Handle is 'source' for regular nodes, or 'approve'/'reject'/etc for HITL
            if handle_suffix:
                expected_prefix = f"rf__edge-xy-edge__{source_id}{handle_suffix}-{target_id}"
            else:
                expected_prefix = f"rf__edge-xy-edge__{source_id}"

            if testid.startswith(expected_prefix) and f"-{target_id}" in testid:
                logger.info("Found edge: %s", testid)
                return True

        logger.debug("All edges in DOM: %s", all_testids)
        return False

    # Exact edge testid, keyed by the LITERAL internal source/target ids as
    # they appear in the DOM (not the logical id `edge_exists()` accepts —
    # see `edge_testid_present()`'s docstring for why the two differ for
    # the END node specifically).
    EDGE_TESTID = '[data-testid="rf__edge-xy-edge__{}---{}"]'

    def edge_testid_present(self, source_internal_id: str, target_internal_id: str) -> bool:
        """Check whether the EXACT edge testid is present in the DOM.

        Unlike `edge_exists()` (prefix + substring matching against a
        LOGICAL target_id — unreliable for the END node, whose real
        internal target id is `EliteAPipelineEnd`, not the literal string
        "END"; see `edge_exists()`'s own docstring caveat), this checks
        the literal, exact DOM testid. Callers must pass the INTERNAL ids
        exactly as ReactFlow renders them (e.g. `EliteAPipelineEnd` for
        the END node), not the display name.

        Added for AFS ELITEA-2028 step 4: proving the SAME edge element's
        testid changed in place (`rf__edge-xy-edge__LLM 1---
        EliteAPipelineEnd` -> `rf__edge-xy-edge__LLM 1---Code 1`) rather
        than merely inferring re-wiring from unchanged edge/node counts.

        Args:
            source_internal_id: Literal source node id as rendered in the
                edge testid.
            target_internal_id: Literal target node id as rendered in the
                edge testid.

        Returns:
            True if an edge with that exact testid exists in the DOM.
        """
        return self.page.locator(self.EDGE_TESTID.format(source_internal_id, target_internal_id)).count() > 0

    def get_edge_locator(self, source_id: str, target_id: str) -> Locator:
        """Return the Locator for the edge from *source_id* to *target_id*.

        Testid-based (ELITEA-2032): uses the same exact ``EDGE_TESTID``
        template :meth:`edge_testid_present` relies on
        (``rf__edge-xy-edge__{source}---{target}``, confirmed live) instead
        of the legacy ``.react-flow__edge`` class-scan + manual prefix/
        substring match ``edge_exists()`` uses. Reading the testid via
        ``get_attribute()`` after a raw CSS-class scan locates the element
        by CLASS, not by testid — not a testid-only locator per
        ``.agents/testing.md`` § Locator policy regardless of precedent
        elsewhere in this file (existing raw handles are tracked tech debt
        — #25/#42 — never a justification for a new one).

        No ``handle_suffix`` parameter (the prior version had one): the
        exact-testid format has no live-confirmed handle-suffix variant
        (e.g. for HITL approve/reject edges), and the sole caller
        (ELITEA-2032) doesn't need one — add it only once a confirmed
        format for a handle-qualified edge testid exists.

        Args:
            source_id: Internal source node id exactly as it appears in the
                edge's data-testid (e.g. "LLM 1").
            target_id: Internal target node id exactly as it appears in the
                edge's data-testid (e.g. "Printer 1", "EliteAPipelineEnd").

        Returns:
            Locator matching the edge's exact
            ``[data-testid="rf__edge-xy-edge__{source}---{target}"]`` element.

        Raises:
            ValueError: If no matching edge is found in the DOM.
        """
        locator = self.page.locator(self.EDGE_TESTID.format(source_id, target_id))
        if locator.count() == 0:
            raise ValueError(f"No edge found from '{source_id}' to '{target_id}'")
        return locator.first

    # CustomEdge.jsx's EdgeLabelRenderer label — added for ELITEA-2047
    # (`EliteaAI/EliteaUI@94d190c9`, `data-testid={`pipeline-edge-label-${id}`}`
    # on the shared edge-label Typography). Keyed by the SAME internal
    # source/target ids as EDGE_TESTID (confirmed live: the ReactFlow edge
    # `id` prop CustomEdge receives is the exact `xy-edge__{source}---{target}`
    # string, matching `EDGE_TESTID`'s middle segment) — one template, reused
    # for both the edge itself and its label, not a second ad-hoc pattern.
    EDGE_LABEL = '[data-testid="pipeline-edge-label-xy-edge__{}---{}"]'

    def get_edge_label_locator(self, source_id: str, target_id: str) -> Locator:
        """Return the Locator for the *source_id* -> *target_id* edge's label pill.

        Renders only when the edge has a non-empty ``data.label`` — e.g. the
        `"interrupt"` pill CustomEdge.jsx shows on the edge immediately after
        an `interrupt_after`/`interrupt_before`-configured node, or a
        Router/Decision/HITL edge's route name. Empty/absent otherwise
        (``.count() == 0``), not just invisible.

        Args:
            source_id: Internal source node id exactly as it appears in the
                edge's data-testid (e.g. "Code 1").
            target_id: Internal target node id exactly as it appears in the
                edge's data-testid (e.g. "Printer 1").

        Returns:
            Locator matching the edge label's
            ``[data-testid="pipeline-edge-label-xy-edge__{source}---{target}"]``
            element (count 0 if the edge currently has no label).
        """
        return self.page.locator(self.EDGE_LABEL.format(source_id, target_id))

    def wait_for_edge(self, source_id: str, target_id: str, timeout: int = 10000) -> None:
        """Poll (not an instant read) until the exact edge testid appears in the DOM.

        Added for ELITEA-2033: `get_edge_locator()` / `edge_testid_present()`
        are both synchronous, non-polling `.count()` reads (by design — other
        callers rely on an instant read right after an action, e.g. asserting
        ABSENCE) — a Router node's edge is created by a React state update
        that can lag a tick behind the click, so this polls the SAME exact
        ``EDGE_TESTID`` template via Playwright's own
        ``expect().to_have_count()`` before a caller's boolean check.

        Args:
            source_id: Internal source node id exactly as it appears in the
                edge's data-testid (e.g. "Router 1", "Router 1default_output").
            target_id: Internal target node id exactly as it appears in the
                edge's data-testid (e.g. "approve", "END").
            timeout: Maximum wait time in milliseconds.
        """
        from playwright.sync_api import expect

        expect(self.page.locator(self.EDGE_TESTID.format(source_id, target_id))).to_have_count(
            1, timeout=timeout
        )

    def fit_view(self):
        """Click the canvas control panel's 'Fit view' button."""
        if self.canvas_fit_view_button.count() > 0:
            self.canvas_fit_view_button.click()
            self.page.wait_for_timeout(500)

    def zoom_in(self):
        """Click the canvas control panel's 'Zoom in' button."""
        if self.canvas_zoom_in_button.count() > 0:
            self.canvas_zoom_in_button.click()
            self.page.wait_for_timeout(300)

    def zoom_out(self):
        """Click the canvas control panel's 'Zoom out' button."""
        if self.canvas_zoom_out_button.count() > 0:
            self.canvas_zoom_out_button.click()
            self.page.wait_for_timeout(300)

    def _select_node(self, node_id: str):
        """Select a node by clicking on it.

        Uses force=True because overlapping nodes can intercept clicks.

        Args:
            node_id: The data-id of the node.
        """
        node = self.page.locator(f'[data-id="{node_id}"]')
        node.click(force=True)
        self.page.wait_for_timeout(300)

    def _deselect_all(self):
        """Click on empty canvas space to deselect all nodes."""
        pane = self.page.locator(".react-flow__pane")
        bb = pane.bounding_box()
        if bb:
            self.page.mouse.click(bb["x"] + 30, bb["y"] + 30)
            self.page.wait_for_timeout(300)

    # ------------------------------------------------------------------
    # Embedded chat (right panel) — pipeline execution
    # ------------------------------------------------------------------

    def _embedded_chat_messages(self):
        """Return a locator for all message LI elements in the embedded chat.

        The embedded chat is in the right panel of the pipeline detail page.
        Messages are li.MuiListItem-root inside ul.MuiList-root.

        Returns:
            Locator for message list items.
        """
        return self.page.locator('ul.MuiList-root li.MuiListItem-root')

    def get_embedded_chat_message_count(self) -> int:
        """Return the number of messages in the embedded chat.

        Returns:
            Message count.
        """
        return self._embedded_chat_messages().count()

    # ------------------------------------------------------------------
    # Testid-scoped embedded chat message inventory (ELITEA-2052)
    # ------------------------------------------------------------------
    # Distinct from `_embedded_chat_messages()`/`get_embedded_chat_message_
    # count()` above (legacy CSS-based, tech debt — additive-only, not
    # modified). These back the "welcome message renders through the
    # agent-answer code path" assertion, mirroring
    # `AgentDetailPage.get_last_chat_message_agent_markers()` exactly.

    def _embedded_chat_message_items_by_testid(self):
        """Return a locator for all ``chat-message-item`` elements in the
        embedded chat, scoped inside ``chat_message_list`` (testid-only).
        """
        return self.chat_message_list.locator(self.CHAT_MESSAGE_ITEM_SELECTOR)

    def get_embedded_chat_message_item_count(self) -> int:
        """Return the number of testid-scoped ``chat-message-item`` elements
        currently rendered in the embedded chat.
        """
        return self._embedded_chat_message_items_by_testid().count()

    def get_last_embedded_chat_message_text(self) -> str:
        """Return the exact body text of the last/only embedded-chat message
        via the ``skill-test-last-response`` testid (mirrors
        ``AgentDetailPage.get_last_chat_response_text``) — unlike raw
        ``text_content()`` on the ``<li>``, this excludes header metadata
        (sender name, timestamp).

        Returns:
            Stripped body text, or "" if no messages are present yet.
        """
        items = self._embedded_chat_message_items_by_testid()
        if items.count() == 0:
            return ""
        if self.skill_test_last_response.count() > 0:
            return (self.skill_test_last_response.last.text_content() or "").strip()
        return ""

    def get_last_embedded_chat_message_agent_markers(self) -> tuple[bool, bool, bool]:
        """Return agent/user code-path markers for the last (or only) message.

        Scoped inside the last ``chat-message-item`` — works equally for a
        single-message list, where "last" == "only" (ELITEA-2052: welcome
        message before any user message). Mirrors
        ``AgentDetailPage.get_last_chat_message_agent_markers`` exactly —
        the pipeline embedded chat shares the same
        ``ChatMessageList.jsx``/``ApplicationAnswer.jsx`` FSD components.

        Returns:
            ``(has_read_out, has_answer_marker, has_delete_button)``. A
            message rendered via the agent code path has
            ``(True, True, False)``. Returns ``(False, False, False)`` if
            the chat has no messages.
        """
        items = self._embedded_chat_message_items_by_testid()
        if items.count() == 0:
            return (False, False, False)

        last_item = items.last
        has_read_out = last_item.locator(self.CHAT_READ_OUT_BUTTON_SELECTOR).count() > 0
        has_answer_marker = (
            last_item.locator(self.CHAT_ANSWER_CONTENT_SELECTOR).count() > 0
            or last_item.locator(self.SKILL_TEST_LAST_RESPONSE_SELECTOR).count() > 0
        )
        has_delete_button = last_item.locator(self.CHAT_MESSAGE_DELETE_SELECTOR).count() > 0
        return (has_read_out, has_answer_marker, has_delete_button)

    def get_tools_module_toggle(self, module_key: str):
        """Return the Locator for the TOOLS MODULES toggle identified by *module_key*.

        E.g. ``module_key="attachments"`` for the Attachments switch
        (ELITEA-2059).
        """
        return self.page.locator(self.TOOLS_MODULE_TOGGLE.format(module_key))

    def is_tools_module_toggle_checked(self, module_key: str) -> bool:
        """Return the toggle's ``checked`` DOM property (NOT `disabled`/
        `aria-disabled`, which this component does not set — mirrors
        ``AgentParticipantCanvasPage.is_tools_toggle_checked``)."""
        return self.get_tools_module_toggle(module_key).is_checked()

    @action("Toggle Attachments module")
    def toggle_attachments_module(self, timeout: int = 10000):
        """Click the TOOLS section's "Attachments" MODULES switch.

        Live-formik-state gate (ELITEA-2059 AFS § Preconditions/Automation
        Hints) — flips the embedded chat's attach button from disabled to
        enabled INSTANTLY, no Save required (unlike the LLM node's TASK
        mapping fix, which does require Save).
        """
        toggle = self.get_tools_module_toggle("attachments")
        # ELITEA-2059 (class A, UI drift): opening the Test Pipeline panel now
        # auto-collapses the left config column, unmounting the MODULES switches;
        # expand it again before reaching for the switch.
        if toggle.count() == 0:
            self.toggle_config_panel_collapse(timeout=timeout)
        toggle.wait_for(state="attached", timeout=timeout)
        toggle.click()

    @action("Open the Test Pipeline panel")
    def open_test_pipeline_panel(self, timeout: int = 10000):
        """Open the embedded-chat side panel via the toolbar 'Test Pipeline' button.

        Idempotent: no-op when the panel is already visible. Waits for the button
        to become enabled (it is disabled while the pipeline is not ready).
        """
        if self.test_pipeline_panel.is_visible():
            return
        self.test_pipeline_button.wait_for(state="visible", timeout=timeout)
        expect(self.test_pipeline_button).to_be_enabled(timeout=timeout)
        self.test_pipeline_button.click()
        self.test_pipeline_panel.wait_for(state="visible", timeout=timeout)

    def open_embedded_chat_file_chooser(self, timeout: int = 10000):
        """Click the bare attach button and return the native FileChooser dialog.

        Targets ``chat-attach-button`` directly — no plus-menu hop needed at
        this call site (contrast ``ChatPage.open_file_chooser()``, which
        opens the plus menu first).

        Args:
            timeout: Maximum wait for the file chooser to appear (ms).

        Returns:
            playwright.sync_api.FileChooser
        """
        self.chat_attach_button.wait_for(state="visible", timeout=timeout)
        with self.page.expect_file_chooser(timeout=timeout) as fc_info:
            self.chat_attach_button.click()
        return fc_info.value

    @action("Attach file in embedded chat")
    def attach_file_in_embedded_chat(self, file_path: str, timeout: int = 10000):
        """Open the embedded chat's file chooser and select *file_path*.

        Args:
            file_path: Absolute or relative path to the file to attach.
            timeout: Maximum wait for the file chooser to appear (ms).
        """
        logger.info("Attaching file in embedded chat: %s", file_path)
        file_chooser = self.open_embedded_chat_file_chooser(timeout=timeout)
        file_chooser.set_files(file_path)
        self.wait_for_network(timeout=timeout)

    def get_embedded_chat_attachment_chip_count(self) -> int:
        """Count of currently visible attachment chips in the embedded chat composer."""
        return self.page.locator(self.CHAT_ATTACHMENT_CHIP_PREFIX).count()

    def get_embedded_chat_attachment_chip_text(self, index: int, timeout: int = 5000) -> str:
        """Return the text content of the attachment chip at *index* (0-based)."""
        chip = self.page.locator(self.CHAT_ATTACHMENT_CHIP.format(index))
        chip.wait_for(state="visible", timeout=timeout)
        return (chip.text_content() or "").strip()

    def send_message_in_embedded_chat(self, message: str, timeout: int = 10000):
        """Type and send a message in the embedded chat panel.

        Args:
            message: The message text to send.
            timeout: Maximum wait time for elements.
        """
        logger.info("Sending message in embedded chat: %s", message[:60])
        # Pipelines 2.0 hosts the embedded chat in the 'Test Pipeline' side panel (EL-7155),
        # hidden until opened. open_test_pipeline_panel is idempotent; skip when chat is already shown.
        if not self.chat_input.is_visible():
            self.open_test_pipeline_panel(timeout=timeout)
        self.chat_input.wait_for(state="visible", timeout=timeout)
        self.chat_input.fill(message)
        self.page.wait_for_timeout(300)

        self.chat_send_button.wait_for(state="visible", timeout=timeout)
        self.chat_send_button.click()
        logger.info("Message sent in embedded chat")

    def get_embedded_chat_tool_chip_texts(self) -> list[str]:
        """Text of every ``chat-answer-tool-chip`` in the embedded chat (tool calls of the run)."""
        chips = self.chat_message_list.locator(self.CHAT_ANSWER_TOOL_CHIP)
        return [(chips.nth(i).text_content() or "").strip() for i in range(chips.count())]

    def wait_for_embedded_chat_run_completion(self, timeout: int = 90000) -> None:
        """Wait until the run produced a Thought accordion AND a settled final answer body."""
        from playwright.sync_api import expect

        accordion = self.chat_message_list.locator(self.CHAT_ANSWER_THOUGHT_ACCORDION)
        expect(accordion.first).to_be_visible(timeout=timeout)
        expect(self.skill_test_last_response.last).not_to_be_empty(timeout=timeout)

    def wait_for_embedded_chat_response(
        self,
        initial_count: int = 0,
        stable_duration_ms: int = 3000,
        timeout: int = 60000,
    ):
        """Wait for the AI response in the embedded chat to stabilise.

        Waits for new messages to appear beyond *initial_count*, then
        waits for the last message's text content to stop changing for
        *stable_duration_ms*.

        Args:
            initial_count: Number of messages before sending.
            stable_duration_ms: Content must be unchanged for this long (ms).
            timeout: Overall timeout in milliseconds.
        """
        logger.info(
            "Waiting for embedded chat response (initial=%d, stable=%dms, timeout=%dms)",
            initial_count, stable_duration_ms, timeout,
        )
        messages = self._embedded_chat_messages()
        deadline = time.time() + timeout / 1000

        # Wait for at least one new message beyond initial_count
        while time.time() < deadline:
            if messages.count() > initial_count:
                break
            self.page.wait_for_timeout(500)

        # Wait for the last AI message to have a Delete button (= response complete)
        ai_msg = messages.last
        try:
            ai_msg.locator('[aria-label="Delete"]').wait_for(
                state="visible",
                timeout=max(1000, int((deadline - time.time()) * 1000)),
            )
        except Exception:
            pass  # Fall through to content-stable check

        # Wait for content to stabilise
        last_content = ""
        stable_start = time.time()

        while time.time() < deadline:
            try:
                current = ai_msg.text_content() or ""
            except Exception:
                current = ""

            if current and current == last_content:
                if (time.time() - stable_start) * 1000 >= stable_duration_ms:
                    logger.info("Embedded chat response stabilised (%d chars)", len(current))
                    return
            else:
                last_content = current
                stable_start = time.time()

            self.page.wait_for_timeout(500)

        logger.warning("Embedded chat response did not stabilise within timeout")

    def get_embedded_chat_last_message(self) -> str:
        """Return the text content of the last AI message in embedded chat.

        Extracts text from the response container, skipping the "Thought"
        accordion header.

        Returns:
            Last AI message text content.
        """
        messages = self._embedded_chat_messages()
        if messages.count() == 0:
            return ""

        ai_msg = messages.last
        # Try to get text from the response content div (css-xn5i2e)
        response_div = ai_msg.locator('div.css-xn5i2e')
        if response_div.count() > 0:
            text = response_div.text_content() or ""
            return text.strip()

        # Fallback: extract from <p> tags (Markdown component)
        paragraphs = ai_msg.locator('p')
        if paragraphs.count() > 0:
            parts = []
            for i in range(paragraphs.count()):
                parts.append(paragraphs.nth(i).text_content() or "")
            text = "\n".join(parts).strip()
            if text:
                return text

        # Last fallback: all text from the message
        text = ai_msg.text_content() or ""
        return text.strip()

    def get_embedded_chat_message_full_text_at(self, index: int) -> str:
        """Return the RAW ``text_content()`` of the embedded-chat message
        ``<li>`` at *index* (ELITEA-2059 fix round).

        Reads a SPECIFIC position rather than ``.last`` — same race
        ``ChatPage.get_message_text_at`` (ELITEA-2369) already documents and
        avoids: right after Send, a transient AI placeholder ("Waking the
        agent…") can already render at ``initial_count + 1`` before the
        reply arrives, so ``.last`` is race-prone for reading back the
        user's OWN just-sent message at ``initial_count`` — confirmed live
        this fix round (a first attempt using ``.last`` intermittently read
        the placeholder's text instead of the sent message).

        Unlike :meth:`get_embedded_chat_last_message` (which extracts only
        an AI response's answer body via ``div.css-xn5i2e``/``<p>`` tags —
        wrong shape for a USER message, whose body renders as
        ``UserMessage.jsx``'s ``.MuiTypography-bodyMedium`` spans instead),
        this reads the entire message container's text via the EXISTING
        ``_embedded_chat_messages()`` locator with no new selector
        construction — sufficient for a substring-containment check (does
        the just-sent bubble show the typed text) rather than an
        exact-body extraction.

        Returns:
            Full raw text of the message ``<li>`` at *index*, or "" if no
            message exists at that position.
        """
        messages = self._embedded_chat_messages()
        if messages.count() <= index:
            return ""
        return (messages.nth(index).text_content() or "").strip()

    def get_embedded_chat_message_attachment_names_at(self, index: int) -> list[str]:
        """Return the filenames of ``chat-artifact-file-card`` attachment
        cards rendered INSIDE the embedded-chat message ``<li>`` at *index*
        (ELITEA-2059 fix round).

        Confirmed via source read (``UserMessage.jsx`` -> ``MessageAttachmentList``
        -> ``NormalAttachment.jsx``) that a user's own just-sent attachment
        renders this SAME pre-existing testid/``data-name`` pair that
        :meth:`AgentDetailPage.get_chat_artifact_file_names` already reads
        for AI-created artifact files — no new testid needed, just a new
        scoping call site (the message ``<li>`` directly, no
        ``chat-artifact-file-list`` wrapper on this render path). Reads a
        SPECIFIC index for the same reason as
        :meth:`get_embedded_chat_message_full_text_at` — ``.last`` races
        against the AI's transient placeholder message.

        Returns:
            List of attachment filenames (``data-name`` values), in DOM
            order. Empty list if no message exists at *index* or it has no
            attachment cards.
        """
        messages = self._embedded_chat_messages()
        if messages.count() <= index:
            return []
        cards = messages.nth(index).locator(self.CHAT_ARTIFACT_FILE_CARD_SELECTOR)
        return [cards.nth(i).get_attribute("data-name") or "" for i in range(cards.count())]

    def wait_for_embedded_chat_message_count(self, minimum: int, timeout: int = 10000) -> int:
        """Condition-wait until the embedded chat has at least *minimum* messages.

        Confirms a message was ACCEPTED (e.g. the user's own message
        rendered as a new list item, ELITEA-2017 step 3) without waiting
        for the full AI response to stabilise — that is
        :meth:`wait_for_embedded_chat_response`'s job. Same polling idiom.

        Args:
            minimum: minimum message count to wait for.
            timeout: maximum wait time in milliseconds.

        Returns:
            The message count once it reaches *minimum*.

        Raises:
            TimeoutError: if the count never reaches *minimum* within timeout.
        """
        deadline = time.time() + timeout / 1000
        count = self.get_embedded_chat_message_count()
        while time.time() < deadline:
            count = self.get_embedded_chat_message_count()
            if count >= minimum:
                return count
            self.page.wait_for_timeout(200)
        raise TimeoutError(
            f"Embedded chat message count did not reach {minimum} within {timeout}ms (last={count})"
        )

    # Transient loading/status placeholders that ``get_embedded_chat_last_message()``
    # can legitimately return mid-stream — NOT real content growth. Same known
    # vocabulary ``ChatPage.TRANSIENT_MESSAGES``/``_is_transient_message``
    # already documents for the main chat; the pipeline's embedded chat renders
    # through the SAME component chain (AFS
    # l2_pipeline-execution-long-response-streaming_ELITEA-2017.md — confirmed
    # live during implementation: "Waking the agent…" then "Packing its
    # tools…" placeholders observed between send and real body text, both
    # non-empty and of DIFFERENT lengths, which defeated a naive length-only
    # growth check). Duplicated here (not imported from ``ChatPage``) rather
    # than restructuring an unrelated, heavily-called page object for a
    # same-vocabulary private helper.
    _EMBEDDED_CHAT_TRANSIENT_PLACEHOLDERS = frozenset([
        "waking the agent", "waking the agent…", "waking the agent...",
        "thinking", "thinking…", "thinking...",
    ])

    def _is_embedded_chat_transient_text(self, text: str) -> bool:
        """Return True if *text* is a transient loading/status placeholder
        rather than real streamed response content.
        """
        normalized = text.replace("\xa0", " ").lower().strip()
        if (
            normalized.rstrip(".…") in self._EMBEDDED_CHAT_TRANSIENT_PLACEHOLDERS
            or normalized in self._EMBEDDED_CHAT_TRANSIENT_PLACEHOLDERS
        ):
            return True
        if normalized.startswith("thought for "):
            return True
        if "packing" in normalized and "tool" in normalized:
            return True
        return False

    def wait_for_embedded_chat_real_content(self, timeout: int = 30000) -> str:
        """Condition-wait until the last embedded-chat message has real
        (non-empty, non-transient) body content, and return it.

        Skips "Waking the agent…"/"Packing its tools…"/"Thought for N
        secs"-style placeholders (see
        :meth:`_is_embedded_chat_transient_text`) so callers get a genuine
        first sample to measure progressive growth from (ELITEA-2017).

        Args:
            timeout: maximum wait time in milliseconds.

        Returns:
            The first non-transient body text sample.

        Raises:
            TimeoutError: if no real content appears within timeout.
        """
        deadline = time.time() + timeout / 1000
        while time.time() < deadline:
            current = self.get_embedded_chat_last_message()
            if current and not self._is_embedded_chat_transient_text(current):
                return current
            self.page.wait_for_timeout(500)
        raise TimeoutError(f"No real (non-transient) embedded chat content within {timeout}ms")

    def wait_for_embedded_chat_body_growth(self, previous_length: int, timeout: int = 60000) -> str:
        """Condition-wait until the last embedded-chat message's body text
        grows past *previous_length* characters.

        Direct analogue of ``ChatPage.wait_for_message_body_growth`` for the
        pipeline's embedded chat panel (ELITEA-2017) — proves progressive
        streaming without a fixed ``sleep()``. Polls
        :meth:`get_embedded_chat_last_message` (same extraction path that
        method already uses, not a raw locator), skipping transient
        placeholder samples (see :meth:`_is_embedded_chat_transient_text`)
        so a placeholder swap is never mistaken for real content growth.

        Args:
            previous_length: the previously-observed body-text length; the
                wait resolves the instant a fresh sample exceeds it.
            timeout: maximum wait time in milliseconds.

        Returns:
            The new (grown) body text.

        Raises:
            TimeoutError: if the body text has not grown within timeout.
        """
        logger.info(
            "Waiting for embedded chat body to grow past %d chars (timeout=%dms)...",
            previous_length, timeout,
        )
        deadline = time.time() + timeout / 1000
        while time.time() < deadline:
            current = self.get_embedded_chat_last_message()
            if (
                len(current) > previous_length
                and not self._is_embedded_chat_transient_text(current)
            ):
                logger.info(
                    "Embedded chat body grew: %d -> %d chars", previous_length, len(current)
                )
                return current
            self.page.wait_for_timeout(500)
        raise TimeoutError(
            f"Embedded chat message body did not grow past {previous_length} chars within {timeout}ms"
        )

    # ------------------------------------------------------------------
    # LLM model selector (embedded chat panel, ELITEA-2017)
    # ------------------------------------------------------------------

    @action("Open LLM model selector")
    def open_model_selector(self, timeout: int = 5000):
        """Click the embedded chat panel's model selector to open the dropdown.

        LOCATOR: ``model-selector-button`` testid. Mirrors
        ``AgentDetailPage.open_model_selector()``.

        Args:
            timeout: Maximum wait for the first option to become visible.
        """
        logger.info("Opening LLM model selector")
        self.model_selector_button.click()
        self.page.locator(self.MODEL_SELECTOR_OPTION_ANY_SELECTOR).first.wait_for(
            state="visible", timeout=timeout
        )

    def get_selected_model_name(self) -> str:
        """Return the currently displayed model name on the closed selector.

        LOCATOR: ``model-selector-name`` testid.
        """
        return (self.model_selector_name.text_content() or "").strip()

    @action("Select LLM model")
    def select_llm_model(self, display_name: str, timeout: int = 5000):
        """Select a model from the OPEN model-selector dropdown by its
        rendered display name.

        Call after :meth:`open_model_selector`. Mirrors
        ``AgentDetailPage.select_llm_model()``.

        Args:
            display_name: Exact rendered model name (e.g. "GPT-5 mini").
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Selecting LLM model: %s", display_name)
        option = self.page.locator(self.MODEL_SELECTOR_OPTION_ANY_SELECTOR).filter(
            has_text=display_name
        )
        option.first.wait_for(state="visible", timeout=timeout)
        option.first.click()
        logger.info("LLM model '%s' selected", display_name)

    def get_model_options(self) -> list[dict]:
        """Return every row of the OPEN model-selector dropdown, in rendered order.

        Call after :meth:`open_model_selector`. Each item is
        ``{"name": <API model name>, "display_name": <rendered label>,
        "selected": <bool>}``: ``name`` is the ``model-selector-option-{name}``
        testid suffix, ``display_name`` the row's first text line, and
        ``selected`` its ``aria-selected`` state.

        LOCATOR: ``MODEL_SELECTOR_OPTION_ROW_SELECTOR`` (testid prefix +
        ``role="option"``), enumerated in full, so no row is picked by position.
        """
        prefix = "model-selector-option-"
        rows = self.page.locator(self.MODEL_SELECTOR_OPTION_ROW_SELECTOR).evaluate_all(
            """els => els.map(e => ({
                testid: e.getAttribute('data-testid'),
                text: (e.innerText || '').trim(),
                selected: e.getAttribute('aria-selected') === 'true',
            }))"""
        )
        return [
            {
                "name": r["testid"][len(prefix):],
                "display_name": r["text"].splitlines()[0].strip() if r["text"] else "",
                "selected": r["selected"],
            }
            for r in rows
        ]

    @action("Select the LLM model after the selected one")
    def select_next_llm_model(self, timeout: int = 5000) -> str:
        """Select the model listed right after the currently selected one.

        Call after :meth:`open_model_selector`. Reads the full list
        (:meth:`get_model_options`), finds the ``aria-selected`` row and
        clicks the next one, wrapping to the first row when the selected row
        is last. Nothing is hardcoded, so a model-catalog change on the env
        cannot break the pick.

        Returns:
            The rendered display name of the newly selected model.
        """
        options = self.get_model_options()
        selected = [i for i, o in enumerate(options) if o["selected"]]
        assert len(options) >= 2, (
            f"Model selector needs at least 2 models to switch, got {len(options)}: {options}"
        )
        assert len(selected) == 1, (
            f"Expected exactly one selected model in the dropdown, got {len(selected)}: {options}"
        )
        target = options[(selected[0] + 1) % len(options)]
        logger.info(
            "Selecting the model after '%s': '%s' (%s)",
            options[selected[0]]["display_name"], target["display_name"], target["name"],
        )
        option = self.page.locator(self.MODEL_SELECTOR_OPTION_TEMPLATE.format(target["name"]))
        option.wait_for(state="visible", timeout=timeout)
        option.click()
        return target["display_name"]

    def get_answer_model_chip_text(self, timeout: int = 5000) -> str:
        """Return the settled response's model-attribution chip text.

        LOCATOR: ``chat-answer-model-chip`` testid (e.g. ``"GPT-5 mini
        (LLM1)"`` — ``"<model display name> (<node id>)"``). Call only
        after the response has settled (e.g. after
        :meth:`wait_for_embedded_chat_response`) — the chip may not have
        rendered yet mid-stream.
        """
        self.answer_model_chip.wait_for(state="visible", timeout=timeout)
        return (self.answer_model_chip.text_content() or "").strip()

    def clear_chat(self, timeout: int = 10000) -> None:
        """Click the embedded chat's 'Clear the chat' button to start a fresh conversation.

        Added for ELITEA-2016: a Printer node with ``transition: END``
        pauses for acknowledgement rather than re-entering the pipeline, so
        sending a SECOND, differently-classified message in the SAME
        conversation resumes at the branch chosen by the FIRST message
        instead of re-invoking the Decision node (confirmed live — the
        ``Run details`` dialog's Timeline literally reads
        ``<branch>_reset`` for the resumed turn). A test proving
        differential routing (a second category routes to a DIFFERENT
        branch) must clear the chat between messages.

        Args:
            timeout: Maximum wait time for the button to be clickable.
        """
        self.chat_clear_button.click(timeout=timeout)
        self.page.wait_for_timeout(300)

    def find_message_containing(self, text: str) -> bool:
        """Return True if any embedded chat message contains *text*.

        Searches all visible message items for the given substring.
        Uses the same locator as ``get_embedded_chat_message_count`` so
        both user and AI messages are searched.

        Args:
            text: Substring to look for (case-sensitive).

        Returns:
            True if at least one message contains *text*, False otherwise.
        """
        messages = self._embedded_chat_messages()
        for i in range(messages.count()):
            if text in (messages.nth(i).text_content() or ""):
                return True
        return False

    def clear_embedded_chat(self, timeout: int = 5000):
        """Clear the embedded chat history via the Clear button — starts a
        fresh, local, unsaved conversation as the new active one (the
        previously-active conversation survives server-side as its own Run
        History row).

        Fixed for ELITEA-2011 (AFS § Known Defects): this method previously
        clicked a stale raw locator, ``[aria-label="Clear the chat
        history"]``, which matches ZERO elements on the live product — a
        silent no-op (both messages before/after landed in the same
        conversation, confirmed live). The real button is
        ``ClearChatButton.jsx`` (``aria-label="clear the chat"``, testid
        ``chat-clear-button``) — the ``chat_clear_button``
        ``LocatorDescriptor`` field already exists on this page object
        (added for ELITEA-2016); this method now uses it directly, same as
        :meth:`clear_chat`.

        Args:
            timeout: Maximum wait time for the clear action.
        """
        logger.info("Clearing embedded chat history")
        self.chat_clear_button.click(timeout=timeout)
        self.page.wait_for_timeout(300)
        logger.info("Embedded chat cleared")

    # ------------------------------------------------------------------
    # Run History panel (ELITEA-2011)
    # ------------------------------------------------------------------
    # Mirrors `AgentDetailPage`'s Run History methods (ELITEA-1877/1876)
    # almost verbatim — same shared `RunHistoryContainer`/`RunHistoryList
    # Item.jsx`/`RunHistoryChat.jsx` components, `source=pipeline` instead
    # of `source=agent` on the underlying conversations-list request (AFS
    # § Network Behavior). Since EliteaAI/EliteaUI@90e20a03 (EL-6537) Run
    # History is a dedicated ROUTE (`/pipelines/:tab/:id/history`), not an
    # in-place panel swap: `ConfigurationTab.jsx` wires `onShowHistory` to
    # `goToRunHistory`, so opening NAVIGATES away from the Configuration
    # form + embedded chat (both unmount) and closing means navigating back
    # via the breadcrumb trail. "Opened" is still confirmed by waiting for
    # at least one `run-history-list-item` row to render (the list fetch is
    # a real network round trip; poll rather than a fixed timeout).

    @action("Open Run History view")
    def open_run_history(self, timeout: int = 10000):
        """Click the Run History button and wait for the Run History view
        to render its list of past executions.

        Since EliteaAI/EliteaUI@90e20a03 (*feat: [EL-6537]*) this NAVIGATES
        to the dedicated `/pipelines/:tab/:id/history` route rather than
        flipping a local `showHistory` state — the Configuration form and
        the embedded chat unmount because the route changed, not because a
        panel replaced them. The breadcrumb trail
        (`Pipelines / <name> / Run History`) is the route's own marker, so
        it is awaited first, then the first execution row.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Opening Run History view")
        self.history_tab.wait_for(state="visible", timeout=timeout)
        self.history_tab.click()
        self.page.locator(self.BREADCRUMB_CURRENT_SELECTOR).first.wait_for(
            state="visible", timeout=timeout
        )
        self.page.locator(self.RUN_HISTORY_LIST_ITEM_SELECTOR).first.wait_for(
            state="visible", timeout=timeout
        )
        logger.info("Run History view opened")

    def get_run_history_item_count(self) -> int:
        """Return the number of rows currently listed in the Run History panel.

        Returns:
            Integer count of ``run-history-list-item`` rows.
        """
        return self.page.locator(self.RUN_HISTORY_LIST_ITEM_SELECTOR).count()

    def get_run_history_item_texts(self) -> list[str]:
        """Return the full rendered text of every Run History row.

        Each ``run-history-list-item`` row renders its Date, Version, and
        Duration columns as plain child text nodes — no per-cell testid is
        needed, the row's own text already exposes all three.

        Returns:
            List of each row's full text content, in current display order.
        """
        return self.page.locator(self.RUN_HISTORY_LIST_ITEM_SELECTOR).all_text_contents()

    @action("Select Run History item")
    def select_run_history_item(self, index: int, timeout: int = 10000):
        """Click the Run History row at *index* (0 = most recent — default
        sort is Date descending) and wait for its conversation detail to
        render.

        **The wait depends on whether the row is already selected**, because
        since EliteaAI/EliteaUI@84025881 (*fix: [EL-6391] select the latest
        run when Run History opens*) the container auto-selects row 0 on
        open and fires the conversation-detail GET itself:

        - **Not yet selected** (any row the user actually switches to) — the
          click DOES cause a conversation-detail GET, and awaiting that
          response is the only reliable signal that *this* row's
          conversation has arrived. The rendered-state checks below are not
          sufficient on their own: ``data-selected`` flips synchronously in
          ``handleHistoryItemSelect`` (``RunHistoryContainer.jsx:156``)
          before the GET is even issued, and ``chat-message-item`` nodes
          from the PREVIOUSLY selected conversation persist across the
          switch (``RunHistoryChat.jsx:51-65`` derives ``chatHistory`` from
          the RTK-Query lazy hook's retained ``data``, and
          ``ChatMessageList.jsx:240`` maps it unconditionally — its
          ``Skeleton`` is gated on ``isLoadingMore``, not ``isLoading``).
          So both would be satisfiable by pre-click state.
        - **Already selected** (row 0 right after open) — the click fires NO
          request at all (verified live 2026-09-09), so an
          ``expect_response`` wrapper would be a race: it could only pass if
          the auto-select's own response happened to land inside its window.

        Either way the rendered-state checks then confirm the detail pane is
        populated. Every observable is produced by the system; nothing is
        stubbed, injected or fabricated.

        Args:
            index: Zero-based row index in the currently-rendered list.
            timeout: Maximum wait time in milliseconds.
        """
        from playwright.sync_api import expect

        logger.info("Selecting Run History item at index %d", index)
        row = self.page.locator(self.RUN_HISTORY_LIST_ITEM_SELECTOR).nth(index)
        row.wait_for(state="visible", timeout=timeout)
        already_selected = row.get_attribute("data-selected") == "true"
        if already_selected:
            row.click()
        else:
            with self.page.expect_response(
                lambda r: "/elitea_core/conversation/prompt_lib/" in r.url
                and r.request.method == "GET",
                timeout=timeout,
            ):
                row.click()
        expect(row).to_have_attribute("data-selected", "true", timeout=timeout)
        self.page.locator(self.CHAT_MESSAGE_ITEM_SELECTOR).first.wait_for(
            state="visible", timeout=timeout
        )
        logger.info(
            "Run History item %d selected (was already selected: %s)",
            index,
            already_selected,
        )

    def is_run_history_item_selected(self, index: int, timeout: int = 5000) -> bool:
        """Return whether the Run History row at *index* carries
        ``data-selected="true"``.

        Args:
            index: Zero-based row index in the currently-rendered list.
            timeout: Maximum wait time for the row to be present.

        Returns:
            True if that row is the one currently marked selected.
        """
        row = self.page.locator(self.RUN_HISTORY_LIST_ITEM_SELECTOR).nth(index)
        row.wait_for(state="visible", timeout=timeout)
        return row.get_attribute("data-selected") == "true"

    def get_run_history_chat_messages_text(self, timeout: int = 10000) -> str:
        """Return the concatenated text of every message in the Run History
        panel's chat (the selected row's conversation).

        ``RunHistoryChat.jsx`` renders the SAME shared ``ChatMessageList``
        component as the main embedded chat, so this reuses
        ``CHAT_MESSAGE_ITEM_SELECTOR`` unchanged — confirmed live: only one
        instance of ``chat-message-item`` exists on the page while History
        is open (the main embedded chat is unmounted).

        Waits (bounded by *timeout*) for at least one message item to render
        before reading. ``select_run_history_item()`` already waits on the
        conversation-detail response (or, for an already-selected row, on
        the rendered state), so this is a defensive re-wait for callers that
        reach the detail pane by another route (e.g. the auto-selected
        newest run on open, EliteaAI/EliteaUI@84025881).

        Args:
            timeout: Maximum wait time in milliseconds for the first message
                item to appear before giving up and reading whatever is present.

        Returns:
            Joined text of all ``chat-message-item`` elements, or "" if none
            render within *timeout*.
        """
        items = self.page.locator(self.CHAT_MESSAGE_ITEM_SELECTOR)
        try:
            items.first.wait_for(state="visible", timeout=timeout)
        except Exception:
            return ""
        return "\n".join(items.all_text_contents())

    @action("Leave Run History view via breadcrumb")
    def close_run_history(self, timeout: int = 10000):
        """Leave the Run History view via the breadcrumb trail and wait for
        the pipeline detail view (Configuration form + embedded chat) to be
        restored.

        **There is no close (``X``) button any more.** EliteaAI/EliteaUI@90e20a03
        (*feat: [EL-6537] Integrate Agent and Pipeline Run History into
        Breadcrumb Navigation*) moved Run History onto its own route, whose
        page (``RunHistoryPage.jsx``) passes no ``onClose`` prop;
        ``RunHistoryContainer.jsx:164`` renders the close button only inside
        ``{onClose && (...)}``, and no caller in ``src/`` passes it — so
        ``run-history-close-button`` never mounts on the Agent or Pipeline
        surface (the testid string survives in source but is unreachable at
        runtime). The replacement affordance is the breadcrumb header the
        route renders: ``Pipelines / <pipeline name> / Run History``, where
        only the last crumb is ``breadcrumb-current``. Clicking the LAST
        ``breadcrumb-item`` — the pipeline-name crumb — navigates back.

        **The trail depth is guarded before ``.last`` is taken.**
        ``applyBreadcrumbLabels`` (``breadcrumb.helpers.js:65-68``) DROPS any
        non-current ancestor whose label is empty, and the pipeline-name
        crumb's label comes from ``useApplicationDetailsQuery`` or a
        ``?name=`` query param (``useBreadcrumbTrail.hooks.js:42-47``) —
        which :meth:`navigate` does not send. On a cold/refetching cache the
        trail can therefore render only ``Pipelines``, and ``.last`` would
        then navigate to the pipelines LIST. Asserting the expected depth of
        2 link crumbs (``Pipelines`` + ``<pipeline name>``, the third being
        ``breadcrumb-current``) fails loudly at the real cause instead.

        Completion is a route change, so it is confirmed by polling for both
        ``chat_input`` and ``history_tab`` to be visible again.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        from playwright.sync_api import expect

        logger.info("Leaving Run History view via the pipeline-name breadcrumb")
        expect(self.page.locator(self.BREADCRUMB_ITEM_SELECTOR)).to_have_count(
            2, timeout=timeout
        )
        crumb = self.page.locator(self.BREADCRUMB_ITEM_SELECTOR).last
        crumb.wait_for(state="visible", timeout=timeout)
        crumb.click()
        # Pipelines 2.0 (EL-7155): the detail view remounts with the 'Test Pipeline'
        # panel closed (history tab + embedded chat live inside it); reopen it.
        self.open_test_pipeline_panel(timeout=timeout)
        self.chat_input.wait_for(state="visible", timeout=timeout)
        self.history_tab.wait_for(state="visible", timeout=timeout)
        logger.info("Run History view closed (returned to pipeline detail)")

    # ------------------------------------------------------------------
    # Run Details panel (RunStateNode/RunStateDialog — ELITEA-2450)
    # ------------------------------------------------------------------

    def open_run_details_panel(self, timeout: int = 10000):
        """Click the run node's label (above the Flow canvas) to open the
        Run Details panel.

        The run node becomes clickable only after the pipeline execution's
        WebSocket-driven state reaches a terminal status — callers must wait
        for the embedded chat response (``wait_for_embedded_chat_response``)
        before calling this.

        Args:
            timeout: Maximum wait time for the run node label to appear.
        """
        logger.info("Opening Run Details panel")
        self.run_node_label.wait_for(state="visible", timeout=timeout)
        # ELITEA-2045 (class A): an open node side panel overlays the run node label.
        if self.node_panel_close_button.is_visible():
            self.node_panel_close_button.click(timeout=timeout)
            self.node_panel_close_button.wait_for(state="detached", timeout=timeout)
        self.run_node_label.click()
        self.run_details_panel.wait_for(state="visible", timeout=timeout)
        logger.info("Run Details panel opened")

    def close_run_details_panel(self, timeout: int = 5000):
        """Click the Run Details panel's close icon button.

        Args:
            timeout: Maximum wait time for the panel to disappear.
        """
        logger.info("Closing Run Details panel")
        self.run_details_close_button.click()
        self.run_details_panel.wait_for(state="hidden", timeout=timeout)
        logger.info("Run Details panel closed")

    def get_run_details_header_text(self) -> str:
        """Return the Run Details panel header text (e.g. "Run 1 details")."""
        return (self.run_details_header.text_content() or "").strip()

    def get_run_details_status(self) -> str:
        """Return the Run Details panel's status badge value via `data-status`."""
        return self.run_details_status_badge.get_attribute("data-status") or ""

    def get_run_details_status_badge_text(self) -> str:
        """Return the Run Details panel's status badge visible text (e.g. "Completed")."""
        return (self.run_details_status_badge.text_content() or "").strip()

    def get_run_details_timeline_section_text(self) -> str:
        """Return the Run Details panel's Timeline step section text content."""
        return (self.run_details_timeline_section.text_content() or "").strip()

    def get_run_details_states_section_text(self) -> str:
        """Return the Run Details panel's States section text content.

        TEMPORARY: Builds locator manually due to missing testid.
        Returns combined text from header + all accordion summaries + any expanded content.
        """
        # TEMPORARY FIX: testid missing, build from parts
        panel = self.page.get_by_test_id("pipeline-run-details-panel")

        # Get "States" header
        header = panel.locator('text="States"').first.text_content() or ""

        # Get all accordion summaries (state variable names)
        # MuiAccordion-root contains MuiAccordionSummary
        accordions = panel.locator(".MuiAccordion-root")
        accordion_texts = []
        for i in range(accordions.count()):
            accordion_texts.append(accordions.nth(i).text_content() or "")

        # Combine: header + all accordion content
        all_text = f"{header} {' '.join(accordion_texts)}"
        return all_text.strip()

    # ------------------------------------------------------------------
    # Run Details panel — multi-run history (RunStateNodeGroup — ELITEA-2454)
    # ------------------------------------------------------------------
    #
    # `RunStateNodeGroup.jsx` renders only the newest run's
    # `pipeline-run-node-label` directly; every other run lives inside a
    # closed-by-default MUI `Menu` that unmounts entirely while closed. The
    # history toggle (`run_node_history_button`) itself only renders once
    # >1 run exists. Always open the toggle before counting/asserting run
    # labels — closed-menu state is indistinguishable from "only one run".

    def open_run_node_history(self, timeout: int = 10000):
        """Ensure the run-history menu (history-toggle clock icon) is open.

        Distinct from the unrelated chat-level ``open_run_history()``
        (``pipeline-history-tab`` / ``RunHistoryContainer``, ELITEA-2011) —
        this opens the ON-CANVAS multi-run menu (``RunStateNodeGroup``).
        Only present once the run-node group holds >1 run.

        Idempotent: once opened, the menu stays open across opening a run's
        Run Details panel AND deleting a run from inside it (confirmed
        live — no auto-close is wired). Re-clicking the toggle while the
        menu is already open would hit the menu's own full-page invisible
        `MuiBackdrop-root` (the interception quirk in
        `.claude/rules/mui-patterns.md`), so this method first checks
        whether more than one `pipeline-run-node-label` is already
        rendered (the live signal the menu is open — see the class-level
        mechanics note above) and skips the click entirely when it is.

        Args:
            timeout: Maximum wait time for the toggle to appear/menu to open.
        """
        if self.run_node_label.count() > 1:
            logger.info("Run-node history menu already open — skipping click")
            return
        logger.info("Opening run-node history menu")
        self.run_node_history_button.wait_for(state="visible", timeout=timeout)
        self.run_node_history_button.click()
        # The menu container itself carries no testid (scope discipline —
        # see AFS Concrete Handles); its opening is observed via every
        # history item's reused `pipeline-run-node-label` testid becoming
        # visible, so wait on that instead of a container locator.
        self.run_node_label.first.wait_for(state="visible", timeout=timeout)
        logger.info("Run-node history menu opened")

    def get_run_history_labels(self) -> list[str]:
        """Return the text of every currently-rendered run-node label.

        Includes the current/last run's label (rendered directly, outside
        the menu) plus every history-menu item's label (rendered only while
        the menu is open) — matching the live semantics of "all runs that
        currently exist". Callers must call ``open_run_node_history()``
        first if more than one run exists; the closed menu unmounts its
        history items entirely.
        """
        labels = self.run_node_label
        return [(labels.nth(i).text_content() or "").strip() for i in range(labels.count())]

    def open_run_details_by_label(self, label: str, timeout: int = 10000):
        """Click the run-node label whose text exactly equals *label*.

        Uses an exact string match (not substring) so "Run 1 details" never
        matches "Run 12 details". Opens that run's own Run Details panel.

        When the history menu is open, the newest run's label renders
        OUTSIDE the `Menu` but is still covered by MUI's full-page invisible
        `MuiBackdrop-root` (the same-origin overlay-interception quirk
        documented in `.claude/rules/mui-patterns.md`) — a plain
        Playwright click would resolve against the backdrop (closing the
        menu) rather than the label underneath it, so the click is
        dispatched via ``evaluate`` to invoke the label's handler directly.

        Args:
            label: Exact label text (e.g. "Run 2 details").
            timeout: Maximum wait time for the panel to appear.
        """
        logger.info("Opening Run Details panel for label %r", label)
        target = self.run_node_label.filter(has_text=re.compile(f"^{re.escape(label)}$"))
        target.first.wait_for(state="visible", timeout=timeout)
        target.first.evaluate("el => el.click()")
        self.run_details_panel.wait_for(state="visible", timeout=timeout)
        logger.info("Run Details panel opened for %r", label)

    def delete_current_run_details(self, timeout: int = 5000):
        """Click the Run Details panel's delete (trash) button.

        No confirmation dialog exists for this action (confirmed live,
        source-verified) — the panel closes immediately once the run is
        removed. No separate close click is needed.

        Args:
            timeout: Maximum wait time for the panel to disappear.
        """
        logger.info("Deleting current run via Run Details panel")
        self.run_details_delete_button.click()
        self.run_details_panel.wait_for(state="hidden", timeout=timeout)
        logger.info("Run deleted; Run Details panel closed")

    # ------------------------------------------------------------------
    # Run Details panel — State Before/After per node (ELITEA-2452)
    # ------------------------------------------------------------------

    def get_run_details_state_row_locator(self, variable: str) -> Locator:
        """Return the Locator for *variable*'s accordion-row header in the STATES section."""
        return self.page.locator(self.RUN_DETAILS_STATE_ROW.format(variable))

    def get_run_details_state_value_locator(self, variable: str, direction: str) -> Locator:
        """Return the Locator for *variable*'s Before or After value box.

        Args:
            variable: State variable name (e.g. "messages").
            direction: ``"before"`` or ``"after"``.
        """
        template = (
            self.RUN_DETAILS_STATE_VALUE_BEFORE if direction == "before" else self.RUN_DETAILS_STATE_VALUE_AFTER
        )
        return self.page.locator(template.format(variable))

    def select_run_details_timeline_step(self, index: int, timeout: int = 10000):
        """Click the timeline stepper dot at *index* to select that run step.

        Args:
            index: Zero-based index into the run's timeline (0 = first
                executed node).
            timeout: Maximum wait time for the step control to appear.
        """
        logger.info("Selecting Run Details timeline step %d", index)
        step = self.page.locator(self.RUN_DETAILS_TIMELINE_STEP.format(index))
        step.wait_for(state="visible", timeout=timeout)
        step.click()

    def get_run_details_selected_timeline_step_id(self) -> str:
        """Return the "Timeline step:" label's currently-selected node id.

        The label and the node id render as sibling Typography elements with
        no separator between them (confirmed live, ELITEA-2450) — the raw
        text is returned as-is; callers substring-match the expected node id.
        """
        return self.get_run_details_timeline_section_text()

    # ------------------------------------------------------------------
    # Run Details panel — Timeline Steps Display (ELITEA-2451)
    # ------------------------------------------------------------------

    def get_run_details_timeline_step_status(self, index: int, timeout: int = 10000) -> str:
        """Return the timeline-step dot's `data-status` attribute at *index*.

        `"completed"` for a successful run step, `"error"` when the run's
        overall status is Error — the color is a SINGLE run-level flag applied
        identically to every step (`ProcessStepIcon.jsx`), not computed per
        step (AFS ELITEA-2451 step 4 mechanism note).

        Args:
            index: Zero-based index into the run's timeline.
            timeout: Maximum wait time for the dot to appear.
        """
        dot = self.page.locator(self.RUN_DETAILS_TIMELINE_STEP.format(index))
        dot.wait_for(state="visible", timeout=timeout)
        return dot.get_attribute("data-status") or ""

    def get_run_details_timeline_step_node_id(self, index: int, timeout: int = 10000) -> str:
        """Return the node name shown under the timeline-step dot at *index*.

        Since EliteaUI PR #1585 the dot has no Tooltip/aria-label; the node name
        is visible text (for a collapsed group: the group label). Rendered
        WITHOUT the YAML id's space (`"LLM 2"` -> `"LLM2"`).

        Args:
            index: Zero-based index into the run's timeline.
            timeout: Maximum wait time for the name to appear.
        """
        dot = self.page.locator(self.RUN_DETAILS_TIMELINE_STEP.format(index))
        dot.wait_for(state="visible", timeout=timeout)
        name = self.RUN_DETAILS_TIMELINE_STEP_NAME.within(dot, index)
        name.wait_for(state="visible", timeout=timeout)
        return (name.text_content() or "").strip()

    def hover_run_details_timeline_step(self, index: int, timeout: int = 10000):
        """Hover the timeline-step dot at *index* (behavioral fidelity with
        the case's literal "on hover" wording — the node-id assertion itself
        reads the visible step-name text, not a popup).

        Args:
            index: Zero-based index into the run's timeline.
            timeout: Maximum wait time for the dot to appear.
        """
        dot = self.page.locator(self.RUN_DETAILS_TIMELINE_STEP.format(index))
        dot.wait_for(state="visible", timeout=timeout)
        dot.hover()

    def get_run_details_timeline_step_timestamp(self, index: int, timeout: int = 10000) -> str:
        """Return the `HH:mm:ss` timestamp text under the timeline-step dot at *index*.

        Args:
            index: Zero-based index into the run's timeline.
            timeout: Maximum wait time for the timestamp element to appear.
        """
        timestamp = self.page.locator(self.RUN_DETAILS_TIMELINE_TIMESTAMP.format(index))
        timestamp.wait_for(state="visible", timeout=timeout)
        return (timestamp.text_content() or "").strip()

    def get_run_details_timeline_step_count(self) -> int:
        """Return the total number of timeline-step dots currently rendered."""
        return self.page.locator(self.RUN_DETAILS_TIMELINE_STEP_PREFIX).count()

    def get_nested_pipeline_trace_text(self, child_name: str, timeout: int = 10000) -> str:
        """Expand the chat trace's nested accordion for *child_name* and return its details text.

        Run Details' Timeline groups a nested child pipeline/agent into ONE entry
        (elitea_issues#3734); the child's own steps (e.g. its code-node call) are only visible
        here, in the answer's "Thought for N secs" trace. Idempotent: expands only if collapsed.

        Args:
            child_name: Exact name of the nested child pipeline/agent.
            timeout: Maximum wait time in milliseconds.
        """
        summary = self.page.locator(self.NESTED_AGENT_ACCORDION_SUMMARY.format(child_name))
        summary.wait_for(state="visible", timeout=timeout)
        if summary.get_attribute("aria-expanded") != "true":
            summary.click()
        details = self.page.locator(self.NESTED_AGENT_ACCORDION_DETAILS.format(child_name))
        details.wait_for(state="visible", timeout=timeout)
        return (details.inner_text() or "").strip()

    def expand_run_details_state_row(self, variable: str, timeout: int = 10000):
        """Click the accordion header for *variable* in the STATES section to
        expand it (a no-op if already expanded — MUI accordion click toggles,
        so only call this on a collapsed row).

        Args:
            variable: State variable name (e.g. "messages").
            timeout: Maximum wait time for the row to appear.
        """
        logger.info("Expanding Run Details state row %r", variable)
        row = self.page.locator(self.RUN_DETAILS_STATE_ROW.format(variable))
        row.wait_for(state="visible", timeout=timeout)
        row.click()

    def get_run_details_state_before_value(self, variable: str, timeout: int = 10000) -> str:
        """Return the Before value box's text for *variable* (row must be expanded)."""
        box = self.page.locator(self.RUN_DETAILS_STATE_VALUE_BEFORE.format(variable))
        box.wait_for(state="visible", timeout=timeout)
        return (box.text_content() or "").strip()

    def get_run_details_state_after_value(self, variable: str, timeout: int = 10000) -> str:
        """Return the After value box's text for *variable* (row must be expanded)."""
        box = self.page.locator(self.RUN_DETAILS_STATE_VALUE_AFTER.format(variable))
        box.wait_for(state="visible", timeout=timeout)
        return (box.text_content() or "").strip()

    def open_run_details_state_value_fullscreen(
        self, variable: str, direction: str, timeout: int = 10000
    ):
        """Click the fullscreen/expand icon on *variable*'s Before or After
        value box, opening the value modal (``PipelineStateViewModal.jsx``).

        Args:
            variable: State variable name (e.g. "messages").
            direction: ``"before"`` or ``"after"``.
            timeout: Maximum wait time for the icon and the resulting modal.
        """
        template = (
            self.RUN_DETAILS_STATE_EXPAND_BEFORE
            if direction == "before"
            else self.RUN_DETAILS_STATE_EXPAND_AFTER
        )
        logger.info("Opening Run Details fullscreen value modal (%s, %s)", variable, direction)
        icon = self.page.locator(template.format(variable))
        icon.wait_for(state="visible", timeout=timeout)
        icon.click()
        self.run_details_value_modal.wait_for(state="visible", timeout=timeout)

    def close_run_details_value_modal(self, timeout: int = 5000):
        """Click the fullscreen value modal's close (X) button."""
        logger.info("Closing Run Details fullscreen value modal")
        self.run_details_value_modal_close_button.click()
        self.run_details_value_modal.wait_for(state="hidden", timeout=timeout)

    # ------------------------------------------------------------------
    # Toolkit credential indicators (Enhancement #5114, Bug #5183)
    # ------------------------------------------------------------------

    def _get_toolkit_item(self, toolkit_name: str, timeout: int = 10000):
        """Get the toolkit item element in the left panel by name.

        Uses XPath to find the toolkit container inside the second MuiAccordionDetails-root.

        Args:
            toolkit_name: Name of the toolkit (may be truncated in UI).
            timeout: Maximum wait time in milliseconds.

        Returns:
            Locator for the toolkit item container.
        """
        name_prefix = toolkit_name[:20]
        toolkit_item = self.page.locator(
            f'xpath=(//div[contains(@class, "MuiAccordionDetails-root")])[2]'
            f'//div[.//div[contains(normalize-space(), "{name_prefix}")]]'
        ).first
        toolkit_item.wait_for(state="visible", timeout=timeout)
        return toolkit_item

    def hover_toolkit_item(self, toolkit_name: str, timeout: int = 10000):
        """Hover over a toolkit item in the left panel to reveal action icons.

        Args:
            toolkit_name: Name of the toolkit.
            timeout: Maximum wait time in milliseconds.
        """
        toolkit_item = self._get_toolkit_item(toolkit_name, timeout)
        toolkit_item.hover()
        self.page.wait_for_timeout(500)

    def has_toolkit_status_indicator(self, toolkit_name: str, timeout: int = 5000) -> bool:
        """Check if toolkit item shows credential status indicator (warning icon).

        In Pipeline, the status indicator is an SVG icon near the toolkit name.
        We detect it by checking for warning message which appears below toolkit.

        Args:
            toolkit_name: Name of the toolkit.
            timeout: Maximum wait time in milliseconds.

        Returns:
            True if status indicator/warning is visible.
        """
        return self.has_toolkit_warning_message(timeout)

    def get_toolkit_status_indicator_tooltip(
        self, toolkit_name: str, timeout: int = 10000
    ) -> str | None:
        """Get the status indicator tooltip text for a toolkit.

        In Pipeline, returns the warning message aria-label.

        Args:
            toolkit_name: Name of the toolkit.
            timeout: Maximum wait time in milliseconds.

        Returns:
            The aria-label value (tooltip text), or None if not found.
        """
        return self.get_toolkit_warning_message(timeout)

    def has_toolkit_warning_message(self, timeout: int = 5000) -> bool:
        """Check if credential warning banner is displayed below toolkit.

        Uses data-testid="credential-warning-banner" which is set on BannerMessage.jsx.
        The banner message text varies (e.g. "Authentication failed:", "Base URL is required",
        etc.) depending on the validation error type.

        Args:
            timeout: Maximum wait time in milliseconds.

        Returns:
            True if warning banner is visible.
        """
        warning_banner = self.page.locator('[data-testid="credential-warning-banner"]')
        try:
            warning_banner.first.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False

    def get_toolkit_warning_message(self, timeout: int = 10000) -> str | None:
        """Get the credential warning banner message text.

        Uses data-testid="credential-warning-banner" which is set on BannerMessage.jsx.
        Returns the aria-label attribute value, which contains the error message text.

        Args:
            timeout: Maximum wait time in milliseconds.

        Returns:
            Warning message text, or None if not found.
        """
        warning_banner = self.page.locator('[data-testid="credential-warning-banner"]')
        try:
            warning_banner.first.wait_for(state="visible", timeout=timeout)
            return warning_banner.first.get_attribute("aria-label")
        except Exception:
            return None

    def has_toolkit_reload_button(self, toolkit_name: str, timeout: int = 5000) -> bool:
        """Check if toolkit has reload button (id=RefreshButton).

        Args:
            toolkit_name: Name of the toolkit.
            timeout: Maximum wait time in milliseconds.

        Returns:
            True if reload button is visible.
        """
        self.hover_toolkit_item(toolkit_name, timeout)
        reload_btn = self.page.locator('#RefreshButton')
        try:
            reload_btn.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False

    def get_toolkit_reload_button_tooltip(
        self, toolkit_name: str, timeout: int = 10000
    ) -> str | None:
        """Get the reload button tooltip text for a toolkit.

        Args:
            toolkit_name: Name of the toolkit.
            timeout: Maximum wait time in milliseconds.

        Returns:
            The aria-label value (tooltip text), or None if not found.
        """
        self.hover_toolkit_item(toolkit_name, timeout)
        reload_btn = self.page.locator('#RefreshButton')
        try:
            reload_btn.wait_for(state="visible", timeout=timeout)
            return reload_btn.get_attribute("aria-label")
        except Exception:
            return None

    def has_toolkit_open_in_new_tab_button(
        self, toolkit_name: str, timeout: int = 5000
    ) -> bool:
        """Check if toolkit has open-in-new-tab button (id=OpenInNewTabButton).

        Args:
            toolkit_name: Name of the toolkit.
            timeout: Maximum wait time in milliseconds.

        Returns:
            True if open-in-new-tab button is visible.
        """
        self.hover_toolkit_item(toolkit_name, timeout)
        open_btn = self.page.locator('#OpenInNewTabButton')
        try:
            open_btn.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False

    def get_toolkit_open_in_new_tab_button_tooltip(
        self, toolkit_name: str, timeout: int = 10000
    ) -> str | None:
        """Get the open-in-new-tab button tooltip text for a toolkit.

        Args:
            toolkit_name: Name of the toolkit.
            timeout: Maximum wait time in milliseconds.

        Returns:
            The aria-label value (tooltip text), or None if not found.
        """
        self.hover_toolkit_item(toolkit_name, timeout)
        open_btn = self.page.locator('#OpenInNewTabButton')
        try:
            open_btn.wait_for(state="visible", timeout=timeout)
            return open_btn.get_attribute("aria-label")
        except Exception:
            return None

    def click_toolkit_open_in_new_tab(
        self, toolkit_name: str, timeout: int = 10000
    ) -> "Page":
        """Click the open-in-new-tab button for a toolkit.

        Args:
            toolkit_name: Name of the toolkit.
            timeout: Maximum wait time in milliseconds.

        Returns:
            The new Page object for the opened tab.
        """
        self.hover_toolkit_item(toolkit_name, timeout)
        open_btn = self.page.locator('#OpenInNewTabButton')
        open_btn.wait_for(state="visible", timeout=timeout)

        with self.page.context.expect_page() as new_page_info:
            open_btn.click()

        new_page = new_page_info.value
        new_page.wait_for_load_state("domcontentloaded")
        logger.info("Opened toolkit in new tab: %s", new_page.url)
        return new_page

    def wait_for_no_toolkit_status_indicator(
        self, toolkit_name: str, timeout: int = 15000
    ):
        """Wait for the toolkit warning message to disappear.

        Args:
            toolkit_name: Name of the toolkit.
            timeout: Maximum wait time in milliseconds.
        """
        from playwright.sync_api import expect

        warning_locator = self.page.locator('[data-testid="credential-warning-banner"]')
        expect(warning_locator.first).not_to_be_visible(timeout=timeout)
        logger.info("Toolkit warning message is no longer visible")

    # ------------------------------------------------------------------
    # HITL node inline config (ELITEA-2014)
    # ------------------------------------------------------------------

    def open_hitl_node_input_select(self, timeout: int = 5000) -> None:
        """Open the HITL node's tool-agnostic Input select."""
        self.expand_node_panel_advanced_section(timeout=timeout, node_type="hitl")
        self.hitl_node_input_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_hitl_node_input_variable(self, variable_name: str, timeout: int = 5000) -> None:
        """Open the Input select and choose *variable_name* (a multi-select; stays open).

        Args:
            variable_name: State variable to select (matches ``select-option-{variable_name}``).
            timeout: Maximum wait time in milliseconds.
        """
        self.open_hitl_node_input_select(timeout=timeout)
        self.page.locator(self.SELECT_OPTION.format(variable_name)).click(timeout=timeout)
        self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(200)

    def get_hitl_node_input_display_text(self) -> str:
        """Return the Input select's full rendered text (all selected chips concatenated).

        Reads the testid-anchored field's own ``text_content()`` rather than
        drilling into a raw MUI chip CSS class (``.MuiChip-label`` is
        unstyled third-party markup with no testid — chaining a raw selector
        off an existing field is a page-objects.md anti-pattern). Callers
        checking whether a given variable is selected use substring
        containment against this text.
        """
        self.expand_node_panel_advanced_section(node_type="hitl")
        return (self.hitl_node_input_select.text_content() or "").strip()

    def open_hitl_node_user_message_type_select(self, timeout: int = 5000) -> None:
        """Open the HITL node's USER MESSAGE Type select."""
        self.ensure_node_panel_open("hitl")
        self.hitl_node_user_message_type_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_hitl_node_user_message_type(self, type_value: str, timeout: int = 5000) -> None:
        """Select the USER MESSAGE Type.

        Args:
            type_value: One of ``"fixed"``, ``"fstring"``, ``"variable"`` (matches
                ``select-option-{type_value}`` — the raw YAML value, not the display label).
            timeout: Maximum wait time in milliseconds.
        """
        self.open_hitl_node_user_message_type_select(timeout=timeout)
        self.page.locator(self.SELECT_OPTION.format(type_value)).click(timeout=timeout)

    def get_hitl_node_user_message_type_display(self, timeout: int = 5000) -> str:
        """Read the USER MESSAGE Type select's current display text."""
        self.ensure_node_panel_open("hitl")
        self.hitl_node_user_message_type_select.wait_for(state="visible", timeout=timeout)
        # MUI's empty-select rendering is a zero-width space (U+200B) — same
        # gotcha as get_mcp_node_toolkit_value.
        text = (self.hitl_node_user_message_type_select.text_content() or "").replace("​", "")
        return text.strip()

    def fill_hitl_node_user_message_value(self, text: str, timeout: int = 5000) -> None:
        """Fill the USER MESSAGE Value textarea (Type = Fixed or F-String).

        Uses click + press_sequentially — MUI/React fields need real keyboard
        events for onChange to fire (.claude/rules/mui-patterns.md).
        """
        self.ensure_node_panel_open("hitl")
        self.hitl_node_user_message_value_input.wait_for(state="visible", timeout=timeout)
        self.hitl_node_user_message_value_input.click()
        self.hitl_node_user_message_value_input.press("Control+a")
        self.hitl_node_user_message_value_input.press("Delete")
        self.hitl_node_user_message_value_input.press_sequentially(text, delay=20)

    def get_hitl_node_user_message_value(self) -> str:
        """Read the USER MESSAGE Value textarea's current value."""
        self.ensure_node_panel_open("hitl")
        return self.hitl_node_user_message_value_input.input_value()

    def open_hitl_node_route_select(self, action: str, timeout: int = 5000) -> None:
        """Open a ROUTER MAPPING Route select for *action*.

        Args:
            action: One of ``"approve"``, ``"edit"``, ``"reject"``.
            timeout: Maximum wait time in milliseconds.
        """
        self.ensure_node_panel_open("hitl")
        select = self.page.locator(self.HITL_NODE_ROUTE_SELECT.format(action))
        select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_hitl_node_route(self, action: str, target_node_id: str, timeout: int = 5000) -> None:
        """Open a Route select for *action* and choose *target_node_id*.

        Args:
            action: One of ``"approve"``, ``"edit"``, ``"reject"``.
            target_node_id: The target node's data-id (or ``"END"``), matches
                ``select-option-{target_node_id}``.
            timeout: Maximum wait time in milliseconds.
        """
        self.open_hitl_node_route_select(action, timeout=timeout)
        self.page.locator(self.SELECT_OPTION.format(target_node_id)).click(timeout=timeout)

    def get_hitl_node_route_value(self, action: str, timeout: int = 5000) -> str:
        """Read a ROUTER MAPPING Route select's current display text.

        Args:
            action: One of ``"approve"``, ``"edit"``, ``"reject"``.
            timeout: Maximum wait time in milliseconds.
        """
        self.ensure_node_panel_open("hitl")
        select = self.page.locator(self.HITL_NODE_ROUTE_SELECT.format(action))
        select.wait_for(state="visible", timeout=timeout)
        text = (select.text_content() or "").replace("​", "")
        return text.strip()

    def is_hitl_node_route_select_disabled(self, action: str, timeout: int = 5000) -> bool:
        """Return whether a ROUTER MAPPING Route select is ``aria-disabled``.

        Used to confirm the EDIT route select's gating on EDIT STATE KEY
        (ELITEA-2014 AFS step 5 — ``aria-disabled`` flips from ``"true"``
        to absent once EDIT STATE KEY has a value).

        Args:
            action: One of ``"approve"``, ``"edit"``, ``"reject"``.
            timeout: Maximum wait time in milliseconds.
        """
        self.ensure_node_panel_open("hitl")
        combobox = self.page.locator(self.HITL_NODE_ROUTE_SELECT_COMBOBOX.format(action))
        combobox.wait_for(state="visible", timeout=timeout)
        return combobox.get_attribute("aria-disabled") == "true"

    def get_hitl_node_route_option_names(self, action: str, timeout: int = 5000) -> list[str]:
        """Open a Route select for *action*, read its option names, then close it.

        Args:
            action: One of ``"approve"``, ``"edit"``, ``"reject"``.
            timeout: Maximum wait time in milliseconds.
        """
        self.open_hitl_node_route_select(action, timeout=timeout)
        names = self.get_open_listbox_option_names()
        self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(200)
        return names

    def open_hitl_node_edit_state_key_select(self, timeout: int = 5000) -> None:
        """Open the HITL node's EDIT STATE KEY Value select."""
        self.ensure_node_panel_open("hitl")
        self.hitl_node_edit_state_key_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_hitl_node_edit_state_key(self, variable_name: str, timeout: int = 5000) -> None:
        """Select *variable_name* in the EDIT STATE KEY Value select."""
        self.open_hitl_node_edit_state_key_select(timeout=timeout)
        self.page.locator(self.SELECT_OPTION.format(variable_name)).click(timeout=timeout)

    def get_hitl_node_edit_state_key_value(self, timeout: int = 5000) -> str:
        """Read the EDIT STATE KEY Value select's current display text."""
        self.ensure_node_panel_open("hitl")
        self.hitl_node_edit_state_key_select.wait_for(state="visible", timeout=timeout)
        text = (self.hitl_node_edit_state_key_select.text_content() or "").replace("​", "")
        return text.strip()

    # ------------------------------------------------------------------
    # Router node inline config (ELITEA-2033)
    # ------------------------------------------------------------------

    def fill_router_node_condition(self, text: str, timeout: int = 5000) -> None:
        """Fill the Router node's Condition Jinja textarea.

        Uses click + press_sequentially — MUI/React fields need real keyboard
        events for onChange to fire (.claude/rules/mui-patterns.md). The
        field is a plain MUI TextField multiline textarea (NOT CodeMirror/
        Monaco despite the `language="jinja"` prop — that only affects the
        separate full-screen AI Assistant modal, confirmed via source read),
        so no CodeMirror-line-scoping technique is needed here. Starts empty
        on a freshly-added node, so no clear-before-type step is needed.

        Args:
            text: The Jinja condition template to type.
            timeout: Maximum wait time for the field to be visible.
        """
        self.router_node_condition_input.wait_for(state="visible", timeout=timeout)
        self.router_node_condition_input.click()
        self.router_node_condition_input.press_sequentially(text, delay=20)

    def get_router_node_condition(self) -> str:
        """Read the Router node's Condition textarea current value."""
        return self.router_node_condition_input.input_value()

    def open_router_node_routes_select(self, timeout: int = 5000) -> None:
        """Open the Router node's Routes multi-select dropdown."""
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.router_node_routes_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_router_node_routes(self, values: list[str], timeout: int = 5000) -> None:
        """Open the Routes dropdown and select every value in *values*, then close.

        Routes is a picklist of EXISTING pipeline node ids (+ a literal
        ``END`` option), not a freeform/creatable tag field (AFS Coverage
        Map clarification) — each value must match a node id already on the
        canvas. A multi-select (like the LLM/HITL Input selects): selecting
        an option does not auto-close the popover, so every value is
        selected before a single Escape closes it.

        Args:
            values: Existing pipeline node ids (or ``"END"``) to select as
                routes — matches ``select-option-{value}``.
            timeout: Maximum wait time in milliseconds.
        """
        self.open_router_node_routes_select(timeout=timeout)
        for value in values:
            self.page.locator(self.SELECT_OPTION.format(value)).click(timeout=timeout)
        self.page.keyboard.press("Escape")
        self._wait_for_open_popovers_closed(timeout=timeout)

    def get_router_node_routes_value(self) -> str:
        """Read the Routes select's currently-selected chips as concatenated text."""
        text = (self.router_node_routes_select.text_content() or "").replace("​", "")
        return text.strip()

    def open_router_node_input_select(self, timeout: int = 5000) -> None:
        """Open the Router node's tool-agnostic Input dropdown."""
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.router_node_input_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_router_node_input_variable(self, variable_name: str, timeout: int = 5000) -> None:
        """Open the Input dropdown and select *variable_name*."""
        self.open_router_node_input_select(timeout=timeout)
        self._select_multi_select_option_and_close(variable_name, timeout=timeout)

    def get_router_node_input_value(self) -> str:
        """Read the Router node's currently-selected Input display text."""
        text = (self.router_node_input_select.text_content() or "").replace("​", "")
        return text.strip()

    def open_router_node_default_output_select(self, timeout: int = 5000) -> None:
        """Open the Router node's Default output single-select dropdown."""
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.router_node_default_output_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_router_node_default_output(self, target_node_id: str, timeout: int = 5000) -> None:
        """Open the Default output select and choose *target_node_id* (or ``"END"``).

        A single-select — selecting an option auto-closes the popover
        (unlike the multi-select Routes/Input fields above).
        """
        self.open_router_node_default_output_select(timeout=timeout)
        self.page.locator(self.SELECT_OPTION.format(target_node_id)).click(timeout=timeout)

    def get_router_node_default_output_value(self, timeout: int = 5000) -> str:
        """Read the Default output select's current display text."""
        self.router_node_default_output_select.wait_for(state="visible", timeout=timeout)
        text = (self.router_node_default_output_select.text_content() or "").replace("​", "")
        return text.strip()

    def expand_router_node_advanced_section(self, timeout: int = 10000) -> None:
        """Expand the open Router panel's collapsed-by-default "Advanced" accordion (Input). Idempotent."""
        toggle = self.node_panel_advanced_toggle
        toggle.wait_for(state="visible", timeout=timeout)
        if toggle.get_attribute("aria-expanded") != "true":
            toggle.click(timeout=timeout)
            expect(toggle).to_have_attribute("aria-expanded", "true", timeout=timeout)
        self.router_node_input_select.wait_for(state="visible", timeout=timeout)

    # ------------------------------------------------------------------
    # Decision node inline config (ELITEA-2034)
    # ------------------------------------------------------------------

    def ensure_decision_node_panel_open(self, timeout: int = 10000) -> None:
        """Make sure the Decision node's config side panel is open (EL-7157, class A).

        Decision config left the canvas card; it lives in the node side panel, which
        exists only while the node is selected (open right after adding, closed after reload).
        """
        self._ensure_node_panel_open(self.decision_node_description_input, "decision", timeout=timeout)

    def expand_decision_node_advanced_section(self, timeout: int = 10000) -> None:
        """Open the Decision panel and expand its collapsed-by-default "Advanced" accordion (Input)."""
        self.ensure_decision_node_panel_open(timeout=timeout)
        toggle = self.node_panel_advanced_toggle
        toggle.wait_for(state="visible", timeout=timeout)
        if toggle.get_attribute("aria-expanded") != "true":
            toggle.click(timeout=timeout)
            expect(toggle).to_have_attribute("aria-expanded", "true", timeout=timeout)
        self.decision_node_input_select.wait_for(state="visible", timeout=timeout)

    def open_decision_node_input_select(self, timeout: int = 5000) -> None:
        """Open the Decision node's tool-agnostic Input dropdown (in the panel's Advanced section)."""
        self.expand_decision_node_advanced_section(timeout=timeout)
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.decision_node_input_select.scroll_into_view_if_needed(timeout=timeout)
        self.decision_node_input_select.click(timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)

    def select_decision_node_input_variables(self, values: list[str], timeout: int = 5000) -> None:
        """Open the Input dropdown and select every value in *values*, then close.

        A multi-select (same ``InputSelect`` component family as Router's
        Input/Routes fields) — selecting an option does not auto-close the
        popover, so every value is selected before a single Escape closes it.

        Args:
            values: State-variable names to select (matches ``select-option-{value}``).
            timeout: Maximum wait time in milliseconds.
        """
        self.open_decision_node_input_select(timeout=timeout)
        for value in values:
            self.page.locator(self.SELECT_OPTION.format(value)).click(timeout=timeout)
        self.page.keyboard.press("Escape")
        self._wait_for_open_popovers_closed(timeout=timeout)

    def get_decision_node_input_value(self) -> str:
        """Read the Decision node's currently-selected Input display text."""
        self.expand_decision_node_advanced_section()
        text = (self.decision_node_input_select.text_content() or "").replace("​", "")
        return text.strip()

    def fill_decision_node_description(self, text: str, timeout: int = 5000) -> None:
        """Fill the Decision node's Description textarea (classification prompt).

        Plain MUI TextField multiline textarea (same ``AIAssistantInput``
        family as Router's Condition field, NOT CodeMirror/Monaco despite
        node-family styling) — click + press_sequentially for real keyboard
        events (.claude/rules/mui-patterns.md). Starts empty on a
        freshly-added node, so no clear-before-type step is needed.
        """
        self.ensure_decision_node_panel_open(timeout=timeout)
        self.decision_node_description_input.scroll_into_view_if_needed(timeout=timeout)
        self.decision_node_description_input.wait_for(state="visible", timeout=timeout)
        self.decision_node_description_input.click()
        self.decision_node_description_input.press_sequentially(text, delay=20)

    def get_decision_node_description(self) -> str:
        """Read the Decision node's Description textarea current value."""
        self.ensure_decision_node_panel_open()
        return self.decision_node_description_input.input_value()

    def get_decision_node_selected_outputs(self, timeout: int = 10000) -> list[str]:
        """Return the Decision outputs currently selected (EL-7157, class A).

        The panel's Decision-outputs multi-select shows selections as untagged chips, so the
        selection is read from the open dropdown's options (``aria-selected="true"``), then closed.
        """
        self.ensure_decision_node_panel_open(timeout=timeout)
        self._wait_for_open_popovers_closed(timeout=timeout)
        # Open by keyboard on the combobox: a pointer click can land on a chip, whose delete icon
        # removes that output.
        self.decision_node_outputs_combobox.focus(timeout=timeout)
        self.decision_node_outputs_combobox.press("Enter", timeout=timeout)
        self.page.locator(self.SELECT_OPTION_PREFIX).first.wait_for(state="visible", timeout=timeout)
        selected = [
            (el.get_attribute("data-testid") or "").removeprefix("select-option-")
            for el in self.page.locator(self.SELECT_OPTION_SELECTED).all()
        ]
        self.page.keyboard.press("Escape")
        self._wait_for_open_popovers_closed(timeout=timeout)
        return selected

    def is_decision_node_output_chip_present(self, value: str) -> bool:
        """Check whether *value* is a selected Decision output."""
        return value in self.get_decision_node_selected_outputs()

    def get_decision_node_output_chip_count(self) -> int:
        """Return the number of selected Decision outputs."""
        return len(self.get_decision_node_selected_outputs())

    def wait_for_edge_present(self, source_id: str, target_id: str, timeout: int = 10000) -> None:
        """Poll until an edge from *source_id* to *target_id* appears, tolerating both shapes.

        Unlike ``wait_for_edge()`` (which polls the EXACT post-reload
        ``EDGE_TESTID`` ``---``-only shape and is NOT valid for a Decision
        node's DECISION OUTPUTS edges pre-Save — their pre-save testid drops
        the ``---`` separator entirely, e.g. ``Decision 1nodes-bug_respondertarget``
        vs. the post-reload ``Decision 1---bug_responder``), this polls via
        the SAME loose prefix+substring matching ``edge_exists()`` uses, so
        it works for both shapes without the caller needing to know which
        one is currently live.

        Args:
            source_id: Internal source node id as it appears in the edge's
                data-testid (e.g. "Decision 1", "Decision 1default_output").
            target_id: Internal target node id as it appears in the edge's
                data-testid (e.g. "bug_responder", "END").
            timeout: Maximum wait time in milliseconds.
        """
        self.page.wait_for_function(
            """([source, target]) => {
                const edges = document.querySelectorAll('.react-flow__edge');
                const prefix = `rf__edge-xy-edge__${source}`;
                for (const edge of edges) {
                    const testid = edge.getAttribute('data-testid') || '';
                    if (testid.startsWith(prefix) && testid.includes(`-${target}`)) {
                        return true;
                    }
                }
                return false;
            }""",
            arg=[source_id, target_id],
            timeout=timeout,
        )

    def open_state_panel(self, timeout: int = 5000) -> None:
        """Open the STATE side panel, if it's not already open (idempotent).

        The toggle button (``pipeline-state-drawer-toggle-button``) is only
        rendered in the DOM while the drawer is CLOSED (``FlowEditor.jsx``:
        ``{!isStateDrawerOpen && (...)}``), so its absence means the panel
        is already open.
        """
        if self.state_drawer_toggle_button.count() > 0:
            # ELITEA-2045 (class A): an open node side panel overlays the toggle; close it first.
            if self.node_panel_close_button.is_visible():
                self.node_panel_close_button.click(timeout=timeout)
                self.node_panel_close_button.wait_for(state="detached", timeout=timeout)
            self.state_drawer_toggle_button.click(timeout=timeout)
        self.state_add_variable_button.wait_for(state="visible", timeout=timeout)

    def add_state_variable(self, name: str, timeout: int = 5000) -> None:
        """Add a new custom state variable via the STATE panel's '+' control.

        Opens a new-row textbox (``pipeline-state-add-variable-name-input``),
        types *name*, and commits via Enter. There is NO separate confirm
        (checkmark) button — live-reverified 2026-08-04 against
        ``StateVariableItem.jsx``/``StateVariableItemActions.jsx``: the
        create-mode row's only other controls are a disabled type-selector
        and a delete/cancel ("x") button. Committing (Enter, which blurs the
        field) unmounts the create-mode row, which this method waits on as
        its completion signal.
        """
        self.state_add_variable_button.click(timeout=timeout)
        self.state_add_variable_name_input.wait_for(state="visible", timeout=timeout)
        self.state_add_variable_name_input.click()
        self.state_add_variable_name_input.press_sequentially(name, delay=20)
        self.state_add_variable_name_input.press("Enter")
        self.state_add_variable_name_input.wait_for(state="detached", timeout=timeout)

    def close_state_panel(self, timeout: int = 5000) -> None:
        """Close the STATE side panel, if it's currently open (idempotent).

        The panel is a wide drawer that overlaps the canvas and intercepts
        clicks/dblclicks on nodes underneath it — close it before continuing
        with node-canvas interactions once state-variable setup is done.
        """
        if self.state_drawer_close_button.count() > 0:
            self.state_drawer_close_button.click(timeout=timeout)
            self.state_drawer_toggle_button.wait_for(state="visible", timeout=timeout)

    def get_state_variable_name_text(self, name: str, timeout: int = 5000) -> str:
        """Read a STATE panel row's display-mode name label text.

        Testid-based (``STATE_VARIABLE_NAME``) — the row's ``<Typography>``
        name label (``StateVariableItem.jsx``), which shows ONLY the
        variable's name, no type indicator (AFS ELITEA-2042 step 4
        clarification — the type is only observable via YAML/the row's own
        type-select icon).
        """
        locator = self.page.locator(self.STATE_VARIABLE_NAME.format(name))
        locator.wait_for(state="visible", timeout=timeout)
        return (locator.text_content() or "").strip()

    def is_state_variable_toggle_checked(self, name: str, timeout: int = 5000) -> bool:
        """Return whether a STATE panel row's toggle switch is checked.

        Testid-based (``STATE_VARIABLE_TOGGLE``) — the testid lands on the
        MUI ``SwitchBase`` span, which itself carries the ``Mui-checked``
        class when on; reading the class is compliant (the testid's
        presence/value is stable identity, state is read separately, same
        discipline as a ``data-*`` state filter per .agents/testing.md §
        Locator policy).
        """
        locator = self.page.locator(self.STATE_VARIABLE_TOGGLE.format(name))
        locator.wait_for(state="visible", timeout=timeout)
        return "Mui-checked" in (locator.get_attribute("class") or "")

    def is_state_variable_delete_button_present(self, name: str) -> bool:
        """Return whether a STATE panel row renders a delete control.

        Testid-based (``STATE_VARIABLE_DELETE``) — used for its ABSENCE on
        default rows (canon ruling #511 extension, absence assertions count
        as references): ``StateVariableItemActions.jsx``'s ``showToggle``
        branch (default rows) is mutually exclusive with the delete-
        ``IconButton`` branch, so a default row's delete testid is never in
        the DOM at all — this is a structural guarantee, not a timing race.
        """
        return self.page.locator(self.STATE_VARIABLE_DELETE.format(name)).count() > 0

    def click_state_variable_delete(self, name: str, timeout: int = 5000) -> None:
        """Click a STATE panel row's delete (trash) button and wait for the row to be removed.

        Testid-based (``STATE_VARIABLE_DELETE``, the same template constant
        :meth:`is_state_variable_delete_button_present` already uses for its
        ABSENCE check on default rows) — only present on non-default
        (custom) rows per the same structural guarantee. Confirmed live
        (ELITEA-2044): the click removes the row immediately, with ZERO
        network requests and NO confirmation dialog (unlike pipeline/version
        delete, which show a type-to-confirm ``DeleteEntityModal``) — the
        removal is purely client-side editor state until Save. Waits on the
        row's own name testid (``STATE_VARIABLE_NAME``) going ``hidden`` as
        the completion signal, testid-only per .agents/testing.md § Locator
        policy.
        """
        locator = self.page.locator(self.STATE_VARIABLE_DELETE.format(name))
        locator.click(timeout=timeout)
        self.page.locator(self.STATE_VARIABLE_NAME.format(name)).wait_for(state="hidden", timeout=timeout)

    def is_state_variable_present(self, name: str) -> bool:
        """Return whether a STATE panel row for *name* currently exists in the DOM.

        Testid-based (``STATE_VARIABLE_NAME``) — used for its ABSENCE
        (canon ruling #511 extension, absence assertions count as
        references) to confirm a variable auto-added by a MODULES toggle
        (e.g. ``input_attachments``, ELITEA-2043) is fully removed from the
        STATE panel after the toggle is disabled again, not merely hidden.
        """
        return self.page.locator(self.STATE_VARIABLE_NAME.format(name)).count() > 0

    def click_state_variable_type_select(self, name: str, timeout: int = 5000) -> None:
        """Open a STATE panel row's type-selector dropdown.

        Testid-based (``STATE_VARIABLE_TYPE_SELECT``). The button is
        genuinely ``disabled`` while the row is still in create-mode
        (``StateVariableItem.jsx``: ``disableTypeSelector={isCreateMode ||
        !editable}``) — callers must commit the row's name first (see
        :meth:`add_state_variable`).

        Waits on the ``str`` (String) option's own testid rather than a raw
        ``[role="menu"]`` selector — ``StateTypeSelector.jsx`` renders all 4
        options unconditionally (never gated on the row's current type), so
        ``STATE_TYPE_OPTION.format("str")`` becoming visible is itself proof
        the dropdown opened, testid-only per .agents/testing.md § Locator
        policy.
        """
        locator = self.page.locator(self.STATE_VARIABLE_TYPE_SELECT.format(name))
        locator.click(timeout=timeout)
        self.page.locator(self.STATE_TYPE_OPTION.format("str")).wait_for(state="visible", timeout=timeout)

    def get_state_type_dropdown_options(self, timeout: int = 5000) -> list[str]:
        """Return the currently-open type dropdown's visible option labels.

        Call after :meth:`click_state_variable_type_select`. Reads all 4
        options via ``STATE_TYPE_OPTION``, keyed by INTERNAL type value
        (``str``/``number``/``list``/``dict``) in the fixed DOM order the
        component renders them (``StateTypeSelector.jsx`` iterates
        ``FlowEditorConstants.StateVariableTypes`` in declaration order).

        Returns:
            List of the 4 options' visible display labels, in DOM order
            (e.g. ``["String", "Number", "List", "Json"]``).
        """
        labels = []
        for type_key in ("str", "number", "list", "dict"):
            option = self.page.locator(self.STATE_TYPE_OPTION.format(type_key))
            option.wait_for(state="visible", timeout=timeout)
            labels.append((option.text_content() or "").strip())
        return labels

    def select_open_state_type_option(self, type_key: str, timeout: int = 5000) -> None:
        """Select *type_key* in the CURRENTLY-OPEN type dropdown.

        Use after :meth:`click_state_variable_type_select` (and, optionally,
        :meth:`get_state_type_dropdown_options` to inspect the options
        first) — mirrors this page object's existing open-then-select split
        for the Toolkit/Tool listbox (:meth:`select_open_listbox_option`).
        For the common "just pick this type" case without inspecting the
        options, prefer :meth:`select_state_variable_type`.

        Args:
            type_key: The option's INTERNAL type value (matches
                ``pipeline-state-type-option-{type_key}``, e.g. ``"str"``).
            timeout: Maximum wait time for the option to be clickable.
        """
        option = self.page.locator(self.STATE_TYPE_OPTION.format(type_key))
        option.click(timeout=timeout)
        # Testid-only close signal (see click_state_variable_type_select's
        # docstring) — all 4 options unmount together when the menu closes,
        # so "str" leaving the DOM is proof the dropdown closed.
        self.page.locator(self.STATE_TYPE_OPTION.format("str")).wait_for(state="hidden", timeout=timeout)

    def select_state_variable_type(self, name: str, type_key: str, timeout: int = 5000) -> None:
        """Open a row's type selector and choose *type_key* (internal value, e.g. ``"str"``) in one call."""
        self.click_state_variable_type_select(name, timeout=timeout)
        self.select_open_state_type_option(type_key, timeout=timeout)

    def is_state_type_option_selected(self, type_key: str, timeout: int = 5000) -> bool:
        """Return whether *type_key* is the CURRENTLY-SELECTED option in an open type dropdown.

        Call while the dropdown is open (after :meth:`click_state_variable_type_select`).
        Testid-based (``STATE_TYPE_OPTION``) — ``StateTypeSelector.jsx`` passes
        MUI's ``MenuItem`` a ``selected={isSelected}`` prop, which renders a
        ``Mui-selected`` class on the option when it matches the row's current
        type; reading the class is compliant (the testid's presence/value is
        stable identity, state is read separately — same discipline as
        :meth:`is_state_variable_toggle_checked`'s ``Mui-checked`` read).
        """
        option = self.page.locator(self.STATE_TYPE_OPTION.format(type_key))
        option.wait_for(state="visible", timeout=timeout)
        return "Mui-selected" in (option.get_attribute("class") or "")

    # ------------------------------------------------------------------
    # Chat HITL runtime actions (ELITEA-2015)
    # ------------------------------------------------------------------

    def wait_for_chat_hitl_actions_panel(self, timeout: int = 30000) -> None:
        """Wait for the chat's HITL pause card (Approve/Edit/Reject) to appear."""
        self.chat_hitl_actions_panel.wait_for(state="visible", timeout=timeout)

    def click_chat_hitl_approve(self, timeout: int = 10000) -> None:
        """Click the Approve button on the chat's HITL pause card."""
        self.chat_hitl_approve_button.click(timeout=timeout)

    def click_chat_hitl_reject(self, timeout: int = 10000) -> None:
        """Click the Reject button on the chat's HITL pause card."""
        self.chat_hitl_reject_button.click(timeout=timeout)

    @contextmanager
    def capture_websocket_frames(self):
        """Context manager that captures socket.io event frames while open.

        **Must be entered BEFORE the page navigates** (before
        :meth:`navigate` / any ``page.goto``) — Playwright's ``"websocket"``
        page event fires once, at connection-open time; a listener attached
        after the connection is already open never fires (confirmed live:
        an attempt to enter this context manager mid-test, after
        navigation, captured zero frames for the rest of the test). Enter it
        once per test and keep the whole flow inside it; use snapshot
        indices (``len(frames)`` before/after an action) to slice out the
        frames a specific step cares about — do NOT re-enter the context
        manager mid-test expecting a fresh capture window.

        Yields a list that accumulates one dict per application-level
        socket.io EVENT frame (Engine.IO type ``4`` + Socket.IO type ``2``,
        i.e. the ``42["event_name", {...}]`` wire shape), in arrival order.
        Each dict is the event's payload (or ``{"_value": payload}`` if the
        payload isn't itself a dict) plus ``event`` (the socket.io event
        name, e.g. ``"chat_predict"`` / ``"chat_continue_predict"``) and
        ``_direction`` (``"sent"`` or ``"received"``). Non-event frames
        (ping/pong/connect acks, raw ``{"type": "ping"}`` keepalives) are
        silently skipped.

        This project's existing tests read chat content via the DOM; HITL
        resume behavior (ELITEA-2015) is only diagnosable via the raw
        socket.io frames — new infrastructure per AFS Automation Hints, not
        present elsewhere in the codebase.

        Example:
            with pipeline_page.capture_websocket_frames() as frames:
                pipeline_page.navigate(pipeline_id)
                pipeline_page.wait_for_canvas()
                pipeline_page.send_message_in_embedded_chat("Hello")
                pipeline_page.wait_for_chat_hitl_actions_panel()
                before = len(frames)
                pipeline_page.click_chat_hitl_approve()
                pipeline_page.page.wait_for_timeout(5000)
                approve_frames = frames[before:]
            assert any(
                f["event"] == "chat_predict" and f.get("type") == "agent_response"
                for f in approve_frames
            )
        """
        frames: list = []

        def _parse_socketio_event(payload):
            """Return (event_name, payload_dict_or_value) or None.

            Only the ``42[...]`` shape (Engine.IO message + Socket.IO event)
            carries application events; ping/pong/connect frames don't
            match the prefix and are skipped.
            """
            if not isinstance(payload, str) or not payload.startswith("42"):
                return None
            rest = payload[2:]
            if rest.startswith("/"):  # optional namespace prefix, e.g. "/ns,"
                comma = rest.find(",")
                if comma == -1:
                    return None
                rest = rest[comma + 1:]
            try:
                data = json.loads(rest)
            except (ValueError, TypeError):
                return None
            if not isinstance(data, list) or not data:
                return None
            event_name = data[0]
            event_payload = data[1] if len(data) > 1 else None
            return event_name, event_payload

        def _record(direction):
            def _handler(payload):
                parsed = _parse_socketio_event(payload)
                if parsed is None:
                    return
                event_name, event_payload = parsed
                record = dict(event_payload) if isinstance(event_payload, dict) else {"_value": event_payload}
                record["event"] = event_name
                record["_direction"] = direction
                frames.append(record)

            return _handler

        def _on_websocket(ws):
            ws.on("framesent", _record("sent"))
            ws.on("framereceived", _record("received"))

        self.page.on("websocket", _on_websocket)
        try:
            yield frames
        finally:
            self.page.remove_listener("websocket", _on_websocket)

    # ------------------------------------------------------------------
    # New-pipeline empty canvas / Test Pipeline gate (ELITEA-4714)
    # ------------------------------------------------------------------

    def read_test_button_tooltip(self, timeout: int = 5000) -> str:
        """Hover the Test Pipeline button and return the tooltip text ('' when none shows).

        The disabled state lives on the inner button and the tooltip on its wrapper, so the
        hover is forced. The pointer is parked away first so a previous tooltip is gone and the
        text read always belongs to THIS hover.
        """
        self.page.mouse.move(0, 0)
        expect(self.tooltip).to_have_count(0, timeout=timeout)
        self.test_pipeline_button.wait_for(state="visible", timeout=timeout)
        self.test_pipeline_button.hover(force=True)
        try:
            self.tooltip.first.wait_for(state="visible", timeout=timeout)
        except PlaywrightTimeoutError:
            return ""
        return (self.tooltip.first.inner_text() or "").strip()

    def _stable_handle_box(self, handle: Locator, timeout: int = 5000, max_reads: int = 20) -> dict:
        """Bounding box of ``handle`` once two consecutive reads (one animation frame apart) agree.

        A ReactFlow node re-lays-out after a save; a box read mid-layout is a wrong drag start.
        """
        prev = None
        for _ in range(max_reads):
            box = handle.bounding_box()
            if box is not None and box == prev:
                return box
            prev = box
            # Frame-boundary wait (not a sleep): lets pending layout/paint commit between reads.
            self.page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        raise RuntimeError(f"Handle box never stabilised within {max_reads} reads (last={prev})")

    def _drag_handle_once(self, handle: Locator, dx: int, dy: int, timeout: int) -> None:
        handle.wait_for(state="visible", timeout=timeout)
        # Hover FIRST: the handle moves/grows (12px resting -> 16px hovered) when the node is hovered, so the
        # box that matters is the hovered one. Read it once stable, then centre the pointer on it.
        handle.hover(timeout=timeout)
        box = self._stable_handle_box(handle, timeout)
        sx = box["x"] + box["width"] / 2
        sy = box["y"] + box["height"] / 2
        viewport = self.page.viewport_size or {"width": 1280, "height": 720}
        tx = min(sx + dx, viewport["width"] - 20)
        ty = min(sy + dy, viewport["height"] - 20)
        self.page.mouse.move(sx, sy)
        self.page.mouse.down()
        steps = 15
        for i in range(1, steps + 1):
            self.page.mouse.move(sx + (tx - sx) * i / steps, sy + (ty - sy) * i / steps)
        # A few extra moves at the release point so onConnectEnd sees a settled pointer.
        for _ in range(3):
            self.page.mouse.move(tx, ty)
        self.page.mouse.up()

    def drag_output_handle_to_empty_canvas(self, node_id: str, dx: int = 260, dy: int = 300, timeout: int = 10000):
        """Drag from a node's Output (+) handle and release on empty canvas; wait for the connection dropdown.

        Real mouse events (hover, down, stepped move, up) — the handle is 16x16 px. The start box is read
        only once stable; a missed drag (no dropdown within ~3s) is idempotent, so it is retried once.
        """
        handle = self.page.locator(self.NODE_OUTPUT_HANDLE.format(node_id))
        self._drag_handle_once(handle, dx, dy, timeout)
        try:
            self.connection_dropdown_menu.wait_for(state="visible", timeout=3000)
            return
        except PlaywrightTimeoutError:
            pass
        self._drag_handle_once(handle, dx, dy, timeout)
        self.connection_dropdown_menu.wait_for(state="visible", timeout=timeout)

    def node_type_menu_labels(self, timeout: int = 5000) -> list[str]:
        """Labels (first line of each item) of the OPEN node-type menu, in DOM order."""
        items = self.page.locator(self.ADD_NODE_MENU_ITEM_PREFIX)
        items.first.wait_for(state="visible", timeout=timeout)
        return [
            (self.ADD_NODE_MENU_ITEM_LABEL.within(items.nth(i)).text_content() or "").strip()
            for i in range(items.count())
        ]

    def node_type_menu_items(self) -> Locator:
        """Every item currently rendered in an open node-type menu (count 0 when closed)."""
        return self.page.locator(self.ADD_NODE_MENU_ITEM_PREFIX)

    def click_outside_menus(self, x: int = 60, y: int = 500) -> None:
        """Click on blank page area (outside any popup) to dismiss an open menu."""
        self.page.mouse.click(x, y)

    def node_entrypoint_badge(self, node_id: str) -> Locator:
        """The 'Entrypoint' badge inside one node card."""
        return self.page.locator(self.NODE_ENTRYPOINT_BADGE.format(node_id))

    def node_summary(self, node_id: str) -> Locator:
        """The summary block of one node card ('Not configured' while unconfigured)."""
        return self.page.locator(self.NODE_SUMMARY.format(node_id))

    def node_summary_primary(self, node_id: str) -> Locator:
        """Primary summary line of a configured node card (absent while unconfigured)."""
        return self.page.locator(self.NODE_SUMMARY_PRIMARY.format(node_id))

    def node_summary_secondary(self, node_id: str) -> Locator:
        """Secondary summary line of a configured node card."""
        return self.page.locator(self.NODE_SUMMARY_SECONDARY.format(node_id))

    # ------------------------------------------------------------------
    # View-only node cards + node config panel (ELITEA-4715)
    # ------------------------------------------------------------------

    def node_card(self, node_id: str) -> Locator:
        """The view-only card of one node (`pipeline-node-card-{id}`)."""
        return self.page.locator(self.NODE_CARD.format(node_id))

    def all_node_cards(self) -> Locator:
        """Every node card on the canvas (END is not one of them)."""
        return self.page.locator(self.NODE_CARD_ANY)

    def end_node(self) -> Locator:
        """The End terminal node."""
        return self.page.locator(self.END_NODE)

    def node_wrapper(self, node_id: str) -> Locator:
        """The ReactFlow wrapper of one node (`rf__node-{id}`)."""
        return self.page.locator(self.RF_NODE_TESTID.format(node_id))

    def node_editable_controls(self, node_id: str) -> Locator:
        """Editable controls (input/select/textarea/contenteditable) inside one node's wrapper."""
        return self.NODE_EDITABLE_CONTROL.within(self.node_wrapper(node_id))

    def node_card_name(self, node_id: str) -> Locator:
        """Name label inside one node card."""
        return self.page.locator(self.NODE_CARD_NAME.format(node_id))

    def node_card_type(self, node_id: str) -> Locator:
        """Type label inside one node card."""
        return self.page.locator(self.NODE_CARD_TYPE.format(node_id))

    def all_entrypoint_badges(self) -> Locator:
        """Every Entrypoint badge on the canvas (exactly one expected)."""
        return self.page.locator(self.NODE_ENTRYPOINT_BADGE_ANY)

    def node_panel(self) -> Locator:
        """The node configuration panel."""
        return self.page.locator(self.NODE_PANEL)

    def node_panel_basic_section(self) -> Locator:
        """The panel's Basic section."""
        return self.page.locator(self.NODE_PANEL_BASIC_SECTION)

    def node_panel_entrypoint_state(self) -> Locator:
        """The 'Entrypoint' state marker that replaces 'Make Entrypoint' in the panel footer."""
        return self.page.locator(self.NODE_PANEL_ENTRYPOINT_STATE)

    def node_panel_name_error(self) -> Locator:
        """'Name is required' helper text inside the panel."""
        return self.NODE_PANEL_NAME_ERROR.within(self.node_panel())

    def open_node_panel_by_card(self, node_id: str, timeout: int = 10000) -> None:
        """Click a node card and wait until the panel is bound to that node and its Basic section settled."""
        self.node_card(node_id).click(force=True, timeout=timeout)
        expect(self.node_panel_name_input).to_have_value(node_id, timeout=timeout)
        expect(self.node_panel_basic_section()).to_be_visible(timeout=timeout)
        # Basic section resolves toolkit/agent names asynchronously ("not found" placeholder first).
        expect(self.node_panel_basic_section()).not_to_contain_text("not found", timeout=timeout)

    def rename_node_in_panel(self, new_name: str, timeout: int = 10000) -> None:
        """Type a new Name in the panel and commit it with Enter (NodeNameField commits on blur/Enter)."""
        self.node_panel_name_input.fill(new_name, timeout=timeout)
        self.node_panel_name_input.press("Enter")

    def expect_edge_count(self, count: int, timeout: int = 10000) -> None:
        """Wait until the canvas shows exactly *count* edges (ReactFlow draws them after the save settles)."""
        expect(self.canvas_edges).to_have_count(count, timeout=timeout)

    # ------------------------------------------------------------------
    # Node-panel YAML tab (ELITEA-4716 / ELITEA-4717)
    # ------------------------------------------------------------------

    def node_panel_view_flow_button(self) -> Locator:
        """Flow tab of the node panel's Flow/YAML toggle."""
        return self.page.locator(self.NODE_PANEL_VIEW_FLOW)

    def node_panel_view_yaml_button(self) -> Locator:
        """YAML tab of the node panel's Flow/YAML toggle."""
        return self.page.locator(self.NODE_PANEL_VIEW_YAML)

    def node_yaml_content(self) -> Locator:
        """The node YAML CodeMirror content (``pipeline-node-panel-yaml-content``)."""
        return self.page.locator(self.NODE_PANEL_YAML_CONTENT)

    def node_yaml_error(self) -> Locator:
        """Inline error under the node YAML editor (absent when the YAML is valid)."""
        return self.page.locator(self.NODE_PANEL_YAML_ERROR)

    def node_yaml_leave_dialog(self) -> Locator:
        """'Invalid node YAML' leave-guard modal."""
        return self.page.locator(self.NODE_YAML_LEAVE_DIALOG)

    def node_yaml_leave_fix_button(self) -> Locator:
        """'Fix' button of the leave-guard modal."""
        return self.page.locator(self.NODE_YAML_LEAVE_FIX)

    def node_yaml_leave_discard_button(self) -> Locator:
        """'Discard YAML changes' button of the leave-guard modal."""
        return self.page.locator(self.NODE_YAML_LEAVE_DISCARD)

    def node_yaml_copy_button(self) -> Locator:
        """Copy icon of the node YAML editor."""
        return self.page.locator(self.NODE_PANEL_YAML_COPY)

    def node_yaml_search_panel(self) -> Locator:
        """CodeMirror search panel inside the node YAML editor."""
        return self.CM_SEARCH_PANEL.within(self.page.locator(self.NODE_PANEL_YAML))

    def node_yaml_search_matches(self) -> Locator:
        """CodeMirror search-match highlights inside the node YAML editor."""
        return self.CM_SEARCH_MATCH.within(self.page.locator(self.NODE_PANEL_YAML))

    def node_yaml_replace_button(self) -> Locator:
        """CodeMirror 'replace' button (visible once the search panel is open)."""
        return self.CM_REPLACE_BUTTON.within(self.page.locator(self.NODE_PANEL_YAML))

    def node_yaml_replace_all_button(self) -> Locator:
        """CodeMirror 'replace all' button (visible once the search panel is open)."""
        return self.CM_REPLACE_ALL_BUTTON.within(self.page.locator(self.NODE_PANEL_YAML))

    def open_node_yaml_tab(self, timeout: int = 10000) -> None:
        """Switch the open node panel to its YAML tab and wait for the editor."""
        self.node_panel_view_yaml_button().click(timeout=timeout)
        expect(self.node_yaml_content()).to_be_visible(timeout=timeout)

    def open_node_flow_tab(self, timeout: int = 10000) -> None:
        """Switch the open node panel to its Flow tab (the Name input returns)."""
        self.node_panel_view_flow_button().click(timeout=timeout)
        expect(self.node_panel_name_input).to_be_visible(timeout=timeout)

    def node_yaml_text(self) -> str:
        """Current node YAML, one ``.cm-line`` per line joined with newlines."""
        lines = self.NODE_YAML_LINE_ITEM.within(self.node_yaml_content())
        return "\n".join(lines.all_text_contents())

    def set_node_yaml_line(self, current_line_text: str, new_line_text: str, timeout: int = 10000) -> None:
        """Replace one node-YAML line (exact, indentation-preserving: ``Home`` skips leading blanks).

        *current_line_text* is matched as a unique substring of the line's text (strict-mode locator; the leading ``- `` of the
        first list item is part of the line text). Writes via ``insert_text`` (CodeMirror ignores fill()).
        """
        line = self.NODE_YAML_LINE.within(self.node_yaml_content(), current_line_text)
        line.click(timeout=timeout)
        self.page.keyboard.press("Home")
        self.page.keyboard.press("Shift+End")
        self._wait_for_yaml_line_selection_applied(line)
        self.page.keyboard.insert_text(new_line_text)

    def replace_node_yaml_text(self, new_text: str, timeout: int = 10000) -> None:
        """Select the whole node YAML and replace it with *new_text* (``insert_text``)."""
        self.node_yaml_content().click(timeout=timeout)
        self.page.keyboard.press("Control+a")
        self.page.keyboard.insert_text(new_text)

    # ------------------------------------------------------------------
    # TOOLS section is read-only; tools attach via node pickers (ELITEA-4718, EL-7159)
    # ------------------------------------------------------------------

    tools_section_empty = LocatorDescriptor(
        testid="pipeline-tools-section-empty",
        description="TOOLS section's 'Tools you select in nodes will appear here.' placeholder (no attachments)",
    )
    tool_card_version = LocatorDescriptor(
        testid="pipeline-tool-card-version",
        description="Version label on a TOOLS card of an attached agent/pipeline (e.g. 'base')",
    )
    toolkit_node_toolkit_select_clear = LocatorDescriptor(
        testid="pipeline-toolkit-node-toolkit-select-clear",
        description="Toolkit node panel's clear (X) button next to the Toolkit picker",
    )
    toolkit_node_picker_menu = LocatorDescriptor(
        testid="pipeline-toolkit-node-toolkit-select-menu",
        description="Toolkit node's project toolkit picker menu",
    )
    toolkit_node_picker_search = LocatorDescriptor(
        testid="pipeline-toolkit-node-toolkit-select-menu-search",
        description="Search field of the Toolkit node's picker menu",
    )
    toolkit_node_picker_create_new = LocatorDescriptor(
        testid="pipeline-toolkit-node-toolkit-select-create-new",
        description="'Create new' entry of the Toolkit node's picker menu",
    )
    agent_node_picker_menu = LocatorDescriptor(
        testid="pipeline-agent-node-agent-select-menu",
        description="Agent node's 'Agents & Pipelines' picker menu",
    )
    agent_node_picker_create_agent = LocatorDescriptor(
        testid="pipeline-agent-node-agent-select-create-agent",
        description="'Create agent' entry of the Agent node's picker menu",
    )
    agent_node_picker_create_pipeline = LocatorDescriptor(
        testid="pipeline-agent-node-agent-select-create-pipeline",
        description="'Create pipeline' entry of the Agent node's picker menu",
    )
    discard_confirm_button = LocatorDescriptor(
        testid="discard-confirm-button",
        description="'Discard' confirm button of the 'Are you sure you want to discard changes?' dialog",
    )
    TOOLKIT_NODE_PICKER_IN_USE = '[data-testid="pipeline-toolkit-node-toolkit-select-option-in-use"]'
    PICKER_GROUP_TITLE = ScopedLocator(
        xpath=".//span[normalize-space(text())='{}']",
        suggested_testid="pipeline-agent-node-agent-select-group-title-{}",
        description=(
            "rungs 1-4 failed: group titles 'Agents'/'Pipelines' are plain MUI typography spans without testid "
            "(PickerMenu.jsx); scoped under the picker menu testid, exact text"
        ),
    )

    def expand_tools_section(self, timeout: int = 10000) -> None:
        """Make the left TOOLS section visible (an open node panel collapses it) — closes the panel if needed."""
        self.ensure_toolkits_section_visible(timeout=timeout)

    def tool_card_named(self, name: str) -> Locator:
        """TOOLS cards whose text contains *name* (toolkit / agent / pipeline name)."""
        return self.toolkit_card.filter(has_text=name)

    def tool_card_used_by_chips(self, name: str) -> Locator:
        """The 'Used by' chips of the TOOLS card named *name*."""
        return self.tool_card_named(name).first.locator(self.TOOLKIT_CARD_USED_BY)

    def click_used_by_chip(self, name: str, node_name: str, timeout: int = 10000) -> None:
        """Click the 'Used by' chip *node_name* of the TOOLS card *name* (selects the node, opens its panel)."""
        self.tool_card_used_by_chips(name).filter(has_text=node_name).first.click(timeout=timeout)

    def toolkit_picker_option_named(self, name: str) -> Locator:
        """The Toolkit picker row whose text contains *name*."""
        return self.page.locator(self.TOOLKIT_NODE_PICKER_OPTION).filter(has_text=name)

    def toolkit_picker_in_use_marker(self, name: str) -> Locator:
        """The 'In use' marker inside the Toolkit picker row *name*."""
        return self.toolkit_picker_option_named(name).first.locator(self.TOOLKIT_NODE_PICKER_IN_USE)

    def get_toolkit_picker_row_texts(self) -> list[str]:
        """Texts of all currently rendered Toolkit picker rows."""
        rows = self.page.locator(self.TOOLKIT_NODE_PICKER_OPTION)
        return [(rows.nth(i).text_content() or "").strip() for i in range(rows.count())]

    # --- Credential indicators on a pipeline's TOOLS card (ELITEA-1182 adjust, EL-7159 read-only TOOLS) ---
    # LLM node "Toolkits" multi-select rows (ToolkitsSelect.jsx; row label = toolkit name).
    LLM_NODE_TOOLKITS_PICKER_OPTION = '[data-testid="pipeline-llm-node-toolkits-select-option"]'
    # "Open toolkit in new tab" action of a TOOLS card (PipelineToolCardActions.jsx), chained off the card.
    TOOLKIT_CARD_OPEN_BUTTON = '[data-testid="pipeline-tool-card-open"]'
    tool_card_reload_button = LocatorDescriptor(
        css="#RefreshButton",
        suggested_testid="pipeline-tool-card-reload-button",
        description=(
            "Reload icon of a TOOLS card. Present on the Agent tool card (ToolCard.jsx); NOT rendered by the "
            "pipeline PipelineToolCard on DEV — the locator exists so its absence/presence is observable"
        ),
    )
    version_warning_icon = LocatorDescriptor(
        label="Toolkit(s) configuration issue in",
        suggested_testid="pipeline-version-warning-icon",
        description=(
            "Attention icon left of the VERSION selector (VersionSelect.jsx); aria-label "
            "'Toolkit(s) configuration issue in <version>', shown when the version has toolkit errors"
        ),
    )

    def select_llm_node_toolkit(self, toolkit_name: str, timeout: int = 10000) -> None:
        """Add *toolkit_name* to the open LLM node's Toolkits multi-select (opens the node panel if needed)."""
        # The Toolkits select sits inside the LLM panel's collapsed "Advanced" accordion (idempotent expand).
        self.expand_node_panel_advanced_section(timeout=timeout, node_type="llm")
        self._wait_for_open_popovers_closed(timeout=timeout)
        self.llm_node_toolkits_select.click(timeout=timeout)
        option = self.page.locator(self.LLM_NODE_TOOLKITS_PICKER_OPTION).filter(has_text=toolkit_name).first
        option.wait_for(state="visible", timeout=timeout)
        option.click(timeout=timeout)
        self.page.keyboard.press("Escape")
        logger.info("Added toolkit '%s' to the LLM node", toolkit_name)

    def add_toolkit_node_with_tool(self, toolkit_name: str, tool_name: str, timeout: int = 15000) -> None:
        """"+ Node" -> Toolkit node on the Flow canvas, then pick *toolkit_name* and *tool_name* in its panel.

        Works on an empty pipeline (empty-state button) and on one that already has nodes.
        """
        if self.empty_state_add_node_button.is_visible():
            self.empty_state_add_node_button.click()
            self.select_add_node_menu_item("toolkit")
        else:
            self.add_node("Toolkit", timeout=timeout)
        self.open_toolkit_node_by_card("Toolkit 1", timeout=timeout)
        self.select_toolkit_node_toolkit(toolkit_name, timeout=timeout)
        self.select_toolkit_node_tool(tool_name, timeout=timeout)
        self.close_node_panel(timeout=timeout)

    def add_llm_node_with_toolkit(self, toolkit_name: str, timeout: int = 15000) -> None:
        """"+ Node" -> LLM node, then add *toolkit_name* to the node's Toolkits select."""
        self.add_node("LLM", timeout=timeout)
        self.open_toolkit_node_by_card("LLM 1", timeout=timeout)
        self.select_llm_node_toolkit(toolkit_name, timeout=timeout)
        self.close_node_panel(timeout=timeout)

    def save_and_reload(self, timeout: int = 30000) -> None:
        """Save the pipeline, then reload the page — the version validation (banner / header icon) runs on load."""
        self.save_button.evaluate("el => el.click()")
        expect(self.save_button).to_be_disabled(timeout=timeout)
        self.page.reload()
        self.wait_for_detail_page_load()
        self.ensure_toolkits_section_visible(timeout=timeout)

    def hover_tool_card(self, name: str) -> None:
        """Hover the TOOLS card named *name* (its action icons only render on hover)."""
        self.tool_card_named(name).first.hover()

    def tool_card_open_button(self, name: str) -> Locator:
        """The 'Open … in new tab' button of the TOOLS card named *name*."""
        return self.tool_card_named(name).first.locator(self.TOOLKIT_CARD_OPEN_BUTTON)

    def hover_and_read_tooltip(self, target: Locator, timeout: int = 5000, reset: bool = False) -> str:
        """Hover *target* and return the text of the MUI tooltip that appears."""
        if reset:
            # Park the pointer away first so a tooltip from a previous hover is dismissed
            # (not for hover-revealed targets: moving away would hide them).
            self.page.mouse.move(1, 1)
            expect(self.tooltip).to_have_count(0, timeout=timeout)
        target.hover(timeout=timeout)
        self.tooltip.first.wait_for(state="visible", timeout=timeout)
        return (self.tooltip.first.text_content() or "").strip()

    def click_tool_card_open_in_new_tab(self, name: str, timeout: int = 10000) -> Page:
        """Click the TOOLS card's open-in-new-tab action and return the new tab's page."""
        self.hover_tool_card(name)
        button = self.tool_card_open_button(name)
        with self.page.context.expect_page(timeout=timeout) as new_page_info:
            button.click(timeout=timeout)
        new_page = new_page_info.value
        new_page.wait_for_load_state("domcontentloaded")
        return new_page

    def clear_toolkit_node_toolkit(self, timeout: int = 10000) -> None:
        """Click the X next to the open Toolkit node panel's Toolkit field."""
        self.toolkit_node_toolkit_select_clear.click(timeout=timeout)
        expect(self.toolkit_node_toolkit_select_clear).to_have_count(0, timeout=timeout)

    def open_toolkit_node_by_card(self, node_id: str, timeout: int = 10000) -> None:
        """Open a Toolkit node's panel by clicking its canvas card (closes another open panel first)."""
        if self.node_panel_close_button.is_visible():
            self.node_panel_close_button.click(timeout=timeout)
            self.node_panel_close_button.wait_for(state="detached", timeout=timeout)
        self.node_card(node_id).click(force=True, timeout=timeout)
        expect(self.node_panel_name_input).to_have_value(node_id, timeout=timeout)

    def start_discard(self, timeout: int = 10000):
        """Click Discard (banner-safe) and return the confirmation dialog locator once visible."""
        self.dismiss_banner_if_present()
        self.discard_button.wait_for(state="visible", timeout=timeout)
        self.discard_button.evaluate("el => el.click()")
        return Dialog.wait_for(self.page, timeout=timeout)

    def confirm_discard(self, timeout: int = 10000) -> None:
        """Confirm the open discard dialog and wait for it to close."""
        self.discard_confirm_button.click(timeout=timeout)
        expect(self.discard_confirm_button).to_have_count(0, timeout=timeout)

    def wait_for_page_yaml_rendered(self, timeout: int = 15000) -> None:
        """Wait until the page-level YAML editor rendered the whole document, not just its first 4 lines."""
        self.yaml_editor.wait_for(state="visible", timeout=timeout)
        lines = self.yaml_editor.locator(self.YAML_LINE_SELECTOR)
        deadline = time.monotonic() + timeout / 1000
        while lines.count() <= 5:
            if time.monotonic() > deadline:
                raise AssertionError(f"YAML editor rendered only {lines.count()} lines")
            self.yaml_editor.wait_for(state="visible", timeout=500)

    def get_yaml_node_blocks(self) -> dict:
        """Parse the page YAML view into ``{node id: node dict}`` (call after ``wait_for_page_yaml_rendered``)."""
        import yaml

        doc = yaml.safe_load(self.get_yaml_content()) or {}
        return {n.get("id"): n for n in doc.get("nodes", [])}

    # ------------------------------------------------------------------
    # Duplicate node (ELITEA-4719)
    # ------------------------------------------------------------------

    node_panel_duplicate_button = LocatorDescriptor(
        testid="pipeline-node-panel-duplicate",
        description="Node side panel footer's 'Duplicate node' icon button (NodeConfigFooter.jsx)",
    )

    def select_node_by_js_click(self, node_id: str, timeout: int = 10000) -> None:
        """Select a node whose card is partly covered (a duplicate overlaps its original by +40,+40).

        A forced click at the card centre lands on the covering copy, so click the card element itself
        via JS and assert the panel bound to *node_id*.
        """
        self.node_card(node_id).evaluate("el => el.click()", timeout=timeout)
        expect(self.node_panel_name_input).to_have_value(node_id, timeout=timeout)

    def duplicate_selected_node(self, timeout: int = 10000) -> None:
        """Click 'Duplicate node' in the open panel's footer (banner-safe JS click)."""
        self.dismiss_banner_if_present()
        self.node_panel_duplicate_button.wait_for(state="visible", timeout=timeout)
        expect(self.node_panel_duplicate_button).to_be_enabled(timeout=timeout)
        self.node_panel_duplicate_button.evaluate("el => el.click()")

    def make_selected_node_entrypoint(self, timeout: int = 10000) -> None:
        """Click 'Make Entrypoint' in the open panel's footer (banner-safe JS click); the state marker replaces it."""
        self.dismiss_banner_if_present()
        self.node_panel_make_entrypoint_button.wait_for(state="visible", timeout=timeout)
        self.node_panel_make_entrypoint_button.evaluate("el => el.click()")
        expect(self.node_panel_entrypoint_state()).to_be_visible(timeout=timeout)

    def node_card_ids(self) -> list[str]:
        """Names of every node card on the canvas, sorted (END is not a card)."""
        cards = self.all_node_cards()
        prefix = "pipeline-node-card-"
        ids = [(cards.nth(i).get_attribute("data-testid") or "")[len(prefix):] for i in range(cards.count())]
        return sorted(ids)

    def canvas_edge_testids(self) -> list[str]:
        """``data-testid`` of every edge currently drawn on the canvas."""
        edges = self.canvas_edges
        return [edges.nth(i).get_attribute("data-testid") or "" for i in range(edges.count())]

    def start_running_node_recorder(self) -> None:
        """Record, in the page, every node card that ever carries ``data-status="running"`` (set by NodeCard.jsx).

        Installs a MutationObserver (plus an initial scan) so a short-lived highlight cannot be missed between
        two polls. Read the result with :meth:`recorded_running_nodes`.
        """
        self.page.evaluate(
            """(sel) => {
                const seen = new Set();
                const scan = (el) => {
                    if (el.getAttribute('data-status') === 'running') {
                        seen.add((el.getAttribute('data-testid') || '').replace('pipeline-node-card-', ''));
                    }
                };
                const all = () => document.querySelectorAll(sel).forEach(scan);
                new MutationObserver((muts) => {
                    muts.forEach((m) => m.target.nodeType === 1 && m.target.matches(sel) && scan(m.target));
                    all();
                }).observe(document.body, {subtree: true, attributes: true, childList: true,
                                           attributeFilter: ['data-status']});
                all();
                window.__runningNodes = seen;
            }""",
            self.NODE_CARD_ANY,
        )

    def recorded_running_nodes(self) -> list[str]:
        """Sorted node names recorded by :meth:`start_running_node_recorder`."""
        return sorted(self.page.evaluate("() => Array.from(window.__runningNodes || [])"))

    # ------------------------------------------------------------------
    # Test panel controls and session behaviour (ELITEA-4720)
    # ------------------------------------------------------------------

    def node_card_running(self, node_id: str) -> Locator:
        """The card of *node_id* only while it carries ``data-status="running"`` (transient)."""
        return self.page.locator(self.NODE_CARD_RUNNING.format(node_id))

    def hover_history_tab_tooltip(self, timeout: int = 5000) -> str:
        """Hover the Run History icon and return the tooltip text of THIS hover."""
        self.page.mouse.move(0, 0)
        expect(self.tooltip).to_have_count(0, timeout=timeout)
        self.history_tab.hover()
        self.tooltip.first.wait_for(state="visible", timeout=timeout)
        return (self.tooltip.first.inner_text() or "").strip()

    def _last_response_copy_icon(self, kind: str) -> Locator:
        if kind == "markdown":
            return self.chat_copy_markdown_button.last
        if kind == "text":
            return self.chat_copy_text_button.last
        raise ValueError(f"kind must be 'markdown' or 'text', got {kind!r}")

    def is_last_response_copy_icon_visible(self, kind: str) -> bool:
        """True when the last AI response's copy icon (markdown/text) is visible."""
        return self._last_response_copy_icon(kind).is_visible()

    def hover_last_response_copy_icon(self, kind: str, timeout: int = 10000) -> str:
        """Hover the last AI response's copy icon and return the tooltip text of THIS hover."""
        icon = self._last_response_copy_icon(kind)
        icon.wait_for(state="visible", timeout=timeout)
        self.page.mouse.move(0, 0)
        expect(self.tooltip).to_have_count(0, timeout=timeout)
        icon.hover()
        self.tooltip.first.wait_for(state="visible", timeout=timeout)
        return (self.tooltip.first.inner_text() or "").strip()

    def click_last_response_copy_icon(self, kind: str, timeout: int = 10000) -> str:
        """Click the last AI response's copy icon; return the toast message text."""
        icon = self._last_response_copy_icon(kind)
        icon.wait_for(state="visible", timeout=timeout)
        expect(icon).to_be_enabled(timeout=timeout)
        icon.click()
        self.toast_message.last.wait_for(state="visible", timeout=timeout)
        return (self.toast_message.last.text_content() or "").strip()

    def hover_send_button_hint(self, timeout: int = 5000) -> str:
        """Hover the (disabled) send button and return the hint tooltip text; hover is forced (native disabled)."""
        self.page.mouse.move(0, 0)
        expect(self.tooltip).to_have_count(0, timeout=timeout)
        self.chat_send_button.hover(force=True)
        self.tooltip.first.wait_for(state="visible", timeout=timeout)
        return (self.tooltip.first.inner_text() or "").strip()

    def test_panel_width(self) -> float:
        """Rendered width (px) of the Test panel (geometry read, not a locator)."""
        box = self.test_pipeline_panel.bounding_box()
        assert box is not None, "Test panel has no bounding box (not visible)"
        return box["width"]

    def drag_test_panel_handle_left(self, dx: int = 150, timeout: int = 10000) -> None:
        """Drag the resize handle ``dx`` px to the left with a real mouse to widen the panel."""
        self.test_panel_resize_handle.wait_for(state="visible", timeout=timeout)
        box = self.test_panel_resize_handle.bounding_box()
        assert box is not None, "Resize handle has no bounding box"
        sx = box["x"] + box["width"] / 2
        sy = box["y"] + box["height"] / 2
        self.page.mouse.move(sx, sy)
        self.page.mouse.down()
        self.page.mouse.move(sx - dx, sy, steps=10)
        self.page.mouse.up()

    def close_test_panel(self, timeout: int = 10000) -> None:
        """Click the panel's close (X) and wait for it to hide and the toolbar button to return."""
        self.test_panel_close_button.click(timeout=timeout)
        expect(self.test_pipeline_panel).to_be_hidden(timeout=timeout)
        expect(self.test_pipeline_button).to_be_visible(timeout=timeout)

    def embedded_chat_items(self) -> Locator:
        """All ``chat-message-item`` rows of the embedded chat (for count assertions)."""
        return self._embedded_chat_message_items_by_testid()

    def wait_for_run_history_rows(self, timeout: int = 10000) -> None:
        """Wait until the Run History route has rendered at least one run row."""
        self.page.locator(self.RUN_HISTORY_LIST_ITEM_SELECTOR).first.wait_for(state="visible", timeout=timeout)
