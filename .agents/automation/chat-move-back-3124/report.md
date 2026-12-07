# Batch chat-move-back-3124

Base `main` - unit `trunk` - integration branch `tests/batch-chat-move-back-3124`

**Totals:** 1 automated.

| Case | Outcome | Note |
|---|---|---|
| ELITEA-2139 | automated | - |

Branch `tests/ELITEA-2139-move-back-to-list` - PR 3161 - AFS `test-specs/chat-interface/l3_move-conversation-back-to-list_ELITEA-2139.md`

## Findings

### clarification
- ELITEA-2139: Case step 5 says a success toast appears but gives no text. Live text is 'Chat moved to ungrouped area successfully', and the spec asserts it. Step 2 says hover opens the Move to submenu, but live it needs a click (#1117 retry helper).
- The toast text 'Chat moved to ungrouped area successfully' is an AFS-declared clarification. The case says only 'toast shown', so asserting the live exact text is the right call, not reverse-masking.

### note
- The locator_inventory scan delta (base vs branch) is not pasted. Ruff is missing from the venv, so lint was not run.
- Triangulation case<->AFS<->diff holds. Steps 1-6 each have a real assertion at their own step (clipped; full text in the unit's receipt under `.agents/automation/_returns/`). Ref: `automation/tests/ui/chat/test_chat_move_conversation_back_to_list.py`
- Mechanical locator grep over the unit diff: 1 hit, `chat_page.py`, COMPLIANT (UPPER_CASE `CONVERSATION_ITEM` constant) (clipped; full text in the unit's receipt). Ref: `automation/pages/chat_page.py:6813`
- TMS pair is correct: `@pytest.mark.tms("ELITEA-2139")` plus `@allure.issue` to the existing case file; id matches file name. The implementer's `tms_backwrite` check line was not re-run (static review).
- Minor timing risk, not blocking: Step 5 reads the toast after the Step 3 and 4 waits; if it auto-dismisses first it would flake. The 3x gate will show this. The optional aria-disabled assertion was not implemented (AFS marked it optional).

## Gate

Verdict: **green** - 3 runs - 35.96s, 36.09s, 36.39s - failures: none.

Quality flags: none. Quota halted: no. Expected red: none. Parked: none.
