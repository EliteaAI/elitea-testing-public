---
name: skill_instructions_preview_testids_and_counter
description: Skill Instructions Preview testids differ create vs saved; counter has no testid; add-skill-body via Control+End insert_text
type: reference
---

- Create form Preview container: `create-skill-instructions-preview`; saved skill: `skill-instructions-preview`. Old `SkillFormPage.instructions_preview_content` (`skill-instructions-preview-content`) matches neither on STAGE2 (left untouched, shared callers).
- "N characters left" counter is a MUI Typography with no testid, not a `<p>` on every build: xpath `//*[text()[contains(., 'characters left')]]` (field `instructions_char_counter`); a `//p` xpath found nothing.
- Edit-mode body: click `.cm-content`, `Control+End`, `keyboard.insert_text` appends below the frontmatter (no clear).
- Saved skill list API returns `rows`; create form dirty-nav dialog handled by `save_and_wait_for_navigation*`.
