"""Regression: the zip export/import spec must load agent pages via the load-error-recovering wait."""
import re
from pathlib import Path

SPEC = Path(__file__).parent.parent / "ui" / "agents" / "test_agent_file_skill_zip_export_import.py"


def test_agent_detail_loads_use_reload_recovery():
    src = SPEC.read_text()
    assert not re.search(r"agent_detail\.wait_for_page_load\(", src), (
        "agent_detail.wait_for_page_load after navigation skips 'Failed to load data' recovery; "
        "use wait_for_page_load_with_reload"
    )
    assert "agent_detail.wait_for_page_load_with_reload(" in src
