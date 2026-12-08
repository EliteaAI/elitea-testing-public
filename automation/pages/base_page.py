"""Base page object with shared navigation and wait helpers.

All page objects should inherit from :class:`BasePage` to get consistent
wait patterns, screenshot helpers, and navigation methods.
"""

import logging

from config import settings
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import Page
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from utils.actions import action

from .locator_descriptor import LocatorDescriptor

logger = logging.getLogger("elitea.pages")

#: Lower-cased message fragments Playwright raises when a navigation tears the
#: JS execution context down while an ``evaluate`` is still in flight.
#:
#: Verified against the driver bundle of the **installed** Playwright 1.61.0
#: (``playwright/driver/package/lib/coreBundle.js``) rather than copied from
#: folklore — every fragment below is emitted there:
#:
#: * ``"Execution context was destroyed, most likely because of a navigation"``
#:   — ``contextDestroyed(...)`` on frame navigation (lines 23618, 23626) and
#:   ``rewriteError`` in the CDP/WebKit execution contexts (35107, 43680,
#:   45271, 47929); also ``"Execution context was destroyed"`` for workers.
#: * ``"Frame was detached"`` / ``"Navigating frame was detached!"`` — the same
#:   race when the frame itself goes away mid-call (23573, 23576, _frame.py:176).
#:
#: Two variants often cited for this race — ``"Cannot find context with
#: specified id"`` and ``"Execution context is not available"`` — do **not**
#: appear anywhere in 1.61.0's bundle (grep: 0 hits), so they are deliberately
#: NOT tolerated here. Anything not listed propagates unchanged.
NAVIGATION_RACE_ERROR_FRAGMENTS = (
    "execution context was destroyed",
    "frame was detached",
)


def is_navigation_race_error(error: BaseException) -> bool:
    """Return ``True`` only for Playwright's navigation-race error class.

    A *navigation race* is the specific, benign situation where the page
    navigated (or the frame detached) while a Playwright call was in flight —
    the call never ran to completion, but nothing is actually wrong.

    Deliberately narrow: a non-Playwright exception, and any Playwright
    ``Error`` whose message does not carry one of
    :data:`NAVIGATION_RACE_ERROR_FRAGMENTS`, returns ``False`` so the caller
    re-raises it. This is what keeps race tolerance from degenerating into a
    blanket ``except Exception``.

    Args:
        error: The exception to classify.

    Returns:
        ``True`` when *error* is a Playwright error describing a destroyed
        execution context or a detached frame; ``False`` otherwise.
    """
    if not isinstance(error, PlaywrightError):
        return False
    message = str(error).lower()
    return any(fragment in message for fragment in NAVIGATION_RACE_ERROR_FRAGMENTS)


class CapturedRequests(list):
    """List subclass that holds captured network requests with cleanup support.

    Returned by :meth:`BasePage.capture_requests_matching`. Behaves like a
    normal list but has a :meth:`stop` method to remove the event listeners
    that populate it.

    Call :meth:`stop` when done capturing to prevent resource leaks.
    """

    _page: Page | None = None
    _on_request = None
    _on_response = None
    _stopped: bool = False

    def stop(self) -> None:
        """Remove the request/response event listeners.

        Safe to call multiple times; subsequent calls are no-ops.
        """
        if self._stopped or self._page is None:
            return
        try:
            self._page.remove_listener("request", self._on_request)
            self._page.remove_listener("response", self._on_response)
            logger.debug("Stopped capturing requests (removed %d listeners)", 2)
        except Exception as exc:
            logger.warning("Failed to remove request listeners: %s", exc)
        finally:
            self._stopped = True
            self._page = None
            self._on_request = None
            self._on_response = None


class CapturedConsoleMessages(list):
    """List subclass that holds captured console messages with cleanup support.

    Returned by :meth:`BasePage.capture_console_errors`. Behaves like a
    normal list but has a :meth:`stop` method to remove the event listener.

    Call :meth:`stop` when done capturing to prevent resource leaks.
    """

    _page: Page | None = None
    _on_console = None
    _stopped: bool = False

    def stop(self) -> None:
        """Remove the console event listener.

        Safe to call multiple times; subsequent calls are no-ops.
        """
        if self._stopped or self._page is None:
            return
        try:
            self._page.remove_listener("console", self._on_console)
            logger.debug("Stopped capturing console messages (removed listener)")
        except Exception as exc:
            logger.warning("Failed to remove console listener: %s", exc)
        finally:
            self._stopped = True
            self._page = None
            self._on_console = None


