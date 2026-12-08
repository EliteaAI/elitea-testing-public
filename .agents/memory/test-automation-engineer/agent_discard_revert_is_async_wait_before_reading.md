---
name: Agent Discard revert is async — wait on editor text before reading
description: After confirm_discard on the Agent form the Instructions editor still shows the draft for a beat; assert with expect(...).not_to_contain_text before read_instructions_editor_text
type: feedback
---

ELITEA-4743: `confirm_discard()` returns when the modal detaches, but the CodeMirror text reverts slightly later
(first run read `...DISCARD-MARKER` back). Wait with `expect(form.instructions_input).not_to_contain_text(marker)`
before a raw read. Section stays in Edit mode after Discard (aria-pressed on edit toggle). After a version switch the
section may land in Preview: call `click_edit_mode()`/`click_preview_mode()` explicitly. Version delete:
`AgentDetailPage.delete_open_version_via_menu()` (testids delete-version-menuitem / delete-confirm-*), then wait
`VERSION_CONVERGED_JS` for "base". Discard modal Cancel has no testid: `AgentFormPage.cancel_discard()` (role+name, scoped).
