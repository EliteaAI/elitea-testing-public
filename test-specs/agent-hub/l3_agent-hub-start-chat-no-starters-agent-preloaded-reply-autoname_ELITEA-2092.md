# Test Case: Create New Conversation via Agents Discover — Start Conversation (agent with no conversation starters)

## Metadata
- **TMS ID**: ELITEA-2092
- **Priority**: l3 (case priority: high) · module chat-interface
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`), `${TEST_USER}` (autotest_user_admin), Private project; scripted Playwright (installed Chromium; the MCP's Chrome binary is missing on this host — no product impact)
- **Status**: **ready-for-automation** (with two case-text drifts and one data drift, see Clarifications)
- **Surface key**: `agent-hub-start-chat`
- **Neighbour reuse**: sibling `ELITEA-2368` (`test-specs/agent-hub/l3_..._no-starters_ELITEA-2368.md`, spec not yet on origin/main as a covering spec for THIS observable — it asserts the same Discover->Start Chat->send flow but its own AFS targets a different expected set: context budget, participants panel, 16 steps). Not `already-covered`/`extend-existing`: no merged spec asserts the agent chip (name+version), respondent name, or sidebar auto-name for a no-starters agent. `test_agent_hub_start_conversation_creates_new_chat.py` (ELITEA-2360) proves only modal -> `/chat` + greeting. Reuse `AgentHubPage` + `ChatPage` as-is. Auto-name assertion pattern: `test_chat_private_project_new_conversation_default_llm.py:78-86` (ELITEA-2090).

## Coverage Map
| Case element | Expected | Covered by | Disposition |
|---|---|---|---|
| Precond: logged in, Private project | — | `auth_state` fixture; project selector default "Private" | setup |
| 1 Navigate to Agents Discover from sidebar | Agents page opens | `sidebar-explore` -> `sidebar-explore-agents` (lands `/agents/all`) -> `agents-mode-discover` (`/agents/discover`, cards render) — OR `AgentHubPage.navigate()` (`/elitea-catalog`) as transit | covered; see Clarification C3 |
| 2 Click card w/o starters | Detail modal opens | `AgentHubPage.open_agent_by_name(name)` | covered |
| 3 CONVERSATION STARTERS: "No predefined … " | No starter buttons | `modal_chat_starters_section` text contains "No predefined chat starters" AND `catalog-agent-modal-starter-item` count == 0 | covered (copy drift C2) |
| 4 Click Start conversation | Modal closes, chat opens w/ agent preloaded | `AgentHubPage.click_start_chat()` (owns the #1043 wait); modal count 0; URL `/chat`; greeting visible | covered (label drift C1) |
| 5 Input bar shows agent name + version + × | Agent chip | `chat-switch-participant-button` text == agent name; `chat-version-selector-trigger` text `v<N>`; × — see C4 | covered, × not observed |
| 6 Send "hi" | Agent responds; agent name as respondent | `chat-message-input` type + `chat-send-button`; AI message header names the agent | covered |
| 7 Sidebar entry in Today, "Naming…" -> title | Auto-named | `chat-conversation-item-{id}` under `chat-conversation-group-header-today`; title not "Naming" and non-empty | covered; Naming placeholder is too transient to assert (C5) |
Axis 2 (extra): zero console errors (CSP image warnings excluded), zero 4xx/5xx — grounded: observed clean live; siblings assert it.

## Handles Reference (all verified live on STAGE2)
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `sidebar-explore`, `sidebar-explore-agents` | — | testid on STAGE2 ✓ (menu items; note `sidebar-explore-applications/-skills` hrefs are onboarding links) |
| 1 | `agents-mode-discover` | — | testid on STAGE2 ✓ |
| 1 | `catalog-agent-card-*` (filter by name via `AgentHubPage.get_agent_card`) | — | testid on STAGE2 ✓ (24 cards) |
| 1 | `catalog-agent-modal`, `-agent-name`, `-chat-starters-section`, `-starter-item`, `-start-chat-button`, `-close-button` | — | testid on STAGE2 ✓ (all already in `AgentHubPage`) |
| 1 | `chat-new-conversation-greeting`, `chat-switch-participant-button` (aria-label "Switch Agent"), `chat-version-selector-trigger`, `chat-participant-settings-button`, `chat-conversation-starter-tile` (count 0 for this agent) | — | testid on STAGE2 ✓ |
| 1 | `chat-message-input`, `chat-send-button`, `chat-message-item`, `chat-answer-thought-accordion`, `chat-answer-model-chip` | — | testid on STAGE2 ✓ |
| 1 | `sidebar-toggle` (aria-label "Collapse sidebar"/expand), `chat-conversation-group-header-today`, `chat-conversation-item-{id}` | — | testid on STAGE2 ✓ |
| ? | Respondent name in AI message header ("Prompt creator engineer to Message") | `chat-message-sender-name` | NO testid seen on `chat-message-item`; implementer: check existing ChatPage message-author API (`get_last_message_text` scope) or use `chat-switch-participant-button` / participants badge; if none, ladder text-within-`chat-message-item` with hint |

## Test Data
- Agent: **"Prompt creator engineer"** (public agent on Discover, 0 starters, STAGE2). Also 0-starter on STAGE2: "Agent For Vahe", "test", "PSY". Case's "Business Analyst" HAS 4 starters here (v1.0) -> do NOT use it. Cross-env portability: implementer should resolve the agent at run time (first card whose modal shows 0 starter items) with this name as preferred, and log which was used.
- Message: "hi". Reply observed in ~2.4s ("Hi! How can I help you today?"). Chip showed `v3`.
- Cleanup: `ConversationAPI.delete_conversation(id)` in `finally` (id from `/chat/{id}`). URL after send: `/chat/{id}?name=HI+Chat`.

## Observations (live)
- Modal: starters section text "CHAT STARTERS | No predefined chat starters – just type your request to begin."; 0 items; button text "Start Chat".
- After click: modal removed, URL `/chat`, greeting "Hello, autotest_user_admin!" + welcome message; chip "Prompt creator engineer | v3"; 0 starter tiles.
- Send: URL -> `/chat/{id}`; message list shows user "hi" then agent answer with header "Prompt creator engineer to Message", Thought accordion + model chip (Bedrock-GPT-5.6-Luna).
- Sidebar (must be expanded: in a conversation the sidebar can be COLLAPSED — click `sidebar-toggle`; list absent from DOM otherwise): `chat-conversation-item-{id}` text "HI Chat" within group `today` at first poll (0.5s) — "Naming" not observed.
- Console: only CSP image-blocked warnings (`stage.elitea.ai` icons; ignore as sibling specs do, cf. #2537); no 4xx/5xx.

## Clarifications (case-text drift, not defects)
- C1 "Start conversation" -> live "Start Chat" (tracked #1042).
- C2 "No predefined conversation starters — just type your request to begin" -> live "No predefined chat starters – just type your request to begin." (header "CHAT STARTERS").
- C3 Sidebar item is "Explore" -> submenu Agents -> toggle "Discover".
- C4 Chip: live shows name + version (`v3`) as two controls; an "×" removal button was not found in the chip row (only settings/switch/version controls). Assert name+version; do not assert ×. Raised as a question for the lead.
- C5 "Naming…" placeholder resolves within <0.5s here; assert final state only (title non-empty, not "Naming"/"New Chat"), using `wait_for_naming_label_to_resolve` as a tolerant wait.
- C6 Agent "Business Analyst v2.1" in case vs 4 starters / v1.0 live: data drift; use a no-starter agent.

## Known Defects
None new. (#1043 Start Chat early-click is handled inside `click_start_chat()`.)

## ADJUST 2026-12-23 (target DEV, https://dev.elitea.ai) — spec red on DEV, case text now matches the product
Executed live (scripted Chromium, auth state): Discover -> "Business Analyst" card -> modal "CHAT STARTERS / No predefined chat starters - just type your request to begin.", 0 `catalog-agent-modal-starter-item` -> Start Chat -> `/chat`, chip `Business Analyst` + `v2.1` (exactly as the case) -> no x/remove control in chip (C4 stands) -> "hi" -> `/chat/{id}`, 2 `chat-message-item`, AI header "Business Analyst to Message" -> sidebar row `chat-conversation-item-{id}` = "HI Chat" (sidebar collapsed, toggle needed). Console: only the GTM CSP error, no 4xx/5xx.
Failure of the merged spec on DEV: `NO_STARTERS_CANDIDATES` contains "test"; `get_agent_card("test")` is a substring `has_text` match, so it opens "Pytest: Quality Agent" (modal name != "test") -> `expect(modal_agent_name).to_have_text(agent_name)` fails. The first candidates (STAGE2 data) are absent on DEV.
Required change (spec/data only, no new handles):
1. Preferred agent = **"Business Analyst"** (case's own data; 0 starters, v2.1 on DEV). Put it first in the candidate list; keep the run-time fallback to any other 0-starter agent.
2. Match candidate cards by EXACT name (e.g. compare the opened modal's `catalog-agent-modal-agent-name` text to the candidate; if it differs, close modal and continue) - never trust a substring card filter. Note DEV lists duplicate cards named "Business Analyst" (x2) and "Pytest: Quality Agent" (x2): `.first` is fine, all copies showed 0 starters.
3. Drop the STAGE2-only names ("Prompt creator engineer", "Agent For Vahe", "PSY", "test") or keep as later fallbacks; DEV 0-starter agents seen: Business Analyst, Reflexion, Pytest: Quality Agent, AB test, Elitea Feature Story Generator, User Story Creator, QA5-team, Sample Agent -webhook, test var.
4. Banner dialog "Got it" must be dismissed before clicking cards (spec already calls `dismiss_platform_banner_dialog` on /chat; keep it before navigating to Discover).
Assertions unchanged in strength. Status: ready-for-automation (adjust of the merged spec).
