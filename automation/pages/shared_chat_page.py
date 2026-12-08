"""Public shared-chat page object (``/app/shared/chat/<token>``), ELITEA-5259.

SharedConversationPage.jsx renders a header "Shared chat · Read only · Expires ..."
and the conversation messages; it has no testids, so handles are text-based.
"""

from config import settings

from .base_page import BasePage
from .locator_descriptor import LocatorDescriptor, ScopedLocator


class SharedChatPage(BasePage):
    """Anonymous, read-only view of an externally shared chat."""

    readonly_header = LocatorDescriptor(
        xpath="//*[contains(text(), 'Read only')]",
        suggested_testid="shared-chat-readonly-badge",
        description="Header line 'Shared chat · Read only · Expires ...' of SharedConversationPage (bare span/Typography).",
    )
    MESSAGE_TEXT = ScopedLocator(
        xpath="//p[contains(normalize-space(), '{}')]",
        suggested_testid="shared-chat-message-text-{}",
        description="Paragraph of a rendered shared message containing the given text (markdown <p>).",
    )

    def open(self, token: str) -> None:
        """Open the public link for *token* (works in a not-logged-in context)."""
        self.page.goto(f"{settings.app_base_url}/shared/chat/{token}", wait_until="domcontentloaded")