class BasePage:
    """Base class for all Elitea page objects.

    Provides:
    - ``navigate(path)`` — go to a relative URL and wait for network idle.
    - ``reload_and_wait()`` — reload and wait for a key selector.
    - ``wait_for_network(timeout)`` — wait for network to settle.
    - ``screenshot(name)`` — save a screenshot via the shared helper.

    Args:
        page: Playwright ``Page`` instance.
    """

    # ------------------------------------------------------------------
    # Sidebar project selector (shared testid, used across all pages)
    # ------------------------------------------------------------------

    project_selector_trigger = LocatorDescriptor(
        testid="project-selector-trigger-combobox",
        description="Sidebar project selector combobox trigger.",
    )

    platform_banner_close = LocatorDescriptor(
        testid="platform-banner-close",
        description="'Got it' button of the platform announcement dialog (platform-banner-center).",
    )

    # Dynamic testid for project-selector dropdown options
    SELECT_OPTION = '[data-testid="select-option-{}"]'

    def __init__(self, page: Page):
        self.page = page

    @action("Switch project")
    def switch_project(self, project_id: str | int, timeout: int = 10000) -> None:
        """Switch the active project via the sidebar project selector.

        Opens the ``project_selector_trigger`` combobox and clicks the
        option matching *project_id*, resolved via the dynamic
        ``SELECT_OPTION`` template — same pattern as other page objects.

        Args:
            project_id: Numeric id of the target project (string or int).
            timeout: Maximum wait time in milliseconds.
        """
        logger.info("Switching active project to id=%s", project_id)
        self.project_selector_trigger.click()
        option = self.page.locator(self.SELECT_OPTION.format(project_id))
        option.wait_for(state="visible", timeout=timeout)
        option.click()
        self.wait_for_network(timeout=timeout)
        # Wait for page content to reload after project switch: the option list closes, the selector is back
        option.wait_for(state="hidden", timeout=timeout)
        self.project_selector_trigger.wait_for(state="visible", timeout=timeout)
        logger.info("Switched to project id=%s", project_id)

    def navigate(self, path: str) -> None:
        """Navigate to *path* relative to ``app_base_url``.

        Args:
            path: URL path (e.g. ``/skills/all``). Absolute URLs are used
                as-is. ``app_base_url`` already includes the app prefix
                (set via ``APP_PREFIX`` in ``.env.test``: ``/app`` on deployed
                envs, ``""`` on localhost), so page objects use bare paths like
                ``/skills/all`` on all targets.
        """
        base = settings.app_base_url
        url = f"{base}{path}" if not path.startswith("http") else path
        logger.info("Navigating to %s", url)
        self.page.goto(url, wait_until="domcontentloaded")
        try:
            self.page.wait_for_load_state("networkidle", timeout=30000)
        except Exception:
            # Pages with persistent WebSocket connections (e.g. Skills, Chat)
            # never reach networkidle.  domcontentloaded is sufficient here;
            # each page object's wait_for_page_load handles the rest.
            logger.debug("networkidle not reached after navigation to %s — continuing", url)

        # Wait for any loading spinner to disappear
        spinner = self.page.locator('svg[class*="CircularProgress"], [role="progressbar"], [class*="spinner"]')
        if spinner.count() > 0:
            try:
                spinner.first.wait_for(state="hidden", timeout=10000)
                logger.info("Loading spinner disappeared after navigation")
            except Exception:
                # Spinner might not be present on all pages, continue
                pass

        # Dismiss any popups that may have appeared (NPS survey, banners)
        self.dismiss_popups()

    def reload_and_wait(self, timeout: int = 15000) -> None:
        """Reload the page and wait for it to be ready.

        Combines reload with networkidle wait and page-specific
        load verification if available (wait_for_page_load method).

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        self.page.reload(wait_until="networkidle", timeout=timeout)
        if hasattr(self, 'wait_for_page_load'):
            self.wait_for_page_load(timeout=timeout)
        else:
            self.wait_for_network(timeout=timeout)
        logger.info("Page reloaded and ready")

    def wait_for_network(self, timeout: int = 15000) -> None:
        """Wait for network activity to settle.

        Args:
            timeout: Maximum wait time in milliseconds.
        """
        self.page.wait_for_load_state("networkidle", timeout=timeout)

    def screenshot(self, name: str, description: str = "") -> None:
        """Take a screenshot using the shared conftest helper.

        Args:
            name: Base file name for the screenshot.
            description: Optional description for log/report entry.
        """
        from conftest import attach_screenshot
        attach_screenshot(self.page, name, description)

    #: How long (ms) to let a navigation settle before retrying a banner
    #: dismissal that lost the race to it. Bounded on purpose: exceeding it is
    #: not an error, it just means the retry runs without the settle.
    BANNER_RACE_SETTLE_TIMEOUT = 5000

    def _click_banner_close_button(self) -> bool:
        """Run the banner-dismissal script once, unguarded.

        Split out of :meth:`dismiss_banner_if_present` purely so the race
        handler there can invoke the exact same script twice without
        duplicating it. Raises whatever Playwright raises — all error handling
        lives in the caller.

        Returns:
            ``True`` if a banner close button was found and clicked.
        """
        # Use JS to find and click close buttons in high-z-index overlays
        # that sit above the conversation header area.
        return bool(self.page.evaluate("""() => {
            const btns = document.querySelectorAll('button[aria-label="close"]');
            for (const btn of btns) {
                // Walk up to check if this button is inside a high-z-index overlay
                let el = btn.parentElement;
                while (el) {
                    const z = parseInt(getComputedStyle(el).zIndex);
                    if (z > 1000) {
                        btn.click();
                        return true;
                    }
                    el = el.parentElement;
                }
            }
            return false;
        }"""))

    def dismiss_banner_if_present(self) -> None:
        """Dismiss the top banner/notification overlay if it exists.

        The MUI banner overlay (z-index 1200) covers the conversation
        header area and intercepts pointer events on buttons like
        "Search conversations".  Clicking its close button removes
        the overlay from the DOM entirely.

        **This helper is best-effort transit machinery, not an observable.**
        Nothing asserts on whether a banner was dismissed; it exists so that
        later clicks are not intercepted. It therefore tolerates ONE class of
        failure by design — the navigation race
        (:func:`is_navigation_race_error`): the autouse
        ``dismiss_banner_after_navigation`` fixture calls this immediately
        after every ``page.goto``/``page.reload``, and ``BasePage.navigate``
        returns at ``domcontentloaded``, so on deployed envs the SPA's
        client-side redirect can destroy the JS execution context while the
        ``evaluate`` above is still in flight. When that happens this method
        lets the navigation settle and retries once; if it races again, the
        dismissal is skipped quietly. A navigation race NEVER fails the caller.

        **Every other error still raises**, unchanged and unswallowed — a
        broken script, a closed target, a timeout. Race tolerance here is a
        narrow, message-matched exception, never a blanket ``except``.

        (Root cause of GHA ``UI Tests DEV Stable [main] [all]`` run
        ``34092431538``, which failed 10/10 jobs across unrelated feature areas
        on this one unguarded ``evaluate``. Issue #2023.)
        """
        try:
            dismissed = self._click_banner_close_button()
        except PlaywrightError as error:
            if not is_navigation_race_error(error):
                raise
            logger.debug(
                "Banner dismissal raced a navigation (%s) — letting it settle and retrying once", error
            )
            try:
                self.page.wait_for_load_state(
                    "domcontentloaded", timeout=self.BANNER_RACE_SETTLE_TIMEOUT
                )
            except PlaywrightTimeoutError:
                logger.debug(
                    "Page did not reach domcontentloaded within %dms — retrying the banner "
                    "dismissal anyway", self.BANNER_RACE_SETTLE_TIMEOUT
                )
            try:
                dismissed = self._click_banner_close_button()
            except PlaywrightError as retry_error:
                if not is_navigation_race_error(retry_error):
                    raise
                logger.info(
                    "Skipping banner dismissal — the page navigated again during the retry (%s)",
                    retry_error,
                )
                return

        if dismissed:
            self.page.wait_for_timeout(500)
            logger.info("Dismissed banner overlay")
        else:
            logger.debug("No banner overlay found to dismiss")

    #: Max wait (ms) for the platform announcement dialog to show up. Short on
    #: purpose: absence is the common case and must stay cheap.
    ANNOUNCEMENT_APPEAR_TIMEOUT = 2500

    def auto_dismiss_announcement_dialog(self) -> None:
        """Close the platform announcement dialog whenever it blocks an action.

        The dialog can render seconds after navigation — past the short window
        :meth:`dismiss_announcement_dialog_if_present` waits — and then intercepts
        the next click. A Playwright locator handler fires right before any
        actionability check while the dialog is visible, so a late dialog is
        closed too. Idempotent per page: any earlier handler for the same locator
        is removed first. Only meaningful on EliteaUI pages (the admin_ui app does not
        render the dialog).
        """
        self.page.remove_locator_handler(self.platform_banner_close)
        self.page.add_locator_handler(self.platform_banner_close, lambda close: close.click())

    def dismiss_announcement_dialog_if_present(self) -> None:
        """Close the platform announcement dialog ("Got it") if it is showing.

        DEV shows a MuiDialog (``platform-banner-center``) whose container
        intercepts pointer events, so later clicks time out. Best-effort transit
        machinery like :meth:`dismiss_banner_if_present`: absence is not an
        error, and a navigation race is tolerated (skipped quietly); any other
        Playwright error still raises.
        """
        try:
            self.platform_banner_close.wait_for(state="visible", timeout=self.ANNOUNCEMENT_APPEAR_TIMEOUT)
        except PlaywrightTimeoutError:
            logger.debug("No platform announcement dialog found to dismiss")
            return
        except PlaywrightError as error:
            if not is_navigation_race_error(error):
                raise
            logger.info("Skipping announcement dismissal — navigation race (%s)", error)
            return
        try:
            self.platform_banner_close.click(timeout=self.ANNOUNCEMENT_APPEAR_TIMEOUT)
            self.platform_banner_close.wait_for(state="hidden", timeout=self.ANNOUNCEMENT_APPEAR_TIMEOUT)
            logger.info("Dismissed platform announcement dialog")
        except PlaywrightTimeoutError:
            logger.debug("Announcement dialog closed or vanished before the click completed")
        except PlaywrightError as error:
            if not is_navigation_race_error(error):
                raise
            logger.info("Skipping announcement dismissal — navigation race (%s)", error)

    def dismiss_nps_survey_if_present(self) -> None:
        """Dismiss NPS survey popup(s) if present.

        The survey now has TWO steps:
        1. "Are you using AI on daily basis in Elitea project" (Yes/No)
        2. "How likely are you to recommend Elitea..." (0-10 NPS)

        Clicking 'Not now' on step 1 shows step 2, so we need to click
        'Not now' multiple times until the survey fully closes.

        This popup covers the chat send button and blocks test execution.
        """
        not_now_button = self.page.locator('button:has-text("Not now")')
        dismissed_count = 0
        max_attempts = 3  # Safety limit

        for _ in range(max_attempts):
            try:
                not_now_button.wait_for(state="visible", timeout=1000)
                not_now_button.click()
                self.page.wait_for_timeout(500)
                dismissed_count += 1
                logger.debug("Clicked 'Not now' on survey step %d", dismissed_count)
            except Exception:
                # No more survey popups visible
                break

        if dismissed_count > 0:
            logger.info("Dismissed NPS survey popup (%d step(s))", dismissed_count)
        else:
            logger.debug("No NPS survey popup found")

    PLATFORM_RELEASE_BANNER_CLOSE_BUTTON = LocatorDescriptor(
        testid="platform-banner-close",
        description=(
            "'Got it' button on the platform release-notes announcement "
            "modal (data-testid=\"platform-banner-center\", e.g. 'Announcing "
            "ELITEA 2.0.7!'), confirmed live 2026-10-19. A full-screen MUI "
            "Dialog, distinct from the z-index-1200 overlay "
            "`dismiss_banner_if_present()` targets (which only matches "
            "`button[aria-label=\"close\"]`) — this modal's only control is "
            "this named 'Got it' button, with no `aria-label`. Dismissing "
            "once per session appears to persist (not re-shown after a "
            "later navigation in the same session, confirmed live)."
        ),
    )

    def dismiss_platform_release_banner_if_present(self, timeout: int = 2000) -> None:
        """Dismiss the full-screen platform release-notes announcement modal
        (``data-testid="platform-banner-center"``, e.g. "Announcing ELITEA
        2.0.7!") if it is currently shown.

        A NEW modal type DEV started serving (2.0.7, 2026-10) that
        :meth:`dismiss_banner_if_present` does not cover — that helper only
        matches ``button[aria-label="close"]``, and this modal's dismiss
        control is a labeled "Got it" button with no such attribute. Left
        undismissed it sits on top of the page and intercepts the next
        click underneath it (e.g. the chat plus-menu button).

        Best-effort transit machinery, same spirit as
        :meth:`dismiss_banner_if_present`: nothing asserts on whether the
        modal was present; this exists so a later click is not intercepted.
        """
        try:
            button = self.PLATFORM_RELEASE_BANNER_CLOSE_BUTTON
            button.wait_for(state="visible", timeout=timeout)
            button.click()
            self.page.wait_for_timeout(300)
            logger.info("Dismissed platform release-notes banner")
        except PlaywrightTimeoutError:
            logger.debug("No platform release-notes banner found to dismiss")

    def dismiss_popups(self) -> None:
        """Dismiss all known popups that may interfere with tests.

        Combines the platform release-notes modal, banner overlay, and NPS
        survey dismissal. Call this before interacting with elements that
        may be covered.

        The release-notes modal is dismissed FIRST — it is a full-screen
        overlay that sits on top of everything else (including the banner
        overlay it can itself reveal once closed), so it must clear before
        the other dismissals have anything to act on.
        """
        self.dismiss_platform_release_banner_if_present()
        self.dismiss_banner_if_present()
        self.dismiss_nps_survey_if_present()

    def capture_requests_matching(self, url_substring: str, method: str | None = None) -> "CapturedRequests":
        """Start capturing network requests whose URL contains *url_substring*.


        Attaches ``page.on("request", ...)`` and ``page.on("response", ...)``
        listeners and returns a ``CapturedRequests`` object (list-like) that is
        populated live as matching requests fire from this point forward.

        **Important:** Call ``.stop()`` when done capturing to remove the event
        listeners and prevent resource leaks. Failing to call ``.stop()`` can
        cause test hangs in subsequent tests.

        Args:
            url_substring: Substring to match against each request's URL
                (e.g. ``"skill/prompt_lib"``).
            method: Optional HTTP method filter (e.g. ``"PATCH"``). When
                omitted, all methods are captured.

        Returns:
            A ``CapturedRequests`` object (behaves like a list of
            ``{"method": str, "url": str, "status": int | None}`` dicts).
            Read it any time to see captured requests; call ``.stop()`` when
            done to remove listeners.

        Example::

            requests = page_obj.capture_requests_matching("/api/users")
            # ... perform actions that trigger requests ...
            assert len(requests) > 0
            requests.stop()  # Clean up listeners
        """
        captured = CapturedRequests()

        def _on_request(request):
            if url_substring not in request.url:
                return
            if method is not None and request.method.upper() != method.upper():
                return
            captured.append({"method": request.method, "url": request.url, "status": None})

        def _on_response(response):
            if url_substring not in response.url:
                return
            if method is not None and response.request.method.upper() != method.upper():
                return
            # Match to the most recent same-URL entry still awaiting a status.
            for entry in reversed(captured):
                if entry["url"] == response.url and entry["status"] is None:
                    entry["status"] = response.status
                    break

        self.page.on("request", _on_request)
        self.page.on("response", _on_response)

        # Store references so stop() can remove them
        captured._page = self.page
        captured._on_request = _on_request
        captured._on_response = _on_response

        logger.debug(
            "Started capturing requests matching %r (method=%s)", url_substring, method
        )
        return captured

    def capture_console_errors(self) -> "CapturedConsoleMessages":
        """Start capturing console error messages.

        Attaches a ``page.on("console", ...)`` listener and returns a
        ``CapturedConsoleMessages`` object (list-like) that is populated live
        as error messages are logged to the console.

        **Important:** Call ``.stop()`` when done capturing to remove the event
        listener and prevent resource leaks. Failing to call ``.stop()`` can
        cause test hangs in subsequent tests.

        Returns:
            A ``CapturedConsoleMessages`` object (behaves like a list of
            console message objects). Read it any time to see captured errors;
            call ``.stop()`` when done to remove the listener.

        Example::

            console_errors = page_obj.capture_console_errors()
            # ... perform actions that might log errors ...
            assert not console_errors, f"Unexpected console errors: {console_errors}"
            console_errors.stop()  # Clean up listener
        """
        captured = CapturedConsoleMessages()

        def _on_console(msg):
            if msg.type == "error":
                captured.append(msg)

        self.page.on("console", _on_console)

        # Store references so stop() can remove them
        captured._page = self.page
        captured._on_console = _on_console

        logger.debug("Started capturing console errors")
        return captured

    def get_clipboard_text(self) -> str:
        """Read text from the system clipboard.

        Uses Playwright's evaluate to access the Clipboard API.
        Requires clipboard permissions to be granted (Playwright handles this automatically).

        Returns:
            Text content from clipboard, or empty string if clipboard is empty or inaccessible.

        Note:
            This reads the actual system clipboard, so it will return whatever
            was last copied, even if it was copied outside the browser.
        """
        try:
            clipboard_text = self.page.evaluate("() => navigator.clipboard.readText()")
            logger.info(f"Read from clipboard: {clipboard_text[:50]}...")
            return clipboard_text
        except Exception as e:
            logger.warning(f"Failed to read clipboard: {e}")
            return ""
