# Batch report: elitea-5209-builder-module

**Totals:** 1 case — automated: 1. Base `origin/main`, trunk `tests/batch-elitea-5209-builder-module`.

| Case | Outcome | Note |
|---|---|---|
| ELITEA-5209 | automated | - |

AFS: `test-specs/chat-interface/l1_elitea-builder-module-single-row-tooltip-toggle-persistence_ELITEA-5209.md`  
Branch: `tests/ELITEA-5209-builder-module-impl`

## Findings

### clarification (7)
- The tooltip text on DEV is 'Create and edit agents, pipelines, skills, project context and other project settings from the chat.' The case text lacks 'and other project settings'. The AFS asserts the live text. _(ref: ELITEA-5209)_
- The chat Modules panel shows the description as inline text and has no (i) hover icon. The hover tooltip exists only in the agent editor Modules dropdown. _(ref: ELITEA-5209)_
- The stored key is `elitea_builder`, not `internal_mcp` as the case says. The off state stores an empty list `[]`, not an absent key. The AFS asserts the live behaviour. _(ref: ELITEA-5209)_
- Tooltip text drifted from the case. Live text adds 'and other project settings'. The chat Modules panel has inline description text and no (i) icon; the hover tooltip is only in the agent editor. I asserted the live contract. _(ref: ELITEA-5209)_
- The stored key is `elitea_builder`, not `internal_mcp` as the case says. Switching it off stores `[]`, not an absent key. _(ref: ELITEA-5209)_
- Case-text drift is handled correctly as live-contract assertions, not defects. The tooltip text now includes 'and other project settings'. The stored key is `elitea_builder`, not `internal_mcp`. The chat Modules panel has no (i) icon, so the hover tooltip is asserted in the agent editor. Step 4 asserts the key appears exactly once with no legacy keys. Step 5 asserts `tools == ['ask_user']`, which … [clipped; full text in the unit's receipt under .agents/automation/_returns/] _(ref: AFS F1, F2, F4)_
- Case-text drift is declared in the spec docstring and not asserted against. The tooltip now says "and other project settings", and the case text omits that phrase. The stored key is `elitea_builder`, not `internal_mcp`. Step 6 (a user without MCP exposure) and the "Toolkits & Indexes internal tools" clause are left out of scope. I did not re-verify these against the AFS Coverage Map in this re-rev… [clipped; full text in the unit's receipt under .agents/automation/_returns/] _(ref: ELITEA-5209)_

### question (3)
- Which surface is 'Toolkits & Indexes internal tools'? No internal-tools list was found on that page. It may mean the pipeline editor Tools section or the agent Tools list. _(ref: ELITEA-5209)_
- Which surface is 'Toolkits & Indexes internal tools'? No internal-tools list was found there, so the clause is uncovered. Step 6 (a user without MCP exposure) is also uncovered, because no such user exists and the flag is platform-wide. _(ref: ELITEA-5209)_
- Two case clauses have no assertion, and both are declared in the AFS as blocked. Step 6 (a user without MCP exposure) needs a second user, or flipping a platform-wide admin flag. The 'Toolkits & Indexes internal tools' clause points at a surface that could not be identified (AFS F3, already raised as a question). I accept both as out-of-scope, but the lead should resolve F3 and decide whether a no… [clipped; full text in the unit's receipt under .agents/automation/_returns/] _(ref: AFS Blocked Steps)_

### note (9)
- Step 6 (a user without MCP exposure) is out of reach. No such user exists in .env.test. The flag is platform-wide admin config and must not be flipped on shared DEV. The implementer should list it as out-of-scope. _(ref: ELITEA-5209)_
- The pages/internal_tools.py enums are stale (they still list 'Agent & Pipeline Builder'). The implementer should key off the testids `modules-row-<key>` and `modules-toggle-<key>` instead.
- A stale branch `tests/ELITEA-5209-elitea-builder-module` (commit 80ec629f) pre-exists with a differently named spec. I did not use it. Ignore or delete it.
- Nit: the spec docstring cites the AFS path `l1_elitea-builder-single-row-...`. That matches the real file name, so it is fine. A commit-message and AFS reference to `l1_elitea-builder-module-single-row-...` (the dispatch name) is the wrong file name; the real file is `l1_elitea-builder-single-row-tooltip-toggle-persistence_ELITEA-5209.md`. The step labels run Step 1, 4, 5, 2/3, 3 out of case order… [clipped; full text in the unit's receipt under .agents/automation/_returns/]
- TMS pair is present: `@pytest.mark.tms('ELITEA-5209')` plus an `@allure.issue` link whose file name `ELITEA-5209_elitea-builder-module-ui-and-toggle.md` exists in the TMS clone under chat/elitea-builder/. Every step is wrapped in allure.step. There is no skip, xfail or weakened assertion. Step 1 asserts the row count by title, not just key presence. I verified `open_modules_menu`, `module_menu_ite… [clipped; full text in the unit's receipt under .agents/automation/_returns/]
- The prior blocker is fixed. The raw `page.locator(detail.MODULES_MENU_ITEM.format(BUILDER_KEY))` is gone from the spec. The new `AgentDetailPage.hover_module_info_icon(key)` is decorated with `@action`, waits for the row to be visible, and hovers through the existing `modules_menu_item_info_icon` ScopedLocator `.within(row)`. The spec calls it and still asserts the tooltip text via `open_tooltips.… [clipped; full text in the unit's receipt under .agents/automation/_returns/] _(ref: automation/pages/agent_detail_page.py:974)_
- Mechanical locator grep, run on `git diff main...tests/ELITEA-5209-builder-module-impl -- automation/pages automation/tests` with the reviewer pattern (get_by_*, query_selector, page.locator, .locator(, .nth(, locator=, fallback=). It returned 2 hits, both in `automation/pages/agent_detail_page.py` and both compliant. (1) Line 12 of the diff, `self.page.locator(self.MODULES_MENU_ITEM.format(key))`… [clipped; full text in the unit's receipt under .agents/automation/_returns/]
- Per-step assertions are real. Chat Step 1 asserts that the Elitea Builder row appears exactly once and that no legacy key or title is rendered. Step 4 asserts the toggle state, then checks `meta.internal_tools` through the API: the builder key appears once, no legacy key is stored, and `ask_user` is present. Step 5 asserts the builder key is gone and `tools == ["ask_user"]`, which covers "other mo… [clipped; full text in the unit's receipt under .agents/automation/_returns/]
- Nit: the docstring AFS path says `l1_elitea-builder-single-row-...` but the actual file is `l1_elitea-builder-module-single-row-tooltip-toggle-persistence_ELITEA-5209.md`. Also, "Step 3" labels two allure steps, and Steps 4 and 5 run before Steps 2/3 in the file. Neither blocks the merge. _(ref: automation/tests/ui/chat/test_chat_elitea_builder_module_single_row.py)_

### defect (1)
- Blocking: raw page.locator(...) in a spec. In the Step 2/3 block, `row = page.locator(detail.MODULES_MENU_ITEM.format(BUILDER_KEY))` builds a locator in the spec file. The constant is a [data-testid=] template, but the ladder rule forbids any raw call in a spec. Move it to an AgentDetailPage method, for example `hover_module_info_icon(key)`. Alternatively use an existing ScopedLocator or helper. T… [clipped; full text in the unit's receipt under .agents/automation/_returns/] _(ref: automation/tests/ui/chat/test_chat_elitea_builder_module_single_row.py (agent-editor block, `row = page.locator(...)`))_

## Gate
Verdict: **green** — 3 runs, durations 56s, 56s, 57s. Failures: none.
