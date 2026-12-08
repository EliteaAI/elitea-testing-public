"""Pins ``SkillDetailPage.wait_instructions_decorated`` (ELITEA-4894 stabilize round 1).

The Instructions CodeMirror decorations are built once per plugin instance, so the Files-tab spec must wait for
the file-link mark before asserting the highlighted mention lines. Guard that the wait exists, is used by the
spec before both mention-line checks, and builds no locator in its body.
"""

import inspect
import re

from pages.skill_detail_page import SkillDetailPage
from tests.ui.skills import test_skill_files_tab as spec


def test_wait_helper_uses_declared_locators_only():
    source = inspect.getsource(SkillDetailPage.wait_instructions_decorated)
    assert "FILE_LINK.within(self.instructions_pane)" in source
    assert "expect(" in source and "not_to_have_count(0" in source
    assert "page.locator" not in source and "sleep" not in source


def test_spec_waits_for_decoration_before_each_mention_assertion():
    source = inspect.getsource(spec)
    for target in ("GUIDE", "RUN"):
        pattern = (
            rf"wait_instructions_decorated\({target}, timeout=UI_ELEMENT_TIMEOUT\)"
            r"\n\s+mentions = detail\.MENTION_LINE"
        )
        assert re.search(pattern, source), f"no decoration wait before the {target} mention-line check"
