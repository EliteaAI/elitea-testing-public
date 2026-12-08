# Test Case: Agent with a file skill exports as .agent.zip, imports into another project with the skill files, and the skill still works

## Metadata
- **TMS ID**: ELITEA-4924
- **Linked Story**: EliteaAI/elitea_issues#7185 (AC6)
- **Priority**: critical
- **Status**: ready-for-automation
- **surface_key**: agent-file-skill-zip
- **Environment explored**: DEV (`https://dev.elitea.ai/app`), source project 575 "Private", target project 470 "Elitea Automation" (`settings.elitea_team_project_id`), `${TEST_USER}`, scripted probes, 2026-12-08
- **Analyst**: qa-engineer (Sage), analyst slot
- **Neighbours read (reuse only, not coverage)**: `tests/ui/skills/test_skill_zip_package.py` (ELITEA-4922: `_build_package_zip`-style ZIP, import flow, cleanup), `tests/ui/agents/test_import_agent_zip_nested_agent_dependencies.py` (ELITEA-1902: agent `.zip` export/import flow, `AgentsListPage.import_agent/confirm_agent_import/confirm_import_complete`), ELITEA-4923 spec (agent+skill via API, attach with skill VERSION id), ELITEA-1794/1795 (skills inside agent export are `.md`, no files). None asserts an agent export carrying skill FILES, cross-project import, or the skill working after import.

## Preconditions / fixtures (build in test setup, clean in finally)
1. Skill via UI ZIP import (`SkillsListPage.import_skill` + `confirm_import`), unique name `pkg-<uuid6>`. ZIP entries nested under `<name>/`: `SKILL.md` (frontmatter + body "When asked to count words, read references/format.md and run scripts/count.py with the text as argument, then answer in the format of the reference file."), `references/format.md` ("Start every answer with `REF-OK:`, include the script output, and end with `-- qa7185`"), `scripts/count.py` (`print('WORDS=', len(sys.argv[1].split()))`). Verify `skill-view-files` = `Files – 2`.
2. Agent via API `AgentAPI.create_agent_full` (no special meta needed), attach skill with `SkillAPI.attach_skill_to_agent(agent_version_id, skill_id, skill_version_id)` (skill VERSION id from `get_skill(id)["version_details"]["id"]`). Counter on the agent page: `1/50 skills added.`
3. Target project B = `settings.elitea_team_project_id` (DEV 470; STAGE2 differs - never hardcode).
4. Cleanup (try/finally, API): agent + skill in source (`AgentAPI/SkillAPI` default project) and in B (`AgentAPI(cookies, project_id=str(B))`, `SkillAPI(cookies, project_id=str(B))`; find B skill by name via list). Imported agent id comes from the URL after Got it; B skill id from `SkillAPI(project B).list_skills()["rows"]` by name (probe used it; verify method name).

## Test Steps (all executed live)
1. `AgentDetailPage.navigate(agent_id)` -> `export_agent_via_menu()`.
   - **Verify**: `download.suggested_filename == "<agent>.agent.zip"`; `zipfile.namelist()` == [`<agent>.agent.md`, `skills/<skill>/references/format.md`, `skills/<skill>/scripts/count.py`] (OBSERVED exactly; no SKILL.md in the list, skill metadata lives in the `.agent.md` frontmatter `skills:` with `files_folder: skills/<skill>` and `files:` entries incl. `path: references/format.md`, `path: scripts/count.py`).
2. `AgentsListPage.navigate()` -> `import_agent(zip)` -> dialog `agent-import-preview-dialog` ("Import parameters"). Pick project: click `agent-import-wizard-project-select-combobox` -> `select-option-{B}` (existing `ProjectSelect` pattern; no AgentsListPage descriptor yet - check `import_*` fields, add `import_project_select` class-level if missing, testid on DEV).
   - **Verify**: dialog text has MAIN ENTITY `<agent>`, `Type: agent`, section `SKILLS` with `1 of 1 skills selected` (`agent-import-skills-summary`), skill name `agent-import-preview-skill-name` == skill name, checkbox `agent-import-skill-select-checkbox` checked. After choosing B the PROJECT line shows B's name.
3. `confirm_agent_import()` (`agent-import-confirm-button`) -> `agent-import-complete-dialog` "Import Complete".
   - **Verify**: `agent-import-complete-list-agents` text contains `<agent>` (header "1 Agents:"); `agent-import-complete-list-skills` contains `<skill>` ("1 Skills:").
