# ELITEA-5259 — External Chat Sharing admin setting controls Externally (owner + invited Editor)

- **Status:** ready-for-automation (owner/admin half fully executed; Editor half has an open question, see § Blocked Steps)
- **Surface key:** chat-external-sharing-admin
- **Priority:** critical · feature: chat / admin · Target: DEV (`https://dev.elitea.ai`, admin at `/admin/app/features`)
- **Executed:** 2026-12-08, headless Playwright scripts (storage state of the admin test user `autotest_user_admin`), setting toggled and RESTORED to enabled.
- **Source of behaviour:** EliteaUI `origin/main` `chatRights.helpers.js` (`isExternalChatSharingEnabled = chat_sharing.external_enabled !== false`; `getShareAction`: private project -> window only if canShareExternally else none; team project -> window if canManage).

## Preconditions / data
- Acting user = admin test user (Keycloak, Elitea Admin access). Team project `settings.elitea_team_project_id` (DEV 470), Private project `settings.elitea_project_id` (DEV 575). Never hardcode ids.
- Seed via `ConversationAPI(project_id=...)`: C1 in Team project must be **persisted with a message** so the sidebar item exists (blank API-created chats also list in sidebar, confirmed). C2 in Private project via API `create_conversation`. Delete both in `finally`.
- Link L1 created through UI (Share > Externally > Create Link), see handles. A link created on a chat WITHOUT messages leaves `share-generate-link` disabled -> send one message first (e.g. "Reply with the single word OK.", Enter, wait generation).
- **Setting restore is mandatory**: the test must always end with the switch ON (try/finally calling the toggle again). Platform-wide switch: run serial, never xdist.

## Handles (verified on DEV 2026-12-08)
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `[data-testid="chat-sharing-external-switch"]` (on the MUI switchBase span; the checkbox is its child `input[role=switch]`, aria-label "Enable External Chat Sharing"; state = `input.checked` / class `Mui-checked`) | - | testid on DEV ✓ |
| 1 | `sidebar-features-item` (admin Features sidebar) | - | testid on DEV ✓ |
| 2 | "Chat Sharing" accordion header on `/admin/app/features`: `get_by_text("Chat Sharing", exact=True)`; click expands it (hint text "Control how chats can be shared..."); no testid | `admin-features-chat-sharing-section` | ladder — no testid on DEV; unique on page |
| 2 | admin Save: `get_by_role("button", name="Save")` ; success text "Configuration saved successfully" | `admin-features-save-button` | ladder — no testid on DEV |
| 1 | `chat-conversation-item-{id}`, `conversation-menu-menu-button` (hover item, click via JS as existing `open_conversation_menu`), `chat-conversation-menu-share-menuitem` | - | testid on DEV ✓ (existing ChatPage constants) |
| 1 | `share-modal`, `share-chat-name`, `share-tab-team`, `share-tab-externally`, `share-tab-externally-count`, `share-generate-link`, `share-create-link`, `share-close`, `share-close-button`, `share-cancel`, `share-save`, `share-access-row`, `share-search`, `share-dropdown-row`, `share-add` | - | testid on DEV ✓ |
| 1 | public page: no testids; assert via `get_by_text("Read only")` / URL `/app/shared/chat/<token>` | `shared-chat-readonly-badge` | ladder — header text "Shared chat · Read only · Expires ..." |

Token for L1: POST `/api/v2/elitea_core/shared_chat_links/prompt_lib/<pid>/<conv>` returns `{token,...}` — capture with `page.expect_response`; public URL = `{app_base_url}/shared/chat/<token>` (open in a fresh `browser.new_context()` = not logged in).
Admin save endpoint family: `GET /api/v2/admin/plugin_config_values/administration/chat_sharing`.
`window.elitea_ui_config.chat_sharing` is NOT exposed on window in a fresh page (None) - do not assert on it; assert on UI.

## Observed behaviour (live)
| State | Team chat C1 (owner) | Private chat C2 (owner) |
|---|---|---|
| Setting ON (default, `external_enabled` true) | Share menu item present; modal has tabs `share-tab-team` + `share-tab-externally`; footer Cancel/Save | Share item present; modal has NO tabs, links-only form ("Create link / What to include / Link expiration / Password (optional)", `share-generate-link`) |
| Setting OFF (after Save, toast "Configuration saved successfully") | Share item present; modal has NO `share-tab-*` (only `share-search`, `share-access-row`, `share-save`) - Team sharing intact | Share menu item **absent** (7 menu items minus share) |
| L1 opened anonymously (fresh context) ON and OFF | opens read-only: "Shared chat · Read only · Expires ..." and messages both times | n/a |
Config takes effect after page reload of the chat app (new page load read `external_enabled:false`); the existing logged-in page needs `goto` again.

