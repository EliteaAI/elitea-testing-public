---
name: Folder dot-menu items have no testid on STAGE2
description: Chat folder dot-menu items (Rename/Delete/etc.) carry no data-testid on STAGE2 release/2.0.9; ChatPage.FOLDER_MENU_RENAME_ITEM is dead
type: reference
---

Verified live 2026-12-03 (ELITEA-2131): folder menuitems print `data-testid=None`. Use role=menuitem + name with `suggested_testid`. `open_folder_rename_editor()` in chat_page.py relies on the dead constant and must be repointed. Confirm checkmark state: `data-disabled` is present and reliable. Playwright MCP chrome is not installed on this host; script Python Playwright instead.
