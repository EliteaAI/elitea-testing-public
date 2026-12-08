# Chat-interface surface — exploration digest

Handle cache for live-confirmed handles/quirks on the Chat surface (`/chat`).
Not a substitute for execution — verify a handle as you use it. One writer at
a time; last confirmed by: qa-engineer analyst, ELITEA-3315, 2026-10-17
(supersedes nothing below — new section, other sections unchanged; previous
confirmer: ELITEA-3369, 2026-10-17).

## Elitea Builder OFF: create/edit/delete (ELITEA-5211, DEV, 2026-12-08)

- `elitea_builder` is OFF by default on a fresh API-created conversation. With it off, "Create/Change/Delete agent" messages get text-only refusals (~10s each) and the only tool call per turn is `Skill Search: search_skills` (chip `chat-answer-tool-chip`; trace row `tool_name=search_skills`, `toolkit_name=skill_search`). Oracle: `ConversationAPI.get_message_traces`. Detail: `l1_elitea-builder-off-create-edit-delete-no-builder-call_ELITEA-5211.md`.

## Elitea Builder: create all entities in one request (ELITEA-5210, DEV, 2026-12-08)

- With `elitea_builder` ON, a fully specified single message creates agent+pipeline+skill+project context in one reply (~40s): 4 `generated-entity-chip` (labels: agent name, pipeline name, skill slug, "Project Context"). An under-specified message ("...a short text", name `Reg-Skill`) triggers sequential ask_user cards (`input[placeholder="Your option"]`, stepper 1/2..3/3, Skip/Continue) and the model rejects capitalised skill names (lowercase-hyphen only).
- Chip `Open entity` opens a right-pane canvas with tabs for every created entity (URL stays `/chat/<id>`). Chip `Delete entity` -> dialog "Delete confirmation / Are you sure to delete the <name>? It can't be restored." Cancel/Delete; chips persist after reload.
- Final reply: summary sentence + bullet per entity, no URL/anchor. Detail: `l1_elitea-builder-create-all-entities-one-request-chips-result-format_ELITEA-5210.md`.

## Pin two folders independently (ELITEA-2161, STAGE2, 2026-12-04)

- Pinning two folders via UI: each gets `chat-folder-pin-button` (total 2), still ONE `chat-conversation-group-header-pinned`. Newest-pinned folder sorts first (DOM + y: header 299, f1 335, f0 443). Folders with children stay `data-expanded=true` after pin, rows intact, order identical after reload. `data-expanded` attr read once gave `[object Object]` - use row visibility. Setup API calls can time out once (10s) - transient. Detail: `l3_chat-multiple-folders-pinned-independently_ELITEA-2161.md`.

## Pin from inside a folder (ELITEA-2158, STAGE2, 2026-12-04)

- Conversation inside a folder: `chat-conversation-menu-pin-menuitem` is an `LI.Mui-disabled` with `aria-disabled="true"` (no `disabled` attr), pointer-events none, opacity 0.5; force-click is a no-op and the menu stays open. After Move to > Back to the list the same item has no aria-disabled (opacity 1) and "Pin on top" pins it (`data-pinned=true`, `chat-pin-icon`, pinned group, persists on reload, no toast). Move to item stays enabled in-folder. Detail: `l3_chat-pin-conversation-inside-folder-by-moving-out_ELITEA-2158.md`.

## Pin folder keeps conversations (ELITEA-2154, STAGE2, 2026-12-04)

- Folder with 3 API-seeded conversations stays expanded after "Pin on top"; all 3 `chat-conversation-item-{id}` rows persist (also after reload). Row inner text is empty right after expand: condition-wait before reading names. Detail: `l3_chat-pinned-folder-retains-conversations_ELITEA-2154.md`.

## Multiple pins via UI (ELITEA-2159, STAGE2, 2026-12-04)

- Both pins via UI work: folder dot-menu labels `['New chat','Rename','Pin on top','Delete']` -> `folder_menu_pin_item`; conv `click_conversation_menu_item("pin")`. Y order (1440x900): pinned header 299, pinned folder 335, pinned conv 371, unpinned folder 415, Today header 523, unpinned conv 559; identical after reload. Detail: `l3_chat-left-panel-order-after-multiple-pins_ELITEA-2159.md`.

## Pinned-ordering of the sidebar (ELITEA-2151, STAGE2, 2026-12-04)

- Single pinned section: `chat-conversation-group-header-pinned` header, then pinned folders (`chat-folder-item-{id}` with `chat-folder-pin-button`), then pinned conversations (`data-pinned="true"` + `chat-pin-icon`), then unpinned folders, then `chat-conversation-group-header-today` + unpinned convs (`data-pinned="false"`). Order identical after reload. `pin_folder_via_api` + `create_conversation` seeding works; reload needed after API seeding. Detail: `l3_chat-pinned-order-above-unpinned_ELITEA-2151.md`.

## Drag conversation onto folder (ELITEA-2142, STAGE2, 2026-12-04)

- dnd-kit (`useDragAndDrop.js`): PointerSensor needs >= 8px before drag starts -> use `page.mouse` down / move 15px / move to folder centre (steps) / up. Drag wrapper = parent `div[role=button][aria-roledescription=draggable]` of `chat-conversation-item-{id}`; drop target = `chat-folder-item-{id}` (id `folder-{id}`).
- Drop moves the chat (gone from Today, folder auto-expands, persists on reload) but shows NO toast for a single item (toast only when >1 dragged; "Chat moved to ..." belongs to the Move-to menu path). Highlight = absolute overlay sibling with cyan box-shadow; no testid. Detail: `l3_drag-drop-conversation-to-folder_ELITEA-2142.md`.

## Unpin a pinned folder (ELITEA-2153, STAGE2, 2026-12-04)

- Pinned folder row: `chat-folder-pin-button` (aria-label "Unpin folder"), sorts above unpinned. Folder menu labels `New chat / Rename / Unpin / Delete` (no testids; "Unpin" = role=menuitem name "Unpin"). Unpin = one PATCH `/prompt_lib/{project}/{id}` 200, no toast; pin icon gone, folder drops below newer unpinned folders, conversations stay, menu flips back to "Pin on top"; persists on reload. `data-expanded` attr read gave `[object Object]` in a probe. Detail: `l3_chat-unpin-pinned-folder_ELITEA-2153.md`.

## Share Chat modal on an existing team conversation (ELITEA-2167, STAGE2, 2026-12-04)

- Blank new chat: NO Users card, plus menu HAS `invite-users-menuitem` (opens modal with Cancel/Done). After first send: plus menu lacks Invite Users; expanded panel shows `chat-users-access-card` + `chat-users-access-share` (visible, no hover); modal footer Cancel/Save.
- Modal handles: `share-modal`, `share-tab-team`, `share-search` (clear before re-typing), `share-dropdown-row`, `share-selected-count`, `share-add` (disabled at 0 selected), `share-save`, `share-cancel`, `share-close`, `share-access-row`, `share-remove-row`. Save -> toast "Access updated", card "N users". Cancel or x with pending adds -> role=dialog "unsaved changes" with Cancel/Leave buttons (no testids). Reopened modal lists only the owner (1 row) despite 3 users on card.
- Sidebar: `chat-conversation-item-{id}` has child `conversation-multi-user-icon` for shared chats. Full detail: `l1_team-chat-share-add-users-cancel-close_ELITEA-2167.md`.

## Share Chat multi-select, users dropdown, @mention, remove (ELITEA-2168, STAGE2, 2026-12-04)