## Steps (executable form)
1. Admin `/admin/app/features` > expand Chat Sharing > assert `chat-sharing-external-switch input` checked. **Pre-state assert; if OFF at start, fail clearly (shared env) / or set ON and note.**
2. [Owner portion, executed] C1: Share > Externally tab visible; Create Link -> `share-tab-externally-count` = 1 and list shows "Active links – 1"; capture token (L1).
   **[Editor portion NOT executed]** see Blocked Steps.
3. Admin: toggle switch OFF, Save, assert toast "Configuration saved successfully" and switch unchecked.
4. Reload chat app. C1: open Share -> `share-tab-externally` count 0 and `share-tab-team` count 0 (no tabs at all); `share-search` visible; add a member via existing `share_modal_add_user` + `share-save` -> toast "Access updated" (behaviour of 2167; Save on add not re-executed here, flow reused from ELITEA-2167 AFS - verify on implement).
5. Switch to Private project; C2: open conversation menu -> `chat-conversation-menu-share-menuitem` count 0.
6. New `browser.new_context()` (no storage state): goto `{app_base_url}/shared/chat/<L1 token>` -> "Read only" text visible and the first message text visible.
7. Admin: toggle ON, Save; reload. C1 Share -> `share-tab-externally` visible; C2 menu -> share item present. (Editor-side re-check: blocked.)
Cleanup (finally): ensure switch ON, revoke nothing needed (deleting conversation removes links), delete C1/C2.

## Coverage Map
| Case element | Expected | Covered by | Disposition |
|---|---|---|---|
| Step 1 default enabled | switch on | step 1 | covered |
| Step 2 Editor opens Share>Externally, sees L1, creates a link | L1 listed + new link | owner half only | **blocked** (no second user with Editor role in `.env`: `test_user_b_email` empty; see Blocked Steps) |
| Step 3 disable + saved | saved | step 3 | covered |
| Step 4 owner: no Externally; Team add+Save works | no tab; add works | step 4 | covered (tab absence observed; Save reused from 2167) |
| Step 5 Private: Share not shown | no menu item | step 5 | covered |
| Step 6 L1 anonymous read-only | opens | step 6 | covered (also verified for OFF state) |
| Step 7 re-enable: Externally back for A and E; Share back on C2 | back | step 7 | covered for owner; Editor blocked |
| Axis 2 extra | share modal Team-tab-less state asserts `share-search` present | step 4 | grounded: proves Team sharing unbroken |

## Blocked Steps / Questions
- **Editor (User E)**: needs a second Keycloak user that is a member of the Team project with a role carrying `models.chat.conversations.manage_shared` (Editor) and is added as a participant of C1 by User A. Not available: `TEST_USER_B_*` unset on DEV, only `autotest_user_admin` exists. Also how to grant the Editor project role in the API is unverified. Recommendation: implement the owner/admin half (this AFS); implementer asks the lead whether a user-E credential can be provisioned, else the Editor assertions go to a follow-up. Do NOT mask with skip inside the spec for the covered half.
- Admin test user is also the platform admin; cases says "User A owns C1" - same user is used as owner and admin (single-session toggle in a second page of one context works, confirmed).

## Findings
- No product defect observed. Case text says "Share is not shown" for C2: confirmed absent. Case text step 4 says "No Externally tab": confirmed - and in fact no tabs at all (single Team view).
- Neighbours checked (not coverage): ELITEA-2167/2168 specs (`tests/ui/chat/test_team_chat_share_*`) drive Share modal Team tab only; `test_chat_export_menu_option.py:114` opens Share modal and closes. Nothing asserts the Externally tab/admin setting -> not already-covered.
- Reuse: `ChatPage.share_*` fields, `get_conversation_menu_item("share")`, `switch_project`. New page object needed for admin Features page (no existing: `admin_users_page.py`/`guardrails_admin_page.py` are siblings; admin URL pattern `{elitea_url}/admin/app/...`).
