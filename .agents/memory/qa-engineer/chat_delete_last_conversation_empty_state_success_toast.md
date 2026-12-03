---
name: chat delete last conversation empty state and success toast
description: Deleting the only chat resets URL to /chat, shows greeting (logo img no testid), and a SUCCESS toast appears; case "no toasts" must be read as no error toasts
type: project
---

STAGE2 (2026-12-03, ELITEA-2117): after deleting the last conversation the list and date groups are gone, `chat-new-conversation-greeting` shows, composer + `sidebar-new-chat-button` stay enabled, URL = `/app/chat`. A success toast "The {name} chat has been successfully deleted." always shows, so "no error banners or toast messages" must assert no `toast-alert[data-severity=error]`. The welcome logo is an `img` inside the greeting with env-specific alt (no testid). Playwright MCP chrome is absent on this host; use python-playwright headless probes with `.playwright-mcp/target-storage-state.json` (`c.request.post` reuses cookies for API setup).
