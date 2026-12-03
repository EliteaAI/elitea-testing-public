# Test Case: Catalog — Create new conversation by clicking a conversation starter in the agent modal

## Metadata
- **TMS ID**: ELITEA-2093
- **Priority**: l2 (case `priority: high`)
- **Target**: STAGE2 (`https://stage2.elitea.ai/app`), analysed 2026-12-03 via scripted python-playwright probes (Playwright MCP chrome binary missing on host; storage state refreshed)
- **Analyst**: qa-engineer, analyst slot
- **Status**: **ready-for-automation** — all 8 steps executed live (with a substitute agent, see Drift #1); no product defect.
- **Neighbour check**: `test_agent_hub_start_chat_no_starters_agent_reply_autoname.py` (ELITEA-2092) is the pattern to copy (same Catalog -> modal -> chat -> reply -> auto-name chain, cleanup, `AgentHubPage`/`ChatPage`). Its no-starters agent and "Start Chat" button are the OPPOSITE branch: this case never clicks Start Chat; it clicks a starter item inside the modal. ELITEA-2369 (`test-specs/agent-hub/..._ELITEA-2369.md`) covers the "Start Chat" then tile-click route, not modal-starter-click. Not coverage -> fresh spec (could live beside ELITEA-2092 in `tests/ui/agent_hub/`).

## Preconditions
- Logged in (auth_state). **Private project** (default; STAGE2 project 100, DEV 575 — never hardcode, `settings.elitea_project_id`).
- A Catalog agent with >=1 conversation starter exists (resolved at run time, Drift #1).

## Live drift vs case text (clarifications, not defects)
1. **"Assistant for ELITEA Documentation" / starter "Tell me about Elitea" do not exist on STAGE2** (search "Assistant", "ELITEA", "Elitea Doc", "Docs" and a full Discover scroll: none; earlier AFS saw that agent on DEV/local). Resolve at run time from candidates with starters, observed on STAGE2: `Code Review Assistant` (card id 10; 2 starters: "Please review PR #37 in the backend repo and let me know if it’s ready to merge." / "Can you summarize the key changes and risks in this pull request?"), `Business Analyst` (4), `API Testing Buddy` (4). Implementer: iterate candidates, open modal, pick the first with `get_modal_starter_items().count() >= 1`, click the FIRST starter and capture its text at run time (never hardcode "Tell me about Elitea"). Starter text contains curly apostrophes — capture, don't retype.
2. Section header reads "CHAT STARTERS" not "CONVERSATION STARTERS" (#1042, tracked).
3. Case step 6 says "all three starter prompts": count is agent-specific (2 for Code Review Assistant). Assert tile count == modal starter count and the clicked text among the tiles, not "3".
4. Sidebar nav: Explore > Agents > Discover (`/agents/discover`), not a "Catalog" sidebar item (see ELITEA-2092 steps for the working path).
5. After the starter click, the composer is a blank new chat (`/app/chat`, no id) — send creates `/chat/{id}`.

## Steps (live-observed, Code Review Assistant)
1. Navigate: `chat.navigate_to_chat()`, `dismiss_platform_banner_dialog()`, `sidebar_explore_button` -> `sidebar_explore_agents_item` -> `hub.agents_mode_discover`; `hub.wait_for_any_agent_card()`. URL `/agents/discover`. (Platform banner may intercept clicks on a fresh session — dismiss first; confirmed it blocked a card click in one probe.)
2. `hub.open_agent_by_name(name)` -> modal opens; wait for modal content (see #1043: not relevant here since Start Chat is not clicked, but starters render once `agentDetails` loads — wait via `expect(hub.modal_chat_starters_section)` visible + item count).
3. `hub.modal_chat_starters_section` visible; `hub.get_modal_starter_items()` (`catalog-agent-modal-starter-item`) count >= 1, each with non-empty text (observed 2/4/4).
4. Click the first starter item: modal closes (`[role=dialog]` count 0, starters section absent), URL `/app/chat` (no id), `chat.new_conversation_greeting` area shown.
5. `chat.message_input` (`chat-message-input`, textarea) `input_value()` == clicked starter text exactly (observed). A second textarea with value "x" exists (hidden sizer) — always use the testid.
6. Agent chip: `chat.switch_participant_button` (`chat-switch-participant-button`) contains agent name (observed "Code Review Assistant"); `chat.chat_version_selector_trigger` text matches `v\d+` case-insensitive (observed "V1.2" — upper-case V in this agent; ELITEA-2092 regex used `v\d+`; use `(?i)`). Starter tiles: `[data-testid="chat-conversation-starter-tile"]` (existing `ChatPage.CHAT_STARTER_TILE`, ~line 851/2524) count == modal starter count, texts equal the modal's.
7. `chat.send_button` (`chat-send-button`, present because input non-empty) click -> URL `/chat/\d+` (initially `?name=New+Chat`); user message item contains the starter text; AI reply arrives (`wait_for_ai_response`, 2 `chat-message-item`; AI item text starts "<agent> to ..." with "Thought for N secs" and tool chips — assert non-empty reply and contains agent name as ELITEA-2092 does). Input cleared.
8. Sidebar: `chat.get_conversation_item(conv_id)` visible inside Today (`chat-conversation-group-header-today`, `is_conversation_group_visible("today")`); "Naming" placeholder text present at poll 0 right after send (body-text poll), then row title becomes AI-derived ("Review #37 backend repo and"). Per ELITEA-2092 precedent the placeholder is transient: assert final title via `chat.wait_for_naming_label_to_resolve()` + row not containing "Naming"/"New Chat"; optionally best-effort catch of "Naming" is NOT a hard assert (flaky window).

Console: 0 app errors apart from image CSP violations for `stage.elitea.ai` default icons (env noise, pre-existing). No 4xx/5xx observed.

## Coverage Map
| Case element | Expected | AFS step | Asserted where | Disposition |
|---|---|---|---|---|
| 1 Navigate to Catalog | Catalog opens | 1 | URL + agent card visible | asserted (nav path drift #4) |
| 2 Click agent card w/ starters | Modal opens | 2 | modal agent name / section | asserted (agent substitute #1) |
| 3 Starters section with clickable buttons | Buttons visible | 3 | section + item count>=1 | asserted (label drift #2) |
| 4 Click starter | Modal closes, chat opens with agent | 4 | dialog gone, URL /chat | asserted |
| 5 Starter text pre-populated | In input | 5 | input_value == starter | asserted |
| 6 Agent name+version in input bar, starters shown as suggestions | Chip + tiles | 6 | chip texts, tile count == modal count | asserted (count drift #3) |
| 7 Send | Sent; agent responds | 7 | URL id, user msg text, non-empty AI reply | asserted |
| 8 New entry in Today, "Naming…" -> title | Auto-named | 8 | Today group, row, no Naming/New Chat | asserted (placeholder not hard-asserted: transient) |
Axis 2: input cleared after send; modal closed after starter click (negative of Start Chat route).

## Handles
| Element | Rung | Handle | Provenance |
|---|---|---|---|
| Agent card | 1 | `catalog-agent-card-{id}` / `hub.open_agent_by_name` | testid on STAGE2 ✓ |
| Modal starters section / item | 1 | `catalog-agent-modal-chat-starters-section`, `catalog-agent-modal-starter-item` (`MODAL_STARTER_ITEM`) | testid ✓ (live) |
| Search | 1 | `catalog-search-input` (the testid is on the input itself) | testid ✓ |
| Composer input | 1 | `chat-message-input` | testid ✓ |
| Agent chip / version | 1 | `chat-switch-participant-button`, `chat-version-selector-trigger` | testid ✓ |
| Starter tile | 1 | `chat-conversation-starter-tile` | testid ✓ |
| Send | 1 | `chat-send-button` | testid ✓ |
| Conversation row / Today group | 1 | `chat-conversation-item-{id}`, `chat-conversation-group-header-today` | testid ✓ |

## Cleanup
Delete the created conversation in `finally` via `conversation_api.delete_conversation(conv_id)` (probe cleanup returned 204). Probe conversation 423 already deleted.
