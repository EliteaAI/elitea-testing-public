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
