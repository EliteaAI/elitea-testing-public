---
name: chat_share_modal_users_dropdown_stage2
description: STAGE2 chat Invite Users = Share Chat modal (share-* testids); Users dropdown chat-users-mention-*; NPS overlay blocks send button
type: reference
---

On STAGE2 (release/2.0.9) plus menu "Invite Users" opens a "Share Chat" modal: pick rows (`share-dropdown-row`), click `share-add`, then `share-done`. The legacy `add-users-*` handles in ChatPage are stale. The Users card is `chat-users-access-collapsed-button`; its dropdown rows `chat-users-mention-user` insert `@Name ` into the composer. The NPS survey widget intercepts `chat-send-button` clicks - send via Enter. Details: test-specs/chat-interface/_surface.md (ELITEA-2174 section).
