---
name: chat context budget is ring+popover; participants USERS card
description: On STAGE2 chat the Context Budget is a ring button opening a popover, not an always-visible panel; USERS shows "Only You" card
type: reference
---

Case texts (ELITEA-2095 etc.) describing "Context Budget widget bottom right" / "PARTICIPANTS avatar" are stale. Live: `context-budget-ring` -> click -> `context-budget-popover` with counters; `context-budget-panel` absent. Participants panel collapsed by default; USERS card "Only You" (`chat-users-access-card`), no avatar testid. Classify as clarification, not defect. Details: test-specs/chat-interface/_surface.md.
