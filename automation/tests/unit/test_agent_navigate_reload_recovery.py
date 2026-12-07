"""Regression: AgentDetailPage.navigate reloads when the first agent GET errors (terminal error screen)."""
from unittest.mock import MagicMock, PropertyMock, patch

from pages.agent_detail_page import AgentDetailPage


def _run(info_side_effect):
    obj = object.__new__(AgentDetailPage)
    obj.page = MagicMock()
    obj.wait_for_page_load = MagicMock()
    info = MagicMock()
    info.wait_for.side_effect = info_side_effect
    err = MagicMock()
    err.count.return_value = 1
    with patch.object(AgentDetailPage, "information_section", new_callable=PropertyMock, return_value=info), \
            patch.object(AgentDetailPage, "load_error_message", new_callable=PropertyMock, return_value=err):
        obj.wait_for_page_load_with_reload()
    return obj


def test_reloads_after_failed_first_load_then_succeeds():
    obj = _run([TimeoutError("err screen"), None])
    obj.page.reload.assert_called_once_with(wait_until="domcontentloaded")
    obj.wait_for_page_load.assert_called_once()


def test_no_reload_when_first_load_ok():
    obj = _run([None])
    obj.page.reload.assert_not_called()


def test_reload_budget_is_bounded_then_full_wait_decides():
    obj = _run(TimeoutError("always"))
    assert obj.page.reload.call_count == 2
    obj.wait_for_page_load.assert_called_once()
