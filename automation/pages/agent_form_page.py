"""Agent Form Page - Create and edit agent forms.

Handles: /agents/create and /agents/all/{id} (edit mode)
- Fill in agent details (name, description, instructions)
- Save/cancel operations
- Form validation
"""

import logging
import re

from config import settings
from playwright.sync_api import Locator, Page, expect
from utils.actions import action

from .base_page import BasePage
from .locator_descriptor import LocatorDescriptor, ScopedLocator

logger = logging.getLogger("elitea.pages.agent_form")


class AgentFormPage(BasePage):
    """Page object for agent create/edit form."""

    # Form field locators
    name_input = LocatorDescriptor(
        testid="agent-name-input",
        fallback=lambda page: page.get_by_role("textbox", name="Name"),
        description="Agent name input field"
    )

    description_input = LocatorDescriptor(
        testid="agent-description-input",
        fallback=lambda page: page.get_by_role("textbox", name="Description"),
        description="Agent description input field"
    )

    # Instructions accordion has an Edit/Preview toggle (#2896). Existing agents open in
    # Preview; the editor (``instructions_input``) exists ONLY in Edit mode and is a
    # contenteditable div (CodeMirror), not a textarea: no input_value()/clear()/fill().
    instructions_input = LocatorDescriptor(
        testid="agent-instructions-input",
        description="Agent instructions editor (contenteditable, Edit mode only)"
    )

    instructions_preview = LocatorDescriptor(
        testid="agent-instructions-preview",
        description="Agent instructions rendered Markdown (Preview mode only)"
    )

    instructions_edit_mode_button = LocatorDescriptor(
        testid="markdown-edit-mode-toggle",
        description="Instructions Edit/Preview toggle — Edit mode button"
    )

    instructions_preview_mode_button = LocatorDescriptor(
        testid="markdown-preview-mode-toggle",
        description="Instructions Edit/Preview toggle — Preview mode button"
    )

    # Rendered-Markdown output inside the Instructions preview (ELITEA-4741). Third-party
    # react-markdown output can never carry a testid: permanent css rung scoped under the
    # testid-bearing preview container (resolve with ``.within(self.instructions_preview)``).
    instructions_preview_link = ScopedLocator(
        css="a[href]",
        suggested_testid="agent-instructions-preview-link",
        description="Link in the rendered Instructions Markdown (react-markdown output)",
    )
    instructions_preview_h1 = ScopedLocator(
        css="h1", suggested_testid="agent-instructions-preview-h1",
        description="Rendered h1 (react-markdown output under the preview testid)",
    )
    instructions_preview_h2 = ScopedLocator(
        css="h2", suggested_testid="agent-instructions-preview-h2",
        description="Rendered h2 (react-markdown output under the preview testid)",
    )
    instructions_preview_ordered_item = ScopedLocator(
        css="ol > li", suggested_testid="agent-instructions-preview-ordered-item",
        description="Rendered numbered list item (react-markdown output)",
    )
    instructions_preview_bullet_item = ScopedLocator(
        css="ul > li", suggested_testid="agent-instructions-preview-bullet-item",
        description="Rendered bullet list item (react-markdown output)",
    )
    instructions_preview_bold = ScopedLocator(
        css="strong", suggested_testid="agent-instructions-preview-bold",
        description="Rendered bold text (react-markdown output)",
    )
    instructions_preview_inline_code = ScopedLocator(
        css="p code, li code", suggested_testid="agent-instructions-preview-inline-code",
        description="Rendered inline code span, not inside a fenced block (react-markdown output)",
    )
    instructions_preview_code_block = ScopedLocator(
        css="pre", suggested_testid="agent-instructions-preview-code-block",
        description="Rendered fenced code block (react-markdown output)",
    )
    instructions_preview_table_header = ScopedLocator(
        css="table th", suggested_testid="agent-instructions-preview-table-header",
        description="Rendered table header cell (react-markdown output)",
    )
    instructions_preview_table_cell = ScopedLocator(
        css="table td", suggested_testid="agent-instructions-preview-table-cell",
        description="Rendered table body cell (react-markdown output)",
    )

    welcome_message_input = LocatorDescriptor(
        testid="agent-welcome-message-input",
        fallback=lambda page: page.get_by_role("textbox", name="Input your welcome message"),
        description="Welcome message field"
    )

    welcome_message_expand_button = LocatorDescriptor(
        testid="agent-welcome-message-expand",
        fallback=lambda page: page.locator('button[aria-label="Full screen view"]'),
        description="Welcome message expand/fullscreen button"
    )

    welcome_message_counter = LocatorDescriptor(
        testid="agent-welcome-message-counter",
        fallback=lambda page: page.get_by_text(re.compile(r'\d+\s*characters?\s*left', re.IGNORECASE)),
        description="Welcome message character counter in collapsed mode"
    )

    welcome_message_fullscreen = LocatorDescriptor(
        testid="agent-welcome-message-dialog",
        fallback=lambda page: page.locator('[role="dialog"]:has-text("Welcome message")'),
        description="Welcome message fullscreen dialog"
    )

    welcome_message_fullscreen_textarea = LocatorDescriptor(
        testid="agent-welcome-message-dialog-textarea",
        fallback=lambda page: page.locator('[role="dialog"]:has-text("Welcome message") textarea, '
                                           '[role="dialog"]:has-text("Welcome message") [contenteditable="true"]'),
        description="Welcome message textarea in fullscreen dialog"
    )

    welcome_message_fullscreen_counter = LocatorDescriptor(
        testid="agent-welcome-message-dialog-counter",
        fallback=lambda page: page.locator('[role="dialog"]').get_by_text(
            re.compile(r'\d+\s*characters?\s*left', re.IGNORECASE)
        ),
        description="Character counter in welcome message fullscreen dialog"
    )

    welcome_message_fullscreen_close = LocatorDescriptor(
        testid="agent-welcome-message-dialog-close",
        fallback=lambda page: page.locator('#variables-dialog-title button[aria-label="Close"]'),
        description="Close button for welcome message fullscreen dialog"
    )

    conversation_starters_section = LocatorDescriptor(
        testid="agent-conversation-starters-section",
        fallback=lambda page: page.get_by_text("Conversation starters"),
        description="Conversation Starters accordion section header"
    )

    conversation_starter_add_button = LocatorDescriptor(
        testid="agent-conversation-starter-add",
        fallback=lambda page: page.locator('div[data-tour="agent-conversation-starters"] button.MuiButton-iconLabel'),
        description="Add conversation starter button"
    )

    conversation_starters_limit_counter = LocatorDescriptor(
        testid="agent-conversation-starters-limit-counter",
        description="Section counter 'n/M starters added.' (ELITEA-4863)",
    )

    conversation_starter_add_tooltip_wrapper = LocatorDescriptor(
        css='[aria-label="You have reached the limit of chat starters"]',
        suggested_testid="agent-conversation-starter-add-tooltip-wrapper",
        description="Wrapper div of the disabled add button carrying the at-limit tooltip; no testid on DEV",
    )

    at_limit_tooltip = LocatorDescriptor(
        role="tooltip",
        name="You have reached the limit of chat starters",
        suggested_testid="agent-conversation-starter-limit-tooltip",
        description="MUI tooltip shown on hovering the disabled add button",
    )

    create_cancel_button = LocatorDescriptor(
        role="button",
        name="Cancel",
        exact=True,
        suggested_testid="agent-create-cancel-button",
        description="Cancel button on the create form (the tab-bar discard-button is absent on create)",
    )

    create_discard_dialog_confirm = LocatorDescriptor(
        role="button",
        name="Discard",
        exact=True,
        suggested_testid="agent-create-discard-confirm-button",
        description="Discard button of the create-form confirmation dialog; no testid on DEV",
    )

    conversation_starter_inputs = LocatorDescriptor(
        testid="agent-conversation-starter-input",
        fallback=lambda page: page.locator('textarea[placeholder="Conversation message"]'),
        description="Conversation starter textarea field(s)"
    )

    conversation_starter_counter = LocatorDescriptor(
        testid="agent-conversation-starter-counter",
        fallback=lambda page: page.locator('text=/\\d+\\s*characters?\\s*left/i'),
        description="Conversation starter character counter"
    )

    conversation_starter_expand_button = LocatorDescriptor(
        testid="agent-conversation-starter-expand",
        fallback=lambda page: page.locator('button[aria-label="Full screen view"]'),
        description="Conversation starter expand/fullscreen button"
    )

    conversation_starter_fullscreen = LocatorDescriptor(
        testid="agent-conversation-starter-dialog",
        fallback=lambda page: page.locator('[role="dialog"]:has-text("Conversation starter")'),
        description="Conversation starter fullscreen dialog"
    )

    conversation_starter_fullscreen_textarea = LocatorDescriptor(
        testid="agent-conversation-starter-dialog-textarea",
        fallback=lambda page: page.locator('[role="dialog"] [contenteditable="true"], [role="dialog"] textarea'),
        description="Conversation starter textarea in fullscreen dialog"
    )

    conversation_starter_fullscreen_counter = LocatorDescriptor(
        testid="agent-conversation-starter-dialog-counter",
        fallback=lambda page: page.locator('[role="dialog"]').get_by_text(
            re.compile(r'\d+\s*characters?\s*left', re.IGNORECASE)
        ),
        description="Character counter in conversation starter fullscreen dialog"
    )

    conversation_starter_fullscreen_close = LocatorDescriptor(
        testid="agent-conversation-starter-dialog-close",
        fallback=lambda page: page.locator('#variables-dialog-title button[aria-label="Close"]'),
        description="Close button for conversation starter fullscreen dialog"
    )

    # Button locators
    save_button = LocatorDescriptor(
        testid="agent-save-button",
        fallback=lambda page: page.get_by_role("button", name="Save", exact=True),
        description="Save button — data-testid added to SaveApplicationButton.jsx"
    )

    cancel_button = LocatorDescriptor(
        testid="agent-cancel-button",
        fallback=lambda page: page.get_by_role("button", name="Cancel"),
        description="Cancel button"
    )

    discard_button = LocatorDescriptor(
        testid="discard-button",
        description="Discard changes button (tab-bar) — ApplicationTabBar.jsx, "
        "shared between the Agent and Pipeline detail pages. Rendered "
        "unconditionally; only `disabled` toggles with form dirtiness. "
        "Confirmed live on the Agent detail page (ELITEA-1873) — the "
        "`fallback=` that used to sit here was dead code (LocatorDescriptor "
        "never invokes it when a testid is set), same pattern already fixed "
        "on `PipelineFormPage.discard_button`.",
    )

    # ------------------------------------------------------------------
    # Discard confirmation modal (ApplicationTabBar.jsx's `Button.DiscardButton`
    # → `Modal.BaseModal`). Testids added via `add-data-testid` for ELITEA-1873
    # — the modal and its confirm button previously carried NO testid (the
    # call site didn't thread `DiscardButton`'s `modalDataTestId`/
    # `confirmButtonDataTestId` props, even though `BaseModal` already
    # supports them — same threading-gap shape as the credential flow's
    # `CredentialsTabBar.jsx` fix, ELITEA-1971). Shared component → generic
    # names, matching the pre-existing generic `discard-button`.
    # ------------------------------------------------------------------
    discard_confirm_modal = LocatorDescriptor(
        testid="discard-confirm-modal",
        description="Discard confirmation modal (BaseModal) — shared Agent/Pipeline tab bar",
    )
    discard_confirm_button = LocatorDescriptor(
        testid="discard-confirm-button",
        description="Discard button inside the confirmation modal",
    )

    discard_confirm_cancel_button = ScopedLocator(
        role="button",
        name="Cancel",
        suggested_testid="discard-confirm-cancel-button",
        description="Cancel button inside the discard confirmation modal (resolve .within(discard_confirm_modal))",
    )

    save_as_version_button = LocatorDescriptor(
        testid="agent-save-as-version-button",
        description="Save as new version button"
    )

    # ------------------------------------------------------------------
    # Tags (ELITEA-1878, ELITEA-1879). Testid-only, threaded via
    # ApplicationEditForm.jsx's TagEditor call site (Agent branch,
    # `isFromPipeline` ternary) onto the shared TagEditor/AutoCompleteDropDown
    # component's `inputTestId`/`chipTestId`/`chipDeleteTestId` props — same
    # mechanism as PipelineFormPage.tags_input/tags_chip, but the Agent
    # branch's chip testids are dynamic (parameterized by tag name) rather
    # than static, so each committed chip stays independently addressable.
    # See `.agents/testing.md`'s dynamic-testid class-constant pattern.
    # ------------------------------------------------------------------
    tags_input = LocatorDescriptor(
        testid="agent-tags-input",
        description="Tags Autocomplete input field (real <input>, MUI TextField)",
    )

    # Dynamic (runtime-parameterized) testid templates.
    AGENT_TAGS_CHIP = '[data-testid="agent-tags-chip-{}"]'
    AGENT_TAGS_CHIP_DELETE = '[data-testid="agent-tags-chip-delete-{}"]'

    def __init__(self, page: Page):
        super().__init__(page)

    # ------------------------------------------------------------------
    # Helper methods
    # ------------------------------------------------------------------

    def _is_element_red(self, locator) -> bool:
        """Check if element has red/error color styling.

        Detects warning state by checking computed CSS color for red-ish values.

        Args:
            locator: Playwright locator for the element to check.

        Returns:
            True if element has red color (r > 150, r > g*1.5, r > b*1.5).
        """
        try:
            color = locator.evaluate("el => window.getComputedStyle(el).color")
            if color:
                match = re.search(r'rgb\((\d+),\s*(\d+),\s*(\d+)\)', color)
                if match:
                    r, g, b = int(match.group(1)), int(match.group(2)), int(match.group(3))
                    return r > 150 and r > g * 1.5 and r > b * 1.5
        except Exception:
            pass
        return False

    def _is_counter_warning(self, locator) -> bool:
        """Check if a character counter shows warning state.

        Checks for:
        - CSS classes containing 'error' or 'warning'
        - Red color in computed style
        - Text content containing 'MAXIMUM' and 'limit'

        Args:
            locator: Playwright locator for the counter element.

        Returns:
            True if counter has error/warning styling.
        """
        try:
            if not locator.is_visible(timeout=2000):
                return False

            # Check CSS classes
            classes = locator.get_attribute("class") or ""
            if any(c in classes.lower() for c in ["error", "muiformhelpertext-error", "warning", "Mui-error"]):
                return True

            # Check computed color style (red color detection)
            if self._is_element_red(locator):
                return True

            # Check text content for warning keywords
            text = locator.text_content() or ""
            if "maximum" in text.lower() and "limit" in text.lower():
                return True

            return False
        except Exception:
            return False

    # ------------------------------------------------------------------
    # Wait helpers
    # ------------------------------------------------------------------

    def wait_for_form_load(self, timeout: int = 15000):
        """Wait for the agent create/edit form to load.

        Waits for the Name field to be visible and for network to settle,
        then adds a brief delay for React to finish rendering.
        """
        self.name_input.wait_for(state="visible", timeout=timeout)
        self.wait_for_network(timeout=10000)
        self.page.wait_for_timeout(1000)
        logger.info("Agent form loaded")

    def wait_for_form_validation(self, timeout: int = 1000):
        """Wait for MUI form validation to complete.

        Handles MUI debounce timing (typically 300-500ms) to ensure
        form validation state is updated before checking Save button.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        self.wait_for_network(timeout=1000)
        self.page.wait_for_timeout(500)  # MUI debounce
        logger.debug("Form validation wait completed")

    # ------------------------------------------------------------------
    # Form filling
    # ------------------------------------------------------------------

    @action("Fill agent form")
    def fill_form(
        self,
        name: str,
        description: str,
        instructions: str = "",
        welcome_message: str = "",
    ):
        """Fill in the agent create/edit form.

        Uses click() + clear() + press_sequentially() to properly trigger
        React's onChange handlers. The press_sequentially() method types one
        character at a time with delays, ensuring React state updates correctly.

        Args:
            name: Agent name (required).
            description: Agent description (required).
            instructions: System prompt / guidelines.
            welcome_message: Welcome message shown to users.
        """
        logger.info("Filling agent form: name=%s", name)

        # Fill name - use slower delay to ensure all characters are captured
        self.name_input.click()
        self.page.wait_for_timeout(100)  # Wait for focus
        self.name_input.clear()
        self.page.wait_for_timeout(100)  # Wait for clear to complete
        self.name_input.press_sequentially(name, delay=20)
        self.page.wait_for_timeout(300)

        # Fill description
        self.description_input.click()
        self.page.wait_for_timeout(100)
        self.description_input.clear()
        self.page.wait_for_timeout(100)
        self.description_input.press_sequentially(description, delay=20)
        self.page.wait_for_timeout(300)

        # Fill instructions if provided
        if instructions:
            self.clear_instructions()
            self.instructions_input.press_sequentially(instructions, delay=20)
            self.page.wait_for_timeout(300)

        # Fill welcome message if provided
        if welcome_message:
            self.welcome_message_input.click()
            self.page.wait_for_timeout(100)
            self.welcome_message_input.clear()
            self.page.wait_for_timeout(100)
            self.welcome_message_input.press_sequentially(welcome_message, delay=20)
            self.page.wait_for_timeout(300)

        logger.info("Agent form filled successfully")

    # ------------------------------------------------------------------
    # Form field getters
    # ------------------------------------------------------------------

    def get_name(self) -> str:
        """Read the current value of the Name field."""
        return self.name_input.input_value()

    def expect_name(
        self, expected: str, timeout: int = 10000, message: str | None = None
    ) -> None:
        """Assert the Name field carries ``expected``, retrying until ``timeout``.

        The auto-retrying, testid-anchored replacement for the one-shot
        ``assert page.get_name() == expected`` shape (#2261 / ELITEA-1902).
        After a detail-page navigation the MUI form shell renders BEFORE the
        agent GET returns, so a single ``input_value()`` read can land on the
        still-empty input -- on DEV that produced ``assert '' == 'el-1902-…'``
        3/3 in nightly runs #126/#127 while the screenshot showed the name
        populated. ``expect(...).to_have_value`` polls the SAME system-produced
        value until it matches or ``timeout`` elapses; on failure it names the
        expected and the actual value. Nothing is weakened: an equality that
        never becomes true still fails, just with a bounded wait instead of a
        racing read.

        Additive: :meth:`get_name` is untouched (callers that legitimately
        read an empty create-form keep their one-shot semantics).

        Args:
            expected: The exact Name value the field must settle on.
            timeout: Maximum wait in milliseconds for the value to appear.
            message: Optional custom assertion message (prefixed to Playwright's
                own expected/actual detail on failure).
        """
        expect(self.name_input, message=message).to_have_value(
            expected, timeout=timeout
        )

    def is_name_invalid(self, timeout: int = 5000) -> bool:
        """Return whether the Name field is currently flagged invalid (ELITEA-1900).

        Reads the ``aria-invalid`` attribute of the already testid-anchored
        :attr:`name_input` — same "read an attribute of an existing
        testid-anchored locator" shape as
        :meth:`ArtifactsPage.is_bucket_name_invalid`. No new testid needed.

        Args:
            timeout: Maximum wait time in milliseconds for the field itself
                to be visible before reading its attribute.

        Returns:
            True if ``aria-invalid="true"``, False otherwise (including
            ``"false"`` or the attribute being absent).
        """
        self.name_input.wait_for(state="visible", timeout=timeout)
        return self.name_input.get_attribute("aria-invalid") == "true"

    def get_description(self) -> str:
        """Read the current value of the Description field."""
        return self.description_input.input_value()

    @action("Switch Instructions to Edit mode")
    def click_edit_mode(self, timeout: int = 10000):
        """Ensure the Instructions accordion is in Edit mode (idempotent).

        Existing agents open in Preview; the Create flow opens already in Edit
        mode (no click). Client-side toggle: waits only on the editor appearing.
        """
        self.instructions_input.or_(self.instructions_edit_mode_button).first.wait_for(
            state="visible", timeout=timeout
        )
        if not self.instructions_input.is_visible():
            self.instructions_edit_mode_button.click()
        self.instructions_input.wait_for(state="visible", timeout=timeout)
        logger.info("Instructions in Edit mode")

    @action("Switch Instructions to Preview mode")
    def click_preview_mode(self, timeout: int = 10000):
        """Switch the Instructions accordion to Preview mode (idempotent)."""
        if not self.instructions_preview.is_visible():
            self.instructions_preview_mode_button.click()
        self.instructions_preview.wait_for(state="visible", timeout=timeout)

    def clear_instructions(self):
        """Enter Edit mode and empty the editor (select-all + Delete on the
        contenteditable; ``clear()`` is not available on a div)."""
        self.click_edit_mode()
        self.instructions_input.click()
        self.instructions_input.press("ControlOrMeta+a")
        self.instructions_input.press("Delete")

    @action("Fill instructions editor with Markdown source (list-safe)")
    def fill_instructions_markdown(self, text: str):
        """Replace the Instructions editor content with raw multi-line Markdown.

        Uses ``keyboard.insert_text`` (one atomic insert) because ``press_sequentially``
        fires Enter keydowns that trigger CodeMirror list auto-continuation and corrupt
        lists (same mechanism as ``SkillFormPage.fill_instructions_markdown``). Does not
        switch modes: the editor must already be open (ELITEA-4741 asserts that default).
        """
        self.instructions_input.click()
        self.instructions_input.press("ControlOrMeta+a")
        self.instructions_input.press("Delete")
        self.page.keyboard.insert_text(text)

    @action("Append text at the end of the Instructions editor (list-safe)")
    def append_instructions(self, text: str):
        """Append raw text after the existing Instructions without replacing them.

        Click the (open) editor, jump to the end, then one atomic ``insert_text`` so
        CodeMirror list auto-continuation does not rewrite the appended lines.
        """
        self.instructions_input.click()
        self.instructions_input.press("ControlOrMeta+End")
        self.page.keyboard.insert_text(text)

    def read_instructions_editor_text(self) -> str:
        """Raw editor text WITHOUT switching modes (editor must be open).

        CodeMirror renders each empty line as an extra line break in ``inner_text()``
        (``a\\n\\nb`` reads back as ``a\\n\\n\\nb``), so every run of line breaks is
        reduced by one to recover the source (sources with 3+ consecutive newlines are unsupported).
        """
        return re.sub(r"\n(\n+)", r"\1", self.instructions_input.inner_text())

    def get_instructions(self) -> str:
        """Read the raw text of the Instructions field.

        Enters Edit mode (idempotent) and reads the contenteditable's text,
        which is the raw Markdown source (Preview renders it). Side effect:
        leaves the page in Edit mode.
        """
        self.click_edit_mode()
        text = self.instructions_input.inner_text()
        # An empty CodeMirror line renders as a lone "\n" in inner_text().
        return "" if text == "\n" else text

    def get_welcome_message(self) -> str:
        """Read the current value of the Welcome Message field."""
        return self.welcome_message_input.input_value()

    def get_tag_chip(self, tag_name: str) -> Locator:
        """Return the locator for a single committed tag chip by tag name.

        Args:
            tag_name: The tag's text (used to build the dynamic testid).
        """
        return self.page.locator(self.AGENT_TAGS_CHIP.format(tag_name))

    def get_tag_chip_delete_icon(self, tag_name: str) -> Locator:
        """Return the locator for a tag chip's delete icon by tag name.

        Args:
            tag_name: The tag's text (used to build the dynamic testid).
        """
        return self.page.locator(self.AGENT_TAGS_CHIP_DELETE.format(tag_name))

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------

    @action("Click save")
    def click_save(self, timeout: int = 10000):
        """Click the Save button and wait for network.

        Uses JavaScript click to bypass MUI overlay interception.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Clicking Save")
        self.save_button.evaluate("el => el.click()")
        self.wait_for_network(timeout=timeout)

    @action("Add tag")
    def add_tag(self, tag_name: str, timeout: int = 5000):
        """Type a tag into the Tags combobox and commit it with Enter.

        Pure client-side Formik state before Save — confirmed live (AFS
        ELITEA-1878): no debounce/delay needed, the chip renders immediately
        after Enter.

        Args:
            tag_name: Tag text to type and commit.
            timeout: Maximum wait time for the input to be visible.
        """
        logger.info("Adding tag '%s'", tag_name)
        self.tags_input.wait_for(state="visible", timeout=timeout)
        self.tags_input.click()
        self.tags_input.press_sequentially(tag_name, delay=20)
        self.tags_input.press("Enter")

    @action("Remove tag")
    def remove_tag(self, tag_name: str, timeout: int = 5000):
        """Click a tag chip's delete icon, removing it from the field.

        Pure client-side Formik state — confirmed live (AFS ELITEA-1879): no
        network request fires from this click alone, only on the subsequent
        Save.

        Args:
            tag_name: The tag's text (used to build the dynamic testid).
            timeout: Maximum wait time for the chip's delete icon to be visible.
        """
        logger.info("Removing tag '%s'", tag_name)
        delete_icon = self.get_tag_chip_delete_icon(tag_name)
        delete_icon.wait_for(state="visible", timeout=timeout)
        delete_icon.click()

    def is_save_enabled(self) -> bool:
        """Check if the Save button is enabled.

        Returns:
            True if Save button is enabled, False otherwise.
        """
        return self.save_button.is_enabled()

    def is_discard_enabled(self) -> bool:
        """Check if the Discard button is enabled (form is dirty).

        Returns:
            True if Discard button is enabled, False otherwise.
        """
        return self.discard_button.is_enabled()

    @action("Click discard")
    def click_discard(self, timeout: int = 5000) -> None:
        """Click the tab-bar Discard button, opening the confirmation modal.

        Args:
            timeout: Maximum wait time for the modal to become visible.
        """
        logger.info("Clicking Discard")
        self.discard_button.click()
        self.discard_confirm_modal.wait_for(state="visible", timeout=timeout)

    @action("Cancel discard")
    def cancel_discard(self, timeout: int = 5000) -> None:
        """Click Cancel inside the discard confirmation modal and wait for it to close."""
        self.discard_confirm_cancel_button.within(self.discard_confirm_modal).click()
        self.discard_confirm_modal.wait_for(state="detached", timeout=timeout)

    @action("Confirm discard")
    def confirm_discard(self, timeout: int = 5000) -> None:
        """Click Discard inside the confirmation modal and wait for it to close.

        Args:
            timeout: Maximum wait time for the modal to close.
        """
        self.discard_confirm_button.click()
        self.discard_confirm_modal.wait_for(state="detached", timeout=timeout)
        logger.info("Discard confirmed")

    @action("Click cancel")
    def click_cancel(self, timeout: int = 5000):
        """Click the Cancel button.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Clicking Cancel")
        self.cancel_button.click()
        self.wait_for_network(timeout=timeout)

    @action("Save agent")
    def save_and_wait(self, timeout: int = 15000):
        """Click Save and wait for the save to complete.

        Uses JavaScript click to bypass MUI overlay, then waits for
        network to settle and adds a brief delay.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Saving agent and waiting for completion")
        self.save_button.evaluate("el => el.click()")
        self.wait_for_network(timeout=timeout)
        self.page.wait_for_timeout(1000)
        logger.info("Agent saved")

    @action("Save agent and navigate")
    def save_and_wait_for_navigation(self, timeout: int = 15000):
        """Click Save and wait for navigation to complete.

        Handles network settling and page transition after save.
        Returns when the detail page is ready for interaction.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Saving and waiting for navigation")
        self.save_button.evaluate("el => el.click()")
        self.wait_for_network(timeout=timeout)

        # Wait for navigation to detail page
        self.page.wait_for_load_state("networkidle", timeout=timeout)
        self.page.wait_for_timeout(1000)

        logger.info("Saved and navigation completed")

    # ------------------------------------------------------------------
    # Field update helpers
    # ------------------------------------------------------------------

    def update_text_field(self, field_name: str, value: str, wait_for_validation: bool = True):
        """Update text field with React-compatible pattern.

        Uses click + select all + type to trigger React onChange.
        Waits for validation if requested.

        Args:
            field_name: Field to update ("name", "description", "instructions")
            value: New value to set
            wait_for_validation: Whether to wait for form validation after update
        """
        field_map = {
            "name": self.name_input,
            "description": self.description_input,
            "instructions": self.instructions_input,
            "welcome_message": self.welcome_message_input,
        }

        if field_name not in field_map:
            raise ValueError(f"Unknown field: {field_name}. Must be one of {list(field_map.keys())}")

        field = field_map[field_name]
        field.click()
        field.press("ControlOrMeta+a")  # Works on both macOS (Cmd+A) and Windows/Linux (Ctrl+A)
        field.type(value)

        if wait_for_validation:
            self.wait_for_form_validation()

        logger.debug(f"Updated {field_name} field to: {value}")

    @action("Update agent name")
    def update_name(self, new_name: str):
        """Update agent name field.

        Args:
            new_name: New agent name
        """
        self.update_text_field("name", new_name)
        logger.info(f"Updated agent name to: {new_name}")

    @action("Update agent description")
    def update_description(self, new_description: str):
        """Update agent description field.

        Args:
            new_description: New agent description
        """
        self.update_text_field("description", new_description)
        logger.info(f"Updated agent description to: {new_description}")

    @action("Update agent welcome message")
    def update_welcome_message(self, new_welcome_message: str):
        """Update the welcome message field (ELITEA-1885).

        Args:
            new_welcome_message: New welcome message text
        """
        self.update_text_field("welcome_message", new_welcome_message)
        logger.info(f"Updated agent welcome message to: {new_welcome_message}")

    # ------------------------------------------------------------------
    # Welcome Message methods
    # ------------------------------------------------------------------

    def get_welcome_message_counter_text(self) -> str | None:
        """Get the character counter text for welcome message in collapsed mode."""
        try:
            if self.welcome_message_counter.is_visible(timeout=2000):
                return self.welcome_message_counter.text_content()
        except Exception:
            pass
        return None

    def get_welcome_message_remaining_chars(self) -> int | None:
        """Parse remaining characters from welcome message counter.

        Welcome message has a 768 character limit.
        Format: "741 characters left"

        Returns:
            Number of remaining characters, or None if counter not found/parseable.
        """
        import re
        counter_text = self.get_welcome_message_counter_text()
        if counter_text:
            match = re.search(r'(\d+)\s*characters?\s*left', counter_text, re.IGNORECASE)
            if match:
                return int(match.group(1))
        return None

    def is_welcome_message_counter_warning(self) -> bool:
        """Check if welcome message counter shows warning state (red/error).

        Returns:
            True if counter has error/warning styling (typically red when at limit).
        """
        return self._is_counter_warning(self.welcome_message_counter)

    def is_welcome_message_at_limit(self) -> bool:
        """Check if welcome message has reached character limit.

        Returns:
            True if remaining characters is 0 or counter shows error state.
        """
        remaining = self.get_welcome_message_remaining_chars()
        if remaining is not None and remaining <= 0:
            return True
        return self.is_welcome_message_counter_warning()

    @action("Open welcome message fullscreen")
    def open_welcome_message_fullscreen(self, timeout: int = 5000):
        """Open the welcome message fullscreen dialog.

        Args:
            timeout: Maximum wait time for dialog to appear.
        """
        logger.info("Opening welcome message fullscreen dialog")
        self.welcome_message_expand_button.click()
        self.welcome_message_fullscreen.wait_for(state="visible", timeout=timeout)
        self.page.wait_for_timeout(300)  # Dialog animation
        logger.info("Welcome message fullscreen dialog opened")

    @action("Close welcome message fullscreen")
    def close_welcome_message_fullscreen(self, timeout: int = 5000):
        """Close the welcome message fullscreen dialog.

        Args:
            timeout: Maximum wait time for dialog to close.
        """
        logger.info("Closing welcome message fullscreen dialog")
        self.welcome_message_fullscreen_close.click()
        self.welcome_message_fullscreen.wait_for(state="hidden", timeout=timeout)
        self.page.wait_for_timeout(300)  # Dialog animation
        logger.info("Welcome message fullscreen dialog closed")

    def is_welcome_message_fullscreen_open(self) -> bool:
        """Check if welcome message fullscreen dialog is open.

        Returns:
            True if dialog is visible.
        """
        try:
            return self.welcome_message_fullscreen.is_visible(timeout=1000)
        except Exception:
            return False

    def get_welcome_message_fullscreen_counter_text(self) -> str | None:
        """Get character counter text from fullscreen dialog."""
        try:
            if self.welcome_message_fullscreen_counter.is_visible(timeout=2000):
                return self.welcome_message_fullscreen_counter.text_content()
        except Exception:
            pass
        return None

    def is_welcome_message_fullscreen_counter_warning(self) -> bool:
        """Check if dialog counter shows warning state (red/error).

        Returns:
            True if counter has error/warning styling.
        """
        return self._is_counter_warning(self.welcome_message_fullscreen_counter)

    def fill_welcome_message_in_fullscreen(self, text: str):
        """Fill welcome message in fullscreen mode.

        The testid is on a Box wrapper div, not the editable CodeMirror element.
        We locate the inner cm-content element to focus and type correctly.

        Args:
            text: Text to enter in the fullscreen textarea.
        """
        logger.info(f"Filling welcome message in fullscreen: {len(text)} characters")
        cm_content = self.welcome_message_fullscreen_textarea.locator(
            '.cm-content[contenteditable="true"]'
        )
        if cm_content.count() == 0:
            cm_content = self.page.locator(
                '[role="dialog"] .cm-content[contenteditable="true"]'
            )
        cm_content.click()
        self.page.keyboard.press("Control+a")
        self.page.keyboard.type(text)
        # Condition wait: CodeMirror applies keystrokes (and its max-length filter)
        # asynchronously; wait until the rendered text stops changing before any read.
        cm_content.evaluate(
            """el => new Promise((resolve, reject) => {
                let last = -1, since = performance.now();
                const deadline = since + 15000;
                const tick = () => {
                    const now = performance.now();
                    const len = el.innerText.length;
                    if (len !== last) { last = len; since = now; }
                    if (now - since >= 400) return resolve(len);
                    if (now > deadline) return reject(new Error('editor text never settled'));
                    setTimeout(tick, 100);
                };
                tick();
            })"""
        )

    def get_welcome_message_fullscreen_value(self) -> str:
        """Get the current text value from the welcome message fullscreen dialog.

        Returns:
            The text content of the fullscreen textarea (CodeMirror).
        """
        cm_content = self.welcome_message_fullscreen_textarea.locator(
            '.cm-content[contenteditable="true"]'
        )
        if cm_content.count() == 0:
            cm_content = self.page.locator(
                '[role="dialog"] .cm-content[contenteditable="true"]'
            )
        # Use inner_text() instead of text_content() for more reliable extraction
        # from CodeMirror's contenteditable div - text_content() can miss chars
        return cm_content.inner_text() or ""

    # ------------------------------------------------------------------
    # Conversation Starter methods
    # ------------------------------------------------------------------

    def get_conversation_starter_count(self) -> int:
        """Get the number of conversation starter inputs visible.

        Returns:
            Number of conversation starter input fields.
        """
        try:
            return self.conversation_starter_inputs.count()
        except Exception:
            return 0

    @action("Add conversation starter")
    def add_conversation_starter(self, text: str = ""):
        """Add a new conversation starter.

        Args:
            text: Optional text to fill in the new starter field.
        """
        logger.info("Adding conversation starter")
        self.conversation_starter_add_button.click()
        self.page.wait_for_timeout(500)

        # Wait for input field to appear
        inputs = self.conversation_starter_inputs
        inputs.last.wait_for(state="visible", timeout=5000)

        # Always click the input to focus it
        last_input = inputs.last
        last_input.click()
        self.page.wait_for_timeout(200)

        if text:
            last_input.fill(text)
            self.page.wait_for_timeout(300)

        logger.info(f"Added conversation starter: {text[:30] if text else 'empty'}...")

    def get_conversation_starter_counter_text(self, index: int = 0) -> str | None:
        """Get character counter text for a specific conversation starter.

        Args:
            index: Index of the conversation starter (0-based).
        """
        try:
            counters = self.conversation_starter_counter
            if counters.count() > index:
                return counters.nth(index).text_content()
        except Exception:
            pass
        return None

    def is_conversation_starter_counter_warning(self, index: int = 0) -> bool:
        """Check if conversation starter counter shows warning state (red/error).

        Args:
            index: Index of the conversation starter (0-based).

        Returns:
            True if counter has error/warning styling.
        """
        try:
            counters = self.conversation_starter_counter
            if counters.count() <= index:
                return False
            return self._is_counter_warning(counters.nth(index))
        except Exception:
            return False

    def fill_conversation_starter(self, index: int, text: str):
        """Fill a specific conversation starter field.

        Args:
            index: Index of the conversation starter (0-based).
            text: Text to enter.
        """
        inputs = self.conversation_starter_inputs
        if inputs.count() > index:
            input_field = inputs.nth(index)
            input_field.click()
            input_field.fill(text)
            self.page.wait_for_timeout(300)
            logger.info(f"Filled conversation starter {index}: {len(text)} characters")

    # ------------------------------------------------------------------
    # Conversation Starter Fullscreen methods
    # ------------------------------------------------------------------

    @action("Open conversation starter fullscreen")
    def open_conversation_starter_fullscreen(self, index: int = 0, timeout: int = 5000):
        """Open the conversation starter fullscreen dialog.
        Args:
            index: Index of the conversation starter (0-based).
            timeout: Maximum wait time for dialog to appear.
        """
        logger.info(f"Opening conversation starter {index} fullscreen dialog")
        inputs = self.conversation_starter_inputs
        if inputs.count() > index:
            inputs.nth(index).hover()
            self.page.wait_for_timeout(500)

        self.conversation_starter_expand_button.click()
        self.conversation_starter_fullscreen.wait_for(state="visible", timeout=timeout)
        self.page.wait_for_timeout(300)
        logger.info("Conversation starter fullscreen dialog opened")

    @action("Close conversation starter fullscreen")
    def close_conversation_starter_fullscreen(self, timeout: int = 5000):
        """Close the conversation starter fullscreen dialog.

        Args:
            timeout: Maximum wait time for dialog to close.
        """
        logger.info("Closing conversation starter fullscreen dialog")
        self.conversation_starter_fullscreen_close.click()
        self.conversation_starter_fullscreen.wait_for(state="hidden", timeout=timeout)
        self.page.wait_for_timeout(300)
        logger.info("Conversation starter fullscreen dialog closed")

    def is_conversation_starter_fullscreen_open(self) -> bool:
        """Check if conversation starter fullscreen dialog is open."""
        try:
            return self.conversation_starter_fullscreen.is_visible(timeout=1000)
        except Exception:
            return False

    def get_conversation_starter_fullscreen_counter_text(self) -> str | None:
        """Get character counter text from conversation starter fullscreen dialog."""
        try:
            if self.conversation_starter_fullscreen_counter.is_visible(timeout=2000):
                return self.conversation_starter_fullscreen_counter.text_content()
        except Exception:
            pass
        return None

    def is_conversation_starter_fullscreen_counter_warning(self) -> bool:
        """Check if dialog counter shows warning state (red/error)."""
        return self._is_counter_warning(self.conversation_starter_fullscreen_counter)

    def fill_conversation_starter_in_fullscreen(self, text: str):
        """Fill conversation starter in fullscreen mode.

        The testid is on a Box wrapper div, not the editable CodeMirror element.
        We locate the inner cm-content element to focus and type correctly.

        Args:
            text: Text to enter in the fullscreen textarea.
        """
        logger.info(f"Filling conversation starter in fullscreen: {len(text)} characters")
        cm_content = self.conversation_starter_fullscreen_textarea.locator(
            '.cm-content[contenteditable="true"]'
        )
        if cm_content.count() == 0:
            cm_content = self.page.locator(
                '[role="dialog"] .cm-content[contenteditable="true"]'
            )
        cm_content.click()
        self.page.keyboard.press("Control+a")
        self.page.keyboard.type(text)
        self.page.wait_for_timeout(500)

    def get_conversation_starter_fullscreen_value(self) -> str:
        """Get the current text value from the conversation starter fullscreen dialog.

        Returns:
            The text content of the fullscreen textarea (CodeMirror).
        """
        cm_content = self.conversation_starter_fullscreen_textarea.locator(
            '.cm-content[contenteditable="true"]'
        )
        if cm_content.count() == 0:
            cm_content = self.page.locator(
                '[role="dialog"] .cm-content[contenteditable="true"]'
            )
        # Use inner_text() instead of text_content() for more reliable extraction
        # from CodeMirror's contenteditable div - text_content() can miss chars
        return cm_content.inner_text() or ""

    # ------------------------------------------------------------------
    # Chat-starters admin limit (ELITEA-4863)
    # ------------------------------------------------------------------

    def _api_get_json(self, path: str, timeout: int = 15000) -> dict:
        """GET ``<elitea_api_base><path>`` with the browser session cookies and return the JSON body."""
        url = f"{settings.elitea_api_base.rstrip('/')}{path}"
        response = self.page.request.get(url, timeout=timeout)
        assert response.ok, f"GET {url} -> {response.status}"
        return response.json()

    @action("Read admin chat-starters limit")
    def get_admin_conversation_starters_limit(self) -> int:
        """Return ``max_conversation_starters`` from the admin guardrails settings."""
        data = self._api_get_json("/admin/plugin_config_values/administration/guardrails")
        return int(data["values"]["max_conversation_starters"])

    @action("Read editor chat-starters limit")
    def get_editor_conversation_starters_limit(self) -> int:
        """Return ``conversation_starters_max`` delivered to the editor via platform settings."""
        data = self._api_get_json("/elitea_core/platform_settings/prompt_lib")
        return int(data["conversation_starters_max"])

    @action("Add conversation starter and wait for count")
    def add_conversation_starter_and_wait_count(self, text: str, expected_count: int, timeout: int = 5000):
        """Click add, fill the new (last) field and wait until ``expected_count`` fields exist."""
        self.conversation_starter_add_button.click()
        expect(self.conversation_starter_inputs).to_have_count(expected_count, timeout=timeout)
        self.conversation_starter_inputs.last.fill(text)

    @action("Hover at-limit add button wrapper")
    def hover_add_button_at_limit(self, timeout: int = 5000):
        """Hover the wrapper of the disabled add button (the tooltip lives on the wrapper)."""
        self.conversation_starter_add_tooltip_wrapper.hover(timeout=timeout)

    @action("Cancel create form and confirm discard")
    def cancel_create_and_confirm_discard(self, timeout: int = 10000):
        """Click Cancel on the create form, confirm Discard in the dialog and wait for it to close."""
        self.create_cancel_button.click()
        expect(self.create_discard_dialog_confirm).to_be_visible(timeout=timeout)
        self.create_discard_dialog_confirm.click()
        expect(self.create_discard_dialog_confirm).to_be_hidden(timeout=timeout)