- Selecting a row twice in `share-dropdown` toggles it off (`share-selected-count` 4 -> "3 selected"); `share_modal_add_user` adds one user per call, no multi-select helper yet. `share-remove-row` appears on row hover, removal is pending until `share-save` (toast "Access updated"); x then `share-cancel` -> unsaved dialog -> Leave keeps access.
- Users dropdown (`chat-users-access-collapsed-button`, panel must be COLLAPSED): `chat-users-mention-everyone`, `-me` (own row "(You)" + `-owner`), `-user` rows (hover shows only the "@" `.mention-icon`, no delete), `-share`. Everyone click inserts "@Everyone " (#1119 NOT reproduced on STAGE2). Composer `@` popper `chat-user-mention-list` excludes the owner. Sends to users/@everyone add +1 message, no assistant reply. Old "Add users"/"Remove user?" notes under ELITEA-2168 above are retired.
- Detail: `l1_team-chat-share-multi-users-mention-remove_ELITEA-2168.md`.

## Unsent-chat USERS participants: remove user (ELITEA-2170, STAGE2, 2026-12-04)

- Avatar group / "Remove user?" flow exists ONLY on an UNSENT team chat with invited users (`!isSaved`); after first Send the panel shows `chat-users-access-card` instead (no delete). Expand panel -> hover `chat-participants-users-avatar` with `force=True` ("@" cover overlay intercepts) -> `chat-participants-badge-button` -> `chat-participants-popper` ("USERS | names | All users"). Row `chat-participant-row-user_<id>_` (dynamic) holds `chat-participant-remove-button` (aria-label "Remove user", hover reveals). Dialog: "Remove user? | Are you sure to remove the <name> user from chat? | Cancel | Remove". After Remove popper stays open, avatar count -1.
- Detail: `l1_team-chat-remove-user-via-users-dropdown-confirm-dialog_ELITEA-2170.md`.

## Folder expand/collapse + empty state (ELITEA-2148, STAGE2, 2026-12-04)

- Folders with conversations render `data-expanded="true"` already on load; empty folders `"false"`. Toggle via `ChatPage.toggle_folder(id)` (folder icon); a click on the folder row centre can land on a nested conversation and not toggle.
- Collapsed folders keep children mounted (MUI Collapse): conversation item count stays 1, visibility false. Assert not-visible, never count 0. Empty-state `chat-folder-empty-state` is mounted always, visible only when expanded; text on STAGE2 "No chats added" (case says "No conversations added").

## Move to > Create folder (ELITEA-2137, STAGE2, 2026-12-04)

- `select_move_to_create_folder()` -> inline `chat-folder-name-input` focused, value `New folder`, confirm/cancel visible. Confirm creates folder (POST `folder/prompt_lib/100` -> 201, id in body) AND moves the chat in one action; toast `Chat moved to "New folder" folder successfully`. Target folder is already expanded afterwards - guard before `expand_folder`.

## Move to > Back to the list (ELITEA-2139, STAGE2, 2026-12-04)

- Submenu item `chat-move-to-back-to-list-menuitem` ("Back to the list"); current folder's item `chat-move-to-folder-{id}-menuitem` has `aria-disabled="true"`. Context menu keys: rename, move-to, playback, export, share, pin, delete.
- Back-to-list toast text: `Chat moved to ungrouped area successfully`; conversation returns to Today group, folder stays (empty, still `data-expanded="true"`). Wait for prior toast to detach before reading `toast_message.first`.

## Search + Modules panel (ELITEA-2162, STAGE2, 2026-12-04)

- Search: `conversation-search-button` -> `conversation-search-input` (auto-focused) + `conversation-search-clear-button`; list stays rendered until a query is typed; results are `chat-conversation-item-{id}` (same testid as the plain list); filter is server-side debounced `folder/prompt_lib?...query=`.
- Conversation create for tests: POST `/api/v2/elitea_core/conversations/prompt_lib/{project}` `{name}` -> 201 `{id}`.
- Modules: `plus-menu-button` -> click (not hover) `internal-tools-menuitem` -> `modules-toggle-{key}`. STAGE2 renders 9 keys (`image_generation,data_analysis,elitea_builder,ask_user,planner,pyodide,swarm,lazy_tools_mode,web_search`) which differs from `ChatPage.MODULE_TOGGLE_ORDER` (10 keys, DEV-shaped). Enumerate at runtime; never hardcode count/order. Toast text `Modules configuration updated`; outside click closes panel.

## Composer send/speaking-mode swap (ELITEA-2466, 2026-10-22)

- `SendButton.jsx`: empty input renders `button[aria-label="enter speaking mode"]` (no testid); non-empty renders `chat-send-button` (absent from DOM when empty). Bottom bar also: `plus-menu-button`, `chat-clear-button`, `model-selector-name`, `model-settings-button`, `button[aria-label="start voice input"]`, `context-budget-ring`.
- After send the composer shows neither send nor speaking-mode for ~1.5-3s; speaking-mode returns when generation ends.
- Platform banner dialog (`platform-banner-close`) and `platform-banner-corner` can intercept clicks on input/Send on a fresh DEV session.
- Playwright MCP chrome binary was missing on the host; scripted python-playwright probes (chromium + dev-storage-state.json) worked.

## Project Context — cross-project isolation + project switch (ELITEA-3315)

- **`ProjectContextContent.jsx`'s `useProjectContextQuery` is keyed purely by
  `useSelectedProjectId()`** — confirmed via source read: zero cross-project
  awareness of any kind, no special-casing for "other projects". Switching
  the active project (sidebar selector / `BasePage.switch_project()`)
  reactively re-queries on the SAME page instance with **no explicit
  page reload/re-navigate needed** — confirmed live: `/settings/project-context`
  correctly flips from Project A's populated editor content to Project B's
  empty-state ("Still no Project Context" + `project-context-create-button`)
  immediately after `switch_project()` returns, no intervening `page.goto()`.
- **A second project for isolation/cross-project tests is discovered at
  runtime via `ProjectAPI.list_projects()`** (same pattern
  `test_pipeline_fork_to_different_project.py`'s `_resolve_source_project_id()`
  already established for a different case) — never hardcode a second
  project id. This session resolved: `1` ("promptlib_public", public, always
  excluded), `470` ("Elitea Automation"), `575` ("project_user_940", UI
  label "Private", `${ELITEA_PROJECT_ID}`). `GET
  /api/v2/projects/project/default/1?check_public_role=true` is the
  underlying request.
- **`ProjectContextAPI` already accepts an explicit `project_id` override**
  in its constructor (`ProjectContextAPI(browser_cookies=..., project_id=str(other_id))`)
  — use a SECOND instance scoped to the other project for cross-project API
  verification; don't mutate the shared session-scoped `project_context_api`
  fixture (stays pinned to `ELITEA_PROJECT_ID` for every other test that
  uses it).
- **The Settings → Project Context "enabled" toggle switch
  (`EnableToggleCard.jsx`'s `Switch.BaseSwitch`, saved-view only — NOT the
  empty-state or the editor) has ZERO testid/aria-label/name of any kind**
  — confirmed via full source read, `role="switch"` only, nothing else.
  Distinct from the chat Modules-panel toggles (which DO have
  `modules-toggle-{tool_key}` testids) — don't confuse the two. No case so
  far clicks or reads this control directly (ELITEA-3315 asserts "enabled"
  via the API's own `enabled: true` field instead); flagged here for
  whichever future case first needs it (`suggested_testid=
  "project-context-enabled-toggle"` if that case arrives).
- **Project selector trigger's visible text concatenates a leading
  avatar-letter glyph with the project label** — confirmed live:
  `"PProject:Private"` for Project A (575), `"EProject:Elitea Automation"`
  for Project B (470). Assert via substring/contains on the label, never an
  exact string match (the leading glyph is cosmetic, not confirmed stable
  across every project name's first letter).

## Ask User clarifying-question card (`ClarifyingQuestionControl`, ELITEA-3369)

- **BOTH `project_context_builder` AND `ask_user` modules must be enabled
  per-conversation to reach the clarifying-question card for an ambiguous
  Project Context request.** `ask_user`'s default is OFF too
  (`GET /api/v2/social/module_settings/{project_id}` →
  `default_ask_user_enabled: false`), same per-conversation-toggle mechanism
  already documented below for `project_context_builder`. Confirmed live:
  `ChatPage.ensure_module_toggle_checked()` (existing, built for ELITEA-3368)
  works UNCHANGED for the `ask_user` key too (no confirmation toast, same as
  `project_context_builder`).
- **Omitting `ask_user` causes SILENT degradation, not a visible failure.**
  With only `project_context_builder` enabled, the identical ambiguous
  message ("Set up project context for this.") gets a plain text follow-up
  question in the chat response ("There is no project context configured
  yet. Please provide the project background...") — no `ask_user` tool chip,
  no clarifying-question card, no stepper. A test that forgets to enable
  `ask_user` will NOT clearly fail on that precondition — it will just never
  see the card and fail several steps later with a confusing symptom.
- **`ClarifyingQuestionControl.jsx` (confirmed via full source read) renders
  ZERO testids anywhere** — the whole card is a plain `<Box>` with no
  `data-testid`, no `role`, no `aria-label`. Detect the card's
  presence/absence via its custom-text input instead (next bullet).
- **The card's custom-text input has a `placeholder="Your option"` but NO
  `aria-label`/`<label>`** — confirmed live `get_by_label("Your option")`
  returns 0 matches; use `css='input[placeholder="Your option"]'` (rung 4),
  not `label=`.
- **A stepper (`"1/2"`, `"2/2"`, ...) only renders when the question set has
  MORE THAN ONE entry** (`total > 1` in source) — a single-question flow
  (confirmed live reachable with a fuller Q1 answer, see below) shows no
  stepper at all. Don't assert the stepper's mere presence as a flow
  invariant; assert its text only within a test that has already confirmed
  a multi-question run.
- **The submit button's ACCESSIBLE NAME toggles `"Skip"` ⇄ `"Continue"`**
  based on whether the current question has been answered (`answered`
  boolean in source) — no `aria-pressed`/`data-*` state attribute exists, so
  the name itself is the only differentiator. No testid on this button
  either. Flagged as a `question` for the lead/testid-migrator (a genuine
  state-dependent-NAME locator, not a state-dependent-handle violation with
  a cleaner alternative available) — `suggested_testid=
  "chat-clarifying-question-submit-button"` would retire the ambiguity.
- **Selecting an option on a NON-last question auto-advances the stepper**
  (`handleSelectSingle` calls `goNext()`); **selecting an option on the LAST
  question does NOT auto-submit** — the submit button must still be clicked.
  Confirmed live and in source (`if (!isLastStep) goNext()` — the final step
  has no equivalent auto-submit branch). A test that assumes the last
  radio-click alone completes the flow will hang waiting for the response.
- **Option rows have no testid and the nested radio control itself has
  `pointerEvents: 'none'`** — click the Typography/row text instead
  (`get_by_text(exact_option_label)`), confirmed live this reliably hits the
  row's own `onClick`.
- **Live question content for the case's own Test Data message ("Set up
  project context for this.") is a reproducible 2-question sequence**
  (confirmed deterministic 3/3 with a SHORT single-sentence Q1 answer): Q1 —
  open-ended project-background free text; Q2 — single-select "when should
  the model load the full context", options `"Always"` / `"When relevant"`
  (option LABELS stable verbatim across all 3 runs — safe to assert exactly;
  the Q1 question's exact WORDING varies run to run, assert topically only).
  **This is NOT a fixed invariant of the `ask_user` tool in general** — a
  fuller Q1 answer (explicitly stating scope inline) was observed to collapse
  the flow to a SINGLE question before completing. Scope any "N questions"
  assertion to the specific test's own run, never assert it as a general
  product fact.
- **The case-text's named scope options ("current project only / all
  conversations / specific Agent or Pipeline") do not exist anywhere in the
  live card** — this is a case-text/product-intent gap, not a defect (the
  feature's actual purpose — ask for missing info, use the answer — IS met);
  see ELITEA-3369's AFS Known Defects for the full clarification writeup.

## Project Context chip + in-chat Canvas (`generated-entity-chip`, ELITEA-3368)

- **`project_context_builder` module toggle is OFF by default, per-conversation**
  (`GET /api/v2/social/module_settings/{project_id}` → `default_project_context_builder_enabled:
  false`, confirmed live for this project). Every new conversation starts
  with it unchecked — enable via the `+` menu → Modules submenu's
  `modules-toggle-project_context_builder` switch (already in
  `ChatPage.MODULE_TOGGLE_ORDER`) before sending a creation message, same
  mechanism every other module key uses.
- **Submenu-interception gotcha, confirmed live**: after clicking a Modules
  toggle, the submenu/tooltip stays open and its DOM intercepts pointer
  events on the composer underneath (`subtree intercepts pointer events`
  Playwright error on a subsequent `composer.click()`) unless explicitly
  dismissed first (`close_modules_panel()`, or click elsewhere on the page
  body — both confirmed to work live).
- **`generated-entity-chip` is the SAME component used for every in-chat
  create flow** (Agent/Pipeline/Toolkit/Skill/Project-Context "Build with
  AI"/create-via-chat) — `GeneratedEntityChip.jsx`, testid
  `data-testid="generated-entity-chip"`, label text = the entity's name
  (literal `"Project Context"` for this entity type). **NOT YET** a declared
  `ChatPage` field as of this session — only confirmed live via raw DOM
  query, not yet added as a `LocatorDescriptor`. Only renders once
  `!isStreaming && !isLoading` (same `ApplicationAnswer.jsx` gating as every
  other entity-chip type) — wait for the chip, don't assume it's present
  immediately after the response text appears.
- **A bare click on the chip's own `Box` container is a no-op** — confirmed
  live via full source read (`GeneratedEntityChip.jsx` has no `onClick` on
  the main container). The chip must be HOVERED first to reveal two child
  buttons: `role="button" name="Open entity"` (opens the Canvas,
  `onEntityCreated?.(entity, true)`) and `role="button" name="Delete entity"`
  (opens a confirm-delete modal). **Neither button carries a testid** —
  `suggested_testid="generated-entity-chip-open-button"` /
  `"generated-entity-chip-delete-button"`.
- **The in-chat Project Context Canvas reuses `ProjectContextPage`'s
  EXISTING testids verbatim** (`project-context-editor-content`,
  `project-context-save-button`, `project-context-char-counter` — all from
  ELITEA-2272, confirmed identical live inside the chat-hosted Canvas, same
  `ProjectContextEditor.jsx` component the Settings page's "Create" flow
  also renders). Compose `ProjectContextPage(page)` on the SAME `page`
  rather than redeclaring these — same pattern as `AgentCanvasPage`+
  `AgentFormPage`.
- **Canvas heading has NO testid** — `ProjectContextEditor.jsx`'s
  `<BaseEditor title="Project Context">` call never passes `titleTestId`
  (prop exists, wired end-to-end in `EditorHeader.jsx`, same omitted-prop
  gap `mcp-canvas-title`/`agent-canvas-title` had before their own fixes).
  `suggested_testid="project-context-canvas-title"`. Confirmable live only
  by exact text match (`"Project Context"`).
- **Canvas close (X) button has NO testid either** — same `EditorHeader.jsx`
  close `IconButton`, same omitted `closeButtonTestId` prop at
  `ProjectContextEditor.jsx`'s `<BaseEditor>` call site.
  `suggested_testid="project-context-canvas-close-button"`. Scope
  non-positionally to a Canvas-container ancestor and pick the one
  icon-button with no visible text inside that scope — do NOT pick by raw
  page-wide coordinate (an exploration-only scratch-script expedient, never
  a shipped locator shape).
- **Project Context is a per-project SINGLETON, not a list** — the case-text
  phrase "navigate to the Project Context list" does not map to any literal
  UI element; `GET .../project-context` always returns one object (never a
  collection) and the Settings sidebar has a single "Project Context" item,
  not a list/table view. Verify "no duplicate was created" via the same
  singleton GET endpoint (`id` stable before/after an update), not a UI list
  navigation.
- **Project Context is correctly NOT auto-added as a chat participant** —
  confirmed live: immediately after chip/Canvas-open, the expanded
  PARTICIPANTS panel (`expand_participants_panel_via_toggle()`) shows ZERO
  rows (`PARTICIPANT_ROW_PREFIX` count == 0) and no badge of any kind,
  unlike Agent/Pipeline/Toolkit/MCP/Skill creation, all of which DO add a
  participant on completion. This is this entity type's own correct,
  distinct behavior — not a regression of the participant-add pattern.
- **Create path = one tool call that generates AND saves**: the create
  message's tool-chip reads `"Elitea Project Context:
  post_elitea_core_generate_project_context_draft"`, and the content is
  already persisted (confirmed via API GET) with no separate manual Save
  click — matching the sibling (unmerged) ELITEA-3254 test's own documented
  drift note. The UPDATE path instead shows a read-then-write PAIR of chips:
  `"...get_project_context_project-context"` then
  `"...put_project_context_project-context"`.
- **AI-generated content is non-deterministic** (same caveat as the
  AI-generated-table family above) — six separate create-prompt runs this
  session produced six differently-worded responses, all topically
  faithful. Never assert exact generated text; assert non-empty + topical
  keyword presence, and use the API-level `id` for the no-duplicate check.

**Resolved/confirmed during ELITEA-3368 implementation (2026-10-17, extends
the section above, does not supersede any of it):** every handle/quirk
documented above held exactly as analyzed, across 2 independent live runs
(project 575) — the create-message tool-chip's text contains BOTH
`"Elitea Project Context"` and the substring `"generate_project_context_draft"`
(asserted as a substring match, not the full literal string, so this does
not independently re-confirm whether the live text has a `post_elitea_core_`
prefix or any other wrapping — only that the documented substring is present).
`ChatPage.generated_entity_chip`/`open_generated_entity_chip()`
and `ProjectContextChatCanvasPage` (new page object, mirrors `McpCanvasPage`'s
shape) now exist in `pages/chat_page.py` / `pages/project_context_chat_canvas_page.py`
— reuse them rather than re-deriving the hover-then-click sequence or the
canvas-chrome locators on any future case touching this same chip/canvas.
`ChatPage.ensure_module_toggle_checked()` (toast-less toggle) and
`close_modules_panel()`'s zero-message fallback also now exist — reuse
directly. `api.client.ProjectContextAPI` + `project_context_api`/
`clean_project_context` fixtures now exist in this branch's `api/client.py`/
`fixtures/`.
a time; last confirmed by: qa-engineer analyst, ELITEA-2875/2876/2877/2878,
2026-10-16 (supersedes nothing below — new section, other sections unchanged;
previous confirmer: ELITEA-2458, 2026-08-07).
a time; last confirmed by: qa-engineer analyst, ELITEA-3366, 2026-10-19
(supersedes nothing below — new section, other sections unchanged;
previous confirmer: ELITEA-2875/2876/2877/2878, 2026-10-16).

## New conversation + plus-menu participants + warning card (ELITEA-2455, 2026-10-20)

- Submenus (Agents/Pipelines/Toolkits/MCPs) open on HOVER of `*-menuitem`; Agent/Pipeline pick closes the popper, Toolkit/MCP are `role=switch` toggles that keep it open. Menu also has `skills-menuitem`; no "Invite Users" in a private project. Create-new buttons: `agents-create-new-button` ("Create Agent") etc.; item testids `{agents|pipelines|toolkits|mcps}-menu-item-{type}-{project}-{id}`.
- Participants panel collapsed by default (`chat-participants-panel-toggle-button`); group headers AGENTS/PIPELINES/TOOLKITS/MCPS are testid-less text; row ids re-key after first Send (entity id -> participant-link id).
- `chat-participant-warning-icon` is a SIBLING card under the misconfigured row (disconnected MCP: "Server is disconnected! Reconnect it to use. Log in.", amber #F2994A).
- Input "Type your message..." is not a placeholder attribute. Playwright MCP Chrome was missing on this host; repo python Playwright + storage state works for probing.
- Full detail: `l1_new-conversation-add-agent-pipeline-toolkit-mcp-participants_ELITEA-2455.md`.
- **Resolved/added during ELITEA-2455 implementation:** (a) the disconnected MCP participant renders as an *attention card* (no `chat-participant-row-*` testid, before AND after Send; name resolves only after Send) -> only 3 `chat-participant-row-*` exist; the MCP card is found via its `chat-participant-warning-icon` parent. (b) "Type your message..." is not in the DOM at all (placeholder="" and no text/pseudo-element) on DEV. (c) `messages_list` (`chat-message-list`) is not rendered in a blank chat, so `close_plus_menu_popper` times out there; use `close_plus_menu_popper_on_blank_chat` (clicks the greeting). (d) Fixtures `agent_id`/`pipeline_id` share an identical truncated name; spec creates distinctly named ones. (e) A pipeline participant makes the "Hi" send run the pipeline; leaving the chat prompts a "Response generation is still in progress" Switch dialog.

## In-chat Skill creation via the "Skills Builder" module + GeneratedEntityChip (ELITEA-3366, 2026-10-19)

- **`modules-toggle-skill_builder` (listed in `ChatPage.MODULE_TOGGLE_ORDER`,
  chat_page.py:462) is OFF by default on every fresh conversation** —
  confirmed live 6/6. Sending a fully-specified "create a skill..." chat
  message WITHOUT first enabling this toggle was not independently tested
  this pass (every run enabled it first) — don't assume the tool is
  reachable without it; treat the toggle as a hard precondition for any
  Skills-Builder-family case, same as ELITEA-3254/3315/3316's
  `project_context_builder` precondition already documented below.
- **The AI invokes the Skills-creation tool TWICE per turn** — the "Thought
  for N secs" accordion shows 2 identical `chat-answer-model-chip` entries
  reading `"Elitea Skills: post_elitea_core_skills"` (different underlying
  model chips alongside them — `Bedrock-GPT-6-Luna` then
  `Dial-GPT-5.6-Luna` in this environment) for ONE successful skill
  creation. Not investigated further (not a case-relevant anomaly — the
  skill WAS created correctly, confirmed via API, in all 6 runs) but worth
  knowing before assuming "chip count == tool-call count" in a future case.
- **`[data-testid="generated-entity-chip"]`** (`GeneratedEntityChip.jsx`,
  `src/[fsd]/features/chat/ui/chat-created-entity/`) is the SHARED chip
  component for every chat-driven entity-creation flow (agent/pipeline/
  skill/toolkit/project_context) — `ApplicationAnswer.jsx:281`'s single
  render call site, entity-type-parameterized via `entity.entity_type`. Its
  **label text is the entity's raw `name` field** (`entity.entity_name`,
  no prefix) — for a Skill this is the slugified name (e.g.
  `daily-standup-summarizer`), NOT a `"Skill: {Display Name}"` string (case
  authors across this family keep writing the latter in Expected Results —
  confirmed case-text drift, not a defect, see ELITEA-3366's own AFS).
  **The chip's "Open entity" button (`aria-label="Open entity"`, no
  testid) only becomes visible on `:hover`** over the chip container — a
  cold `.click()` without a preceding `.hover()` times out (element
  present in DOM, `is_visible()` false). Clicking it opens the
  entity-specific editor as a right-side Canvas — for Skills, this is
  `SkillEditor.jsx`, which reuses the IDENTICAL `CreateSkillForm.jsx` field
  testids the standalone `/skills/create` page uses
  (`skill-name-input-field`/`skill-description-input-field`/
  `skill-instructions-editor-content`) — zero new testids needed for the
  form fields themselves.
- **Same four-way canvas-chrome testid gap as Pipeline/MCP (documented
  below under "In-chat Create New X canvas family"), now confirmed to
  extend to Skill too**: `SkillEditor.jsx`'s `BaseEditor` call site
  (source-read, `origin/main`) never supplies `titleTestId`/
  `subtitleTestId`/`closeButtonTestId` despite `BaseEditor.jsx`/
  `EditorHeader.jsx` already accepting all three as optional props (same
  plumbing the Agent canvas, ELITEA-2166, already uses). Save/Discard
  buttons (`SkillEditorSaveButton.jsx` / `EditorHeader.jsx`'s
  `Button.DiscardButton`) also carry no testid — reachable via role+name
  ("Save"/"Discard" text, unique within the open canvas) in the meantime.
- **Skill is never auto-added as a chat participant on creation** —
  confirmed BOTH live (no skill-participant UI anywhere, any of 6 runs)
  AND via source trace: `GeneratedEntityChip`'s `onEntityCreated` → (for
  `entity_type==='skill'`) `ChatBox.jsx`'s local `onShowSkillEditor` →
  `useEditSkill.hooks.js`'s `setEditingSkill` — purely local React state,
  no `addNewParticipants`/participant-mutation call anywhere in that
  chain. Contrast with the Agent-creation flow (ELITEA-2166 section below),
  which DOES auto-add + auto-activate the created agent as a participant
  via a completely different hook (`useAgentCreation.js`) — don't assume
  parity across entity types in this family.
- **Description field is AI-rephrased, NOT a verbatim copy of the chat
  message's stated description** — confirmed live, Instructions WAS a
  byte-exact copy in all 6 runs, Description never was (e.g. supplied
  `"Summarizes daily standup notes into action items"` →  stored
  `"Summarizes daily standup notes by extracting blockers, decisions, and
  action items."`). Assert topical content, not exact string, for
  Description in this family — same non-determinism-handling precedent as
  the AI-generated-table-content entry below.
- **`SkillAPI.list_skills()`/`delete_skill()` (existing, `automation/api/
  client.py:1784`/`1855`) is sufficient for this family's cleanup** — no
  new API client work needed. Six throwaway skills (ids 459–471,
  name pattern `daily-standup-summarizer*`) were created and deleted
  live during this analysis session, confirmed zero leaked rows after
  cleanup (`list_skills()` total dropped from 25 → 14 net of the two
  pre-existing originals this session reused).
  Full details: `test-specs/chat-interface/l1_skill-creation-happy-path-with-chip-and-canvas_ELITEA-3366.md`.

## Mid-turn interjection / message queuing (ELITEA-2875/2876/2877/2878, 2026-10-16)

- **Feature-gated, OFF by default per project — gate check before any case in
  this family.** `ChatBox.jsx`'s `isMidturnInjectionEnabled` requires BOTH tiers:
  platform tier (`GET /elitea_core/platform_settings/prompt_lib` →
  `is_midturn_injection_blocked`/`midturn_injection_whitelist_project_ids` — this
  env has it unblocked for everyone, confirmed `is_midturn_injection_blocked:
  false`) AND project tier (`GET /api/v2/social/module_settings/{projectId}` →
  `midturn_injection_enabled`, confirmed **`false`** for this suite's default
  project, `ELITEA_PROJECT_ID`). **The project-tier flag must be turned on before
  any case in this family can run** — `PUT /api/v2/social/module_settings/{projectId}`
  with body `{"midturn_injection_enabled": true}` (confirmed live, 200, persists).
  No UI control reachable without Admin-UI access from this harness (the toggle
  lives at a project-settings "Mid-turn input" card, source-confirmed
  `MidturnInjection.jsx`, hidden entirely — not just disabled — when either tier
  is off) — the API PUT is the only reachable path from automation. **A fixture
  (session- or project-scoped, enable-once / restore-after) is needed before any
  test in this family can run reliably in CI** — flagged as an Automation Hint on
  every member AFS, not duplicated per-file here.
- **Core confirmed testids (all real, on `main`, zero gaps found this pass):**
  `interjection-composer` (data-testid on the composer's outer `Box`, present only
  while `isStreaming && isInjectable` — i.e. appears once the running turn reports
  it is listening, NOT the instant Send is clicked — confirmed live, there is a
  "Waking the agent…"/early-stream window before it as well as after, during
  which it is absent), `chat-inject-button` (send-to-running-agent icon,
  `disabled` while the composer is empty, same send icon as the normal send
  button), `interjection-queue-area` (container, only rendered when
  `pendingInjections.length > 0`), `interjection-queue-label` (exact text format
  **`"Waiting messages – {N}"`** — en-dash `–`, not hyphen; the case texts'
  paraphrase "Waiting messages · N" with a middot is cosmetic case-text drift,
  not a defect — assert the literal en-dash string), `interjection-queue-item`
  (one per queued item, contains the raw message text), `interjection-queue-remove`
  (per-item remove/delete icon, only rendered while `!item.inFlight` — i.e.
  hidden for the head-of-queue item currently being sent, confirmed via source
  read of `PendingInjectionItem.jsx`; not independently click-tested this pass).
- **Stop button has NO testid and NO aria-label** (confirmed via source read,
  `UserInput.jsx` — a bare icon `BaseBtn` wrapped only in a `Tooltip` whose title
  is "Stop generating", not forwarded as an accessible name) — same gap class as
  Regenerate (ELITEA-2181 section above). **Only reliable handle found this pass**:
  DOM-position relative to `chat-inject-button` — it is the icon button
  immediately preceding `chat-inject-button`'s own container `Box` inside the
  composer's `sendButtonContainer` row (confirmed live via `previousElementSibling`
  walk + click, see probe in daily log). **`testid needed: chat-stop-button`**
  on the Stop `BaseBtn` in `UserInput.jsx` — this is the family's own executed
  path (ELITEA-2878), so flag it as a real gap, not a lower-priority item.
- **Attach-blocking mechanism, confirmed live both halves**: the real "Attach
  Files" entry point (`chat-attach-menuitem-button`, inside the `plus-menu-button`
  popper — see ELITEA-2197/2200 section above for why it's not a standalone
  button) renders with the DOM `disabled` attribute present and
  `pointerEvents: none` while a turn is streaming (`disableAttachments ||
  isLoading || isStreaming` in `NewChatInput.jsx`) — a real click during this
  state fires **zero** `filechooser` event (confirmed via Playwright's own
  `page.on("filechooser")` listener, 0 opens). Re-enables (`disabled` attribute
  gone) within ~1s of the turn completing (`InjectionConsumedReport`/stream-end).
  **Drag-and-drop onto the composer during a run is ALSO blocked**, same gate
  (`onDrop` in `NewChatInput.jsx` checks `disableAttachments || isLoading ||
  isStreaming` and short-circuits to `toastError('Attachments are not
  allowed.')` before ever reaching the file-processing path) — not independently
  drag-tested this pass (JS-dispatched `dragend`/`drop` events are unreliable
  for Playwright file transfer simulation without a real OS-level drag; the
  disabled-button + zero-filechooser proof is the stronger, already-live-verified
  signal for this case's actual Pass/Fail criteria).
- **A plain-text interjection sent while attach is blocked carries no attachment
  indicator** — confirmed live, `interjection-queue-item`'s DOM has zero
  `[data-testid*="attachment"]` descendants (there is no attach-while-queued path
  to begin with; `PendingInjectionItem.jsx` only ever renders the item's text).
- **FIFO order, confirmed live for 3 rapid injections ("First message"/"Second
  message"/"Third message")**: `interjection-queue-item`s render in submission
  order (`stopQueueRef.current.push` always appends to the tail — ChatBox.jsx's
  own comment: "so all messages process in submission order rather than
  injecting ahead of the queue"), and each of the 3 produced **exactly one**
  individual agent response in the SAME order they were submitted — verified by
  reading the full message timeline after drain, not just the queue-area
  snapshot. No duplicate or missing responses across 2 independent live runs.
- **Stop preserves the queue, confirmed live, exact mechanism**: clicking Stop
  while N items are queued converts the **head-of-queue item only** into a real
  sent user message immediately (its own placeholder agent response starts
  "Waking the agent…" within ~1s — this is the rescue-then-redrain mechanism,
  `onInjectionReport`/the `isStreaming` effect's "safety net" rescue in
  `ChatBox.jsx`), while the REMAINING queued items stay visible in
  `interjection-queue-area` with a decremented `interjection-queue-label` count.
  The whole queue is preserved and NOTHING is silently dropped, but it drains
  automatically rather than freezing; a case asserting "both queued messages
  visible in the timeline immediately after ONE Stop click" needs amending —
  **CLARIFICATION filed** (see case's own Known Defects/Clarifications
  section) since the live mechanism (auto-resume-drain, not a frozen queue) is
  the correct, by-design behavior (confirmed by the explicit `ChatBox.jsx`
  code comments narrating this exact rescue path), not a defect. After the
  full queue drains, a brand-new message sends and gets a response normally —
  chat is not left broken.
  **Resolved/corrected during ELITEA-2878 implementation (2026-10-17):** the
  line above ("Clicking Stop again continues draining one at a time") in this
  digest's own earlier analyst pass was itself imprecise and is corrected
  here — a SINGLE Stop click rescues the ENTIRE pending-injection map (not
  just the head item) into `stopQueueRef` in one batch (the `isStreaming`
  effect's rescue reads `[...pendingInjectionsRef.current.entries()]`, not
  just one entry), and `drainQueue()` then dequeues that whole batch
  automatically, one item at a time, re-triggered by each turn's own
  `isStreaming` transition — no second click is read anywhere in that path,
  and a second click during the auto-drain is a no-op (nothing left in
  `pendingInjections` to rescue). Decisive re-check: 2 independent headless
  trials, exactly one Stop click each, full drain reached by polling alone,
  cross-verified against the conversation's own API `message_groups` (4
  persisted groups matching the DOM exactly — not a UI-only illusion). The
  implementer-side AFS (`l1_interjection-stop-preserves-queued-messages_ELITEA-2878.md`)
  carries the full correction and the test asserts single-click drain.
- **`conversation_id` API-created conversations reach the interjectable state
  reliably** — confirmed across 10+ independent live conversations this pass,
  zero reproductions of the #1085-class loading-spinner hang (that gotcha is
  tied to raw `sidebar-create-button` clicks, not API-created + direct
  `/chat/{id}` navigation, which is what every probe in this family used).
- **Model used in this environment, `Dial-GPT-5.6-Luna`, answers a "write a
  500-word story" prompt in ~5-6s "Thought for N secs"** — long enough to
  reliably observe the interjection-composer/queue window, but short enough that
  a case relying on a LONGER busy-window (e.g. to queue 3+ messages with real
  typing delay between them, not back-to-back `.click()`) should pad with an
  explicitly slower prompt or accept the fast-model timing; not independently
  stress-tested beyond 3 near-simultaneous injections.

## Folder rename editor — checkmark enable/disable logic + a11y-snapshot gotcha (ELITEA-2458)
- **Full validation logic, read from `FolderItem.jsx` source** (grounds every
  assertion, don't re-derive): `isFolderNameValid = ConversationNameRegExp.test(folderName)`
  where `ConversationNameRegExp = /^[a-zA-Z0-9_[\].()][a-zA-Z0-9_[\].() -]{2,63}$/`
  (3–64 chars total). `isFolderSaveEnabled = isFolderNameValid && (isNewFolder
  || folderName !== name)` — for an EXISTING folder (rename, not create) this
  means BOTH valid AND changed are required to activate the checkmark.
  Tooltip `title={isFolderNameValid ? '' : FolderNameWarningMessage}` — shows
  ONLY when the regex fails (empty, 1–2 chars, bad first-char, bad charset),
  NEVER for "valid but unchanged". Exact tooltip copy (`src/common/constants.js:97`,
  `FolderNameWarningMessage`): `"The folder name should be 3 to 64 characters
  long. It can include letters (a-z, A-Z), numbers (0-9), underscores (_),
  brackets ([]), parentheses (()), dots (.), hyphen(-), and spaces. Please
  note that the first character should not be a space."`
- **The confirm checkmark has NO `data-*` state attribute today** — only a
  CSS `fill` color (bright=active/dim=inactive via `theme.palette.icon.fill.default`
  vs `.disabled`) and `cursor` (`pointer` vs `default`). Confirmed via full
  source read: `onClick={isFolderSaveEnabled ? handler : null}` on a plain
  `Box`, no `disabled`/`aria-disabled` anywhere. Any case asserting this
  button's active/inactive state needs a NEW `data-disabled`/`data-enabled`
  attribute added (`needs-adding`, not yet done as of ELITEA-2458).
- **Accessibility-snapshot gotcha, confirmed live (4 states compared
  side-by-side: empty / 2-char / unchanged-valid / 3-char-changed):** the
  confirm `Box`'s representation in a Playwright `browser_snapshot` CHANGES
  with state. Invalid-name states (empty, "AB") → element appears WITH the
  tooltip text as its accessible name (MUI wires non-empty `title` as
  accessible-name source). Valid-name states (unchanged OR 3-char-changed) →
  `title=''`, no accessible-name attribute, element is either a bare
  unlabeled `generic` (only distinguishable from the adjacent Cancel button
  by DOM position) or PRUNED FROM THE SNAPSHOT ENTIRELY when `cursor` isn't
  `pointer` (the inactive-but-valid "unchanged" state specifically — this bit
  once caused a real accidental misclick onto the Cancel button during manual
  exploration, since only ONE non-textbox `generic` showed up where two
  should have existed). **Only `page.locator('[data-testid="chat-folder-name-confirm-button"]')`
  resolved correctly in all 4 states** — role/label/text locators are not
  just against this project's policy here, they are functionally unreliable.
  Same likely applies to the sibling Cancel button (untested — not exercised
  by ELITEA-2458's case steps).
- **`set_folder_name()`'s documented "append not replace" race is real and
  currently causing visible data pollution** — confirmed live: the shared DEV
  project's folder list carries a `"New folder6New folder"` artifact,
  matching exactly the failure mode `ChatPage.set_folder_name()`'s own
  docstring warns about (a bare `Control+a` losing the race against React's
  re-render of the default value). Always use `.clear()` after focus, per
  that method's existing implementation — don't hand-roll a `Control+a`-only
  clear for any new folder/conversation-name editing code.
- **REGRESSION, filed EliteaAI/elitea-testing-public#1309**: the folder
  dot-menu "Delete" item's `key: 'chat-folder-menu-delete'` (→ testid
  `chat-folder-menu-delete-menuitem` via `DotMenu`'s `item.key` mechanism) has
  been added and lost TWICE in `EliteaUI` history (`de154cc2` added it,
  `8147d5c1`'s own commit message says it re-added a testid "lost by an
  earlier main merge", then `6bec1451` — "Fix rename conversation block
  behaviour" — dropped it a second time). **Absent from both `main` and
  `automation/testids` HEAD as of 2026-08-07.** This silently breaks
  `ChatPage.delete_folder_via_menu()`'s cleanup in `test_folder_creation.py`
  and `test_move_conversation_to_folder.py` (swallowed by their own
  `try`/`except`) — confirmed 19 leaked "New folder"/"New folder6" folders
  sitting in the shared DEV project as a result. **Do not assume
  `FOLDER_MENU_DELETE_ITEM`/`delete_folder_via_menu()` work** until #1309 is
  confirmed fixed — check the ticket before reusing either as a pattern.
- **The Rename dot-menu item has NEVER had a testid** (not a regression, a
  gap — Pin also has none, out of scope unless a future case touches it).
  `DotMenu`/`BasicMenuItem`'s mechanism (`testId={item.key}` →
  `data-testid={testId}-menuitem`) is generic and battle-tested (same
  mechanism powers `chat-conversation-menu-rename-menuitem` on
  `ConversationItem.jsx`'s sibling items) — adding `key: 'chat-folder-menu-rename'`
  to `FolderItem.jsx`'s menuItems array is a one-line, low-risk addition.
- **Tooltip content has no testid** — `@/ComponentsLib/Tooltip` (the specific
  Tooltip wrapper `FolderItem.jsx` uses, distinct from `@/[fsd]/shared/ui`'s
  Tooltip used elsewhere in the Folders feature) is a thin MUI `Tooltip`
  spread-through wrapper; `slotProps={{ popper: { 'data-testid': '...' } }}`
  can be set directly at the call site with no shared-component change
  needed (unlike the `toolkit-field-bucket-info-tooltip-content` precedent,
  which needed a prop threaded through several layers — this one's simpler).

**Resolved/confirmed during ELITEA-2459 implementation (extends the section
above, does not supersede any of it):** live-drove two ADDITIONAL invalid-name
scenarios beyond ELITEA-2458's own {empty, 2-char, unchanged, 3-char-changed}
set — a name with unsupported special characters (`"Folder$$%%"`) and a name
whose first character is a space (`" ValidRest"`, otherwise fully valid).
Both behaved identically to the already-documented invalid states: same
`data-disabled="true"` on `chat-folder-name-confirm-button`, same exact
`FolderNameWarningMessage` tooltip text (verbatim match, not just prefix),
same network-silent no-op click (zero new PUT requests). Confirmed this is
ONE static tooltip message shown for ANY regex-failure reason (length,
change-state, charset, or first-character) — `FolderItem.jsx` does not
differentiate WHY `isFolderNameValid` is false. Also **reconfirmed live**
that `chat-folder-menu-delete-menuitem` is still dead (issue #1309,
unresolved as of this session) — `document.querySelector` returns `null`
for it even though the visible "Delete" menuitem/confirmation dialog still
function by text/role (i.e. the UI-level Delete flow works, only the
specific testid used by `delete_folder_via_menu()` is missing — same
symptom already documented above, now reverified on a fresh session/date).
No new testids or page-object changes were needed for ELITEA-2459 — every
handle ELITEA-2458 added was reused verbatim and all resolved correctly.

## Table/diagram/code canvas editing — the "Edit table"/"Edit diagram" family (ELITEA-2086/2087/2088)
- **Entire component tree has ZERO `data-testid` anywhere** — confirmed via
  full-file reads + `git grep -c "data-testid\|testId"` returning 0 on both
  `origin/main` and `origin/automation/testids` for: `MarkdownTableBlock.jsx`,
  `Canvas.jsx`, `CanvasEditHeader.jsx`, `MarkdownTableEditor.jsx`,
  `EditingPlaceholder.jsx`, `MermaidCodeBlock.jsx`, `CanvasEditor.jsx`. This is
  a large, previously-undiscovered testid gap on a heavily-used chat feature.
- **Shared chrome across ALL canvas-edit types (table/diagram/code)** —
  `Canvas.jsx`'s `CanvasContent` + `CanvasEditHeader.jsx` + `EditingPlaceholder.jsx`
  render identically regardless of `type`/`language` (`'table'`/`'diagram'`/`'code'`),
  only the TEXT content changes (`editButtonTitle`/`editingTitle` computed via a
  ternary in `Canvas.jsx`). One set of testids covers all three:
  `chat-canvas-title` (heading, dynamic text "Edit table"/"Edit diagram"/"Edit
  code"), `chat-canvas-close-button` (X, first button in the header row, no
  aria-label today), `chat-canvas-editing-indicator` (the conversation-pane
  placeholder, dynamic text "Table editing..."/"Diagram editing..."/"Code
  editing..."). **Add these ONCE** — whichever of ELITEA-2086/2087/2088
  implements first should add them; the others just consume, don't
  re-request/duplicate.
- **Per-type edit-icon trigger is a SEPARATE `IconButton` per source component**
  (not shared): `MarkdownTableBlock.jsx`'s own icon (Tooltip "Edit table") vs
  `MermaidCodeBlock.jsx`'s own icon (Tooltip "Edit diagram") — each needs its
  own testid (`chat-table-edit-button` / `chat-diagram-edit-button`), even
  though the resulting CANVAS chrome they open is the shared one above.
- **Interim (pre-testid) reachable handle, confirmed live, NOT for shipped
  automation**: `[aria-label="Edit table"] button` / `[aria-label="Edit
  diagram"] button` both resolved to the correct edit `IconButton` live —
  exact origin of the `aria-label` not independently traced to source (MUI
  `Tooltip` wrapping, not a literal `aria-label` prop anywhere in
  `MarkdownTableBlock.jsx`/`MermaidCodeBlock.jsx`/`Canvas.jsx` — worth a closer
  look if reused, but per policy this is scaffolding-only, not a shipped
  locator).
- **Table editing** (ELITEA-2086/2087): the canvas grid is MUI X `DataGrid`
  (`MarkdownTableEditor.jsx`). Cells addressable via MUI-provided
  `data-field="<ColumnName>"` (NOT custom testids); row-selection checkbox
  column is `data-field="__check__"`. **`.MuiDataGrid-columnHeader`'s own
  `innerText` reads EMPTY** — the visible label lives one level deeper
  (`.MuiDataGrid-columnHeaderTitle`) or just read `data-field` directly
  (more stable). Pagination footer text confirmed exact: `"Rows per page: 50"`
  / `"1–10 of 10"` (MUI default `.MuiTablePagination-root`, not custom-built).
  Cell-edit mechanism: **`dblclick()` required** (single click only
  selects/focuses); the nested cell editor's `input`/`textarea` DOES accept
  plain Playwright `fill()` (unlike the general MUI-form-field `fill()`
  caveat in `mui-patterns.md` — DataGrid's own cell editor wires `onChange`
  directly to input events). **Declared improvisation flagged for reviewer
  sign-off**: DataGrid's per-cell/`data-field` DOM is treated as analogous to
  the #579 sanctioned-exception categories (not a 1:1 match — DataGrid renders
  app data per cell, unlike ReactFlow/CodeMirror) — recommend ONE testid on
  the DataGrid's containing `Box` (`chat-table-canvas-grid`), then scope raw
  `data-field` selectors as children, mirroring the CodeMirror pattern below.
- **AI-generated table content is NON-DETERMINISTIC across generations** —
  confirmed live, two separate runs of the identical prompt ("generate a
  table of top 10 IT companies") produced DIFFERENT row orders (run 1: Apple
  first; run 2: Microsoft first) and a differing column set (a 5th "Market Cap
  (Approx.)" column present in one run, absent the other). **Never assert
  fixed row index or a fixed exact column list** — assert set-membership /
  core-column-presence instead. This applies to any case built on an
  AI-generated-content prompt, not just this cluster.
- **Diagram editing** (ELITEA-2088): the canvas code editor is CodeMirror
  (`.cm-editor`/`.cm-content`/`.cm-line`, one `.cm-line` per source line) —
  a **direct match to the existing #579 sanctioned exception** (same category
  as `mcp_form_page.py:121`'s precedent, no reviewer escalation needed): add
  ONE real testid on the editor's container (`chat-canvas-mermaid-editor-content`),
  scope `.cm-line` raw selectors as children.
- **Real-time Mermaid syntax validation is CONFIRMED WORKING and genuinely
  live** — editing the diagram-TYPE declaration line (`flowchart TD` →
  `flowchart TD edited`, NOT a node-label line) breaks Mermaid syntax and
  immediately surfaces a red error panel: exact text `"Syntax error: Missing
  semicolon, new line, or unexpected characters (Line 1)"` +
  `"Problematic code: <text>"` + a "Quick Fix" affordance (AI-assisted,
  backed by `useGenerateContentBlockingMutation`/`MERMAID_QUICK_FIX` service
  prompt, not exercised live) + `mermaid version 11.16.0` shown. **For a
  happy-path automation assertion (valid re-rendered diagram, not an error
  state), edit a NODE-LABEL line instead of line 1** — confirmed live that
  editing the type-declaration line is what triggers the error, this is a
  case-text ambiguity ("edit one block of text" doesn't specify which),
  not a defect.
- **Canvas→conversation sync on close is CONFIRMED for the error-path edit**
  (closing after the type-line edit above: the conversation's OWN diagram
  render shows the identical error state/text the canvas did) — the
  MECHANISM (canvas state persists to conversation on close) is proven; the
  specific "valid edit → diagram re-renders normally" sub-path was not
  independently re-verified in the same session (time went to the more
  informative real-time-validation discovery) — flagged for the ELITEA-2088
  implementer's first pass, not a blocker.
- **Wait-strategy trap, confirmed live**: a bare `page.wait_for_selector("svg")`
  after sending "generate a mermaid diagram" false-positive-matches an
  unrelated icon SVG elsewhere on the page (nav/sidebar icons) well before the
  actual diagram renders — produced a false "edit icon not found" on the
  first live attempt. Use `wait_for_ai_response()` +
  `wait_for_message_content_stable()` (existing `ChatPage` methods) instead,
  same as any other AI-generated-content wait on this surface.
- **CodeMirror `.cm-line` re-reads can go stale** — an `all_inner_texts()`
  snapshot captured before a `.keyboard.type()` edit, then reused without
  re-querying, read as unchanged even though the live DOM (confirmed via
  screenshot) had updated. Always re-query `.cm-line` fresh after an edit,
  don't reuse a pre-edit locator handle/array.

## Context Management / Auto-Summarization — settings location, autosave defect (ELITEA-2218)
- **Global settings moved**: Context Management + Automatic Summarization now
  live at `/settings/memory` (tab id `memory`), NOT `/settings/personalization`
  (that route 404s via `SettingsRedirect.jsx` — `personalization` isn't in its
  `VALID_TABS` list). `UserProfileSettingsPage.navigate_to_profile()` still
  points at the dead route — fix before reuse.
- **CONFIRMED DEFECT, filed #1129**: on `/settings/memory`, the THREE numeric
  fields (Max Context Tokens, Preserve Recent Messages, Target Summary
  Tokens) do not autosave — typed value shows on-screen, zero network calls
  fire on blur, value reverts on reload. Toggle controls on the SAME form
  (Context Management toggle, Context Editing toggle) autosave correctly
  (`PUT /api/v2/social/author/`, confirmed persists). Root cause:
  `useFormikAutoSaveOnBlur` (blur+dirty gated, in `MemoryFormContent.jsx`) vs
  the toggles' `onChange` handlers calling `onAutoSaveRequested()` directly —
  the three numeric fields' `onChange` handlers (`handleNumericInputChange`,
  `handleMaxTokensChange`) never call `onAutoSaveRequested()`. Do not use
  these fields to configure a custom threshold; use the per-conversation
  "Edit context settings" modal instead (below), or accept the default
  (confirmed live: 10,000 tokens).
- **Context Management + Automatic Summarization are ON by default** for a
  fresh session/user (`context_enabled: true`, `enable_summarization: true`
  confirmed via both the settings form and a new conversation's
  `meta.context_strategy.enabled: true`).
- **Missing testids** (none of these have `data-testid` in source, confirmed
  via file read of `MemoryContextManagement.jsx`/`MemorySummarization.jsx`):
  Automatic Summarization toggle, Summarization Instructions textarea, Target
  Summary Tokens input. Also the Preserve Recent Messages input — the
  existing `UserProfileSettingsPage.preserve_recent_messages_input` field
  CLAIMS `testid="preserve-recent-messages-input"` but this does not exist in
  source (dead/aspirational testid, existing tech debt, uses a forbidden
  `fallback=`).
- **Context Budget panel (chat side) is behind a COLLAPSED-by-default
  Participants panel** — must call `ChatPage.expand_participants_panel()`
  first (existing method; a from-scratch reimplementation of its click
  heuristic did not reproduce the same result on the first try in this
  session — reuse the merged method, don't re-derive).
- **"Edit context settings" per-conversation modal** (`context-settings-button`,
  opens `ContextStrategyModalContent`) has its OWN explicit Save button +
  `submitForm()` — a DIFFERENT code path from the broken global-settings
  blur-autosave. Source-reviewed only (not click-verified this session) as
  the recommended path to set a custom low threshold without hitting #1129.
  **None of this modal's fields or its Save button have a `data-testid`
  either** (confirmed via file read — zero hits) — needs `add-data-testid`
  work across the board if this path is used.
- **Not reached live this session** (time budget, after isolating #1129): the
  actual max-token summarization trigger, the "Summarizing the chat history"
  indicator (no handle found anywhere in `chat_page.py` or discovered live),
  and the warning-state affordance near the token bar as it approaches max.
  First implementer pass on ELITEA-2218 should confirm these.

## File attachments — 10-file limit, unsupported-type rejection, toast severity (ELITEA-2197/2200)
- **The real "Attach Files" control lives INSIDE the "+" (plus-menu) popper,
  not as a standalone visible button.** `ChatPage.attach_files_button`
  (`automation/pages/chat_page.py:55-58`, `testid="chat-attach-button"`) is
  **dead — that testid does not exist anywhere in `EliteaUI/src`** (confirmed
  `git grep` against both `origin/main` and `origin/automation/testids`, zero
  hits); the field only "works" today via its (forbidden-in-new-code)
  `fallback=`. Reach the real control via: click `[data-testid="plus-menu-button"]`
  (pre-existing, on-main) to open the popper, then click the "Attach Files"
  row inside it (`button[aria-label="attach files"]` — 2nd match of that
  selector on the page; the 1st match, bbox `28×28` at the composer's bottom
  toolbar, is a separate, functionally-hidden `AttachmentButton` instance
  with `pointerEvents:none` — do not target it).
- **`AttachmentButton` (`PlusChatButton.jsx`) renders THREE times**: (1)
  hidden/`pointerEvents:none` instance at `PlusChatButton.jsx:336` (ref'd,
  never click-targeted), (2) the real popper item at `PlusChatButton.jsx:373`
  (`showLabel`, text = `"Attach Files\n{N} left"`) — THIS is what
  ELITEA-2197/2200 touch, (3)+(4) separate instances in `UserMessage.jsx`
  (edit mode) and `NewChatInput.jsx` — not explored this pass. Needs a
  `testId` prop threaded through the shared component, set ONLY at the
  popper call site (`chat-attach-menuitem-button`) — per the shared-component
  testid rule, don't hardcode a feature name inside `AttachmentButton` itself.
- **The popper does not auto-close after a file-chooser selection.** Its
  `isOpen` state persists across the native OS dialog. A second click on
  `plus-menu-button` right after selecting files **toggles it CLOSED**
  (don't re-click to "confirm" the menu is still open — just re-query the
  existing, still-open popper's elements).
- **The "Attach Files" popper item becomes `disabled` once `attachments.length
  >= 10`** (`isAtMaxCapacity` in `AttachmentButton.jsx`), showing
  `"Attach Files\n0 left"`. A disabled MUI button never fires `onClick` — no
  file picker, no toast. This means the case-text flow "attach 10, then
  separately attempt an 11th" is **unreachable** live — filed as a
  clarification, issue #1122. The `toastWarning`
  (`"You've reached the {N}-file limit. Only the first {N} will be
  processed."`) only fires from `validateAttachmentFiles()`'s count check
  **inside a single file-chooser selection** that itself exceeds remaining
  capacity (e.g. select 11 files in ONE action when 0 attached, or select 2
  when 9 are already attached) — confirmed live: selecting 11 `.txt` files at
  once correctly triggers the warning and keeps exactly the first 10
  (selection order, `fileArray.splice(allowedCount)`).
- **`FileList.jsx` (`EliteaUI/src/components/Chat/FileList.jsx`) renders the
  attachment chips — ZERO testids anywhere in this component** (confirmed via
  full-file read, not just grep). Per-chip `Box` (no testid), its remove (X)
  icon (no testid), the `"+N"` overflow `Button.BaseBtn` (no testid,
  `aria-label="Show more files"`), and the overflow `Menu`'s per-item
  `MenuItem`s (no testid, **not** `keepMounted` — items only exist in the DOM
  while the overflow menu is open) all need `add-data-testid` work. The
  visible-vs-overflow split is **container-width-dependent**
  (`useGetComponentWidth` + `Math.floor(availableWidth / 208)`, confirmed
  live: `1700px`-wide viewport → 4 visible + `"+6"` overflow for 10 total) —
  automation must assert the SUM (visible + parsed overflow number), never a
  hardcoded "N visible" count.
- **Toast severity/dismiss have no testid either** (`EliteaUI/src/components/Toast.jsx`).
  `[data-testid="toast-message"]` (pre-existing, on-main) covers only the
  message TEXT node — the outer `Alert` (which carries `severity` as a CSS
  class, e.g. `MuiAlert-colorWarning`/`MuiAlert-colorInfo`) and its
  auto-rendered MUI default close button (`aria-label="Close"`, from the
  `onClose` prop) both need new testids: `toast-alert` +
  `data-severity={severity}` on the `Alert` (state-via-`data-*` on a stable
  identity, matching this project's own established pattern), and
  `toast-dismiss-button` via a custom `action` prop (MUI's default close
  icon has no prop path for a testid without one).
- **CONFIRMED DEFECT, filed #1121**: the unsupported-file-type toast
  (`"Invalid file types detected: {file} ({ext}). Only {allowed} files are
  allowed."`) renders with `severity="info"` (blue, info icon) — NOT an
  error-level severity, despite the feature's own naming and the case's
  "error banner" framing. Root cause: `AttachmentButton.jsx`'s
  `displayErrorMessages()` calls `toastInfo(...)` for the invalid-type
  branch while its sibling 10-file-limit branch (same function) correctly
  uses `toastWarning(...)`. Message text/dismiss/non-attachment are all
  correct — only the severity color/icon is wrong.
- **Allowed extensions are backend-driven and dynamic** (`useAllowedExtensions()`
  → `GET` document-loaders query) — don't hardcode the full list in an
  assertion; match the toast's stable prefix/suffix instead (`"Invalid file
  types detected: {file} ({ext}). Only "` … `" files are allowed."`).
- **Non-attachment check ordering matters**: the rejected-file toast's own
  message TEXT contains the filename substring, so a naive
  `page.get_by_text(filename)` "not attached" check will false-positive
  while the toast is still open. Dismiss the toast first, then check.

## Users participant type — mention, removal, avatar overflow (ELITEA-2168)
- **"All users" dropdown footer item is BROKEN — filed #1119.** Clicking it
  inserts nothing into the composer and a follow-up send goes through the
  normal LLM path (message count +2, not +1). Root cause: `DropdownFooter.jsx`
  passes the literal string `'All users'` into `ChatBox.jsx`'s
  `onSelectParticipant`/`NewChat.jsx`'s `onSelectThisParticipant`, which
  expects a real participant object and has no `@everyone` special case (that
  only exists in `onSelectUserMention`, the handler for the COMPOSER'S OWN
  typed-`"@"` popper). **Working alternative, confirmed live**: type `"@"` in
  the composer, select "Everyone" from `UserMentionList` — inserts
  `"@Everyone "` correctly and correctly suppresses the LLM response.
- **Individual user mention DOES work both ways**: clicking a user's row in
  the participants dropdown inserts `"@Name "` into the composer (confirmed
  live) — same mechanism as typing `"@"` and picking that user from
  `UserMentionList`.
- **"No LLM response" is a structural, not timing, fact.** `isSendingToUser`
  sends (to one user or `@everyone`) never create an assistant-message
  placeholder at all (`initializeNewMessages()` in
  `src/common/initializeNewMessages.js`) — assert via message-count delta
  (+1, not +2), never a timed "nothing appeared" wait.
- **Composer's typed-`"@"` mention popper (`UserMentionList`/
  `UserMentionItem`) has ZERO testids anywhere** — needs
  `chat-user-mention-list` (container) + `chat-user-mention-item-{id}`
  (dynamic; the "Everyone" row's id is the literal string `@everyone`).
- **"Users" dropdown rows (`UserMenu.jsx`) have no per-row testid** — unlike
  `ParticipantItem.jsx` (Agents/Pipelines/Toolkits/MCP), which already carries
  `chat-participant-row-{uniqueId}`. Needs
  `chat-participant-row-user_{userId}_{projectId}` (same
  `getChatParticipantUniqueId()` shape) so the already-existing, already-
  shared `chat-participant-remove-button` can be scoped to one specific row.
  The "Remove user?" confirm dialog itself is the SAME shared
  `Modal.DeleteEntityModal` agent-removal already uses — no new dialog handle
  needed, `components.mui.Dialog` works as-is.
- **Residual-hover gotcha reproduces for user rows too** (previously only
  documented for `remove_agent_participant()`): after confirming a removal,
  `page.mouse.move(0, 0)` before hovering the NEXT row is needed or the
  delete icon may not reveal (same fix, same root cause: a lingering
  real-mouse `:hover` on the now-gone element).
- **"Add users" modal chip delete icon has no testid.** Each chip
  (`add-users-chip-{userId}`, pre-existing) has a nested untestid'd
  `<svg class="MuiChip-deleteIcon">` — needs
  `add-users-chip-remove-{userId}` (dynamic). Clicking it removes the chip
  from the pending selection (never exercised by ELITEA-2167, which only
  ever adds chips, never deselects one before confirming).
- **Blind-Escape trap on `click_add_users_confirm()` after a chip removal.**
  That helper unconditionally presses `Escape` first to close a results
  popper — fine after a fresh option SELECTION (a popper is genuinely open),
  but if the immediately-prior action was a chip DELETION (no popper open at
  that point), the same `Escape` instead closes the whole "Add users" dialog,
  discarding the selection. Click `add_users_confirm_button` directly in that
  sequence instead.
- **Expanded USERS section (5-avatar + "+N" overflow)** — separate component
  (`ExpandedParticipantsList.jsx`) from the collapsed badge
  (`CollapsedPerticapantsList.jsx`); only visible once the Participants panel
  is expanded, and needs > 5 total "users"-type participants to show the
  overflow. `usersToDisplay = users.slice(0, componentWidth <= 200 ? 3 : 5)`,
  overflow text = `` `+${users.length - usersToDisplay.length}` `` (no
  testid on the overflow `Typography` — needs
  `chat-participants-users-overflow-count`). Avatar itself already has
  `chat-participants-users-avatar` (pre-existing).
- **Expanding the panel HIDES the collapsed-badge testid entirely** — while
  expanded, `chat-participants-badge-users` (and its nested `-button`) is not
  rendered at all (`ExpandedParticipantsList.jsx` doesn't emit it), so any
  `get_participants_badge_count()`/`open_participants_popover()` call after
  expanding will time out until the panel collapses back.
  `collapse_participants_panel()` (legacy raw-JS heuristic) FAILED live this
  session (`expand_participants_panel()` worked); `page.reload()` is a
  working interim fallback. The panel's own expand/collapse `IconButton`
  (`Participants.jsx`) has NO testid — needs
  `chat-participants-panel-toggle-button` with a `data-expanded` state
  attribute (testid=identity/state=data-* ruling), since this case's own
  steps directly depend on the toggle, not just incidental exploration.
- **Live user roster for search** (client-side substring filter, confirmed
  this session): `Hrach Sargsyan`, `Levon Dadayan`, `Mariam Hakobyan`,
  `Tatiana Bontsevich` (same four ELITEA-2167 already uses), plus
  `Daniyar Chambylov`, `Ihar Bylitski` (new this session) — six distinct
  users now confirmed live in this environment, enough to exercise the
  5-avatar-plus-overflow case without reusing the same four names twice.

## Conversation context menu — "Move to" submenu (ELITEA-2135/2137)
- **CONFIRMED DEFECT, filed EliteaAI/elitea-testing-public#1117**: the "Move
  to" menu item's submenu (Create folder / Back to the list / existing
  folders) does NOT open reliably. Hovering it (even real mouse movement +
  1.5s dwell, 0/2) and keyboard `ArrowRight` (0/1, after `ArrowDown`×2 focus)
  never open it. A plain click — the item's own coded activation gesture
  (`ConversationItem.jsx`: `hasSubMenu: true`, `DotMenu.jsx`'s
  `BasicMenuItem`: `onClick={subMenuItems?.length ? onClickMenu : onClick}`)
  — opened it on the first attempt in roughly half of ~6 isolated repros and
  needed a second click the rest of the time; clicking again while it IS
  open closes it (backdrop click-away). **Automation workaround**: click,
  poll for `.MuiPopover-root` count to go 1→2 (or for
  `chat-move-to-create-folder-menuitem` to become visible) within ~350ms,
  retry the click if not — reaches the open state reliably within 1–2
  attempts every time. See `ChatPage.open_move_to_submenu()` (specced,
  ELITEA-2135's AFS).
- Submenu items previously rendered ZERO testids regardless of `key` — a
  SEPARATE, purely cosmetic gap from the defect above: `DotMenu.jsx`'s
  `BasicMenuItem` nested-submenu rendering (`subMenuItems.map(...)`) never
  forwarded `testId` to `subCommonProps` at all. Fixed this pass (commit
  `cf348d32`, `automation/testids`): `chat-move-to-create-folder-menuitem`,
  `chat-move-to-back-to-list-menuitem`, `chat-move-to-folder-{folder_id}-menuitem`
  (dynamic, one per existing folder — the `folderItems.map()` call in
  `Conversations.jsx` had NO `key` field at all before this pass, which ALSO
  meant two same-named folders — e.g. two default-named "New folder"s —
  collided on React's fallback key (`subMenuItem.key || subMenuItem.label`),
  producing a live-confirmed "two children with the same key" console
  warning; fixed by the same `key` addition).
- Toast on move: `Chat moved to "${targetFolder.name}" folder successfully`
  (source: `useMoveToFolderConversation.hooks.js`) — WITH quote marks around
  the folder name; the case texts' paraphrase ("Chat moved to [folder name]
  folder successfully") omits them — cosmetic case-text drift, not a defect.
- "Move to" is DISABLED while the conversation is pinned
  (`ConversationItem.jsx`: `disabled: isPinned || ...`) — a pin/move-to test
  pairing needs an UNPINNED conversation.
- "Move to" > "Create folder" seeds a CLIENT-SIDE-ONLY placeholder folder
  (`isNew: true`, default name "New folder") the instant it's clicked; the
  REAL server-side folder + the actual conversation move only happen on
  confirm (`moveTargetConversationToNewFolder()`: `createFolder()` THEN
  `onMoveToFolderConversation()`) — same two-phase shape ELITEA-2132 already
  documented for the CHATS-header create-folder button, but this entry
  point's confirm ALSO moves a conversation in the same action (and DOES
  show a toast) — the two "Create folder" entry points are similar-looking
  but functionally different flows, don't conflate them.

- STAGE2 re-check (2026-12-04, ELITEA-2135): single click opened the submenu first try; hover still does not. After a
  move-to-existing-folder the target folder is already `data-expanded="true"` — don't click-toggle it blindly. Menu has 7
  items (Rename, Move to, Playback, Export, Share, Pin on top, Delete). Folder seeding via `ChatPage.create_folder_via_api`.

## Pin conversation (ELITEA-2149)
- `chat-conversation-menu-pin-menuitem` (pre-existing, ELITEA-2114) — single
  click, no submenu, NOT affected by the "Move to" defect above (0 flake
  across every repro this pass).
- "Pin on top" is DISABLED when the conversation is already inside a folder
  AND not currently pinned (`disabled: !isPinned && !!conversation.folder_id`)
  — pin tests need an conversation that's NOT inside a folder.
- ADDED this pass (commit `cf348d32`): `data-pinned="true"/"false"` on
  `chat-conversation-item-{id}` (mirrors the pre-existing `data-active`
  attribute, ELITEA-2114); `chat-pin-icon` testid on the inline `PinIcon`
  usage inside `ConversationItem.jsx` (conditionally rendered
  `{isPinned && !isPlayback && <PinIcon .../>}` — confirmed live 0→1 count
  transition on pin, not a static/always-present icon).
- Panel order (source-confirmed, `Conversations.jsx`'s literal JSX order):
  pinned folders → `<PinnedConversations>` → unpinned folders →
  date-grouped/ungrouped conversations. Live-verified 2 of these 4 tiers
  (pinned conversation Y=56, well above "Today" heading Y=178–260 across
  repro runs) — a full 4-tier live check needs a seeded pinned FOLDER, which
  no case so far has needed; flagged as a follow-up opportunity, not done.
- No success toast on pin (`usePinConversation.hooks.js`'s
  `onPinConversation` only calls `toastError` on FAILURE) — don't wait for
  one.

## Conversation search (ELITEA-2162)
- `conversation-search-button` (on-main) opens `conversation-search-input`
  (on-main) + an X/clear icon — but the folder/date-group list is **not**
  replaced on click alone; it stays visible until a query is actually typed
  (500ms debounce). Case text sometimes implies immediate replacement — it
  isn't (issue #1114).
- The X/clear icon (`IconButton onClick={handleSearchClear}` in
  `Conversations.jsx`) has **no testid** — needs `add-data-testid`
  (`conversation-search-clear-button`).
- Filtering is server-driven: `GET /elitea_core/folder/prompt_lib/{projectId}
  ?...&query=<value>&grouped=true`, case-insensitive substring match on
  conversation name. Matching rows get testid
  `chat-conversation-item-{conversation.id}` — **on `automation/testids`
  only**, not yet on `main` as of 2026-08-03.
- Clicking a result: URL becomes `/chat/{id}?name=<name>`, search input stays
  visible (doesn't auto-close).

## Modules panel / internal tools toggle (ELITEA-2162)
- `plus-menu-button` (on-main) → **hover** (not click) the `Modules`
  menuitem, testid `internal-tools-menuitem` (on-main; same-element
  conditional pair, `undefined` on the unused branch — compliant #277
  shape (a)). Existing `ChatPage.internal_tools_menuitem` field uses a raw
  `has-text("Modules")` locator instead of this testid — pre-existing tech
  debt, worth fixing when next touched.
- 7 toggle switches render (`role="switch"`, MUI `Switch.BaseSwitch`), each
  with **zero testid** — only locatable via accessible name (`label` prop =
  the tool's `title`). Stable underlying keys (from
  `internalTools.constants.js`): `image_generation`, `data_analysis`,
  `internal_mcp`, `planner`, `pyodide`, `swarm`, `lazy_tools_mode`. Needs
  `add-data-testid` with a dynamic pattern: `modules-toggle-{tool_key}`.
- Toggling any switch PUTs `meta.internal_tools` via
  `useConversationEditMutation` (same endpoint family as
  `ConversationAPI.rename_conversation`), then shows the app-wide
  `toast-message` toast with text **`"Modules configuration updated"`**
  (lowercase "u" — case text across ELITEA-2162/2464 says "Updated", issue
  #1115).
- **`Escape` does NOT close the panel** (live-confirmed: switch count stayed
  at 7 after `Escape`). Closing requires an outside click (anywhere in the
  main chat/message area) — that took the switch count to 0.

## Slash-mention ('/') toolkit/MCP picker (ELITEA-2202/2203/2204)
- Component tree: `SlashSuggestionList.jsx` (`EliteaUI/src/[fsd]/features/chat/ui/slash-suggestion-list/`)
  renders `NewParticipantList` (`EliteaUI/src/pages/NewChat/Recommendations/`,
  **shared** with `RecommendationList`/`SearchResultList`) for the toolkit-pick
  phase, and its own `ToolList`/`ToolItem` (NOT shared elsewhere — confirmed via
  `git grep -rl "ToolList"` inside `src/`) for the tool-pick phase. **Every one
  of these 4 files has ZERO testids** — confirmed via full-file read AND
  `git grep -c "data-testid\|testId"` returning empty for all four against both
  `origin/main` and `origin/automation/testids`.
- Trigger: typing `/` as the first character of an empty composer (via
  `chat-message-input`, pre-existing on-main) opens the picker. Dropdown title
  DOM text is title-case `"Mention Toolkit or MCP"` (CSS-uppercased on screen to
  "MENTION TOOLKIT OR MCP" — assert the title-case string, not the visual caps).
  Empty-state body text (zero toolkit/MCP participants): exact string
  `"No matching results"`.
- Closes via **outside click** (`ClickAwayListener`, confirmed live). Do **not**
  use `Escape` — same architecture as the Modules panel documented above, which
  is live-confirmed NOT to close on `Escape`; not independently isolated for
  THIS popper, but the shape is identical, so treat as the same quirk.
- Only conversation **participants** of type Toolkit/MCP ever appear
  (`filteredParticipants` filters `activeConversation.participants` client-side
  — a toolkit that exists in the project but isn't a participant never shows).
- Selecting a toolkit: composer becomes `/{toolkit_name}` (no trailing space),
  and a SECOND list appears titled `` `{toolkitName} available tools` `` (DOM
  text lowercase, CSS-uppercased on screen), populated from
  `toolkitDetails.settings.selected_tools` (non-MCP) or
  `settings.available_mcp_tools` (MCP) — i.e. whatever `selected_tools` the
  toolkit was CONFIGURED with, not a fixed list. `useToolkitsDetailsQuery` has a
  brief `isToolsFetching` loading state before the list renders.
- Selecting a tool: composer becomes `/{toolkit_name}/{tool_name} ` — **WITH a
  trailing space** (`onSlashCommitMention`'s replacement is
  `` `${mentionToken} ` ``) — assert the trailing space, it's the confirmed
  mechanism, not incidental whitespace.
- **Add-participant mechanism differs from the AGENT flow** (existing
  `ChatPage.add_toolkit_participant()`, `chat_page.py:3910-3952`, is NOT
  reusable here): Toolkits/MCPs entries in the plus-menu (`toolkits-menuitem`/
  `mcps-menuitem`, both **on-main**) render as **toggle switches**
  (`showToggle: true` in `PlusChatSubmenu.jsx`) — clicking a row toggles
  participant membership WITHOUT closing the submenu (contrast with Agents'
  select-and-close). The search inputs (`{section}-search-input`) and per-row
  items (`` `${sectionKey}-menu-item-${item.key}` ``, live-confirmed concrete
  shape: `toolkits-menu-item-toolkit-{project_id}-{toolkit_id}` /
  `mcps-menu-item-mcp-{project_id}-{toolkit_id}`) are all real testids —
  **on `automation/testids` only**, commit `73595e8d` ("add data-testid for
  plus-menu entity items/rows (ELITEA-2094)"), not yet on `main`.
- **Quirk, confirmed live**: closing the plus-menu popper (`Escape`) and
  re-clicking `plus-menu-button` to switch from the Toolkits submenu to the
  MCPs submenu **toggles the whole popper CLOSED** instead of reopening it —
  same "second click on an already-open popper closes it" shape already
  documented above for the Attach-Files popper. Fix: go directly from Toolkits
  to MCPs by clicking `mcps-menuitem` within the SAME already-open outer
  popper (these top-level items are `onMouseEnter`-triggered, and Playwright's
  `.click()` hovers first, so a plain `.click()` on `mcps-menuitem` works
  without needing to reopen anything).
- `mcps-menuitem`'s visibility is gated by `useIsMcpVisible()` (platform
  settings `mcp_exposure_enabled`/`mcp_in_menu_enabled`) — confirmed live via
  `GET /elitea_core/platform_settings/prompt_lib`: both `true` in this
  environment.
- **CLARIFICATION filed, issue #1125**: ELITEA-2204's case text names an
  expected tool `list_collections`, which is not a valid tool name in this
  environment (backend rejects it — corroborated by a pre-existing error
  already in this repo's own `automation/reports/archive/junit_20260722_212653.xml`,
  from before the suite's `create_artifact_toolkit()` factory was fixed). The
  live, correct tool name for the same capability is `list_indexes`.
- Icon differentiation per participant type (`EntityIcon.jsx`) has real,
  different SVG components per type but **zero testids on any of them** — out
  of scope to testid (shared across many unrelated call sites); the type-label
  TEXT ("Toolkit"/"MCP"/"agent"/"pipeline", `NewParticipantCard.jsx`'s
  `participant.type` ternary) is the practical, in-scope assertion signal
  instead.
- **Environment note (569+ stale artifact buckets already present)**: this
  project's `/artifacts/buckets/default/{project_id}` list already carries
  500+ `autotest-*` buckets from prior sessions before this pass added one more
  — `ArtifactAPI.delete_bucket()` 404'd on both the plain-name and compound-ID
  URL forms for a bucket created and confirmed-existing minutes earlier in the
  SAME session (toolkit cleanup via `ToolkitAPI.delete_toolkit()` succeeded
  fine). Not independently root-caused this pass (pre-existing, wide-spread
  pattern, not a new regression) — flagging for whoever next does bucket
  hygiene, not filed as a defect.

## Agent Hub ("Catalog") participant read-only canvas + per-conversation LLM override (ELITEA-2075)
- **Naming drift, case-text only**: the sidebar nav item is **"Catalog"**
  (`EliteaCatalog.jsx`, route `/elitea-catalog`), NOT "Agent HUB" — `AgentHub`
  is only a legacy redirect source (`RouteDefinitions.AgentHub = '/agents-hub'`
  → redirects to `/elitea-catalog`). The agent detail modal's action button
  is **"Start Chat"**, not "Start conversation". Both are stale case-text,
  not defects — assert the live labels.
- **CONFIRMED DEFECT, already tracked #1043** (re-encountered, not re-filed):
  the Catalog agent-detail modal's "Start Chat" button has no loading guard —
  clicking it before `AgentModal.jsx`'s own `getPublicApplicationDetail` fetch
  resolves throws `TypeError: Cannot read properties of null (reading
  'version_details')` and silently no-ops (no navigation, no toast). Confirmed
  live 2/2 on a fast click, 0/2 on a click after a ~1.5s wait. Automation must
  wait for the modal's own content (e.g. the "Show instructions" link or
  conversation-starters block) to render before clicking Start Chat — this is
  synchronization, not defect-masking.
- **"View settings" is the SAME `EditParticipantButton`/`#EditButton` as
  "Edit agent"** (`ParticipantActions.jsx`) — its tooltip and aria-label swap
  to "View settings" specifically when `canEdit` is false (public/Agent-Hub
  agent + no edit permission on it). Reached via: expand collapsed Participants
  badge (`chat-participants-panel-toggle-button`) → hover the agent row → click
  `#EditButton` (no dedicated testid on this button itself — it's a raw `id`
  attribute, not `data-testid`; confirmed `aria-label="View settings"` is
  present and stable, but per project locator policy this element still
  **needs a real `data-testid`** — e.g. `chat-participant-edit-view-button` —
  since it's on this case's own executed path).
- **The canvas that opens is `AgentEditor.jsx`/`CreateAgentForm`'s shared
  edit surface** (SAME component tree as the "+ Create New Agent" canvas
  ELITEA-1920/2166 already documented above), NOT a separate read-only view.
  `isPublic={!canEditIt}` (passed to `BaseEditor`/`EditorHeader`) is what:
  (a) renders the "Public" label (plain `Typography`, text "Public", **no
  testid**) instead of Discard+Save buttons, (b) sets `canEditModel =
  canEditIt || !!onPublicLlmOverride` — TRUE for a public agent specifically
  *because* the chat canvas passes a `onConversationLlmOverride` callback, so
  the LLM selector is the ONE editable control by design, not an oversight.
  Confirmed live: `model-selector-name`/`model-selector-button`/
  `model-settings-button` (all pre-existing, on-main, shared with
  `AgentDetailPage` — same `LLMModelSelector.jsx` widget) all present and
  clickable; `agent-canvas-title`/`agent-canvas-subtitle`/
  `agent-canvas-close-button` (pre-existing) show "Reflexion"/"v1.0".
- **Model change is saved to the chat PARTICIPANT's `entity_settings.llm_settings`
  (`onChangeParticipantSettings`), never PUT to the agent's own version** —
  confirmed live: selecting a model or clicking Apply in the settings dialog
  fires ZERO `PUT`/`PATCH`/`POST` request containing "application" in the URL.
  Confirmed persistence: closing the canvas (`agent-canvas-close-button`) and
  reopening it (View settings again) in the SAME conversation still shows the
  overridden model — this is the case's "changes are saved per conversation
  only" contract, live-verified both halves (persists in-conversation, never
  reaches the backend agent record).
- **Model dropdown option text drift**: the case's literal "Anthropic Claude
  4.5 Sonnet" does not exist verbatim in this environment; the live option is
  named **"Azure Claude Sonnet 4.5"** (11 total models in the
  `model-selector-option-*` list this session). Match by a partial/case-
  insensitive "sonnet" + "4.5" filter, not the exact case string.
- **TOOLS module toggles are functionally inert, not just visually greyed**:
  confirmed live — the `<input type="checkbox" role="switch">`'s `checked` JS
  property (read via `page.evaluate`) is unchanged before/after BOTH a raw
  `page.mouse.click()` at its bounding-box center AND a Playwright
  `.click(force=True)`, and zero network calls fire. **Do NOT assert via the
  `disabled`/`aria-disabled` HTML attributes** — neither is actually set on
  the raw `<input>` in this component (MUI disables it through a different
  mechanism); assert via the `checked` property staying constant across a
  click attempt instead. 4 toggles visible without scrolling (Attachments,
  Data Analysis, Image creation, Agents & Pipeline Builder) + a "Show all"
  expander; no testid on any of the 4 (each only has an icon + label text).
- **Model Settings dialog (`model-settings-dialog`, pre-existing, shared
  `LLMSettingsDialog.jsx`) — REASONING slider + MAX COMPLETION TOKENS +
  CAPABILITIES all confirmed live** for this model: `model-settings-
  reasoning-slider` (pre-existing) renders Low/Medium/High; MAX COMPLETION
  TOKENS shows a Default/Custom radio pair (`model-settings-max-tokens-section`
  pre-existing, container only — the two radios themselves have no testid);
  a "Capabilities" section (own `CapabilitySection.jsx`, **zero testid**,
  conditionally rendered only when the model supports vision and/or
  reasoning) showed "Image analysis" + "Reasoning" chips for this model.
  **Selecting "High" reasoning has no dedicated per-level testid or click
  target** — `ReasoningSlider.jsx`/`DiscreteSlider.jsx` renders one invisible
  click-trigger `Box` per mark, absolutely positioned by percentage
  (`left: {(value-min)/(max-min)*100}%`) OVER the slider control, each with
  `pointerEvents: 'none'` at the CURRENTLY-selected mark (so it can't be
  re-clicked, only dragged). Confirmed live mechanism: click within the
  `model-settings-reasoning-slider` container's bounding box at
  `x = box.x + box.width - 5` (rightmost ≈ 100% position = "High") — this is
  a bounding-box-relative click, not a stable handle; needs a `data-testid`
  per mark (e.g. templated `model-settings-reasoning-level-{level}`) if this
  becomes a recurring automation need beyond this one case.
- **The Apply button in `LLMSettingsDialog.jsx` has NO testid** (confirmed —
  `AgentDetailPage`'s own docstring already flagged this as "out of scope,
  only Cancel exercised" for ELITEA-1880/1881; THIS case is the first that
  needs to click it). Located this session via `get_by_role("button", name=
  "Apply")` (single match, MUI `Button.BaseBtn` text "Apply") — needs a real
  `model-settings-apply-button` testid added. Same gap for "Reset to
  defaults" (only rendered when `onResetToDefaults` is passed, i.e. only in
  this per-conversation-override flow — not exercised by this case's steps).
- **Composer participant-chip text is "Viewing..." for a public/Agent-Hub
  agent** while its own canvas is open — a THIRD state alongside the already-
  documented "Editing..." (own agent) — confirmed live, `chat-{participant}-
  v{version}-chip` area. Same transient-state family as issue #709
  (clarified, not a defect).

## Sibling TMS cases — near-duplicate scope
ELITEA-2463 (search) and ELITEA-2464 (Modules panel) are both still
`draft`/unautomated (tracking cards #971/#972) and are, respectively, a more
granular breakdown of ELITEA-2162's steps 1–4 and 5–9. Once ELITEA-2162's
spec merges, both should very likely resolve `already-covered` /
`extend-existing` against it — sequence their analysis after this one lands.

## Streaming / in-progress response widget (ELITEA-2181)
- **DEV re-verified 2026-10-20:** every handle below now has a testid on DEV (`chat-answer-loading-placeholder`, `-thought-accordion`, `-model-chip`, `-pause-scroll-toggle`, `chat-copy-button`, `chat-regenerate-button`) and is declared in ChatPage. `/app/chat` reopens the previous conversation -> scope counts to `chat-message-item` last. Platform banners (`platform-banner-center` dialog / `-corner`) block composer clicks. Generation ~12-15s today.
- The "loading indicator" shown between Send and content-arrival is
  `RotatingMessages.jsx` — text-cycling placeholder ("Waking the agent…", …),
  NOT a `CircularProgress` spinner. No testid.
- Once content starts, a "Thought for `<n>` secs" accordion
  (`ApplicationThinkView.jsx` → `ActionView.jsx`) carries the model-name chip
  AND the "Pause scroll"/"Resume scroll" toggle — both scoped to that
  accordion, not the message bubble or page level. Neither has a testid.
  Clicking the toggle flips its own label (confirmed) — that's the stable
  automation signal, not a scrollTop delta (only proves out when the
  conversation's content genuinely overflows the viewport).
- Message action icons (Read-out/speaker, Copy, Regenerate, Delete) only
  render **on hover** over the message block. Confirmed testids:
  `chat-read-out-button`, `chat-delete-button` (both on `main`). Copy has
  NO testid but does get an MUI-auto-injected `aria-label="Copy to
  clipboard"` (its `StyledTooltip` wraps the `IconButton` directly).
  **Regenerate has NEITHER testid NOR aria-label** — its `StyledTooltip`
  wraps a bare `<Box>`, breaking MUI's auto aria-label injection. The page
  object's existing `copy_message_button`/`regenerate_button`
  `LocatorDescriptor`s reference stale, nonexistent testids
  (`message-copy-button`/`message-regenerate-button`) — pre-existing tech
  debt (not introduced by ELITEA-2181), still functioning today only via
  their `fallback=` role/aria-label lookups. Don't reuse those dead names
  when adding real testids — follow the live sibling convention instead
  (`chat-copy-button`/`chat-regenerate-button`).
- The last message's `Answer` block carries a **same-element,
  state-conditional testid** (`ApplicationAnswer.jsx:640`):
  `data-testid={isLastMessage ? 'skill-test-last-response' :
  'chat-answer-content'}` — pre-existing tech debt (not this case's
  anti-pattern to fix). For any single-exchange test the value will be
  `skill-test-last-response` (misleadingly named — unrelated to Skills).
  Scope through the parent `chat-message-item` container instead of either
  literal string.
- This environment's default chat participant answered "write a poem"
  requests by invoking a file-writing TOOL (visible via "I'll create this
  poem in a file for you." + an artifact reference), not a plain text
  completion — full generation took 34–54s across 4 live runs. Don't assume
  a short prompt like this completes quickly; size waits ≥90s.

## "+ Create New Agent" canvas + Build with AI (ELITEA-1920/2166)
- `ChatPage.open_create_new_agent_canvas()` (plus_menu_button → hover
  agents_menuitem → click agents-create-new-button) opens `AgentCanvasPage`,
  which renders the SAME `CreateAgentForm.jsx` as `/agents/create` — including
  its conditional `GenerateAgentButton` (`generate-agent-open-button`,
  entityType !== 'pipeline'). Build-with-AI works identically inside the
  canvas as on the standalone create page (same testids, same network
  contract) — confirmed live, ELITEA-1920.
- **Completion wiring differs by host page.** `/agents/create`'s
  `onAgentCreated` auto-navigates to `/agents/all/{id}` (ELITEA-1909). The
  chat canvas's `onAgentCreated` is `src/hooks/chat/useAgentCreation.js`
  instead: it adds the created agent as a chat participant
  (`addNewParticipants`) and auto-activates it — URL stays on
  `/chat?edited_participant_id={id}`, NO navigation away. Don't reuse
  ELITEA-1909's "wait for /agents/all navigation" pattern here; wait on
  `AgentCanvasPage.title` (switches to the agent's name post-creation) or the
  Participants popover instead.
- Participants panel: `ChatPage.open_participants_popover(timeout, section="agents")`
  (pre-existing, ELITEA-2166) — reuse directly, don't re-derive.
- Composer shows `"Editing..."` (not the agent name) while that agent's own
  canvas/editor is still open — a transient state, already documented +
  clarified (issue EliteaAI/elitea-testing-public#709). Don't mistake it for
  a broken participant-name display.

## Fragility note — `switch_project()` to an already-active project
In a from-scratch `sync_playwright` script (no pytest fixture chain),
calling `ChatPage.switch_project(<already-active-project-id>)` was observed
once to leave the composer stuck behind a permanent `MuiCircularProgress`
loading overlay that then blocks `plus-menu-button` clicks entirely (30s
timeout, `<div class="MuiBox-root css-1qkypnf">` intercepts pointer events).
Skipping the redundant switch (project was already correct) avoided it
entirely. Not reproduced through the normal pytest fixture chain — flagging
as a possible transit-path fragility for a from-scratch driver, not filed as
a product defect (never observed via the real test suite's own fixtures).

## HITL sensitive-action authorization card + direct-toolkit-call chip rendering (ELITEA-2211..2215)
- **Admin UI Guardrails (`${ELITEA_URL}/admin/app/configuration#guardrails`)
  is NOT served on `localhost:5173`** — confirmed live this pass
  (`page.goto()`, body text literally `"Page not found. Try Home page"`,
  under the normal app shell/sidebar). This is a pre-existing, ALREADY
  DOCUMENTED constraint (`tests/ui/admin/test_guardrails_cleanup_only.py`'s
  own comment: "Admin UI isn't served on localhost"); every case in this
  cluster whose precondition is "toolkit configured with HITL authorization"
  (ELITEA-2211/2212/2213/2214) needs the SAME `pytest.mark.guardrails`
  marker + CI-against-deployed-env execution path the existing
  `TestSensitiveToolLiveReload` (ELITEA-3748) already uses — not a new gap.
- **Sensitivity is toolkit-TYPE scoped, not per-toolkit-instance.**
  `GuardrailsAdminPage.add_sensitive_tool(toolkit_type, tool_name)` marks
  the tool sensitive for EVERY toolkit of that type project-wide. Any new
  test using this must clean up (`remove_sensitive_tool` + `save_configuration`)
  or it silently breaks unrelated tests that call the same tool name on a
  different toolkit instance of the same type.
- **`ChatHitlActions.jsx` (`EliteaUI/src/[fsd]/features/chat/ui/chat-hitl-actions/`)
  is the sensitive-action card's source** (read in full this pass, not just
  grepped). Confirmed testids: `sensitive-action-panel` (container, only
  rendered when `guardrail_type` is `sensitive_tool`/`parallel_sensitive_tools`),
  `sensitive-action-authorize-button`. **NO testid exists** on: the "Block"
  button (same component, `variant="alarm"`), or ANY element in
  `BlockWithCommentControl.jsx` (collapsed trigger, expanded textarea,
  Cancel button, Submit button) — confirmed via full-file read of both
  components, zero `data-testid` occurrences outside the two named above.
  These testids currently exist ONLY on `AgentDetailPage`
  (`sensitive_action_panel`/`sensitive_action_authorize_button` fields,
  `pages/agent_detail_page.py:188-189`) — `ChatPage` (the main chat, used
  by this cluster's "no agent" flow) has ZERO HITL/sensitive-action
  `LocatorDescriptor`s today; they need to be added there too (same
  underlying React component, same testids apply).
- **The Block-with-Comment collapsed trigger and its expanded-state Submit
  button are TWO SEPARATE DOM elements with the SAME visible label**
  ("Block with Comment") — `BlockWithCommentControl.jsx` swaps its entire
  return branch on `open` state (not a same-element ternary, so canon
  ruling #277's same-element-pair rule does not apply here). Each needs its
  own distinct testid; text-based disambiguation would be ambiguous/fragile.
- **Toolkit/tool-call chip has NO testid** (`ActionView.jsx:360`,
  `data-testid={toolkitType === 'model' ? 'chat-answer-model-chip' : undefined}` —
  only the `model` branch is named). Confirmed live (direct toolkit call,
  no agent, `delete_file` on a fresh artifact toolkit): the rendered chip
  text is `"{toolkit_name}: {tool_name}"` (colon-separated, via
  `ActionView.jsx`'s `buildTitle(': ', true)`) — e.g.
  `"autotest-hitl-tk-749815: delete_file"`. A turn can render **multiple**
  model chips (2 observed live for one multi-step reasoning chain: Sonnet +
  Haiku) alongside exactly ONE toolkit/tool chip — don't assert a fixed
  chip count without accounting for the model-chip count being
  data-dependent.
- **Message-composer mechanics (from-scratch script, not the `ChatPage`
  fixture chain):** `page.keyboard.press("Enter")` after typing into the
  composer does NOT submit the message — confirmed live, the text just sat
  in the composer. Must click the actual send button
  (`[data-testid="chat-send-button"]`) — matches `ChatPage.send_message()`'s
  own default (`use_enter=False`), so this is a from-scratch-script pitfall,
  not a real page-object gap.
- **Reloaded/history conversation view collapses the thought accordion by
  default** (`aria-expanded="false"`) and shows a plain-text summary
  (`data-testid="skill-test-last-response"`) instead of the live chip row —
  the model/toolkit chips only render once the accordion is (re-)expanded
  (`[data-testid="chat-answer-thought-accordion"] button` click). Don't
  assert chip presence on a freshly-reloaded/history-navigated conversation
  without first expanding it.
- **Test-data-hygiene finding (not a defect in scope for this cluster):**
  the project had **588 artifact buckets** at analysis time. A throwaway
  bucket created this pass could NOT be deleted via `ArtifactAPI.delete_bucket()`
  — both the bucket-name and the `p--{project_id}.{bucket_name}` fallback
  paths returned 404 immediately after creation. `artifact_bucket` fixture's
  teardown swallows this (`logger.warning`, non-fatal,
  `fixtures/data_fixtures.py:487-489`), so failures accumulate silently
  across runs. Likely root cause of the 588-bucket pileup; worth its own
  investigation outside this cluster.
- **An unambiguous, single-target chat message is required to reach a real
  tool-call attempt** when the toolkit is scoped to a project with many
  buckets — confirmed live: the literal ELITEA-2211 case text ("remove from
  the bucket all files") produced a CLARIFYING QUESTION from the LLM
  ("you have 588 buckets... which one?"), never a tool call, given the
  ambient bucket-count noise above. Naming the bucket explicitly in the
  message reliably reaches a real tool-call attempt (confirmed live twice).

## In-chat "Create New X" canvas family — Pipeline/MCP (ELITEA-2079/2085, 2026-08-03)

Covers the `+` menu's **Pipelines** and **MCPs** submenus → their respective
"Create New …" in-chat canvases. Both canvases are the SAME shared
`BaseEditor`/`EditorHeader` chrome + entity-specific form, exactly like the
Agent canvas (ELITEA-2166) — confirm-as-you-go still required, but the shape
below is now load-bearing precedent for any sibling case in this family
(Toolkit-from-chat, ELITEA-2080-2083, is the one remaining unexplored
sibling and should follow the identical pattern).

- **Entry-point testids, both confirmed on-main ✓**: `pipelines-menuitem` /
  `mcps-menuitem` (hover-triggered, `PlusChatButton.jsx`'s static
  `EXPANDABLE_ITEMS`), then `pipelines-create-new-button` /
  `mcps-create-new-button` (`PlusChatSubmenu.jsx`'s
  `${sectionKey}-create-new-button` pattern — `sectionKey` = the raw
  `SUBMENU_KEYS` value, i.e. `"pipelines"`/`"mcps"`, NOT a display label).
- **Pipeline-canvas Flow Editor is the SAME `EditorPanel` component the
  standalone `/pipelines/all/{id}` page uses** (`PipelineEditor.jsx` imports
  `@/pages/Pipelines/Components/EditorPanel`) — `PipelineDetailPage`'s
  existing methods (`add_node`, `switch_to_yaml_view`/`switch_to_flow_view`,
  `get_yaml_content`, `get_node_count`) work UNCHANGED on the chat canvas.
  Same reuse pattern for the MCP-canvas form: `ToolkitEditor.jsx` renders the
  identical `ToolkitForm`/`ToolkitTypeSelector` the standalone
  `McpFormPage`/toolkit-creation flow uses — `toolkit-form-name-input`,
  `toolkit-field-url-input`, `toolkit-field-client_secret-input-field`,
  `toolkit-type-card-mcp`, `toolkit-connection-status`, `category-filter-tab`
  ("Local"/"Remote", 2 instances — disambiguate with `.filter(has_text=...)`)
  all confirmed **on-main ✓**, identical testids, zero new form-field work.
- **`get_yaml_content()` MUST be used for YAML-line assertions — never raw
  `inner_text()` on the editor.** CodeMirror's gutter renders line-numbers
  BEFORE the content lines in DOM order, so `inner_text()` on the whole
  editor yields `"1\n2\n3...19\nentry_point: LLM 1\nnodes:\n..."` — numbers
  first, content after. A naive read silently misaligns "line N" assertions.
  `PipelineDetailPage.get_yaml_content()` (existing, `.cm-line`-scoped)
  already avoids this.
- **Four-way canvas-chrome testid gap, confirmed across BOTH Pipeline and
  MCP canvases (BaseEditor/EditorHeader-level, not entity-specific code):**
  `BaseEditor`/`EditorHeader` already support optional `titleTestId` /
  `subtitleTestId` / `closeButtonTestId` props (wired end-to-end, confirmed
  by reading `EditorHeader.jsx`) — ELITEA-2166 supplied them ONLY at
  `AgentEditor.jsx`'s call site (`agent-canvas-title` /
  `agent-canvas-close-button`). Neither `PipelineEditor.jsx` nor
  `ToolkitEditor.jsx` supplies them at all — confirmed live: the close-X
  button (first header button, no text, no aria-label) and the post-save
  canvas title both resolve via testid on the Agent canvas but NOT on
  Pipeline/MCP. `testid needed` on each remaining call site:
  `pipeline-canvas-close-button` (Pipeline; title not needed by any case yet);
  `mcp-canvas-title` + `mcp-canvas-close-button` (MCP — `ToolkitEditor.jsx`
  ALSO renders the plain-Toolkit-creation canvas through the same component,
  so both must be threaded conditionally: `isMCP ? 'mcp-canvas-*' :
  undefined`, leaving the Toolkit path's own future testid for whichever
  case first touches it).
- **Canvas create-mode Save/Create buttons are two DIFFERENT components with
  different gaps**: `CreateApplicationSaveButton.jsx` (Agent/Pipeline
  create-mode) still has ZERO testid on `main` despite ELITEA-2166's AFS
  recommending `agent-save-button` — re-flag if you hit it, the fix hasn't
  landed yet. `CreateToolkitButton.jsx` (Toolkit/MCP create-mode, a
  DIFFERENT component) also has zero testid — `testid needed:
  mcp-canvas-create-button` (`isMCP`-conditional, same shape as above). The
  EDIT-mode Save button (`SaveApplicationButton.jsx`) already carries
  `agent-save-button` unconditionally and DOES work as-is inside both the
  Pipeline and (presumably) Toolkit/MCP chat canvases — confirmed live for
  Pipeline. This misleading-name quirk is already tracked as issue #1040.
- **Participant infra is fully generic and needs NO new work for
  Pipeline/MCP participant types**: `PARTICIPANTS_BADGE`/`PARTICIPANT_ROW`
  dynamic templates already in `chat_page.py` work unchanged —
  `chat-participants-badge-pipelines`/`-mcp`,
  `chat-participants-badge-icon-pipelines`/`-mcp`, and
  `chat-participant-row-{pipeline,mcp}_{id}_{project_id}` all confirmed live.
  PARTICIPANTS panel groups by entity-type heading exactly as case text
  describes ("PIPELINES" / "MCPS" sections, confirmed verbatim).
- **Disconnected-participant warning icon has NO testid**: `ParticipantWarning.jsx`
  (shared between MCP and Pipeline misconfigured-participant rendering per
  issues #684/#687) has zero `data-testid` anywhere. `testid needed:
  chat-participant-warning-icon` — UNconditional (component is already
  entity-agnostic, not a per-caller hardcode situation). Exact confirmed
  live text for a disconnected Remote MCP: `"Server is disconnected!
  Reconnect it to use. Log in."`
- **Known test-robustness gotcha (issue #1085) reproduces easily on THIS
  surface** if you drive a brand-new conversation via a raw
  `sidebar-create-button` click without the `conversation_id` fixture's
  readiness handling: the center message-pane can show a persistent loading
  spinner (an overlay `MuiBox` that swallows clicks/covers the composer)
  for far longer than a short fixed wait — reproduced live, root-caused to
  the SAME class of issue as #1085 (conversation-list load time under
  accumulated local test data), NOT a defect in whatever feature you're
  actually testing. The real fixture-driven suite (`conversation_id` +
  `navigate_to_chat(conversation_id=...)`) does NOT hit this — verified live
  by re-running `test_chat_interface.py::TestSendingMessages` (5/5 passed)
  in the identical environment immediately after reproducing the hang in a
  raw script. **Always use the `conversation_id` fixture for message-send
  assertions on this surface**, never a bare `+Chat` button click + short
  wait, regardless of which entity/canvas the case is actually about.
- **Known pre-existing console noise, dedup-checked, do not re-file:**
  issue #656 ("unique key prop" React warning in `CategorySection.jsx`)
  fires on EVERY toolkit-type-picker render (Toolkit AND MCP creation,
  chat-canvas AND standalone) — filter it the same way `test_edit_instructions`
  filters its own known #538 noise.

**Resolved/added during ELITEA-2464 implementation (2026-08-07):** the Modules
panel documented above (ELITEA-2162 section) now renders **8** toggles, not 7 —
live-confirmed a new **"Ask User"** toggle (`data-testid="modules-toggle-ask_user"`,
tool key `ask_user`) between "Python Sandbox" and "Swarm Mode". Both ELITEA-2162's
merged spec and ELITEA-2464's case text predate it (product change, not a defect —
filed as clarification EliteaAI/elitea-testing-public#1293).
`ChatPage.MODULE_TOGGLE_ORDER` was extended with the new entry in its live DOM
position (additive; the 7 pre-existing entries are unchanged) so the covering
spec's dynamic `len(MODULE_TOGGLE_ORDER)` count assertion stays correct. The
plus-menu's full top-level item list was also live-confirmed this session (non-Team
project): exactly 6 items in DOM order — Attach Files, Modules, Agents, Pipelines,
Toolkits, MCPs (no "Invite Users" — Team-project-only, per the existing
`invite_users_menuitem` docstring).

**ELITEA-3254 (2026-10-16) — `project_context_builder` module, confirmed
live.** Enabling this toggle (already in `MODULE_TOGGLE_ORDER`) and sending a
chat message that both describes the project AND asks to generate+save a
context makes the AI invoke a tool whose live chip reads `"Elitea Project
Context: put_project_context_project-context"` — it both generates AND
persists in one call (confirmed via a follow-up API GET,
`/elitea_core/project_context/prompt_lib/{project_id}/project-context`,
content length ≤2500). A message with no project description in it (just
"generate a project context for this project") makes the AI ask a
clarifying follow-up instead of invoking any tool. Full detail + the family
AFS: `test-specs/settings-project-params/_surface.md` and
`l1_project-context-char-limit-enforced-across-surfaces_ELITEA-3252.md`.

**Resolved/added during ELITEA-3254 implementation (2026-10-16):**
`ChatPage.close_modules_panel()` clicks the top-left corner of
`chat_messages_scroll_container`, which does not exist yet on a brand-new
conversation with zero messages (confirmed live: `.count() == 0`) — the
method would hang on its own `expect(...)` otherwise. Fixed to fall back to
`self.page.mouse.click(10, 10)` (equally "outside" the Modules popper) when
the scroll container isn't rendered yet; unchanged when it is. Also added
`ChatPage.ensure_module_toggle_checked()`: `click_module_toggle()` waits for
a confirmation toast that `project_context_builder` never shows (confirmed
live, 10s timeout), so the new method polls the switch's own checked state
instead and is click-idempotent (no-ops if already checked).

**ELITEA-3370 (2026-10-19) — `skill_builder`/`project_context_builder`
default-OFF + server-side enforcement, confirmed live.** Both toggles are
`False` by default on a never-touched fresh conversation (confirmed live via
`is_module_toggle_checked()` immediately after `sidebar-create-button`).
With either disabled, the AI **never attempts the tool call at all** — no
`chat-answer-tool-chip` renders, confirming this is enforced server-side via
`meta.internal_tools` (the predict payload), not merely a disabled UI
control (`ChatBox.jsx:3183` passes `internal_tools` straight through, source
read on `origin/main` in `EliteaUI`) — a more explicit/insistent chat message
does not bypass it (tried 3/3 this run). Enabling `skill_builder` mid-
conversation and re-sending only affects the NEW request; the earlier
message/response pair is byte-identical before/after (string-equality
checked). **New handle, not previously documented anywhere in this suite:
`[data-testid="generated-entity-chip"]`** — renders inside an AI message
only when a chat-builder module (Skill confirmed this run; likely also
Agent/Pipeline/Project-Context, not independently verified for those) ACTUALLY
created/persisted an entity; absent when the owning module is disabled.
Distinct from `chat-answer-tool-chip` (the tool-invocation label, which also
only renders when the tool fires) — `ChatPage` has no `LocatorDescriptor`
field for either the entity chip yet; `chat-answer-tool-chip` was used
ad-hoc via raw locator in this exploration, worth promoting to a class-level
field when an implementer first touches it. Also re-confirmed (same flake
class `click_module_toggle()`'s docstring already names for
`project_context_builder`): `skill_builder`'s toggle-click sometimes raced
`click_module_toggle()`'s `expect_response` wait into a `TimeoutError` even
though the switch DID flip and a toast WAS shown when polled directly —
`ensure_module_toggle_checked()` is the robust helper for this module too,
not just `project_context_builder`.

**ELITEA-3372 (2026-10-19) — `internal_mcp`/`ask_user` positive path +
`generated-entity-chip` confirmed for Agent/Pipeline too + Guardrails WORKS
on DEV.** Three load-bearing findings this pass:
1. **`generated-entity-chip` fires for `entity_type: 'agent'` and
   `'pipeline'`, not just `'skill'`** — confirmed live via
   `ChatPage.GENERATED_ENTITY_CHIP`/`message_has_generated_entity_chip()`
   (added by ELITEA-3370's implementation, unchanged, direct reuse — no new
   page-object work needed for THIS case).
2. **The Ask-User clarifying card's trigger is genuinely non-deterministic**
   for identical messages across fresh conversations — confirmed ~14 live
   runs, same message ("Create an agent for customer support" and
   variants) sometimes produces the card (`ClarifyingQuestionControl.jsx`,
   `get_by_placeholder("Your option")`), sometimes the AI proceeds directly
   and the `generated-entity-chip` appears with no card at all. This is a
   genuine LLM routing decision, not a test-infra flake — any automation
   touching Agent/Pipeline-builder creation via chat MUST branch (poll for
   either outcome), never assert the card always/never appears. Full
   evidence table in ELITEA-3372's own AFS § Known Defects/Clarifications —
   don't re-derive, reuse that table. **No `data-testid` on either the
   custom-option `TextField` or its submit button** (`Continue`/`Skip` same-
   element ternary, `ClarifyingQuestionControl.jsx`) — reachable via
   `get_by_placeholder("Your option")` (rung 3) and
   `get_by_role("button", name="Continue")` (rung 2, re-query after
   filling — the accessible name changes from `"Skip"` once answered).
   `testid needed: ask-user-custom-option-input` /
   `ask-user-clarifying-submit-button`.
3. **Admin UI Guardrails (`/admin/app/configuration#guardrails`) IS served
   on DEV** — confirmed live, `add_sensitive_tool`/`is_tool_in_sensitive_list`/
   `save_configuration` all worked exactly as the existing
   `GuardrailsAdminPage` methods already document. This is the OPPOSITE of
   the long-standing localhost gap the ELITEA-2211..2215 HITL cluster AFS
   (2026-08-03 section above) and `test_guardrails_live_reload.py`'s own
   comments describe — that gap is specific to `localhost:5173`, not DEV.
   **A test whose Guardrails precondition runs against DEV (per the 2026-10
   cut-over this whole suite now targets) does NOT need
   `pytest.mark.guardrails`/a CI-only gate** — don't copy that marker onto a
   new DEV-targeted HITL test by habit; it would wrongly exclude it from the
   normal local loop. The ELITEA-2211..2215 cluster's specs are still
   unautomated as of this pass (no corresponding files under
   `automation/tests/`) and should be re-examined against this finding when
   next picked up — their AFS's "CI-only, localhost doesn't serve Guardrails"
   framing is accurate for the environment they were analysed against but
   is stale advice for a DEV-targeted implementation.
4. **`ChatPage.add_toolkit_participant()` can be blocked by a lingering open
   popper** — confirmed live: adding a toolkit participant right after
   closing the Modules panel (same conversation, same session) intercepted
   the method's own internal click on a stale popper subtree
   (`[data-testid="skills-menuitem"]`/a leftover tooltip, "intercepts
   pointer events" per the Playwright error). Fix: `page.keyboard.press("Escape")`
   + an outside-point click (`page.mouse.click(10, 10)`) before calling
   `add_toolkit_participant()` when it follows ANY other popper interaction
   in the same conversation — not previously documented because earlier
   HITL AFS (ELITEA-2211) never chained it after a Modules-panel sequence.

## ELITEA-3316 (2026-10-19 blocked; 2026-10-20 RE-EXECUTED OK): project scoping of Skills Builder
- 2026-10-20: ran live, skill created only in project 575; absent in 470 and 1 (API lists). Needs `APP_PREFIX=/app` when `.env.test` is missing. See AFS.

- Projects in selector (`project-selector-trigger-combobox`; options `select-option-{id}`): Public=1, Private=575 (active), Elitea Automation=470.
- First-load `platform-banner-center` dialog blocks clicks until `platform-banner-close` ("Got it"); after hovering Modules, a tooltip popper intercepts the composer click (click elsewhere/Escape first).
- DEV chat produced no reply (only the model chip) for 120s on a Skills Builder message; same as ELITEA-3367. See AFS l1_skill-builder-runtime-context-current-project-only_ELITEA-3316.md.


## Skills Builder happy path (ELITEA-3366, re-verified 2026-10-20)
- Create conversation BEFORE enabling `modules-toggle-skill_builder`; otherwise the toggle is lost and the model replies in prose with no tool call.
- `ensure_module_toggle_checked` works for skill_builder after hover on `internal-tools-menuitem`. Chip `generated-entity-chip` label = slugified name; canvas fields via `skill-*-input-field`; instructions/description are AI-rephrased.
- Scripted headless probes work (Playwright MCP chrome missing); dismiss `platform-banner-center` first.


## Ask User clarification card (ELITEA-3367, live 2026-10-20)
- Trigger is model-discretionary: `Create a skill for onboarding` with skill_builder+ask_user on asks in only ~3/17 fresh conversations; otherwise creates the skill directly. Detect branch by waiting on `input[placeholder="Your option"]` vs `generated-entity-chip`.
- Card: radio rows (title+description), `Your option` free text, `Skip`->`Continue` once answered, `Previous/Next question`, counter `1/2`. Click on option auto-advances; radio input is overlay-covered (click the visible row). Submit -> card gone, answer summary `1. q / answer` in the message, then `post_elitea_core_generate_skill_draft` + `post_elitea_core_skills` run and one chip appears. Full AFS: l1_skill-creation-ask-user-clarification_ELITEA-3367.md.
- DEV chat answers again as of 2026-10-20 (earlier "no reply" notes are resolved).

## Export chat modal (ELITEA-3784, 2026-10-20)

- Entry: conversation hover 3-dot menu -> `chat-conversation-menu-export-menuitem` (right-click opens nothing). Menu on a Private-project chat has 7 items incl. playback, share-external.
- Modal testids all on DEV: `export-chat-modal`, `-chat-name`, `-option-without|with`, `-option-description`, `-cancel-button`, `-export-button`; `-progress`/`-browser-download-note`/`-large-warning` conditional (source only).
- "With attachments" option disabled when chat has no attachments.
- DEV export is ENCRYPTED: download name `<name>_<date>_<time>.json.enc`, body starts `ELITEA-CHAT-ENC/1`. Success toast "Chat exported successfully"; modal closes.
- Platform announcement dialog on DEV intercepts hover/click: dismiss `platform-banner-close` first.
- Playwright MCP browser binary missing in this environment (chrome not found); scripted pytest-playwright chromium probes work.

### ELITEA-3764 addendum (2026-10-21): export WITH attachments
- Seed: `attach_files_via_menu([3 files])` + `send_message` on an API-created chat; modal option label becomes `With attachments (3 files · 36 Bytes)` (summary query, loads async - option disabled while loading).
- Selecting it swaps description to the ZIP sentence; Export click shows `Exporting chat... 3 files` + `export-chat-modal-progress` + button "Exporting..." (transient; capture with a MutationObserver installed before click). Download `<name>_<date>_<time>.zip.enc`, encrypted (`ELITEA-CHAT-ENC/1`), toast "Chat exported successfully", modal closes.
- Needs `APP_PREFIX=/app` exported if `.env.test` is absent, else all pages 404.

### ELITEA-3762 addendum (2026-10-22): export chat WITH text messages, no attachments
- Chat with 2 AI exchanges: modal identical (title, desc "Only chat messages will be exported as a JSON file."); download `<name>_<date>_<time>.json.enc`, 3055 B, `ELITEA-CHAT-ENC/1` header (encrypted; content unverifiable). Toast already gone when read after `save_as` - assert it right after the click.
- `ConversationAPI` has only list/create/delete: messages must be seeded via UI send_message.

## Stop generation (ELITEA-2182, 2026-10-20)

- **Timeline on DEV (Haiku 4.5), "generate a poem"**: Stop control renders ~0.5s after Send (bubble "Waking the agent..."), agent bubble shows `Thinking` ~2.3s, final text ~2.9s, Stop disappears the moment final text starts. Windows are short: poll <=100ms, never 500ms+.
- **Stop in the thinking phase REMOVES the turn**: user bubble + partial agent bubble vanish from the timeline (new chat -> `li` count 0, sidebar keeps an empty "Generate poem" row, URL `/chat/<id>?name=Generate+poem`); composer returns to `chat-send-button` with the exact original prompt restored in `chat-message-input`, editable. Input is `disabled` ~100ms right after the click.
- **Stop button without injection**: `chat-inject-button` is absent when mid-turn injection is off, so `ChatPage.STOP_BUTTON` (scoped under it) cannot resolve; the Stop is then the only `button` in the composer footer with no `data-testid` and no `aria-label`. Use `midturn_injection_enabled` fixture or declare a second anchor.
- **Send click needs `force=True`** (MUI overlay intercepts); `platform-banner-close` toast/modal ("Announcing ELITEA 2.0.7") can cover the composer on a fresh session - dismiss it.
- **Transit flag**: `ChatPage.navigate_to_chat(conversation_id=...)` timed out (15s `wait_for` in a pytest scratch run, 2 attempts) while a plain `page.goto('/app/chat/<id>')` + waiting for `chat-message-input` worked - possible regression/flake (#1847 networkidle class), worth watching.

### ELITEA-2183 addendum (2026-10-20): send after Stop
- After Stop (restored input), `fill("")` + `fill("hello")` + `send_message("hello")` works: user + assistant reply, no error toast, no `generate a poem` bubble remains. Reply completes ~12s (Copy button).
- `ChatPage.wait_for_ai_response(initial_count=N)`: N = count BEFORE the send (AI at N+1); `n+1` hangs 60s.
- `navigate_to_chat(conversation_id=...)` timed out again in scratch runs (3x); `page.goto('.../app/chat/<id>')` fine. Repeat of the 2182 transit flag.

## Regenerate only on last AI response (ELITEA-2184, 2026-10-20)
- DEV now serves `chat-regenerate-button` (no aria-label). Regenerate and Delete are rendered ONLY on the last message (`ChatMessageWrapper.jsx` isLastMessage gate); earlier AI items have read-out+copy (hover-gated) but regenerate/delete count 0 in DOM. Last item's Regenerate stayed visible with mouse parked at (0,0).
- Two short exchanges ("Reply with the single word: one") finish in seconds. `ChatPage._is_ai_message(item)` filters AI rows.
- `navigate_to_chat(conversation_id=)` timed out again (3rd analysis in a row); `page.goto(app_base_url + "/app/chat/<id>")` works (app_base_url lacks `/app`). Playwright MCP chrome was missing this session; scratch pytest used instead.

## Regenerate flow (ELITEA-2185, 2026-10-20)
- Clicking `chat-regenerate-button` replaces the last AI item IN PLACE (count unchanged; `onRegenerateAnswer` re-sends the stored question with `message_id` = the AI id). During regeneration: `chat-answer-loading-placeholder` (t~0-0.6s) -> `chat-answer-thought-accordion` + model chip + `chat-inject-button` (Stop) -> Copy/Regenerate/Delete/Read-out back (~2s with Haiku 4.5 for a short prompt). Regenerate/Copy absent while generating.
- User item text is untouched. Output is nondeterministic: never assert new text != old text hard.
- "New Models are added" toast can cover the Send button on DEV: send with Enter.
- `navigate_to_chat(conversation_id=...)` still times out on DEV (15s); goto `/app/chat/<id>` directly.

## Regenerate on 3 exchanges (ELITEA-2187, 2026-10-21)
- Verified live with 3 exchanges: earlier AI items regen 0 / delete 0 / copy 1 / read-out 1; last 1/1/1/1; page-wide regenerate count 1, and still 1 after a regenerate completes. Click -> `chat-inject-button` (Stop) appears then clears; message count unchanged. Classified extend-existing of the ELITEA-2184 spec.
- `page.goto(app_base_url + "/app/chat/<id>")` + `chat-message-input` wait worked this run.

## Conversation context menu contents (ELITEA-3779, 2026-10-21)
- Right-click on a conversation item opens NOTHING; the menu is the hover 3-dot `conversation-menu-menu-button` (scope to `chat-conversation-item-{id}`).
- DEV menu = 7 items in order: rename, move-to, playback, export, share-external, pin, delete (no "Duplicate", no make-public in a private project). Items are `role=menuitem tabindex=-1`, none `aria-disabled`; each has 1 svg (move-to 2). Export label "Export".
- Keyboard: focus sits on the menu container (DIV, no role); ArrowDown/Tab do not move to items; Enter no-op. Click-away closes the menu (items 0).
- `navigate_to_chat()` + `wait_for_page_load()` timed out (15s `chat-message-input`) on the blank-chat landing in this run even for the existing export spec (ELITEA-3784); `page.goto("https://dev.elitea.ai/app/chat")` + banner dismiss works. Playwright MCP chrome missing; scratch pytest used (`--reruns 0` overrides rerun addopts; `-p no:rerunfailures` breaks).

## Folder context menu "New chat" (ELITEA-2757, 2026-10-22)
- Folder 3-dot menu (hover row; button hidden until hover): New chat, Rename, Pin on top, Delete. Right-click on folder opens nothing. Menuitems showed no data-testid in this run (incl. Delete/Rename) - re-verify.
- "New chat" opens a blank composer at `/app/chat` (no id); folder does NOT expand until first message sent; then POST conversation 201 + PUT folder_id, URL `/chat/<id>?name=...`, folder `data-expanded=true`, entry present with AI-shortened name immediately ("Naming" label not observed). Reload keeps conversation in folder.
- Live default model: `Anthropic Claude Haiku 4.5` (case text says Sonnet 5 - example only). Platform banner dialog blocks pointer events on first load.
- Playwright MCP chrome missing on this host; used scripted Python Playwright with the storage state.

### ELITEA-3775 / 3786 addendum (2026-10-22): export content & permissions
- Export is encrypted server-side (`GET /elitea_core/conversation_export/prompt_lib/{P}/{cid}` -> `application/octet-stream`, `ELITEA-CHAT-ENC/1`); `?summary=true` returns JSON `{messages_count, attachments_count, total_size}` - usable as server-side count oracle. Chat messages: `GET .../conversation/prompt_lib/{P}/{cid}` -> `message_groups[]` (`created_at`, `message_items[].item_details.content`).
- Sending: `send_message(text, use_enter=True)`; Send-button click sent nothing in a headless probe (platform-banner overlay). `get_message_count()` counts user+AI (2 per exchange). Row testid `chat-conversation-item-{id}`.
- Export menu item has NO author gating in `ConversationItem.jsx`; only Rename/Delete (disabled), Restrict access, Share externally (hidden) are creator-gated. User B creds absent in sandbox (`TEST_USER_B_*` unset). Non-author API export returned 200 (chat 385, project 470).

## Plus menu -> Skills participants (ELITEA-4628, 2026-11-11)

- `skills-menuitem` exists in the plus menu; its submenu opened on **click** (hover for 3 s did not, in a scripted probe). Placeholder "Search skills...", "Create Skill" button (source: `skills-create-new-button`, `skills-search-input` - search testid not seen in DOM dump, verify).
- Rows: `skills-menu-item-skill-{projectId}-{skillId}`; own skills use the active project id, catalog skills project **1** and carry inner text "Catalog". Skill click = select-and-close.
- Panel: `SKILLS` group, `chat-participant-row-{skillId}`; catalog row has `chat-participant-catalog-tag` + version "v1.0"; own skill's version text is "base". Rows have `chat-participant-remove-button`.
- Catalog on DEV has `code-reviewer` (1-31), `bug-report-generator` (1-33). Own skills named in the case do not exist - create via `skill_api`.
- Blank chat is not persisted until first send (no conversation cleanup for add-participant-only flows).


## Tilde `~` skill mention in a chat (ELITEA-4629, 2026-11-11)

- `~` popper (`skill-mention-list`) in a chat with NO agent lists ONLY the conversation's skill PARTICIPANTS, never all project skills, and EXCLUDES the active participant (last-added skill = active, chip `chat-switch-participant-button`). 0 skills or 1 skill -> `skill-mention-list-empty` "No skills in this chat". Need 2 skill participants; the first-added is mentionable. Source: `useChatSkillMention.hooks.js` `toConversationSkillItems`.
- Items `skill-mention-item-{name}`; filtering is live on typed query; groups (`skill-mention-group-*`) only appear when agent-attached + chat skills both present. Selecting inserts `~name ` (trailing space) and unmounts the popper. Use `press_sequentially` (fill() skips trigger).
- Sending persists the conversation (URL `/app/chat/<id>?name=...`) -> needs cleanup. Reply shows tool chips `Skill: <name>` for the mentioned AND active skills; both skills' instructions applied.
- Skill create API: POST `/api/v2/elitea_core/skills/prompt_lib/575` `{name,description,versions:[{name:"base",instructions}]}`.

## Skill auto-invocation by intent (ELITEA-4630, 2026-11-11)

- Gate: Settings -> Project general "Project skills in chat" (`project-skills-settings-card`, hidden native input `project-skills-project-setting`, value `default|true|false`; DEV default = "Use platform default (Enabled)"; API `GET /api/v2/elitea_core/project_skills_settings/prompt_lib/{pid}`). No participant or `~` needed when enabled.
- Plain-language message in a blank chat -> AI message shows `chat-answer-tool-chip` text `Skill: <name>` and the skill's instruction marker token; ~9 s. No participant row is added.
- Leftover project skills from crashed runs also match intents (extra chips) - assert chips by exact fixture name.
- DEV had a transient 503 window on skills endpoints; wait/retry.

**Added during ELITEA-3744 adjustment (implementation-time facts, verify before reuse):**
- Settings -> Memory `/settings/memory`: Context window radio (`memory-context-window-mode`; options `context-window-mode-balanced|full` are `<label>`s wrapping a native `input[type=radio]`; checked state lives on the input). Selecting fires `PUT /social/author/` + `PUT /social/module_settings/<project>`; persists across reload. The "What's New" announcement dialog can intercept clicks on a fresh session.
- In-chat widget: after the first message, expand the Participants panel (`chat-participants-panel-toggle-button`) -> `context-budget-panel` holds `context-window-mode-selector` with toggle buttons `context-window-mode-balanced|full` (`aria-pressed`), text `Balanced · 272K` / `Full · 400K`, and `context-budget-tokens` "of N tokens" (N = window minus safety margin; Balanced on a 400K model showed 269 280). There is NO literal "Total window" label on DEV; the mode tab label carries the window size.
- Oracle: `GET /configurations/models/<project>` -> items[].display_name / context_window (`CredentialAPI.list_models`). Selected model's display name = `model-selector-name`.
- `ChatPage.wait_for_ai_response` waits on the retired `button[aria-label="Copy to clipboard"]` (DEV split it into `chat-copy-markdown-button`/`chat-copy-text-button`) and times out on DEV; ELITEA-3744 waits on `chat-copy-text-button` instead. `wait_for_context_budget_panel` (text "Context Budget") is also stale (heading now "Context management"). Both are legacy-helper regressions, not touched here.
- Env note: with no `automation/.env.test` present, `APP_PREFIX` defaults to '' and `/chat` 404s - run with `APP_PREFIX=/app`.

## Chat run continues in background (ELITEA-4953, 2026-11-27)
- Leaving a running chat by clicking another row: no dialog, no `DELETE` request. Row `chat-conversation-item-<id>` gains `chat-list-item-running-icon` (`aria-label="Generating…"`, no `[role=tooltip]` on hover headless) for the whole run; gone when run ends.
- Live run: `chat-answer-tool-chip` appears ~2-4 s after send. After leave+return mid-run: chips restored WITHOUT `: <tool>` (#7763), "Agent is running…" bubble shown (no testid), Stop PRESENT (**Resolved/added during ELITEA-4953 implementation:** icon-only button next to the bubble, no testid/aria-label; `ChatPage.COMPOSER_STOP_BUTTON`; `chat-inject-button` is "Send to the running agent", absent when not injectable — earlier "Stop absent" note was a wrong locator, per #3052). After end + re-open: accordion collapsed; click `[data-testid=chat-answer-thought-accordion] button` to see 5 chips `<Toolkit>: <tool> · <dur>`.
- `message_traces/prompt_lib/{pid}/{conv}` -> `{total, rows}`; 5 `tool_call` + 1 `thinking_step`.
- `platform-banner-close` must be dismissed first (modal intercepts clicks). Participant picker item testid `agents-menu-item-agent-<pid>-<agent_id>`.
- Fixtures R7385* (agent/toolkits) are created via `ToolkitAPI.create_toolkit(..."openapi", {spec, selected_tools, openapi_configuration})` + `AgentAPI.create_agent_full` + `PATCH /elitea_core/tool/...` link; token-auth clients work with `[]` cookies.

## Leave a running chat 4 ways + New response dot (ELITEA-4954, 2026-11-27)

- Sidebar testids: `sidebar-new-chat-button`, `sidebar-toggle`, `sidebar-explore` -> `sidebar-explore-{agents,pipelines,skills,toolkits,mcps,applications,credentials}`; Artifacts is a plain link (no testid, href `/app/<pid>/artifacts`).
- New chat: URL `/app/chat`, composer enabled at once, 0 dialogs/DELETE while a run continues. Browser Back from `/app/agents` returns to `/chat/<A>`.
- Sidebar is COLLAPSED (no `chat-conversation-item-*`) on /chat reached from Artifacts and while on Agents/Artifacts: click `sidebar-toggle` to see rows.
- Dot: `chat-list-item-unread-badge` in A's row, `data-reason="new_response"`, `aria-label="New response"` (no `[role=tooltip]` headless); clears when A opens and stays gone. Source `ConversationRunIndicator.jsx`.
- Participant row count + `switch_participant_button` text must be awaited before send, else the message goes to a plain chat (no tool chips).

## New chat + send-and-switch race (ELITEA-4956, 2026-11-27)
- New chat button is now `sidebar-new-chat-button` (`/app/chat?create=1`); `ChatPage.click_create_new_conversation` uses the older `sidebar-create-button` and timed out on DEV today (verify before reuse).
- `#<agent name>` in the empty composer opens a "SEARCH RESULTS" panel (no testids; row text = agent name + "Agent"); clicking the name text sets the participant (`switch_participant_button`). `get_by_role("option")` matches nothing there.
- One `page.evaluate` clicking `chat-send-button` then `chat-conversation-item-<B>` completes in ~30 ms: URL stays on B, new row `chat-conversation-item-<newid>` gets `chat-list-item-running-icon` (aria-label "Generating…"), generated title (e.g. `Word SMK4.`), run ends ~40 s with `RUN-DONE SMK4`, 5 tool_call traces.
- No `.env.test` on this host -> `APP_PREFIX` empty -> 404 page; run with `APP_PREFIX=/app`. venv lacks pytest-rerunfailures (use `-o addopts=""` for probes).

## Two concurrent runs + Stop isolation (ELITEA-4957, 2026-11-27)
- Two chats can run at once: both rows show `chat-list-item-running-icon`. Stop in C -> one `DELETE /elitea_core/task/prompt_lib/<pid>/<C message_group_uuid>`; C icon + Stop gone, A icon stays, `has_running_task` A True / C False. Socket `chat_run_status` frames carry `conversation_id`, `message_group_uuid`, `status` (running/stopped).
- `ChatPage.add_agent_participant_by_id` timed out on DEV today for a 2nd conversation (picker: "No agents found" for the run-unique agent; empty search lists 39). Workaround: API-attach participant (`POST .../participants/prompt_lib/{pid}/{conv}`, list body, entity_name application) then click `chat-participant-row-*` to ACTIVATE until `chat-switch-participant-button` shows the name; unactivated send goes to the default assistant (no run).
- No testid found for the "New response" dot on a list row (row contains `conversation-multi-user-icon`, `conversation-menu-menu-button`).

## Ask User pause while away (ELITEA-4955, 2026-11-27)

- Waiting dot: `chat-list-item-unread-badge[data-reason=waiting]` in the row (aria-label "Waiting for your answer"); replaces the running spinner when the run pauses on `ask_user` (~10-15 s with the fixture).
- Card (`ClarifyingQuestionControl`) has no testids: match question/option text exactly; action button reads "Skip" until an option is picked, then "Continue". Pill "Agent paused — waiting for your input" shows above the composer.
- `ask_user` for an agent comes from `meta.internal_tools: ["ask_user"]` on the version (fixture `ask_user_agent`).

## New chat in Team project: attach + model change + auto-name (ELITEA-2091, STAGE2 2026-12-03)
- Model selector on release/2.0.9: `model-selector-button` opens a listbox of `model-selector-option-{model-id}` (role=option, `aria-selected`; every option has an svg so "checkmark" = aria-selected). Existing `ChatPage.select_model()` (role=menuitem text) is stale for this UI.
- Plus menu label instance shows only "Attach Files" - the "N left" counter lives solely in the hidden toolbar instance's tooltip (`chat-attach-button-tooltip`).
- Drop onto `chat-input` with dispatched dragenter/dragover/drop + DataTransfer creates `chat-attachment-chip-{i}` exactly like the picker.
- After send: URL -> `/chat/{id}?name=...`, user `chat-message-item` carries text + filenames, `chat-artifact-file-card` per file, "Naming" row appears briefly (<8s poll caught it) then title (truncated-ish first message).
- Sidebar project switch: `project-selector-trigger` -> `select-option-{id}`; NPS survey dialog may appear at end of session (ignore).

## Open existing conversation from a folder (ELITEA-2098, STAGE2 release/2.0.9)
- `chat-conversation-item-{id}` DOES carry `data-active="true|false"` and `data-pinned` on release/2.0.9 (`ConversationItem.jsx:370`) - supersedes the older "no data-active" note.
- Folder row `chat-folder-item-{id}` `data-expanded`; after a reload the folder containing the ACTIVE conversation renders already expanded. Click on `chat-folder-icon` toggles.
- Seeding: move a conversation into a folder with `PUT /elitea_core/conversation/prompt_lib/{pid}/{cid}` `{"folder_id": fid}` (200). `PUT /social/move_to_folder/prompt_lib/{pid}` returned 500 on STAGE2. Create-conversation API ignores `folder_id`.
- URL after clicking a folder conversation can stay `/app/chat` for a moment before becoming `/chat/{id}?name=...` - prefer `data-active` + message text.
- Participants: Private project renders no `chat-participants-badge-users`; Team project (STAGE2 48) does. Expanded view has `chat-users-access-card/-label/-summary/-share`.
- `platform-banner-top` intercepts clicks on `chat-participants-panel-toggle-button` until `platform-banner-close` is clicked.
- Delete: `DELETE /elitea_core/conversation/prompt_lib/{pid}/{id}` and `/elitea_core/folder/prompt_lib/{pid}/{fid}` -> 204.

## Conversation inline rename editor (ELITEA-2099, STAGE2 release/2.0.9, 2026-12-03)

- Menu item is labelled **Rename** (testid `chat-conversation-menu-rename-menuitem`); case text says "Edit".
- Clicking it swaps the row (`chat-conversation-item-{id}`) for an editor: `input[type="text"][autocomplete="off"]` (no testid), check wrapper `div:has(> svg[viewBox="0 0 14 10"])` (no testid/aria), X = its next sibling div. Editor is NOT inside the row testid. Check/Enter -> `PUT /api/v2/elitea_core/conversation/prompt_lib/{pid}/{id}` 200; X reverts. Name persists across navigation + API.
- A clean STAGE2 Private project has zero conversations: seed via `ConversationAPI.create_conversation`.

## New chat in Private project: +Chat toggle + default LLM + auto-name (ELITEA-2090, STAGE2, 2026-12-03)

- Private project = id 100 on STAGE2 (selector text "P\nProject:\nPrivate"). `sidebar-new-chat-button` is enabled on `/chat` with an open conversation, **disabled** on a blank greeting chat, re-enabled within ~0.5s of Send (not gated on generation/naming). Old lextend AFS for 2090 retired (its target spec was deleted from main).
- Default model on blank chat (`model-selector-name`) = "GPT-6-Luna" on STAGE2 (env/config-specific); unchanged after send. Naming = truncation ("Generate test cases for login"); "Naming" text seen via 100ms body poll.
- Send creates POST conversations 201 -> select_conversation 200 -> PUT conversation 200 x2; URL `/chat/{id}?name=...`. No console errors.

## Open existing conversation from Today / Context Budget ring / USERS card (ELITEA-2095, STAGE2, 2026-12-03)

- Today group: `chat-conversation-group-header-today` wraps header + items; header `div[role=button]` carries `aria-expanded` (true by default). Items `chat-conversation-item-{id}`. Team project (`users_team_project_id`=48 on STAGE2) shows only the `today` group when chats are recent; Private project had no group header in the probe.
- `context-budget-panel` is ABSENT from the chat DOM on STAGE2. Context budget = `context-budget-ring` (`role=button`, aria-label "Context N% used", `aria-expanded`, `aria-haspopup=dialog`); click opens popover (`context-budget-popover`, `-title`, `-edit-button`, `context-window-mode-*`, `context-budget-tokens` "5 447 of 269 280 tokens", `-percentage`, `-messages-count`, `-summaries-count`, `-chat-input-tokens`, `-chat-output-tokens`, `-chat-cost`). Messages counter (12) != visible `chat-message-item` count (10).
- Participants panel is collapsed by default; toggle `chat-participants-panel-toggle-button` `data-expanded`. Expanded USERS section = `chat-users-access-card/-label/-summary/-share`, text "Only You"; `chat-participants-users-avatar` count 0. Collapsed badge `chat-participants-badge-users` visible in Team project.
- Scroll container `chat-messages-scroll-container` (DIV, aria-label "scrollable content"). MCP chrome missing on host: use python-playwright probes with `.playwright-mcp/target-storage-state.json`.

## Delete-confirmation modal UI (ELITEA-2116, STAGE2 release/2.0.9, 2026-12-03)

- Testids all present: `delete-confirm-dialog|title|message|cancel-button|button`. Title "Delete confirmation"; body "Are you sure to delete the {name} chat? It can't be restored." (long names truncated with "...").
- Dialog root `role=presentation`, no aria-labelledby (#694). Backdrop `.MuiBackdrop-root` full-viewport rgba(0,0,0,0.5).
- Cancel = `MuiButton-eliteaSecondary` (bg rgba(255,255,255,.1)), Delete = `MuiButton-eliteaAlarm` (bg rgb(215,22,22)); Cancel x < Delete x.
- Escape and `mouse.click(5,5)` on backdrop both close the dialog, no DELETE, item stays.
- Playwright MCP chrome missing on host: use scripted python-playwright with `.playwright-mcp/target-storage-state.json`.

## Catalog modal starter-click -> new chat (ELITEA-2093, 2026-12-03, STAGE2)
- Clicking a `catalog-agent-modal-starter-item` closes the modal, lands on blank `/app/chat`, fills `chat-message-input` with the starter text, shows agent chip (`chat-switch-participant-button` + `chat-version-selector-trigger`, text "V1.2" upper-case) and `chat-conversation-starter-tile` tiles (== modal starter count). No auto-send. Send -> `/chat/{id}?name=New+Chat`, "Naming" in body text at first poll, row retitled by AI shortly.
- Case agent "Assistant for ELITEA Documentation"/"Tell me about Elitea" absent on STAGE2; starter-bearing agents there: Code Review Assistant (2), Business Analyst (4), API Testing Buddy (4). Resolve at run time.
- `catalog-search-input` testid sits on the input element itself (`[data-testid=...] input` finds nothing).
- Chat textarea: a second hidden textarea (value "x") exists; use `chat-message-input`. Private project id on STAGE2 = 100.

## Delete last remaining conversation -> empty state (ELITEA-2117, 2026-12-03, STAGE2)
- After deleting the only conversation: URL resets to `/app/chat`, item + date-group header count 0, `chat-new-conversation-greeting` shown (logo = plain `img` inside it, alt is env brand e.g. "EliteaStage2", no testid), `chat-message-input` enabled, `sidebar-new-chat-button` enabled. A SUCCESS toast "The {name} chat has been successfully deleted." appears (`toast-message`) - assert no error-severity toast, not "no toast".
- Delete modal on STAGE2: title "Delete confirmation", body "Are you sure to delete the {name} chat? It can't be restored." DELETE conversation + select_conversation both 204.
- API-created conversations have no messages; opening one gives `data-active="true"` and URL `/app/chat/{id}?name=...`.
- Precondition "exactly one conversation" needs API purge of the private project's conversations in setup.

**Added during ELITEA-2117 implementation:** `ChatPage.NEW_CONVERSATION_GREETING_LOGO` (css `img` within `new_conversation_greeting`, hint `chat-new-conversation-logo-image`) and `CONVERSATION_GROUP_HEADER_PREFIX`. Setup purges all private-project conversations via API (list pages by 10 — loop until empty); test is destructive, run serially. Green on STAGE2 first run (~26s).

## Delete a conversation inside a folder (ELITEA-2115, STAGE2 2026-12-03)
- API seeding is enough: `POST /elitea_core/folder/prompt_lib/{pid}` + `POST .../conversations/prompt_lib/{pid}` + `PUT .../conversation/prompt_lib/{pid}/{id}` `{folder_id}`; folder renders auto-expanded after reload when it holds the active conversation.
- In-folder conversation menu = same 7 items as top-level; delete uses `chat-conversation-menu-delete-menuitem` -> `delete-confirm-*`. Deleting the active conversation auto-navigates to a remaining one (extra `DELETE select_conversation` call); last one -> `/app/chat`.
- Emptied folder stays, `data-expanded="true"`, shows `chat-folder-empty-state` "No chats added"; no numeric count in the folder header.

## Folder rename — STAGE2 re-verification (ELITEA-2131, 2026-12-03, release/2.0.9)
- `chat-folder-name-{input,confirm-button,cancel-button}` and `data-disabled` on confirm all present on STAGE2. Unchanged name => `data-disabled="true"`, click is a no-op (no write requests), cancel closes the editor.
- **Folder dot-menu items carry NO testid on STAGE2** (New chat / Rename / Pin on top / Delete all `data-testid=None`) — `ChatPage.FOLDER_MENU_RENAME_ITEM` is dead; use role=menuitem name "Rename" with a `suggested_testid`.
- Folder created via `create_folder_via_api` shows at `chat-folder-item-{id}`; the 2458 spec's test file is no longer on main.
- Playwright MCP chrome binary is missing on this host; use a scripted Python Playwright probe (`PYTHONPATH=. ../.venv/bin/python`) with `.playwright-mcp/target-storage-state.json`.


## Folder create-then-cancel (ELITEA-2120, STAGE2 2026-12-03)
- Create flow: `chat-create-folder-button` -> `chat-folder-name-input` prefilled "New folder", focused. Typing a valid name leaves `chat-folder-name-confirm-button[data-disabled="false"]`. Clicking `chat-folder-name-cancel-button` closes the editor immediately, no folder POST/PUT/DELETE fires, no list change, no console errors.
- Playwright MCP chrome binary still missing; scripted python-playwright probe with `.playwright-mcp/target-storage-state.json` works. Fresh STAGE2 account had an empty folder list.

## Conversation rename — 50-char boundary (ELITEA-2102, STAGE2 release/2.0.9, 2026-12-03)
- Rename input has NO `maxlength` attr; limit is JS: `value.slice(0, MAX_CONVERSATION_LENGTH)` (=50, `src/common/constants.js`). `fill("A"*50)` keeps 50; typing 55 chars yields 50. Save with 50 -> PUT 200, row shows full 50 chars, no error toast, API name length 50. Reuse ChatPage `conversation_name_input` / `conversation_name_confirm_button` (ELITEA-2099).

## Pinned folder rename (ELITEA-2130, STAGE2 release/2.0.9, 2026-12-04)
- Pin a folder deterministically via API: `PATCH {api}/elitea_core/folder/prompt_lib/{project}/{id}` body `{"is_pinned": true}` -> 200 (`meta.is_pinned`). Sidebar needs a reload to reflect it.
- Pinned folder row (`chat-folder-item-{id}`) contains `[data-testid="chat-folder-pin-button"]` (aria-label "Unpin folder") — the pin icon; absent for unpinned folders (FolderAccordion.jsx:136-147). Row stays `chat-folder-item-{id}`; rename (PUT) keeps same id + pin, survives reload.
- Folder dot-menu on STAGE2: New chat / Rename / Unpin (or "Pin on top") / Delete; menuitems carry no testid.

## Conversation context menu + delete flow (ELITEA-2114, 2026-12-04, STAGE2 release/2.0.9)

- Context menu (default private project) = 8 items: Rename, Move to, Playback, Duplicate, Export, Share, Pin on top, Delete. Testids `chat-conversation-menu-{rename,move-to,playback,export,share,pin,delete}-menuitem`; Duplicate has none; no make-public. Count helper `get_open_conversation_menu_item_count()` returns 7.
- Delete dialog handles `delete-confirm-{dialog,title,message,button,cancel-button}`; sidebar item `data-active` works; deleting the active conversation auto-navigates to a sibling. All verified green via a scratch run of the pre-removal spec (`git show 3fcc1478^:automation/tests/ui/chat/test_conversation_deletion_flow.py`).

## Folder plain rename (ELITEA-2121, 2026-12-04, STAGE2)
- Unpinned folder dot-menu labels live: `New chat, Rename, Pin on top, Delete` (pinned: `Unpin`). Existing `open_folder_menu` / `open_folder_rename_editor` / `set_folder_name` / `folder_name_confirm_button` / `folder_name_cancel_button` drive the whole flow with no new locators; rename issues one `PUT .../elitea_core/folder/prompt_lib/{project}/{id}`, no error toast, name persists after reload.

## Folder create with custom name — checkmark saves (ELITEA-2119, STAGE2, 2026-12-04)

- Flow confirmed live with existing ChatPage handles only: `chat-create-folder-button` -> `chat-folder-name-input` ("New folder" default) -> `set_folder_name()` -> `chat-folder-name-confirm-button[data-disabled="false"]` -> click -> `POST /api/v2/elitea_core/folder/prompt_lib/{project}` 201 `{name,id,position}` -> editor closes, `chat-folder-item-{id}` (`data-expanded="false"`) shows the name as plain text (no `<input>` inside), persists after reload.
- No console errors; folder created by UI is deleted via `delete_folder_via_api(id)` (HTTP 204 on STAGE2).
- Platform banner (`platform-banner-close`) may appear; dismiss before clicking.

## Pin folder via "Pin on top" (ELITEA-2152, STAGE2, 2026-12-04)
- Folder dot-menu (unpinned): `New chat, Rename, Pin on top, Delete`; pinned: `... Unpin ...`. Menuitems carry no testid (role+name only).
- Clicking "Pin on top": single `PATCH /elitea_core/folder/prompt_lib/{project}/{id}` -> 200, no toast; folder list re-sorts (pinned first), `chat-folder-pin-button` appears (aria-label "Unpin folder"). Persists after reload.
- New folders list newest-first; moving to top is only observable with a second folder above the target. Conversations inside stay intact (`get_folder_conversation_items`).
- `data-expanded` read right after pin returned a non-string in a probe; judge expansion by row visibility.

## Header create-folder re-verified on STAGE2 (ELITEA-2132, 2026-12-04)
- `chat-create-folder-button` sits right of `conversation-search-button` in the CHATS header. Click -> placeholder editor (input "New folder", focused, no POST); confirm -> single POST 201, folder prepended at index 0, collapsed, `chat-folder-empty-state` reads "No chats added" (case text says "No conversations added"). All testids served on STAGE2; no console errors. AFS: `l3_chat-folder-creation-via-chats-header-icon_ELITEA-2132.md`.

## In-chat "Create Agent" canvas (ELITEA-2166, STAGE2, 2026-12-04)

- `agents-menuitem` opens its submenu on CLICK (hover did not reveal it on STAGE2); submenu holds `agents-submenu`, `agents-search-input`, `agents-create-new-button` (label "Create Agent"). Private project plus menu = 6 menuitems (internal-tools, agents, pipelines, skills, toolkits, mcps), no `invite-users-menuitem`.
- Canvas: `agent-canvas-title|subtitle|close-button`, `agent-canvas-section-{general,instructions,welcome-message,chat-starters,advanced}`, `agent-name-input`/`agent-description-input` are the `<input>` itself, `agent-instructions-input` is a contenteditable DIV; `agent-save-button`. After Save: title `echo`, subtitle `base`; POST `applications/prompt_lib/100` 201.
- With canvas open, `chat-switch-participant-button` already reads the agent name; participants popper text `AGENTS / echo / Editing...`. After close: `chat-version-selector-trigger` = `base`.
- `platform-banner-top` (STAGE2 release banner) intercepts clicks on the canvas Save button; click `platform-banner-close` first.
- Cleanup: `DELETE /api/v2/elitea_core/application/prompt_lib/{pid}/{id}` and `.../conversation/prompt_lib/{pid}/{id}` both 204. Agent reply to first message arrived in ~1.4s (old #708 not reproduced).

## Move to: folder A -> folder B (ELITEA-2141, STAGE2, 2026-12-04)
- After a move into a folder the target folder is already `data-expanded="true"`; the move-to submenu disables the conversation's current folder (`aria-disabled="true"`) and lists other folders enabled. Toast: `Chat moved to "<name>" folder successfully`.
- Toast-wait gotcha: `expect(toast_message).to_have_count(0)` right after a click passes before the toast mounts; wait visible, then detach, else the next `toast_message.first` is the previous move's toast.
- `scripts/storage_state.py` login 500'd once (login_callback) then worked on retry.

## Team chat - Users dropdown mention + Share modal (ELITEA-2174, STAGE2 rel/2.0.9, 2026-12-04)

- Users card: `chat-users-access-collapsed-button` (aria-label "Users in this chat") + `chat-users-access-collapsed-badge` (count incl. owner). Dropdown `chat-users-mention-dropdown` -> `-summary` ("3 users"), `-everyone`, `-me`/`-owner`, `-user` (per participant) > `-name`, `-share`. Click on a user row inserts `@Name ` (trailing space) and closes the dropdown; reopen works. Two clicks append.
- Typed `@` list testids: `chat-user-mention-list` / `chat-user-mention-item-{id}` (incl. `@everyone`); needs `press_sequentially`, and `@` only opens in a chat with other users.
- "Invite Users" (plus menu) now opens a **Share Chat** modal (not "Add users"): `share-search` (input), `share-dropdown-row`, `share-selected-count`, `share-add` (required before `share-done` enables), `share-access-row`, `share-done/cancel/close`. Old `ChatPage.add_users_*` handles are stale on STAGE2.
- NPS widget overlay intercepts `chat-send-button`; send with Enter.
- Mention-send in an existing chat creates only the user message (no LLM); first message of a brand-new chat still got an LLM reply (see AFS ELITEA-2174 Finding 1).

## Users mention dropdown (ELITEA-2174 implementation, STAGE2, 2026-12-04)

**Resolved/added during ELITEA-2174 implementation:** `chat-users-access-collapsed-badge` only renders once the conversation exists (after first send) - not right after Invite Users. The seed message gets an `ask_user` reply, so wait with `ChatPage.wait_for_generation_complete()` before counting items (count 2 appears before streaming ends). Plus-menu click right after `switch_project` can miss: `invite_users_via_share_modal` re-opens up to 3x. Team-project conversations must be deleted with `ConversationAPI(project_id=team_id)` (the session fixture is pinned to the private project; 404 otherwise).

**Resolved/added during ELITEA-2167 implementation (STAGE2, 2026-12-04):** (1) Share icon `chat-users-access-share` is width-collapsed at rest and only clickable after hovering the card (summary box intercepts otherwise). (2) After Save the Share modal STAYS open (toast "Access updated", card "3 users"); close with x (no warning). (3) On reopen the access list shows saved users (Finding 2 did not reproduce: "People with access – 4" with 3 saved + 1 new). (4) Sidebar `conversation-multi-user-icon` stays `data-has-icon="false"` in the live session after Save/send; flips to "true" only after a page reload (possible stale-sidebar product issue, unfiled). (5) Badge `chat-users-access-collapsed-badge` renders only with the participants panel collapsed.

## Unpin a pinned conversation (ELITEA-2150, STAGE2, 2026-12-04)

- Pinned conversation's `chat-conversation-menu-pin-menuitem` text is "Unpin" (same testid toggles with "Pin on top"). Click = one `DELETE /api/v2/social/pin/prompt_lib/{project}/conversation/{id}` 204, no toast. Then `data-pinned="false"`, `chat-pin-icon` count 0, item back in `chat-conversation-group-header-today`, pinned header gone; persists on reload. No API pin helper in ChatPage; seed the pin through the UI menu. Detail: `l3_chat-unpin-pinned-conversation_ELITEA-2150.md`.

## Search clear (X) restores default view (ELITEA-2164, STAGE2, 2026-12-04)
- While search is open the magnifier `conversation-search-button` stays mounted. Typing `un` filters server-side: matching `chat-conversation-item-{id}` stays, non-matches vanish, and ALL `chat-folder-item-*` rows disappear (2 -> 0 on the test account).
- Click `conversation-search-clear-button`: `conversation-search-input` and the X are removed from the DOM (count 0); the full list returns (folders back, non-match rows back, "Today" group header text; header has no testid). No console errors. AFS: `l2_chat-search-clear-x-restores-default-view_ELITEA-2164.md`.
- API seeding via `ConversationAPI(browser_cookies=storage_state cookies)`; raw Bearer POST to `/conversations/prompt_lib/{pid}` returns 404 - use the cookie client.


## Search no-results state (ELITEA-2163, STAGE2, 2026-12-04)
- Typing a non-matching query (`xyznotexists`) -> `GET .../folder/prompt_lib/{pid}?...&query=...` 200; rows `chat-conversation-item-*` and `chat-folder-item-*` -> 0. Empty state inside `sidebar-chats-list`: span "No chats found" + "Try adjusting your search terms" (no testids; case text says "No conversations found"). Source: `ChatHistory.jsx:618` (release/2.0.9).
- Quirk: "Still no chats created." (`GroupedConversations.jsx:87`, when total==0) is ALSO visible during a no-match search. Absent in default view when >=1 chat exists. Don't assert on it. No console errors. AFS: `l2_chat-search-no-results-state_ELITEA-2163.md`.

## Single-user mention via users dropdown (ELITEA-2173, STAGE2, 2026-12-04)

- Persisted chat with 1 invited user: badge `chat-users-access-collapsed-badge` = "2"; dropdown text `2 users | owner (You)/Owner | <name> | Share`. Click `chat-users-mention-user` -> composer plain text `@Hrach Sargsyan ` (no chip element; "highlight" unassertable). Typing "hi" then Enter -> `@Hrach Sargsyan hi`, message count +1, no assistant reply (stable 10s). Reuses ChatPage methods from 2174; no new declarations. Detail: `l2_mention-single-user-via-users-dropdown-click_ELITEA-2173.md`.

**Added during ELITEA-2170 implementation:** on the unsent chat the `chat-participants-badge-button` is NOT nested under `chat-participants-badge-users` (UsersParticipantDropdown.jsx renders it standalone), so `open_participants_popover(section="users")` times out there; use `ChatPage.open_unsent_users_participants_popper()` (force-hover avatar, then page-wide badge button). Row-scoped helpers: `open_remove_user_dialog_by_name`, `hover_remove_user_button`.


## Elitea Builder module (ELITEA-5209, verified 2026-12-08 DEV)
- Chat Modules panel rows: `modules-row-<key>` (role menuitemcheckbox, aria-checked) with `modules-toggle-<key>`; keys: image_generation, data_analysis, elitea_builder, ask_user, planner, pyodide, swarm, lazy_tools_mode, web_search. Description inline, no (i) icon.
- Toggle -> PUT /elitea_core/conversation/prompt_lib/<pid>/<id>; GET meta.internal_tools == ["elitea_builder"]; off -> []. New conversations have no internal_tools key.
- Agent editor Modules dropdown: 11 rows incl. attachments, code_mode; (i) `[data-info-tooltip]` + `[role=tooltip]` text on hover.
- Stale: pages/internal_tools.py enums ("Agent & Pipeline Builder").

## External chat sharing admin switch (ELITEA-5259, DEV, 2026-12-08)

- Admin: `{elitea_url}/admin/app/features` > "Chat Sharing" accordion (text, no testid) > `chat-sharing-external-switch` (testid on MUI switchBase span; `input[role=switch]` child holds checked state). Save = role button "Save", toast "Configuration saved successfully". New chat-app page load needed to pick up the change.
- OFF: Team chat Share modal has NO tabs (only team view); Private chat context menu has NO share item. ON: Private modal is tab-less links-only form (`share-generate-link`, disabled until chat has messages); Team modal has `share-tab-team`/`share-tab-externally`. Link POST `/api/v2/elitea_core/shared_chat_links/prompt_lib/<pid>/<conv>` -> `{token}`; public URL `/app/shared/chat/<token>` shows "Shared chat · Read only", survives switch OFF.
- No second (Editor) user credential on DEV (`TEST_USER_B_*` unset). Detail: `l1_external-chat-sharing-admin-setting-owner-editor_ELITEA-5259.md`.

**Resolved/added during ELITEA-5259 implementation:** Externally tab on a chat with no links opens the link form directly (no `share-create-link` click needed; that button appears only once links exist). New Team chat URL is `/chat?create=1` then `/chat/<id>?name=...` only after the first message is sent; read the id from the URL. `ChatPage.navigate_to_chat()` skips navigation when already on a chat URL, so after an admin setting change use `page.goto(...)` to reload config. Public shared page header "Shared chat · Read only" is a non-`<p>` element (use `//*[contains(text(),'Read only')]`). Page objects added: `AdminFeaturesPage`, `SharedChatPage`.
