---
name: CodeMirror instructions editor list auto-continue
description: Typing markdown lists into agent/skill Instructions editor via type()/press_sequentially corrupts lists; use keyboard.insert_text
type: reference
---

Agent and skill Instructions editors are CodeMirror (markdown mode) and auto-continue lists on Enter, so `press_sequentially` produces `2. 2. Second rule` / `- - item`. Click the editor, then `page.keyboard.insert_text(md)`. Also: when the Playwright MCP Chrome is missing, use repo Python Playwright with `.playwright-mcp/target-storage-state.json` and dismiss `platform-banner-close` first.
