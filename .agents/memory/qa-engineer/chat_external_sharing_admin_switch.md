---
name: chat_external_sharing_admin_switch
description: Admin Features>Chat Sharing switch (chat-sharing-external-switch) hides Externally tab/Private Share item; platform-wide, restore after test
type: reference
---

DEV admin `/admin/app/features` > Chat Sharing > `chat-sharing-external-switch`; Save role button. OFF removes Externally tab in Team chats and the Share menu item in Private chats; old links stay readable at `/app/shared/chat/<token>`. Platform-wide: always restore ON in finally, run serial. No Editor-role second user is provisioned on DEV (TEST_USER_B unset). Detail: test-specs/chat-interface/_surface.md (ELITEA-5259).
