"""Skill Compare versions dialog — step bars, bottom bar and the Files step (ELITEA-4965).

Opened from the skill detail overflow menu (``SkillDetailPage.open_actions_menu`` then ``open_compare``).
Frontend: ``entities/compare-versions/ui/*``, ``features/skill/ui/skill-compare-files/*``.
"""

import logging

from playwright.sync_api import expect

from .base_page import BasePage
from .locator_descriptor import LocatorDescriptor, ScopedLocator

logger = logging.getLogger("elitea.pages.skill_compare_versions")


class SkillCompareVersionsPage(BasePage):
    """Page object for the Compare versions dialog of a skill."""

    compare_versions_menuitem = LocatorDescriptor(
        testid="compare-versions-menuitem", description="'Compare versions' item of the skill overflow menu"
    )
    compare_dialog = LocatorDescriptor(
        role="dialog",
        suggested_testid="compare-versions-dialog",
        description="Compare versions modal (MUI dialog, no testid on the target env); only one dialog is open",
    )
    DIALOG_BUTTON = ScopedLocator(
        role="button",
        name="{}",
        exact=True,
        suggested_testid="compare-dialog-button-{}",
        description="Dialog footer button by exact name (Compare / Next / Previous / Finish); "
        "resolve within compare_dialog",
    )

    step_instructions = LocatorDescriptor(testid="compare-step-instructions", description="Step bar 1")
    step_files = LocatorDescriptor(testid="compare-step-files", description="Step bar 'Files'")
    step_run_settings = LocatorDescriptor(
        testid="compare-step-run-settings", description="Step bar 'Run settings'"
    )
    select_versions_button = LocatorDescriptor(
        testid="compare-select-versions", description="'Select versions' bottom-bar button (left)"
    )

    files_step = LocatorDescriptor(testid="skill-compare-files-step", description="Files step container")
    files_summary = LocatorDescriptor(
        testid="skill-compare-files-summary", description="'N changed · N new · …' line"
    )
    file_tree = LocatorDescriptor(testid="skill-compare-file-tree", description="Files step tree")
    only_changed_switch = LocatorDescriptor(
        role="switch",
        name="Only changed",
        suggested_testid="skill-compare-files-only-changed-switch",
        description="'Only changed' MUI switch input of the Files step",
    )

    FILE_ROW = ScopedLocator(testid="skill-compare-file-row-{}", description="Tree row by package path")
    FILE_STATUS = ScopedLocator(
        testid="skill-compare-file-status-{}", description="Status chip (changed/new/removed/replaced) inside a row"
    )
    FILE_TEXT = ScopedLocator(testid="skill-compare-file-text-{}", description="Text viewer of a side (left/right)")
    FILE_ABSENT = ScopedLocator(testid="skill-compare-file-absent-{}", description="'Not in <version>' side")
    FILE_CARD = ScopedLocator(testid="skill-compare-file-card-{}", description="Binary file card of a side")
    FILE_DOWNLOAD = ScopedLocator(testid="skill-compare-file-download-{}", description="Download button of a card")
    FILE_HIGHLIGHTS = ScopedLocator(
        testid="skill-compare-file-highlights", description="Highlight overlay of a text side"
    )
    FILE_FIELD = ScopedLocator(
        testid="skill-compare-file-field", description="Editable textarea of a text file side (within a side)"
    )
    DIFFERING = ScopedLocator(
        css='[data-differing="true"]',
        suggested_testid="skill-compare-file-highlight-differing",
        description="Differing word span under the highlights overlay (attribute on app span, terminal css rung)",
    )

    header_save_left = LocatorDescriptor(testid="compare-header-save-left", description="BASE version header Save button")
    header_save_right = LocatorDescriptor(testid="compare-header-save-right", description="V2 header Save button")
    SAVE_WRAPPER = ScopedLocator(
        xpath="..",
        suggested_testid="compare-header-save-wrapper-{}",
        description="Wrapper span of a header Save button: the disabled button swallows hover, so the "
        "tooltip is triggered on its parent (rungs 1-4 cannot address a parent of a testid element)",
    )
    save_tooltip = LocatorDescriptor(
        role="tooltip",
        suggested_testid="compare-header-save-tooltip",
        description="MUI tooltip popper of the disabled Save; one tooltip is open at a time",
    )
    INSTRUCTION_EDITOR = ScopedLocator(
        xpath='//span[@aria-label="Copy Instructions from version {}"]/../..//*[@contenteditable="true"]',
        suggested_testid="compare-instructions-editor-{}",
        description="Instructions editor of one side, reached from the side's own 'Copy Instructions from "
        "version <name>' tooltip wrapper (same field section); rungs 1-4 cannot scope per side, the column has no testid",
    )
    instructions_editors = LocatorDescriptor(
        css='[role="dialog"] [contenteditable="true"]',
        suggested_testid="compare-instructions-editors",
        description="Every Instructions editor of the step (used only for the two-editors count)",
    )
    unsaved_changes_text = LocatorDescriptor(
        xpath='//*[contains(normalize-space(.), "You have unsaved changes in the compared versions")]'
        '[not(*[contains(normalize-space(.), "You have unsaved changes in the compared versions")])]',
        suggested_testid="compare-discard-dialog-content",
        description="Body text of the discard confirmation (BaseModal content, no testid, text is not a ladder "
        "rung); innermost element carrying the sentence",
    )
    discard_title = LocatorDescriptor(
        role="heading",
        name="Discard unsaved changes?",
        suggested_testid="compare-discard-dialog-title",
        description="Title of the discard-unsaved-changes confirmation (BaseModal, no testid on the target env)",
    )
    discard_confirm_button = LocatorDescriptor(
        role="button",
        name="Discard and continue",
        suggested_testid="compare-discard-confirm-button",
        description="Confirm button of the discard confirmation",
    )
    discard_keep_button = LocatorDescriptor(
        role="button",
        name="Keep editing",
        suggested_testid="compare-discard-keep-button",
        description="Cancel button of the discard confirmation",
    )

    SIDE_VERSION = {"left": "base", "right": "v2"}

    def instruction_editor(self, side: str):
        """Instructions editor of ``side`` (left = BASE, right = V2), scoped through its own copy button."""
        return self.INSTRUCTION_EDITOR.within(self.page, self.SIDE_VERSION[side])

    def append_instructions(self, side: str, text: str) -> None:
        """Click into the side's editor, jump to the end and insert ``text`` atomically."""
        editor = self.instruction_editor(side)
        editor.click()
        editor.press("ControlOrMeta+End")
        self.page.keyboard.insert_text(text)

    def clear_instructions(self, side: str) -> None:
        """Select all text of the side's editor and delete it."""
        editor = self.instruction_editor(side)
        editor.click()
        editor.press("ControlOrMeta+A")
        editor.press("Delete")

    def append_file_text(self, side: str, text: str) -> None:
        """Append ``text`` to the open text file field of ``side`` (editable textarea)."""
        field = self.FILE_FIELD.within(self.side("text", side))
        field.click()
        field.press("ControlOrMeta+End")
        self.page.keyboard.insert_text(text)

    def hover_save(self, side: str) -> None:
        """Hover a Save button through its wrapper span (a disabled button swallows hover)."""
        save = self.header_save_left if side == "left" else self.header_save_right
        self.SAVE_WRAPPER.within(save, side).hover()

    def open_compare(self, detail) -> None:
        """Open Compare versions (defaults base/v2 are kept) and confirm with 'Compare'."""
        detail.open_actions_menu()
        self.compare_versions_menuitem.click()
        expect(self.compare_dialog).to_be_visible(timeout=10000)
        self.DIALOG_BUTTON.within(self.compare_dialog, "Compare").click()
        expect(self.step_instructions).to_be_visible(timeout=15000)

    def button(self, name: str):
        """Dialog footer button by exact name."""
        return self.DIALOG_BUTTON.within(self.compare_dialog, name)

    def row(self, path: str):
        return self.FILE_ROW.within(self.page, path)

    def chip(self, path: str, status: str):
        return self.FILE_STATUS.within(self.row(path), status)

    def side(self, kind: str, side: str):
        """Locator of ``kind`` (text/absent/card/download) for ``side`` (left/right)."""
        spec = {"text": self.FILE_TEXT, "absent": self.FILE_ABSENT, "card": self.FILE_CARD,
                "download": self.FILE_DOWNLOAD}[kind]
        return spec.within(self.page, side)