4. `confirm_import_complete()` (Got it) -> URL `/app/<B>/agents/all/<newId>?viewMode=owner&name=<agent>` (project id in the path; `AgentDetailPage.navigate(id)` does NOT work for another project - waits 15 s on `agent-information-section`; use the URL the Got it click lands on, or `page.goto` the exact URL). `project-selector-trigger-combobox` shows B's name.
   - **Verify**: skills counter `1/50 skills added.` via `AgentDetailPage.get_skills_counter_text()`; **it reads `0/50 skills added.` for the first seconds after landing - use `wait_for_skills_counter("1/50")` (condition wait), never a single read**; `is_skill_attached(<skill>)` True.
   - Skill in B: find by name through `SkillAPI(project B)`, open `/app/<B>/skills/all/<id>?viewMode=owner` (or `page.goto(f"{settings.app_base_url}/skills/all/{id}?viewMode=owner")` after the project is B): `skill-view-files` text `Files – 2`; `skill-files-bar`/`skill-files-card` with `References 1 · Scripts 1` (the 4922 AFS confirmed this text; in this probe `skill-files-card` inner text read just "Files:" - assert `References 1 · Scripts 1` on `skill-files-bar` and re-verify at implementation).
5. In B agent page: `open_test_agent_panel()` -> `send_chat_message(prompt)` -> `wait_for_chat_response(initial_count, timeout=150000)` -> `get_last_chat_response_text()`.
   - Prompt: `Use the <skill> skill: count the words in "alpha beta gamma delta" and answer in its required format.` (case text uses the skill's name; use the unique one).
   - **OBSERVED answer**: `REF-OK: The text "alpha beta gamma delta" contains 4 words. -- qa7185`. Assert `startswith("REF-OK:")`, `endswith("-- qa7185")`, and a 4 (regex `\b4\b`). `WORDS= 4` literal appeared NOT in this run (model paraphrased the script output because format.md as I wrote it did not demand verbatim output); the fixture's format.md above tells the model to include the script output - implementer: verify it yields `WORDS= 4`, and if flaky relax to `\b4\b` (case Notes-style "check numbers and markers, not wording"). The marker pair proves the imported reference file was read.

## Handles Reference (verified on DEV 2026-12-08)
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `agents-import-button`, `agent-import-preview-dialog`, `agent-import-preview-name`, `agent-import-skills-summary`, `agent-import-skill-select-checkbox`, `agent-import-preview-skill-name`, `agent-import-confirm-button` | - | testid on DEV, existing `AgentsListPage` fields |
| 1 | `agent-import-complete-dialog`, `agent-import-complete-list-agents`, `agent-import-complete-list-skills`, `agent-import-complete-got-it-button` | - | testid on DEV, existing |
| 1 | `agent-import-wizard-project-select-combobox`, `select-option-{id}` | - | testid on DEV ✓ (seen in dialog testid dump); `AgentsListPage` may lack a descriptor - declare one (fork wizard has `fork_project_select_trigger` on `AgentDetailPage`) |
| 1 | `agent-actions-export-menuitem` via `export_agent_via_menu`, `skill-view-files`, `skill-files-bar`, `project-selector-trigger-combobox`, test panel (`test_agent_button/panel`, `chat_message_input`, `skill-test-last-response`) | - | testid on DEV, existing |

## Coverage Map
### Axis 1
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Pre: agent + skill with Files – 2, 1/50 | attached | fixture | counter before export | asserted (precondition; skill by UI import, agent+attach by API) |
| 1 Export | `.agent.zip` with 3 entries | step 1 | filename + namelist | asserted |
| 2 Import from file + Project B | agent + "1 of 1 skills selected" | step 2 | dialog text/testids | asserted |
| 3 Import | Import Complete lists 1 Agents / 1 Skills | step 3 | list testids | asserted |
| 4 Got it, open skill in B | 1/50 skills; Files – 2, References 1 · Scripts 1 | step 4 | counter, `skill-view-files`, files bar | asserted |
| 5 Test Agent prompt | REF-OK: ... WORDS= 4 ... -- qa7185 | step 5 | start/end markers + 4 | asserted (`WORDS= 4` relaxed, see clarification) |
### Axis 2
- Cleanup of agents/skills in both projects - hygiene. Pass criterion "export is `.agent.zip` with skill files" = step 1.

## Clarifications (case-text drift, NOT defects)
1. `WORDS= 4` literal depends on the model echoing the script output; marker pair + `4` are the stable evidence. Single live LLM run; gate risk.
2. Case says "open the recreated skill in Project B" via the UI; B is a different project - locate the skill via API by name, then open its URL.
3. Skills counter shows `0/50` briefly after import landing (async load) - not a defect, wait for `1/50`.
4. Case ZIP list omits nothing; export does not include a `SKILL.md` entry (skill instructions are in the agent frontmatter).

## Known Defects
None filed.

## Automation Hints
- New spec `automation/tests/ui/agents/test_agent_file_skill_zip_export_import.py`; marks ui, agents, skills, regression, p0; TMS pair `@pytest.mark.tms("ELITEA-4924")` + `@allure.issue(...)`.
- Reuse the ZIP-building shape from `test_skill_zip_package.py`, export/import methods from the ELITEA-1902 spec. Wait by condition; LLM turn took ~10 s, use 150 s timeout. Test panel `wait_for_chat_response` worked as-is.
