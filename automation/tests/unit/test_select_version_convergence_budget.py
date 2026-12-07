"""Regression: select_version_by_name convergence waits must not shrink with a short per-element timeout."""
from unittest.mock import MagicMock

from pages.agent_detail_page import AgentDetailPage


def _page_obj():
    obj = object.__new__(AgentDetailPage)
    obj.page = MagicMock()
    obj.open_version_selector = MagicMock()
    obj.get_version_id = MagicMock(return_value="42")
    return obj


def _convergence_timeouts(obj):
    return [c.kwargs["timeout"] for c in obj.page.wait_for_function.call_args_list]


def test_convergence_budget_independent_of_short_timeout():
    obj = _page_obj()
    obj.select_version_by_name("v", timeout=10_000, convergence_timeout=15_000)
    assert _convergence_timeouts(obj) == [15_000, 15_000]


def test_default_behaviour_unchanged():
    obj = _page_obj()
    obj.select_version_by_name("v", timeout=10_000)
    assert _convergence_timeouts(obj) == [10_000, 10_000]


def test_failed_convergence_reloads_to_reissue_detail_get_then_recovers():
    obj = _page_obj()
    # attempt 1: pre-reload wait times out (throttled GET); attempt 2 converges.
    obj.page.wait_for_function.side_effect = [TimeoutError("429"), None, None]
    assert obj.select_version_by_name("v", attempts=3) == "42"
    # attempt 2 starts with a reload (re-issues the GET), plus the belt-and-braces one.
    assert obj.page.reload.call_count == 2
    obj.page.remove_listener.assert_called_once()


def test_exhausted_attempts_report_failed_responses():
    import pytest

    obj = _page_obj()
    obj.page.wait_for_function.side_effect = TimeoutError("never")
    with pytest.raises(AssertionError, match="failed responses seen"):
        obj.select_version_by_name("v", attempts=2)
