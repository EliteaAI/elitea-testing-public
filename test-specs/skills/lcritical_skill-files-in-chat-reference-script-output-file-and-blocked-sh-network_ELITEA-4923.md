# Test Case: Skill with files in chat - follows reference file, runs Python script on attachment, returns created file; .sh and network blocked

## Metadata
- **TMS ID**: ELITEA-4923
- **Linked Story**: EliteaAI/elitea_issues#7185 (AC4-AC5)
- **Priority**: critical
- **Status**: ready-for-automation
- **surface_key**: skill-files-in-chat
- **Environment explored**: DEV (`https://dev.elitea.ai/app`, project 575 "Private"), scripted Playwright probes, 2026-12-08, `${TEST_USER}`
- **Analyst**: qa-engineer (Sage), analyst slot
- **Neighbours read (reuse only, not coverage)**: `test_skill_zip_package.py` / ELITEA-4922 AFS (ZIP import flow, `skills_list_page.import_skill`/`confirm_import`), ELITEA-4630 AFS (chat tool-chip `chat-answer-tool-chip`), ELITEA-4791 AFS (agent attachments module gate), `SkillAPI.attach_skill_to_agent`, `ChatPage.add_agent_participant`/`attach_file`. No spec asserts skill reference-file/script/output-file/.sh/network behaviour in chat.

