---
name: Share Chat modal on existing team conversation quirks
description: ELITEA-2167 Share icon hover-reveal, modal stays open after Save, sidebar multi-user icon stale until reload
type: project
---

- `chat-users-access-share` is width-collapsed until the Users card is hovered; hover `users_access_card` first (ChatPage.open_share_modal_from_users_card).
- After Save the modal stays open; close with x (no unsaved warning). Cancel/x with pending adds -> dialog with "Leave" (role=button name=Leave).
- `conversation-multi-user-icon` data-has-icon stays "false" after Save/send until page reload.
- `chat-users-access-collapsed-badge` only renders with participants panel collapsed.
