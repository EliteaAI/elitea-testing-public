# Batch report — fix-elitea-2366

Base: `main` · Integration branch: `tests/batch-fix-elitea-2366` · PR unit: trunk

**Totals:** 1 case — automated: 1

## Cases

| Case | Outcome | Note |
|---|---|---|
| ELITEA-2366 | automated | — |

AFS: `test-specs/agent-hub/lextend_agent-hub-trending-category-displays-agents_ELITEA-2366.md` · Branch: `tests/ELITEA-2366-trending-explore-fix` · Gate: 3 runs (17.33s, 16.81s, 17.88s)

## Findings

### clarification

- ELITEA-2366 — The case text's 'Reload the category items' icon next to the Trending title does not exist in the product (0 matches for a reload icon, button or aria-label on DEV). Same drift as ELITEA-2352. Not asserted, to avoid reverse-masking. (#1212)
- ELITEA-2366 — Case text step 6 'Reload the category items' control does not exist in the product (re-verified in the AFS live run). Not asserted, per the reverse-masking guard. Already tracked. (#1212)

### note

- ELITEA-2366 — The Trending count '(36)' is a separate sibling span with no testid. Assert the pattern `\(\d+\)` and N>=1, never a literal, because the value is dynamic.
- ELITEA-2366 — The known gtag CSP console error on DEV must not be asserted against in this case. (#3269)
- ELITEA-2366 — The branch tests/elitea-2366-trending holds implementation commit 7689c27b, which is not on the trunk. May be a leftover from an earlier pass.
- ELITEA-2366 — The venv at .venv lacks pytest-rerunfailures and ruff, so pytest.ini addopts (--reruns, --only-rerun) fail at startup. Worked around with `-o addopts=""`. The gate agent may hit the same problem.
- ELITEA-2366 — Mechanical locator grep on the diff gave 1 hit (`self.page.locator(self.CATEGORY_HEADING.format(category_slug)).first` in `get_category_heading_count_text`), compliant under rule (a): CATEGORY_HEADING is an UPPER_CASE `[data-testid=` class constant. (`automation/pages/agent_hub_page.py`; full text clipped, see the unit's receipt under `.agents/automation/_returns/`)
- ELITEA-2366 — Declaration check on the new `CATEGORY_HEADING_COUNT` ScopedLocator: rung matches the AFS, XPath is relative and non-positional, description explains why rungs 1-4 failed. (`automation/pages/agent_hub_page.py:71`; full text clipped, see receipt)
- ELITEA-2366 — Triangulation case to AFS to diff, step by step: steps 1-5 asserted with real assertions, same pattern as merged sibling ELITEA-2352. (full text clipped, see receipt)
- ELITEA-2366 — Coverage Map disposition `extend-existing` is valid; covering spec is on main and rewritten in place; TMS pair unchanged and agrees with the case file. (full text clipped, see receipt)
- ELITEA-2366 — Nit (non-blocking): Step 5 reads `get_agent_card_count()` as an immediate `.count()` after the heading-visible wait; could flake at 0 if cards render later. A `card.first.wait_for` would be more robust. (`automation/tests/ui/agent_hub/test_agent_hub_trending_category.py`)
- ELITEA-2366 — Nit (non-blocking): the spec imports `pages.agent_hub_page` before `playwright.sync_api` without a blank line. Run `ruff check` to confirm isort passes; not run in the static review.
- ELITEA-2366 — Not verified statically: that #1212 is the right clarification issue number, and the live count `(36)` / 6-card claims. The hardening gate exercises them.

## Gate

Verdict: **green** — 3 runs: 17.33s, 16.81s, 17.88s. Failures: none.

Quality flags: none · Quota halted: no · Expected red: none · Parked: none
