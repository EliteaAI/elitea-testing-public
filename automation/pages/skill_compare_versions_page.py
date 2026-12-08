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
        description="Dialog footer button by exact name (Compare / Next / Previous / Finish); resolve within compare_dialog",
    )

    step_instructions = LocatorDescriptor(testid="compare-step-instructions", description="Step bar 1")
    step_files = LocatorDescriptor(testid="compare-step-files", description="Step bar 'Files'")
    step_run_settings = LocatorDescriptor(testid="compare-step-run-settings", description="Step bar 'Run settings'")
    select_versions_button = LocatorDescriptor(
        testid="compare-select-versions", description="'Select versions' bottom-bar button (left)"
    )

    files_step = LocatorDescriptor(testid="skill-compare-files-step", description="Files step container")
    files_summary = LocatorDescriptor(testid="skill-compare-files-summary", description="'N changed · N new · …' line")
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
    FILE_ROW_ANY = '[data-testid^="skill-compare-file-row-"]'
    FILE_TEXT = ScopedLocator(testid="skill-compare-file-text-{}", description="Text viewer of a side (left/right)")
    FILE_ABSENT = ScopedLocator(testid="skill-compare-file-absent-{}", description="'Not in <version>' side")
    FILE_CARD = ScopedLocator(testid="skill-compare-file-card-{}", description="Binary file card of a side")
    FILE_DOWNLOAD = ScopedLocator(testid="skill-compare-file-download-{}", description="Download button of a card")
    FILE_HIGHLIGHTS = ScopedLocator(testid="skill-compare-file-highlights", description="Highlight overlay of a text side")
    DIFFERING = ScopedLocator(
        css='[data-differing="true"]',
        suggested_testid="skill-compare-file-highlight-differing",
        description="Differing word span under the highlights overlay (attribute on app span, terminal css rung)",
    )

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

    def row_paths(self) -> list[str]:
        ids = self.page.locator(self.FILE_ROW_ANY).evaluate_all("els => els.map(e => e.dataset.testid)")
        return [i[len("skill-compare-file-row-"):] for i in ids]

    def side(self, kind: str, side: str):
        """Locator of ``kind`` (text/absent/card/download) for ``side`` (left/right)."""
        spec = {"text": self.FILE_TEXT, "absent": self.FILE_ABSENT, "card": self.FILE_CARD,
                "download": self.FILE_DOWNLOAD}[kind]
        return spec.within(self.page, side)
