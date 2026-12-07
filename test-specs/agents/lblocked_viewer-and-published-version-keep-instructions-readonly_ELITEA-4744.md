# Test Case: Viewer role and published versions keep Instructions read-only in Preview and Edit

## Metadata
- **TMS ID**: ELITEA-4744 (snapshot `.agents/automation/elitea-4744-viewer-instructions-readonly/cases/ELITEA-4744.md`; requirement EliteaAI/elitea_issues#7377)
- **Priority**: high
- **Environment**: STAGE2 `https://stage2.elitea.ai/app` (`FACTORY_TARGET_ENV=STAGE2`, UI ref `origin/release/2.0.9`), scripted headless Chromium + API probes (Playwright MCP Chrome not used)
- **Status**: `blocked` (no AFS-grade handles for Part A/B observed; both parts unreachable with available credentials)
- **Neighbours checked**: `test-specs/agents/l2_build-with-ai-button-not-visible-for-viewer-role_ELITEA-1904.md` (same viewer-credential blocker), `test-specs/agents/lcritical_agent-instructions-default-mode-new-edit-saved-preview_ELITEA-4741.md` (toggle/preview handles on agent), `l2_publish-draft-version-status-changes-unpublish-available_ELITEA-1892.md` (agent publish wizard). Not already-covered: nothing asserts read-only Instructions for Viewer/published.

## Blocked Steps (what is needed to unblock)
1. **Part A (Steps 1-5) - no Viewer login.** Only `TEST_USER_*` (autotest_user_admin, admin on every project) and the API token exist in the env. `GET /admin/users/prompt_lib/48` on STAGE2 shows 20 users: 18 admin, 2 editor, **0 viewer**; no viewer/editor credentials are provided. Self-downgrading the shared automation account is not acceptable. Needed: a Viewer (and ideally Editor) credential pair, e.g. `VIEWER_USER_EMAIL/PASSWORD`, who is a member of a shared project (48 "Elitea Automation") that contains the agent, plus the lead's decision on how a second login is supplied to `auth_state`.
2. **Part B (Steps 6-9) - cannot create a published skill version.** Created a disposable skill via `POST /elitea_core/skills/prompt_lib/{pid}` (201; name must be lowercase-hyphen; payload needs `versions:[{name:"base",instructions}]`). `POST .../publish_skill_validate|publish_skill/prompt_lib/{pid}/{skill}/{version}` returns `400 ai_validation_failed "User token not found. Please create user_token"` for the admin account on projects 100 and 48 (same known per-account gap noted in testing.md merge-gate corollary / `localhost_can_run_image_generation.md`). The case also says publishing needs moderation approval. STAGE2 has 0 published skills in projects 1/48/100, so no pre-existing fixture. Needed: a `user_token` for the test account (operator action), a moderator path or a pre-published fixture skill, and the case precondition fixture "regression-published-skill". All disposable probe skills were deleted (204).

## Live observations (partial, steps NOT claimed as executed)
- Skill detail page for an owner (draft base version): `/skills/all/{id}?viewMode=owner`; testids seen: `markdown-edit-mode-toggle` / `markdown-preview-mode-toggle` (`aria-pressed`; Preview=true on a saved skill), `skill-instructions-pane`, `skill-instructions-preview`, `skill-instructions-header`, `skill-save-button` (disabled when pristine), `skill-save-as-version-button`, `skill-version-select(-combobox)`, `skill-controls-menu-button`. No `skill-actions-menu-button`. No Discard / Full-screen / Copy testid enumerated on the skill page at load (not verified for a published version).
- Source (read-only, release/2.0.9): agent `InstructionsMarkdownEditor.jsx:186 readOnly={disabled}` and full-screen passes `disabled` through (`:196`); skill `SkillInstructionsPane.jsx:219 readOnly={disabled}`. So read-only is driven by the page-level `disabled` prop; the Viewer/published expectation is plausible by code but unobserved live.
- The platform "What's New" dialog + NPS toast intercept clicks on STAGE2; dismiss with the "Got it" button.
- Console/network side channels not exercised for the blocked parts.

## Coverage Map
| Case element | Disposition |
|---|---|
| Steps 1-5 (Viewer, agent) | blocked - no viewer credential |
| Steps 6-9 (published skill version) | blocked - publish gate needs user_token (+ moderation) |
| Pass criteria (copy to clipboard for Viewer) | blocked - depends on Part A |

## Known Defects
None filed. Nothing observed contradicts the case.

## Hints for a future analysis once unblocked
Viewer typing probe: CodeMirror `.cm-content` should report `contenteditable="false"` / `aria-readonly`; Preview must not be switchable-to-writeable. Assert content unchanged via text equality before/after `keyboard.insert_text("READONLY-MARKER")`; Save/Save As Version/Discard `to_be_hidden` or `to_be_disabled`; copy via clipboard read permission on the context. Use ladder per `.agents/testing.md`.
