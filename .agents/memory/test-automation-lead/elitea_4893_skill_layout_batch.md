---
name: ELITEA-4893 batch (2026-12-08)
description: skill layout case landed; workflow haiku dispatches 403, MCP Chrome missing
type: project
---
- batch-build workflow's triage/report agents (haiku) fail 403 "team not allowed" → workflow returns report_written:false, outcome "blocked" even though unit built. Lead classified manually, ran static review + fix + merge + 3x gate by hand, wrote report.json myself.
- Playwright MCP Chrome missing at /opt/google/chrome; analysts use scripted venv chromium with target storage state.
- ruff not installed in .venv; check E501 by awk length>120 on added lines.
