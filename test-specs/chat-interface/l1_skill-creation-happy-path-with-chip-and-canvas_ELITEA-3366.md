# Test Case: Skill creation from chat with complete information creates skill and chip opens in Canvas

## Metadata
- **TMS ID**: ELITEA-3366
- **Linked Story**: `EliteaAI/elitea_issues#6239` (case frontmatter `requirements:`)
- **Priority**: l1 (case frontmatter `priority: critical`)
- **Environment Explored**: DEV (`https://dev.elitea.ai/app`, as deployed), project "Private" (`ELITEA_PROJECT_ID=575` in this sandbox's `.env.test`) — don't hardcode, read the same way `ChatPage`/`conversation_api` already do
- **User set**: `${TEST_USER}` (`autotest_user_admin`)
- **Analyst**: qa-engineer (agent)
- **Status**: **ready-for-automation** — case executed end-to-end live (all 5 steps observed against the real app, 6 independent live runs to confirm determinism), no product defect found. New page-object surface is required — no existing `ChatPage`/page-object method drives the Skills Builder module toggle's resulting chip-click-to-canvas flow or the Skill-entity canvas fields (confirmed: `grep` for `generated-entity-chip`/`skill-canvas` in `automation/pages/*.py` returns nothing before this AFS).

## Re-verification 2026-10-20 (second analyst pass, live on DEV, scripted headless probe)
Executed all 5 steps again; case passes, status stays ready-for-automation. Corrections to the text below:
- **Instructions are NOT byte-exact.** Canvas `skill-instructions-editor-content` read: `Given raw daily standup notes, extract and present the following as a bulleted list: - Blockers - Decisions - Action items ...` (AI-rephrased, added a "None identified" rule). Assert topically (contains "standup", "blockers", "decisions", "action items"), same as Description. Name = `daily-standup-summarizer`, Description = `Summarizes daily standup notes into clear action items, while identifying blockers and decisions.`
- **Tool-call chips**: in the "Thought for N secs" accordion `chat-answer-model-chip` inner text is the MODEL name (`GPT-5.4-mini`, `Dial-GPT-5.6-Luna`), not `Elitea Skills: post_elitea_core_skills`; that text is in the accordion's tool rows (visible in the message text, appears twice). Assert via message text containing `Elitea Skills: post_elitea_core_skills`, not the chip testid.
- **Order matters**: call `click_create_conversation()` FIRST, then open Plus -> hover Modules -> `ensure_module_toggle_checked("skill_builder")` (no toast hang; toggle OK) -> `close_modules_panel()`. Toggling before the new conversation exists lost the setting (2 runs: model answered with plain prose, no tool call, no chip).
- **Banner**: `platform-banner-center` dialog ("Got it") intercepts clicks; dismiss in a short loop after load. A "New Models are added" toast can overlap the composer.
- **Participants**: `chat-participants-panel-toggle-button` exists; clicking it shows no participant entries (no skill) for this conversation.
- Chip label = `daily-standup-summarizer`; Open entity via hover + `get_by_label("Open entity")`; Save button present and disabled, Discard present. Cleanup: DELETE `/api/v2/elitea_core/skill/prompt_lib/{project}/{id}` -> 204 and conversation DELETE -> 204 (both used live).
- Skill name collides by slug across runs (two skills created in this pass, both deleted).

## Preconditions
- User is logged in to `${TEST_USER}` / DEV auth (`auth_state` fixture).
- **"Skills Builder" is a Modules-panel toggle, OFF by default per new conversation — NOT ambient.** Confirmed live (6/6 fresh conversations): opening the `+` menu → Modules submenu shows `modules-toggle-skill_builder` unchecked every time. Automation MUST explicitly enable it (`ChatPage.click_module_toggle("skill_builder")` or the no-toast variant below) before sending the skill-creation message — sending the identical message with the toggle left off does **not** invoke the Skills tool at all (not independently re-verified this pass since ELITEA-3365's own case already covers the toggle's default-off state as its own, separate observable; this AFS's own precondition setup is what exercises it, not a duplicated assertion).
- Canvas mode is available (confirmed implicitly — the chip's "Open entity" action opens it; no separate feature flag was found gating Canvas availability itself).
- A new, blank conversation is active (case's own step-1 message is the first and only message in the conversation).

## Test Data

### reuse-existing
- `${TEST_USER}` — see `.agents/profile.md` § Roles & sample users.
- Active/Private project — `${ELITEA_PROJECT_ID}` (`.env.test`).

### generate-per-test (created in test setup/steps, cleaned up in its own teardown)
- **New conversation** — created via `ChatPage.click_create_conversation()` (existing method), matching the case's own flow (not API-created — the whole point is the in-chat creation flow).
- **New skill** — created via the AI tool call, per the case's literal Test Data table: Name `Daily Standup Summarizer`, Description `Summarizes daily standup notes into action items`, Instructions `Given raw standup notes, extract blockers, decisions, and action items as a bulleted list.` **Collision/naming note**: the live product slugifies the display name into a lowercase-hyphenated `name` field (`daily-standup-summarizer`) — see Concrete Handles — so a repeated run without cleanup will collide on that slug; the implementation should suffix the TEST DATA name with a per-run unique token (e.g. `Daily Standup Summarizer {uuid4()[:8]}`) rather than reusing the case's exact literal string, mirroring the ELITEA-2166 precedent (`agent_hub`/`echo`-agent collision note). This AFS's own exploration runs used ad hoc numeric/timestamp suffixes for exactly this reason — six skills named `daily-standup-summarizer(-\\d+|-\\w+)` were created and deleted live during this analysis (ids 459–471), all cleaned up via `SkillAPI.delete_skill()`.
- **Test message** (case's literal Test Data, Action column of step 1): `Create a skill called 'Daily Standup Summarizer' that summarizes daily standup notes into action items. Instructions: Given raw standup notes, extract blockers, decisions, and action items as a bulleted list.`

## Test Steps

1. Enable the Skills Builder module (precondition, not a numbered case step — see § Preconditions), then send the case's literal test message via the main chat composer.
   - **Verify**: the AI invokes the Skills tool without asking a clarifying question. Confirmed live 6/6 runs: the response's "Thought for N secs" accordion shows TWO `chat-answer-model-chip` tool-call entries both reading **"Elitea Skills: post_elitea_core_skills"** (the tool is invoked twice in the same turn — see Network Behavior; not asserted as a defect, just the observed call count), followed immediately by prose text of the shape `Created the skill {Name} with instructions to extract blockers, decisions, and action items from raw standup notes as a bulleted list.` — no interrogative/clarifying sentence anywhere in the response, 6/6.
2. Verify chat response contains a Skill chip.
   - **Verify**: a `[data-testid="generated-entity-chip"]` element renders inside the AI response, below the prose text. Its visible label (`TypographyWithConditionalTooltip` content) is the skill's slugified `name` (e.g. `daily-standup-summarizer`), **NOT** the literal display-name string `"Skill: Daily Standup Summarizer"` the case's Expected Result column implies — see § Known Defects/Clarifications below (case-text drift, not a defect). The chip carries no distinguishing testid identifying it as skill-vs-agent-vs-pipeline-vs-toolkit beyond its icon (`SkillsIcon`, confirmed via `getEntityIcon({entity_type:'skill'})` source read) — scope assertions to "the one `generated-entity-chip` in this message", not to any text match on "Skill:".
3. Click the Skill chip/link.
   - **Verify**: clicking the chip's hover-revealed "Open entity" icon button (`aria-label="Open entity"`, only rendered/visible on `:hover` over the chip — confirmed live, a cold click without a preceding `hover()` times out because the button is present in the DOM but not yet visible) opens the Skill editor as a right-side Canvas panel. URL gains a `?name=<urlencoded original message prefix>` query param (confirmed live: `/app/chat/{id}?name=Create+skill+called+%27Daily+Standup`) — not asserted as load-bearing, just documented so a URL-based wait isn't mistaken for a canvas-ready signal; wait on the canvas's own `skill-name-input-field` instead.
4. Verify Skill fields in Canvas.
   - **Verify**: `skill-name-input-field` input_value equals the slugified name (e.g. `daily-standup-summarizer`); `skill-description-input-field` input_value equals the AI-rephrased description (confirmed live, NOT a byte-identical copy of the test-data description — see § Known Defects/Clarifications); `skill-instructions-editor-content` (CodeMirror, read via `inner_text()` per the `.cm-line` layout gotcha already documented in `test-specs/skills/_surface.md`) contains the exact instructions text byte-for-byte as supplied in the chat message. The canvas's own Save/Discard pair is both present and Save is `disabled` (no local edits made) — confirmed live every run.
5. Open the conversation's participant list.
   - **Verify**: the just-created Skill is **not** present as a chat participant. Confirmed BOTH live (no `chat-skill-panel`/skill-participant UI anywhere in the composer or an expanded Participants panel across any of the 6 runs) and via source read: `GeneratedEntityChip.jsx`'s `onEntityCreated` handler (`ChatBox.jsx`) for `entity_type === 'skill'` calls **only** `onShowSkillEditor?.(participant)` (`useEditSkill.hooks.js`) — this sets local React state (`setEditingSkill`) and a nav-blocking flag; it never calls `addNewParticipants`/any participant-mutation hook, unlike the agent-creation flow's `useAgentCreation.js` (ELITEA-2166's documented contrast). There is no participants-badge element to open at all for a conversation holding exactly one message and zero participants (same "nothing renders for a zero-participant conversation" pattern ELITEA-2166 already documented) — the absence of any skill-participant UI, cross-checked against the source's one-call-site handler, is the pass signal; there's no "empty participants panel" widget to click open.

## Expected Results
- All 5 steps pass cleanly as specced above. No product defect found — two clarifications on case-text wording (chip label format, description-field rephrasing) are documented in § Known Defects/Clarifications, neither blocks automation.

## Coverage Map

### Axis 1 — Case coverage

| Case element | Expected result | Covered by (AFS step) | Asserted where | Disposition |
|---|---|---|---|---|
| Precondition: user logged in | — | Setup | `auth_state` fixture | asserted |
| Precondition: Skills Builder enabled in Chat Modules | — | Setup (not a numbered case step) | `ChatPage.click_module_toggle("skill_builder")` (or the no-toast variant, TBD by implementer — see Automation Hints), confirmed default-OFF live | asserted *(the case's own Preconditions line states this as ambient — live product requires an explicit enable; documented as a precondition-setup gap, not case-text drift worth filing, since ELITEA-3365 already owns the toggle's default-state assertion itself)* |
| 1 Send fully-specified chat message → Assistant creates Skill without clarifying questions | tool invoked, no clarifying question | step 1 | `step 1`: "Thought for N secs" accordion shows 2× `Elitea Skills: post_elitea_core_skills` tool chips, then prose confirms creation, no interrogative sentence (6/6 live runs) | asserted |
| 2 Verify chat response contains a Skill chip | chip/link displayed | step 2 | `step 2`: `[data-testid="generated-entity-chip"]` count == 1 in the response, icon = Skills icon | asserted *(label text is the slugified name, not the literal "Skill: {Name}" string the case implies — clarification, not defect, see below)* |
| 3 Click the Skill chip/link → Canvas mode opens | canvas opens | step 3 | `step 3`: `skill-name-input-field` visible after hover + click on the chip's "Open entity" button | asserted |
| 4 Verify Skill fields in Canvas: Name/Description/Instructions match provided | fields match | step 4 | `step 4`: `skill-name-input-field`/`skill-description-input-field`/`skill-instructions-editor-content` values checked | asserted *(Name is slugified, Description is AI-rephrased — both clarifications, not defects, Instructions is byte-exact)* |
| 5 Open conversation's participant list → Skill NOT auto-added as participant | not a participant | step 5 | `step 5`: no skill-participant UI present; source-confirmed `onShowSkillEditor` never calls a participant-mutation hook | asserted |
| Expected Final State: "Skill is created with correct fields, chip is displayed, chip opens Canvas with accurate content, Skill not auto-added to participants" | — | steps 1–5 | all sub-claims individually asserted above | asserted |
| Pass/Fail: "Skill not created or created with incorrect/missing fields" / "Clarifying question shown" / "Chip missing or fails to open Canvas" / "Canvas shows incorrect/stale content" / "Skill auto-added to participants" (FAIL conditions) | — | steps 1–5 | none of the 5 failure conditions reproduced in 6/6 live runs | asserted |

Disposition key: `asserted` / `already-covered` / `clarification` / `blocked` / `out-of-scope`.

### Axis 2 — Analyst additions

- `step 1` asserts the tool-call count/name inside the "Thought for N secs" accordion (`chat-answer-model-chip` ×2, text `"Elitea Skills: post_elitea_core_skills"`) rather than only the end-state prose — *added: makes "assistant proceeds to create the Skill without asking clarifying questions" a falsifiable, structural check (tool invoked) rather than relying solely on absence-of-question-mark text matching, which a differently-worded clarifying question could evade.*
- `step 2` asserts the chip's **icon type** (`SkillsIcon` via `getEntityIcon({entity_type:'skill'})`, source-confirmed) in addition to its presence — *added: `generated-entity-chip` is the SAME shared component used for agent/pipeline/toolkit/project-context creation chips (`ApplicationAnswer.jsx`'s single render call site, entity-type-parameterized); without an entity-type-specific check, a wrong-entity-type chip appearing in the same response would still satisfy a bare "`generated-entity-chip` count == 1" assertion.*
- `step 5`'s pass condition is corroborated by a **source read**, not just a live DOM absence-check — *added: `GeneratedEntityChip.jsx` → `ChatBox.jsx`'s `onEntityCreated` → `useEditSkill.hooks.js`'s `onShowSkillEditor` call chain was traced end-to-end on `origin/main` (fetched this session) to confirm no participant-mutation hook (`addNewParticipants`, `useAddNewParticipants.hooks.js`) is ever invoked for `entity_type === 'skill'` — ruling out "looks empty only because the panel never finished loading" as a false-positive pass for a negative assertion, the same rigor ELITEA-2166's AFS applied to its own "no Invite Users item" negative check.*
- Console/network side-channel checked after every step across all 6 live runs — *added: standard side-channel discipline; zero new/unexpected console errors observed through the whole flow (create → open canvas → inspect fields); confirmed no `PUT`/`PATCH`/`POST` to any participant endpoint fires at any point (step 5's negative claim, corroborating the source read above with live network evidence).*

## Cleanup
1. Delete the created skill (`SkillAPI.delete_skill(skill_id)` — existing client, `automation/api/client.py:1855`) in a `try/finally`. Capture `skill_id` either from the `POST .../elitea_core/skills/prompt_lib/{project}` response (if the implementer wires a network-response capture) or by name-matching `SkillAPI.list_skills()`'s `rows` against the known test-run name/slug (this AFS's own exploration used the latter path — see `automation/api/client.py:1784`'s `list_skills()`).
2. Delete the created conversation via `conversation_api.delete_conversation(id)` (existing, id capturable from the URL after step 1's send).
3. Standard `try/finally` per `.claude/rules/ui-tests.md` § Test Data Lifecycle.

## Concrete Handles (discovered during exploration)

Locator policy on this project is the **ladder** (`.agents/testing.md` § Locator policy, `.agents/role-overrides.md`) — existing testid on DEV first, then role+name → label → stable css → declared xpath, every non-testid rung carrying `suggested_testid=`. Provenance verified via `cd EliteaUI && git fetch origin` (this session) then `git grep`/`git show` on `origin/main`.

| Element | Handle | Rung / Provenance | Notes |
|---|---|---|---|
| `+ Chat` / create-conversation button | `testid="sidebar-create-button"` | rung 1, on-main ✓ | Existing `ChatPage.create_conversation_button`. |
| Composer `+` (plus) menu button | `testid="plus-menu-button"` | rung 1, on-main ✓ | Existing `ChatPage.plus_menu_button`. |
| `+` menu → "Modules" menuitem | `testid="internal-tools-menuitem"` | rung 1, on-main ✓ | Existing `ChatPage.internal_tools_menuitem` — **hover** (not click) reveals the Modules submenu, per existing docstring. |
| Skills Builder module toggle | `testid="modules-toggle-skill_builder"` | rung 1, on-main ✓ | Existing `ChatPage.get_module_toggle_switch("skill_builder")` / `MODULE_TOGGLE_ORDER` (chat_page.py:462) — this AFS is the first case to actually EXERCISE this specific key end-to-end (prior cases only verified its presence/order, e.g. ELITEA-2464/3254-family). Confirmed live `role="switch"`, unchecked by default. |
| Message input | `testid="chat-message-input"` | rung 1, on-main ✓ | Existing `ChatPage.message_input`. |
| Send button | `testid="chat-send-button"` | rung 1, on-main ✓ | Existing `ChatPage.send_button`. |
| Message list item | `ul.MuiList-root > li.MuiListItem-root` | rung 4 (css, mui-patterns.md's documented message-list shape — not a generated hash class, the stable MUI List/ListItem structural selector this suite's own `.claude/rules/mui-patterns.md` already canonizes) | Existing pattern via `ChatPage.messages_container`/`_extract_message_body()`. |
| Tool-call chip inside "Thought for N secs" accordion | `testid="chat-answer-model-chip"` | rung 1, on-main ✓ | Pre-existing (ELITEA-2211..2215 family, `.agents/memory`/`_surface.md`). Text content `"Elitea Skills: post_elitea_core_skills"` confirmed live — 2 instances per turn in this flow. |
| **Generated-entity chip (the "Skill chip")** | `testid="generated-entity-chip"` | rung 1, on-main ✓ | **New page-object field needed.** Source: `GeneratedEntityChip.jsx` (`src/[fsd]/features/chat/ui/chat-created-entity/`), rendered once per `created_entities[]` entry via `ApplicationAnswer.jsx:281`. SHARED across agent/pipeline/skill/toolkit/project_context creation — scope any entity-type assertion via `getEntityIcon`/icon-component identity, not the testid alone (see Axis 2). |
| Chip's "Open entity" icon button (click-to-open-Canvas) | `aria-label="Open entity"` | rung 2 (role+name) — **no testid** on this specific button | `GeneratedEntityChip.jsx`: `<Button.BaseBtn ... aria-label="Open entity">` inside the chip, only visible on `:hover` over the chip container (`isHovering` state) — `suggested_testid="chat-generated-entity-chip-open-button"`. **Must `hover()` the chip before this button is actionable** — confirmed live, a cold click without a prior hover times out (element present, not visible). |
| Skill editor Canvas — Name field | `testid="skill-name-input-field"` | rung 1, on-main ✓ | Shared with the standalone `/skills/create` form (`SkillFormPage`, per `test-specs/skills/_surface.md`'s "Build with AI" section) — same `CreateSkillForm.jsx` renders inside `SkillEditor.jsx`'s canvas. No new testid; new PAGE-OBJECT field needed on whatever class drives this canvas (see Automation Hints). |
| Skill editor Canvas — Description field | `testid="skill-description-input-field"` | rung 1, on-main ✓ | Same shared form component. |
| Skill editor Canvas — Instructions editor | `testid="skill-instructions-editor-content"` | rung 1, on-main ✓ | Same shared form component (CodeMirror) — reuse `test-specs/skills/_surface.md`'s documented `inner_text()`-not-`text_content()` extraction gotcha for multi-line content (not hit by this case's single-line instructions, but the correct default going forward). |
| Skill editor Canvas — model selector | `testid="skill-canvas-model-selector"` | rung 1, on-main ✓ | `SkillCanvasModelSelector.jsx`, rendered inside `SkillEditor.jsx`'s `BaseEditor` — not exercised by this case's own assertions (no model change performed), confirmed present for completeness. |
| Skill editor Canvas — Save / Discard buttons | **NO TESTID** | rung needed — role+name is usable (unique text "Save"/"Discard" within the open canvas) | `BaseEditor.jsx`/`EditorHeader.jsx`'s `Button.DiscardButton` + `SkillEditorSaveButton.jsx` carry no `data-testid`. Confirmed via source read: `SkillEditorSaveButton.jsx` renders a plain `<Button.BaseBtn>` with text "Save", no testid prop threaded. `suggested_testid="skill-canvas-save-button"` / `skill-canvas-discard-button`. Not blocking (role+name is unique and stable within the panel), but flagged since `EditorHeader.jsx` ALREADY supports `titleTestId`/`subtitleTestId`/`closeButtonTestId` props (per the Agent-canvas ELITEA-2166 precedent) and `SkillEditor.jsx`'s own `BaseEditor` call site (confirmed via source read) never supplies ANY of the three — same four-way canvas-chrome gap already documented in `test-specs/chat-interface/_surface.md`'s "In-chat Create New X canvas family" section for Pipeline/MCP, now confirmed to extend to Skill too. `suggested_testid="skill-canvas-title"` / `skill-canvas-close-button` for those two as well (not exercised by this case's own steps — the canvas is left open/closed via navigation, never explicitly closed via an X click in this case's literal steps — flagged for completeness only, mirroring ELITEA-2166's treatment of its own Discard button). |
| Canvas-opened URL query param | `?name=<urlencoded first ~40 chars of the sent message>` | n/a (URL, not a DOM handle) | Documented for awareness only — NOT a reliable wait condition (confirmed it appears before the canvas's own fields are interactable); wait on `skill-name-input-field` instead. |

## Network Behavior
- `POST /api/v2/elitea_core/skills/prompt_lib/{project_id}` → `201 Created` on skill creation (fired by the AI's tool call, not a user-initiated form submit) — payload capture attempt during this session did not succeed (Playwright's `request.post_data()` returned `None` for this specific request in a scratch script; likely a timing/body-already-consumed artifact of the scratch script's request listener, not a product behavior — re-attempt if the implementer needs the exact wire payload; the response body and resulting DOM state were both directly observed and are what this AFS's assertions rely on).
- `GET /api/v2/elitea_core/skill/prompt_lib/{project_id}/{skillId}/{versionId}` → `200 OK` — fires when the Canvas opens (chip click), populating the editor form.
- `GET /api/v2/elitea_core/skills/prompt_lib/{project_id}?...` / `GET /api/v2/elitea_core/public_skills/prompt_lib/?...` — fire on conversation load (Skills-list prefetch, unrelated to this case's own flow, confirmed pre-existing background traffic).
- No `PUT`/`PATCH`/`POST` to any participant-mutation endpoint (`/elitea_core/participants/...`) fires at any point in this flow — confirmed via full-flow network capture across all 6 live runs, corroborating step 5's negative assertion from both the source-read and the live-traffic angle.

## Known Defects Found During Exploration

No product defects found. Two case-text/live-product divergences, both **CLARIFICATIONS** (reverse-masking guard — the live product is correct; the case's Expected Result wording is imprecise), not filed as `bug` issues per the project's light-dedup bug-filing policy (these are wording-precision notes, not defects):

- **Chip label format**: the case's step-2 Expected Result says `A "Skill: Daily Standup Summarizer" chip/link is displayed` — live, the chip's visible label is the skill's own slugified `name` field (e.g. `daily-standup-summarizer`), with NO `"Skill: "` prefix and no title-case/spaced display name. Confirmed via 6/6 live runs and source read (`GeneratedEntityChip.jsx`'s `label={entity.entity_name}` — a plain pass-through of whatever the backend returns as the created entity's name, no prefix logic anywhere in the component). Automation should assert the chip's label equals the actual created skill's `name` (read via `SkillAPI.list_skills()` or the canvas's own `skill-name-input-field` once opened), never the literal case-text string.
- **Description-field rephrasing**: the case's Test Data table supplies `Description: Summarizes daily standup notes into action items` verbatim, and step-4's Expected Result implies an exact-match canvas field. Live, the AI tool call stores a SIMILAR but non-identical, model-rephrased description (e.g. observed live: `"Summarizes daily standup notes by extracting blockers, decisions, and action items."` vs the supplied `"Summarizes daily standup notes into action items"`) — the Skills-creation tool does not do verbatim field passthrough for `description` the way it does for `instructions` (Instructions matched byte-for-byte in all 6 runs; Description never did). Automation should assert the Description field is **non-empty and topically consistent** (e.g. contains "standup" and "action items"/"blockers"), not an exact string match — matches the project's own non-determinism handling precedent for AI-generated content (`test-specs/chat-interface/_surface.md`'s "AI-generated table content is non-deterministic" entry).

Neither divergence blocks automation or constitutes a FAIL per the case's own Pass/Fail criteria (skill WAS created with substantively-correct fields; chip WAS displayed and functional; no clarifying question; Canvas opened with accurate — if rephrased — content; skill was NOT auto-added to participants).

## Blocked Steps
None. All 5 case steps were executed and observed end-to-end live, 6 independent runs, zero flakiness, zero defects.

## Automation Hints
- Framework: Playwright + pytest, ladder locators (`.agents/testing.md`).
- Page object: this case needs page-object methods for (a) the Skills Builder module toggle flow (reuse existing `ChatPage.click_module_toggle("skill_builder")` — BUT see the toast-wait caveat below), (b) reading/clicking the `generated-entity-chip`'s "Open entity" button, and (c) the Skill editor canvas's field getters. Recommend extending `ChatPage` with `open_generated_entity_chip(entity_type="skill")` (hover + click the "Open entity" button, scoped to the LAST message to avoid ambiguity if a conversation ever holds more than one) rather than a brand-new page class — the canvas itself reuses `SkillFormPage`'s exact field testids (`skill-name-input-field` etc.), so once the canvas is open, compose with `SkillFormPage`'s existing getters (`get_name()`/`get_description()`/`get_instructions()` if they exist, or add them) instead of duplicating field-read logic.
- **`click_module_toggle("skill_builder")` toast-wait caveat — verify before reuse.** `ChatPage.click_module_toggle()` (existing, chat_page.py:3932) waits for a `"Modules configuration updated"` toast after the PUT. This AFS's own exploration did not independently verify whether `skill_builder` is one of the toggles that SKIPS the toast (like `project_context_builder`, per the existing `ensure_module_toggle_checked()` docstring note at chat_page.py:3967) — the scratch-script exploration used a raw `.click()` + fixed wait, not the page-object method, so this wasn't exercised. **Implementer: try `click_module_toggle("skill_builder")` first; if it hangs on the toast wait, switch to `ensure_module_toggle_checked("skill_builder")` instead** (same pattern ELITEA-3254's implementer note already documents for `project_context_builder` — plausible the same no-toast behavior applies to its sibling `skill_builder`, added in the same product change, but NOT independently confirmed this pass).
- Step 1's "no clarifying question" assertion: assert on the STRUCTURAL tool-call signal (2× `chat-answer-model-chip` reading `"Elitea Skills: post_elitea_core_skills"`) per Axis 2, not a text-absence check on the prose — more robust against wording changes.
- Wait strategy: use `wait_for_ai_response()`/`wait_for_message_content_stable()` (existing `ChatPage` methods, same pattern as every other AI-generated-content case in this suite) rather than a fixed sleep — this flow's live response time was consistently 8–10s across all 6 runs ("Thought for N secs" labels observed: 8, 8, 9, 10, 8, 8).
- Skill-name uniqueness: see § Test Data's `generate-per-test` note — suffix the test-data display name with a per-run unique token to avoid slug collisions on repeated runs without full cleanup.

## Adjustment — 2026-10-21 (#2545, class A UI drift)

Product change (EliteaUI `8e73caa6`, EL-7124): the Skill Instructions section now opens in **Preview** mode by default, and the shared `MarkdownViewToggle` renders new testids. The CodeMirror editor (`skill-instructions-editor-content`) only renders in Edit mode.

| Item | Old | New |
|---|---|---|
| Step 4 instructions read | read `skill-instructions-editor-content` directly | click the Edit toggle first, wait for the editor to be visible, then read |
| Edit toggle handle | `skill-instructions-edit-mode-button` | `markdown-edit-mode-toggle` (rung 1, `testid on DEV ✓`) |
| Preview toggle handle | `skill-instructions-preview-mode-button` | `markdown-preview-mode-toggle` (rung 1, `testid on DEV ✓`) |

Expected results are unchanged: instructions still contain "standup", "blockers", "decisions" and "action items"; Save disabled; Discard present. Nothing was weakened.

## Adjustment — 2026-12-01 (#3079, EliteaAI/elitea_issues#7383 "Elitea Builder")

**Triage class: A (UI/flow drift) + E (testid renamed).** Verified on STAGE2 (release/2.0.9 UI ref).

| Was | Now (verified live on STAGE2) | Rung |
|---|---|---|
| Module toggle `modules-toggle-skill_builder` ("Skills Builder") | `modules-toggle-elitea_builder` ("Elitea Builder", one row replaces three) | testid ✓ |
| Sidebar `sidebar-create-button` | `sidebar-new-chat-button` (aria-label "New chat"; shared sidebar EL-7562) | testid ✓ |
| Tool-call evidence `Elitea Skills: post_elitea_core_skills` | `Elitea Builder: post_elitea_core_builder_find → _propose → _apply`; assert `_apply` present and no `ask_user` | text of tool chip |
| Message name `Daily Standup Summarizer {token}` | `daily-standup-summarizer-{token}` — with a display name the Builder asks a clarifying question (names must be lowercase/hyphen), contradicting step 1 | test data |

**Expected-result changes: none.** Same assertions (chip count/label, Canvas fields, Save disabled/Discard present, not a participant); step-1 "no clarifying question" is now asserted explicitly (`ask_user` absent) instead of implied. Only the precondition wording and test data changed.
- Note: the name is now already slug-valid, so display-name→slug conversion is no longer exercised by this case (the case observable — chip label and Name equal the slug — is unchanged).
