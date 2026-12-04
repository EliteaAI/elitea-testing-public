# Test Case: Chat – Private Project – Create New Conversation and Add Agent via Create New Agent Canvas

## Metadata
- **TMS ID**: ELITEA-2166
- **Priority**: l2 (case: high)
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`), project "Private" (id 100), re-analysed live 2026-12-04. This AFS **supersedes** the 2026-07 localhost/testid-only version (spec was merged in d7bd0915, then removed by 3fcc1478 "unstable UI tests" — no covering spec exists on main).
- **Status**: **ready-for-automation** — all 10 steps executed live on STAGE2, all green, no defect observed.
- **Browser tool**: Playwright MCP chrome binary missing on host; scripted python-playwright probe with `.playwright-mcp/target-storage-state.json`.

## Preconditions
- Logged in as `${TEST_USER}`; **Private** project is the active project on STAGE2 (page title `Chat - Private`, project-selector text `Private`). Still assert via `ChatPage.get_selected_project_text()`; switch with `switch_project(settings.elitea_project_id)` if not.
- Close the platform banner first: `platform-banner-top` (`New Release … deployed on Stage 2`) intercepts pointer events on the canvas Save button (observed: Save click times out on "subtree intercepts pointer events"). Click `platform-banner-close` (button, aria-label `close`) once after load — or rely on `BasePage.dismiss_banner_if_present`.

## Test Data
- Agent: name `echo`, description `test agent`, instructions `echo every user input`; message `hi`.
- Name collision: none found; to be parallel-safe the implementer may suffix the name — keep case literal `echo` unless collision appears.
- **Cleanup (mandatory)**: delete agent (id from `POST …/applications/prompt_lib/100` response, `DELETE /api/v2/elitea_core/application/prompt_lib/100/{id}` → 204) and conversation (`DELETE /api/v2/elitea_core/conversation/prompt_lib/100/{id}` → 204), try/finally. Verified live.

## Test Steps (all observed live, STAGE2)
1. `sidebar-new-chat-button` click → blank conversation; open `plus-menu-button`: top-level `*-menuitem` items are exactly `internal-tools, agents, pipelines, skills, toolkits, mcps` (6 on STAGE2 — the old "5" is stale); `invite-users-menuitem` count 0. No `chat-participants-badge*` element rendered (participants "empty" = nothing rendered).
2. Click `agents-menuitem` (**click** on STAGE2; hover did NOT reveal the submenu — old `open_create_new_agent_canvas()` uses hover and must be changed/verified) → submenu `agents-submenu` with `agents-search-input`, `agents-create-new-button` (label "Create Agent", not "+ Create New Agent"), then click it → canvas: `agent-canvas-title` text `Create New Agent`.
3. Section headers visible: `agent-canvas-section-{general,instructions,welcome-message,chat-starters,advanced}` (each count 1). GENERAL contains `agent-name-input`, `agent-description-input`, Tags (text "Tags").
4. `agent-save-button` `is_enabled()` False.
5. `press_sequentially` (delay 20) into `agent-name-input` (the testid is the `<input>` itself), `agent-description-input`, `agent-instructions-input` (a contenteditable `DIV`, not an input — assert text, not `input_value`).
6. Save enabled → True.
7. Click Save → `POST /api/v2/elitea_core/applications/prompt_lib/100` 201; `agent-canvas-title` = `echo`, `agent-canvas-subtitle` = `base`.
8. Canvas still open: `chat-switch-participant-button` text = `echo` (STAGE2 differs from old AFS "Editing…"); `chat-participants-badge-button` click → `chat-participants-popper` text `AGENTS / echo / Editing...`. Assert `echo` under AGENTS (text within popper); do not assert exact full text. Escape closes popper.
9. Click `agent-canvas-close-button` → `agent-canvas-title` count 0; `chat-switch-participant-button` text `echo`, `chat-version-selector-trigger` text `base`.
10. `press_sequentially("hi")` into `chat-message-input`, click `chat-send-button` → `chat-message-item` ×2 within 15s: user `hi`, agent `echo … hi` (reply echoed "hi", ~1.4s, model shown). Network: `POST conversations/prompt_lib/100` 201, `PUT conversation/…` 200, `POST participants/…` 200, `POST select_conversation/…` 200. Console: only a CSP image error for `stage.elitea.ai` agent icon (unrelated env noise).

## Expected Results
Agent created and listed; canvas closes; composer shows `echo`/`base`; agent responds with the echoed message and no errors.

## Coverage Map

### Axis 1 — Case coverage
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Precond: logged in, Private project | — | Setup | selected project text `Private` | asserted |
| 1 Chats → + Chat; participants empty; no Invite Users | blank chat, no invite | step 1 | `invite-users-menuitem` count 0; item testids == expected set; no participants badge | asserted |
| 2 + → Agents → Create New Agent | canvas opens | step 2 | `agent-canvas-title` == "Create New Agent" | asserted |
| 3 Sections GENERAL(Name*,Description*,Tags)/INSTRUCTIONS/WELCOME/CHAT STARTERS/ADVANCED | all visible | step 3 | 5 section testids visible + name/desc inputs + Tags | asserted |
| 4 Save disabled when empty | disabled | step 4 | `is_enabled()` False | asserted |
| 5 Fill fields | filled | step 5 | input values / instructions text | asserted |
| 6 Save active | enabled | step 6 | `is_enabled()` True | asserted |
| 7 Save → saved view 'echo' + 'base' | title/subtitle | step 7 | POST 201 + title/subtitle text | asserted |
| 8 PARTICIPANTS lists echo under AGENTS | listed | step 8 | popper contains AGENTS + echo | asserted |
| 9 X closes canvas; composer 'echo/base'; conversation view | closed, composer chips | step 9 | title count 0; switch button `echo`; version trigger `base` | asserted |
| 10 Send 'hi'; agent responds; no errors | reply, no errors | step 10 | user msg + non-empty agent reply body (wait on content stable); no new console errors except CSP-image noise | asserted |
| Expected Final State | agent created & responds | 7, 10 | as above | asserted |

### Axis 2 — Analyst additions
- Step 7 POST 201 asserted — guards the old agent-create 400 (#524) watch item; cheap and observed.
- Cleanup deletes via API — avoids stacking `echo` agents.

## Concrete Handles (verified STAGE2 2026-12-04; EliteaUI `origin/release/2.0.9` read for `agents-create-new-button`)
| Element | rung | handle | suggested_testid | provenance |
|---|---|---|---|---|
| + Chat | 1 | `sidebar-new-chat-button` | — | testid on STAGE2 ✓ (`ChatPage.create_conversation_button`) |
| Plus menu | 1 | `plus-menu-button` | — | testid ✓ |
| Agents menuitem | 1 | `agents-menuitem` (CLICK to open) | — | testid ✓ |
| Create new | 1 | `agents-create-new-button` | — | testid ✓ (PlusChatSubmenu.jsx:100 on release/2.0.9) |
| Invite Users (absence) | 1 | `invite-users-menuitem` count 0 | — | testid not observable when absent; absence of the testid + the exact 6-item set is the check; the old DEV-added testid may not exist on STAGE2 — verify, fall back to asserting absence of any item with text "Invite Users" is NOT allowed as inline locator; use the enumerated-testid-set check |
| Canvas title/subtitle/close | 1 | `agent-canvas-title` / `agent-canvas-subtitle` / `agent-canvas-close-button` | — | testid ✓ (`AgentCanvasPage`) |
| Section headers | 1 | `agent-canvas-section-{key}` | — | testid ✓ |
| Name/Description/Instructions | 1 | `agent-name-input` / `agent-description-input` / `agent-instructions-input` | — | testid ✓ (`AgentFormPage`) |
| Save | 1 | `agent-save-button` | — | testid ✓ |
| Tags label | 4 | text "Tags" within GENERAL | `agent-canvas-tags-label` | ladder — no testid on STAGE2; if impractical, skip the Tags assertion and note it |
| Composer chips | 1 | `chat-switch-participant-button`, `chat-version-selector-trigger` | — | testid ✓ |
| Participants | 1 | `chat-participants-badge-button`, `chat-participants-popper` | — | testid ✓ |
| Message input/send/items | 1 | `chat-message-input`, `chat-send-button` (absent when empty), `chat-message-item` | — | testid ✓ |
| Banner close | 1 | `platform-banner-close` | — | testid ✓ |

## Notes for implementer
- Existing page objects (`ChatPage.open_create_new_agent_canvas`, `AgentCanvasPage`, `AgentFormPage`) already exist on main from d7bd0915; check `open_create_new_agent_canvas` uses hover — STAGE2 needs click on `agents-menuitem`.
- `ChatPage.get_open_plus_menu_item_count`/`EXPECTED 5` constants from the old spec are DEV-shaped; STAGE2 has 6. Enumerate, don't hardcode.
- Old spec soft-asserted known defect #708 (first-message empty reply). Issue #708 no longer resolves in this repo and the reply arrived normally (1.4s) in this run — treat step 10 as a HARD assertion; if it flakes, file fresh.
- Old spec was removed as "unstable": wait on conditions (reply body stable), dismiss the banner, no fixed sleeps.
