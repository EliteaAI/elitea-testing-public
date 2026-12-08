---
name: Admin setting toggle specs - reload via goto, new Team chat id from URL
description: Platform-wide admin switch specs (ELITEA-5259) - navigate_to_chat skips goto on a chat URL; new chat id appears in URL only after first send
type: feedback
---

- `ChatPage.navigate_to_chat()` is a no-op when already on a `/chat` URL, so it does NOT reload admin config; use `page.goto(f"{settings.app_base_url}/chat/<id>")` + `wait_for_page_load()`.
- New chat: URL is `/chat?create=1` until first send, then `/chat/<id>?name=...`; wait for generation, then `get_current_conversation_id()` (a list-diff via API found nothing).
- Admin Features: `AdminFeaturesPage.set_external_sharing(bool)`; save alert is role=alert with no accessible name (xpath on text). Always restore ON in `finally`.
- Externally tab with zero links shows the form directly; no Create Link click.
