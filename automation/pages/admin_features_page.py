"""Admin Features page object (Elitea Admin > Features), ELITEA-5259.

URL: ``{elitea_url}/admin/app/features`` (admin_ui app, outside the ``/app`` prefix).
Only the "Chat Sharing" accordion is modelled: its "Enable External Chat Sharing"
switch (platform-wide ``chat_sharing.external_enabled``) and the page Save.
"""

import logging

from config import settings
from playwright.sync_api import expect
from utils.actions import action

from .base_page import BasePage
from .locator_descriptor import LocatorDescriptor

logger = logging.getLogger("elitea.pages.admin_features")


class AdminFeaturesPage(BasePage):
    """Admin Features configuration page (Chat Sharing accordion)."""

    chat_sharing_section = LocatorDescriptor(
        role="button",
        name="Chat Sharing",
        suggested_testid="admin-features-chat-sharing-section",
        description="'Chat Sharing' accordion header (div[role=button], aria-expanded); no testid on the target env.",
    )
    external_sharing_switch = LocatorDescriptor(
        testid="chat-sharing-external-switch",
        description="MUI switchBase span of the 'Enable External Chat Sharing' switch (click target).",
    )
    external_sharing_checkbox = LocatorDescriptor(
        label="Enable External Chat Sharing",
        suggested_testid="admin-features-external-sharing-checkbox",
        description="input[role=switch] inside the switch; its checked state is the setting's value.",
    )
    save_button = LocatorDescriptor(
        role="button",
        name="Save",
        exact=True,
        suggested_testid="admin-features-save-button",
        description="Page footer Save button.",
    )
    save_success_toast = LocatorDescriptor(
        xpath="//*[@role='alert'][contains(normalize-space(), 'Configuration saved')]",
        suggested_testid="admin-features-save-success-alert",
        description="Save success snackbar (filled MUI Alert, role=alert has no content-derived name).",
    )

    @action("Open Admin Features > Chat Sharing")
    def open_chat_sharing(self, timeout: int = 30000) -> None:
        """Navigate to the Features page and expand the Chat Sharing accordion."""
        self.page.goto(f"{settings.elitea_url}/admin/app/features", wait_until="domcontentloaded")
        self.chat_sharing_section.wait_for(state="visible", timeout=timeout)
        if self.chat_sharing_section.get_attribute("aria-expanded") != "true":
            self.chat_sharing_section.click()
        self.external_sharing_switch.wait_for(state="visible", timeout=timeout)

    @action("Set external chat sharing and save")
    def set_external_sharing(self, enabled: bool, timeout: int = 15000) -> None:
        """Flip the switch to *enabled* if needed, Save, and wait for the success toast."""
        if self.external_sharing_checkbox.is_checked() == enabled:
            return
        self.external_sharing_switch.click()
        expect(self.external_sharing_checkbox).to_be_checked(checked=enabled, timeout=timeout)
        self.save_button.click()
        self.save_success_toast.wait_for(state="visible", timeout=timeout)
