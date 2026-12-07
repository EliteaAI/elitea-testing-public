# 2026-12-07 — #3195 ELITEA-2356..2360 adjust (Agent Hub -> Explore > Agents > Discover)
- Nav: hover sidebar-explore, click sidebar-explore-agents, click agents-mode-discover (ToggleButton, aria-pressed); header testid agents-page-header. "User Story Creator" absent on STAGE2 -> 'Prompt creator engineer' (0 starters).
- STAGE2 CSP default-icon console errors filed #3197 (regression of #2537); 2356/2357/2360 sanctioned RED 3/3; 2358 classifies them via soft_failures.
- Alert toast can intercept Explore menu click -> force=True. Playwright MCP chrome missing in this container; explored with venv playwright + storage state.
