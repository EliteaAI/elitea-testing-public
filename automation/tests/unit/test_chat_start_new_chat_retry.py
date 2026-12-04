"""Regression: ChatPage.start_new_chat re-clicks when a late auto-open lands the URL on /chat/<id>."""
from unittest.mock import MagicMock

import pytest
from pages import chat_page as cp


class _FakeExpect:
    """expect() stand-in whose URL assertion fails until the 2nd click."""

    def __init__(self, state):
        self.state = state

    def __call__(self, target):
        state = self.state
        m = MagicMock()
        if target is state["page"]:
            def to_have_url(*a, **k):
                if state["clicks"] < state["good_click"]:
                    raise AssertionError("URL moved to /chat/1321")
            m.to_have_url.side_effect = to_have_url
        return m


def _build(good_click):
    state = {"clicks": 0, "good_click": good_click, "page": MagicMock()}
    class _Chat(cp.ChatPage):
        new_conversation_greeting = MagicMock()
        message_input = MagicMock()

        def wait_for_network(self, timeout=0):
            pass

        def click_new_chat(self, timeout=0):
            state["clicks"] += 1

    chat = _Chat.__new__(_Chat)
    chat.page = state["page"]
    return chat, state


def test_start_new_chat_reclicks_after_late_auto_open(monkeypatch):
    chat, state = _build(good_click=2)
    monkeypatch.setattr(cp, "expect", _FakeExpect(state))
    chat.start_new_chat()
    assert state["clicks"] == 2


def test_start_new_chat_fails_loudly_when_url_never_settles(monkeypatch):
    chat, state = _build(good_click=99)
    monkeypatch.setattr(cp, "expect", _FakeExpect(state))
    with pytest.raises(AssertionError):
        chat.start_new_chat()
    assert state["clicks"] == 3
