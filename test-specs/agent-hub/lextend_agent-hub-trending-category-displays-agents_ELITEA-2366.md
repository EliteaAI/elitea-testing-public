---
status: extend-existing
priority: medium
family_afs: false
afs_version: 2.0
tms_id: ELITEA-2366
tms_link: "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/agent_hub/ELITEA-2366_agent-hub-trending-category-displays-agents.md"
---

# ELITEA-2366: Agents Discover — Trending category displays agents (FIX pass, new Explore UI)

**Status:** `extend-existing` — rewrite of the merged spec
`automation/tests/ui/agent_hub/test_agent_hub_trending_category.py` (merged to main). Its Step 1-5 follow the OLD
"Catalog" flow (`navigate()` straight to `/elitea-catalog`, "Catalog" wording, no count assertion). The case now has 6
steps through Explore > Agents > Discover > filter icon. Mirror the already-fixed sibling
`test_agent_hub_filter_single_category.py` (ELITEA-2352) for step structure; reuse `AgentHubPage` helpers
(`navigate`, `expect_discover_tab_active`, `open_filter_rail`, `click_category_filter_chip`,
`is_category_filter_chip_selected`, `get_agent_card_count`, `is_category_section_visible`).
No "catalog" wording in docstring, step names, assertion messages (case + wording requirement).

## Executed live (DEV, 2026-12-28, scripted Playwright, auth state)

1. Sidebar `sidebar-explore` hover -> `sidebar-explore-agents` : lands `/agents/all`, tabs "Yours" / "Discover". OK
2. `agents-mode-discover` click : URL `/agents/discover`; `catalog-search-input` + `agents-filters-button` visible. Before any chip, no `catalog-category-heading-*` sections rendered (initial view).
3. `agents-filters-button` click -> rail opens; chip `catalog-agent-category-filter-chip-trending` `data-selected="false"`; click it.
4. Chip `data-selected="true"` after click.
5. 6 `catalog-agent-card-*` cards displayed.
6. `catalog-category-heading-trending` text "Trending"; the count is a SEPARATE sibling span "(36)" (no testid) inside the same Box: `<div><span data-testid=catalog-category-heading-trending>Trending</span><span>(36)</span></div>`. **No reload icon / button / aria-label "reload" anywhere** (0 matches).
Console: only the known CSP gtag error (#3269).

## Coverage Map

| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Step 1 Explore > Agents | Agents page w/ Yours/Discover tabs | `AgentHubPage.navigate()` (sidebar hover path) | Step 1: heading, both tabs visible | ready |
| Step 2 Discover tab | search bar + filter icon | `expect_discover_tab_active`, `search_input`, `filters_button` | Step 2 | ready |
| Step 3 filter icon -> Trending | chip responds | `open_filter_rail` + `click_category_filter_chip("Trending")` | Step 3 | ready |
| Step 4 chip active | `data-selected="true"` | `is_category_filter_chip_selected("Trending")` | Step 4 | ready |
| Step 5 agents under Trending | >=1 card | `get_agent_card_count() >= 1` (condition wait on section first) | Step 5 | ready |
| Step 6 title "Trending (count)" | heading text "Trending" + count `(N)` N>=1 digits | heading testid + count span (see Handles) | Step 6 | ready |
| Step 6 "Reload the category items" next to it | icon | none exists in product | not asserted | clarification — #1212 (same drift as 2352; reverse-masking guard) |

Axis 2 (beyond case): none required. Optional: section count N >= visible card count is NOT asserted (cards capped at 6 with "Show more").

## Handles

| Element | rung | handle | suggested_testid | provenance |
|---|---|---|---|---|
| Discover tab, filter icon, search, chip, heading, cards | 1 | existing `AgentHubPage` fields/constants (`agents-mode-discover`, `agents-filters-button`, `catalog-search-input`, `catalog-agent-category-filter-chip-trending`, `catalog-category-heading-trending`, `catalog-agent-card-*`) | — | testid on DEV ✓ |
| Trending count "(36)" | 4 css/xpath scoped | `ScopedLocator` : sibling span after `[data-testid="catalog-category-heading-trending"]` (xpath `following-sibling::span`, description: count span has no testid/role/label; MUI classes unusable) | `catalog-category-heading-count-text-{}` | ladder — no testid on DEV; unique within heading's Box (verified: 1 sibling span) |

Alternative with no new declaration: read the heading's parent Box text ("Trending (36)") — but that needs a raw parent handle; prefer the declared sibling.

## Known issues / notes
- #1212: reload icon absent (clarification). Do not re-file.
- #3269: gtag CSP console error on DEV; only matters if the test asserts zero console errors (2352 does, stays sanctioned-RED). Not required by this case — do NOT add a console assertion.
- Count is dynamic (36 live): assert the pattern `\(\d+\)` and N >= 1, never a literal.
- Old docstring/messages mention "Catalog"; remove. Keep `@pytest.mark.tms("ELITEA-2366")` + `@allure.issue` pair unchanged.
