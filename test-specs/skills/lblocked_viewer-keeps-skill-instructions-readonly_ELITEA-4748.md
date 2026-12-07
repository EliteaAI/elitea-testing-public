# Test Case: Viewer role keeps skill Instructions read-only in Preview and Edit

## Metadata
- **TMS ID**: ELITEA-4748 (snapshot `.agents/automation/elitea-4748-viewer-instructions-readonly/cases/ELITEA-4748.md`; requirement EliteaAI/elitea_issues#7377)
- **Priority**: high
- **Environment**: STAGE2 `https://stage2.elitea.ai/app` (UI ref `origin/release/2.0.9`)
- **Status**: `blocked` (no Viewer credential; steps 1-6 need User B = Viewer and not executable)
- **Neighbours checked**: sibling `test-specs/agents/lblocked_viewer-and-published-version-keep-instructions-readonly_ELITEA-4744.md` (same blocker, Part A is the agent twin), `lcritical_skill-instructions-default-mode-new-edit-saved-preview_ELITEA-4745.md` (owner-side toggle/preview handles), `test-specs/skills/_surface.md`. Not already-covered: no merged spec uses a Viewer on skills.

## Blocked Steps (what is needed to unblock)
1. **No Viewer login.** `settings.test_user_b_email` / `test_user_b_password` are unset in this factory env (checked via `config.settings`; only `TEST_USER_*` admin + API token exist). The `auth_state_user_b` fixture (`automation/fixtures/session_fixtures.py:115`) would skip. Per the 2026-12-07 ELITEA-4744 probe, project 48 on STAGE2 has 0 viewer users. Self-downgrading the shared admin automation account is not acceptable.
2. **Needed:** a dedicated Viewer credential (`TEST_USER_B_*`, role Viewer) in the shared team project (`USERS_TEAM_PROJECT_ID`=48), plus the skill `regression-instructions-skill` created there by the admin (API: `POST /elitea_core/skills/prompt_lib/{pid}`, name lowercase-hyphen, `versions:[{name:"base",instructions}]`).

## Live observations
None claimed. Steps 1-6 not executed (every step needs User B). Owner-side handles are in the ELITEA-4745 AFS and `_surface.md`.

## Hints for a future analysis once unblocked
- Source (release/2.0.9): skill `SkillInstructionsPane.jsx:219 readOnly={disabled}` driven by page-level `disabled`; Viewer expectation plausible by code, unobserved live.
- Expected probes: CodeMirror `.cm-content` `contenteditable="false"`; text equality before/after `keyboard.insert_text("READONLY-MARKER")`, paste and Delete; Save/Save As Version/Discard hidden or disabled; copy via clipboard permission on the context; then admin re-open asserts no marker. Dismiss platform banner / "Got it" dialog first on STAGE2.

## Coverage Map
| Case element | Disposition |
|---|---|
| Steps 1-5 (Viewer: preview, Edit switch, typing/paste/delete, actions, copy) | blocked - no Viewer credential |
| Step 6 (User A sees skill unchanged) | blocked - depends on steps 3-5 |
| Pass criteria (cannot change; can copy) | blocked |

## Known Defects
None. Nothing observed contradicts the case.
