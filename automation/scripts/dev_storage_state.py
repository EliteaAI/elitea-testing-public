#!/usr/bin/env python3
"""Alias of ``scripts/storage_state.py`` (renamed: the target env is no longer always DEV).

Kept so older docs, memories and sessions keep working. Usage (from automation/):
    ../.venv/bin/python scripts/dev_storage_state.py [--out PATH]
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from storage_state import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