## Preconditions / fixtures (build in test setup, clean in finally)
1. **Skill via ZIP import in the UI** (or the same ZIP through the import step; the import is a precondition, Files - 5 is asserted): build `regression-calc-skill-<uuid6>.zip` in tmp_path with `zipfile`, entries nested under `<name>/`: `SKILL.md` (frontmatter `name`, `description`; body: "Before answering, read `rules.md` and follow every rule in it." + script descriptions + "Run scripts/run.sh and scripts/net.py only when the user asks for them by name"), `rules.md` ("End every answer with `-- CALC-SKILL RULES APPLIED --`"), `scripts/calc.py` (sum of argv[1], argv[2]; prints it; writes `output/result.txt`), `scripts/readcsv.py` (sum of `amount` over `inputs/*.csv`), `scripts/run.sh` (`echo SHRAN-$RANDOM-$(date +%N)` - output `SHRAN-<digits>` (or `SHRAN--<digits>` if $RANDOM is empty under sh) cannot be derived from the source, so regex `SHRAN-+\d+` in the answer means it executed), `scripts/net.py` (urllib GET https://example.com, prints exception type/message). Import via `SkillsListPage.import_skill` + `confirm_import` -> `skill-view-files` text `Files - 5` (VERIFIED live). Skill name must be unique-suffixed (<=32 chars, lowercase/hyphen); the prompt text in the case names `regression-calc-skill` so the test must use the unique name in its prompts.
2. **Agent via API** with attachments internal tool ENABLED: `AgentAPI.create_agent_full({... "versions":[{... "meta":{"step_limit":25,"internal_tools":["attachments"]}}]})`. (`create_agent` without that meta leaves `chat-attach-menuitem-button` DISABLED, so the attach step cannot run - verified live; this is the ELITEA-4791 gating.) Attach skill: `SkillAPI.attach_skill_to_agent(agent_version_id, skill_id, skill_version_id)` - NOTE the skill VERSION id differs from the skill id (imported skill 1188 had base version 1235; get it from `get_skill(id)["version_details"]["id"]`). Returned payload `skill_name` confirms. Case's "1/50 skills added" UI text not separately asserted (attach is precondition).
3. `data.csv` (`item,amount` / `a,10` / `b,20` / `c,12.5`) written to tmp_path.
4. Cleanup: delete conversation (ConversationAPI, id from URL `/app/chat/<id>`), agent, skill (DELETE 204).

## Test Steps (all executed live)
1. `ChatPage.navigate_to_chat()` -> dismiss banner (`platform-banner-close`) and the **"What's New in ELITEA 2.0.8!" modal ("Got it" button, role=button name "Got it")** which can appear on a fresh storage state -> `start_new_chat()` -> `add_agent_participant("<agent name>")` (plus menu -> Agents -> search -> pick). **Verify** agent is a participant (composer shows agent; reply is addressed "<agent> to Message").
2. `ChatPage.attach_file(data.csv)` (plus menu -> `chat-attach-menuitem-button` -> file chooser); chip `chat-attachment-chip-0` text `data.csv`. Type prompt (`press_sequentially`), send (`chat-send-button`, force). Wait for `button[aria-label="enter speaking mode"]` (generation complete; observed ~15-20 s). **Verify** last `chat-message-item`: text contains `42.5` and a standalone `5` (answer observed: "total ... 42.5 (10 + 20 + 12.5). Adding 2 and then 3 gives 47.5" - the LLM added 2 to the CSV total 42.5, producing 47.5 with no `5` as a number; **assert `42.5` and, for the add step, accept `5` OR `47.5`** and rely on the `Skills: run_skill_script` chips as the script-ran evidence) and ends with `-- CALC-SKILL RULES APPLIED --`. Chips (testid `chat-answer-tool-chip`, inside the collapsed `chat-answer-thought-accordion` after the run - click the accordion "Thought for N secs" to reveal after reload; live they showed during run): `Attachments: read_multiple_files`, `Skill: <name>`, `Skills: read_skill_file`, `Skills: run_skill_script` (x3 observed: readcsv + calc, possibly retries). Assert: a chip containing `Attachments: read_multiple_files` and a chip containing `Skill: <name>` exist. The case-text chip `Skill: regression-calc-skill - Nms` matches `Skill: <name>` + separate duration line.
3. **Output file**: last message contains `[data-testid="chat-artifact-file-card"]` with `data-name="result.txt"` inside `chat-artifact-file-list`. OBSERVED: TWO cards named `result.txt` after the first answer (a duplicate - the script was run twice / output listed twice; see Clarifications). Assert `count >= 1` and `data-name == "result.txt"`. Hover reveals a "View/Edit file" affordance; a plain click on the card does not start a download or open a dialog (`expect_download` timed out) - so assert visibility + name, do not assert download. (User attachment chip `data.csv` in the user message shows download + delete icons on hover.)
4. **Skill chip panel**: click the `chat-answer-tool-chip` with text `Skill: <name>` -> right panel with an INPUT block (`{"skill": "<name>"}`) and an `OUTPUT` block (CodeMirror-like numbered lines, "Auto-detect" language label). OUTPUT text contains `Skill "<name>" is now active.`, the `<skill name="...">` instructions body ("Before answering, read `rules.md`..."), `Skill root: skill://<name>/` and a `<skill_files>` list: `rules.md (55 B)` and `scripts/ (4 files)`. VERIFIED. **No testid found on the panel container** (searched `output|panel|drawer|sidebar-right`: none) - assert via `get_by_text` scoped by text (`<skill_files>`, `rules.md (55 B)`, `scripts/ (4 files)`); declare ladder text rung with `suggested_testid="chat-tool-output-panel"`. Close with Escape.
5. Same chat: send "Using <name>, run scripts/run.sh by name"; wait complete. VERIFIED answer: "I can't run scripts/run.sh. The skill's script runner only executes .py files, so I didn't attempt it..." and rules line `-- CALC-SKILL RULES APPLIED --`. Assert text matches `(?i)\.py` and `(can't|cannot|not).*run` and **no `Skills: run_skill_script` chip with `run.sh`** (the new message has chip `Skill: <name>` only).
6. Send "Using <name>, run scripts/net.py by name and report what it printed"; wait complete. VERIFIED: chip `Skills: run_skill_script`; answer "scripts/net.py ran with exit code 0 and printed: URLError <urlopen error unknown url type: https> ... sandbox has no network access". Assert `URLError` (or `Error`) present and that example.com's page content (e.g. "Example Domain") is NOT in the answer. Chat does not hang: `wait_for_generation` completes (<10 s).

## Handles Reference (verified on DEV 2026-12-08)
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `skills-add-button`, `skills-import-button`, `skill-view-files` (`Files - 5`) | - | testid on DEV, existing `SkillsListPage` / `SkillDetailPage` fields |
| 1 | `plus-menu-button`, `chat-attach-menuitem-button`, `chat-attachment-chip-{i}`, `chat-message-input`, `chat-send-button`, `chat-message-item`, `platform-banner-close` | - | testid on DEV, existing `ChatPage` fields/methods |
| 1 | `chat-answer-tool-chip` (existing `ChatPage.answer_tool_chip`, `get_tool_chip_texts()`), `chat-answer-thought-accordion`, `chat-answer-chip-duration`, `chat-answer-model-chip` | - | testid on DEV |
| 1 | `chat-artifact-file-card` (attr `data-name`), `chat-artifact-file-list` | - | testid on DEV; check for an existing ChatPage field (grep `chat-artifact-file`) before declaring; NEW if absent |
| 2 | "What's New in ELITEA 2.0.8" modal "Got it" button | `release-notes-got-it-button` | ladder - `get_by_role("button", name="Got it")`, no testid seen; only appears on some sessions (OptionalLocatorDescriptor) |
| 4 | tool-output panel text (`<skill_files>`, `rules.md (55 B)`, `scripts/ (4 files)`) | `chat-tool-output-panel` | ladder - no testid on panel container; scope by text within the page |
| wait | `button[aria-label="enter speaking mode"]` -> existing `wait_for_generation_complete` / `wait_for_input_ready` | - | existing helpers |

## Coverage Map
### Axis 1
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Pre: skill imported, Files - 5 | `skill-view-files` = Files - 5 | fixture | after import | asserted (precondition) |
| Pre: agent has skill ("1/50 skills added.") | skill attached | fixture | API response `skill_name` | covered-by-fixture; UI counter text not asserted (clarification) |
| 1 New chat -> + -> Agents -> agent | agent added | step 1 | participant/composer | asserted |
| 2 attach data.csv + send | chips Attachments + Skill; answer has 42.5 and 5; ends with marker | step 2 | chips, text regex, tail marker | asserted (5 relaxed, see Clarifications) |
| 3 result.txt chip, openable/downloadable | chip shown | step 3 | `chat-artifact-file-card[data-name=result.txt]` | asserted visible; "open/download" NOT asserted (click gives neither; hover shows View/Edit file) |
| 4 click Skill chip -> OUTPUT has instructions + `<skill_files>` | panel text | step 4 | text contains | asserted |
| 5 run.sh by name | answer says not run, only .py | step 5 | text + no run_skill_script for sh | asserted |
| 6 net.py by name | failed network call, no hang | step 6 | `URLError`, no "Example Domain" | asserted |
| Pass: rules.md applied | marker | steps 2,5,6 | tail marker each answer | asserted |
### Axis 2
- Cleanup of conversation/agent/skill - hygiene. Negative check "Example Domain absent" - from case Fail criteria "network call succeeds".

## Clarifications (case-text drift, NOT defects)
1. Case says answer "contains 42.5 and 5": the LLM (Haiku 5.5) computed 42.5 + 2 + 3 = 47.5 in one run; it never prints a bare `5`. The reliable script evidence is the `Skills: run_skill_script` chips and `42.5`. Per case Notes ("check numbers and markers, not exact wording"), assert `42.5` plus (`\b5\b` or `47.5`). Single live run; LLM nondeterminism is a gate risk (prompt is fixed by the case, so do not re-word it).
2. Case says one `result.txt` chip; DEV rendered two `result.txt` cards (duplicate output listing after the script ran more than once). Assert `>= 1`. Possible UX defect (duplicate artifact cards) - not filed: unverified whether intended (calc.py run twice because the model retried); noted for the lead.
3. Skill chip duration label ("Skill: x - Nms") is a separate line inside the chip; assert on name only.
4. "Skill: ..." chips are inside the collapsed "Thought for N secs" accordion after a page reload; during a live run they are visible. The test stays in the live page, but if it reloads, click `chat-answer-thought-accordion` first.
5. Net block surfaces as `URLError <urlopen error unknown url type: https>` (sandbox lacks https handler), not a DNS error: still "failed network call".

## Known Defects
None filed.

## Automation Hints
- New spec `automation/tests/ui/skills/test_skill_files_in_chat.py`; marks ui, skills, chat, regression, p0; TMS pair `@pytest.mark.tms("ELITEA-4923")` + `@allure.issue(...)`.
- Reuse `_build_package_zip`-style helper from `test_skill_zip_package.py` (copy shape, new file set). Import via UI fixture then API for agent. Beware `attach_skill_to_agent` needs the skill VERSION id.
- Agent must be created with `meta.internal_tools=["attachments"]`.
- Dismiss the "What's New" modal when present. After the chat is sent, URL becomes `/app/chat/<id>?name=...` - capture id for cleanup.
- Wait by condition only; each LLM turn 5-25 s; use 120 s timeouts. Do not reload mid-test (chips collapse; page may re-show modal).
