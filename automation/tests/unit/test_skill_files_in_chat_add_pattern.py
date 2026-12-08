"""Regression: the add-step pattern in the skill-files-in-chat spec must not match the 5 in 42.5."""
import re

from tests.ui.skills.test_skill_files_in_chat import ADD_RESULT_PATTERN


def test_pattern_rejects_csv_total_only():
    assert not re.search(ADD_RESULT_PATTERN, "The CSV total is 42.5")


def test_pattern_accepts_sum_forms():
    assert re.search(ADD_RESULT_PATTERN, "2 + 3 = 5")
    assert re.search(ADD_RESULT_PATTERN, "Total 42.5 and sum 5.")
    assert re.search(ADD_RESULT_PATTERN, "combined 47.5")
