# Batch chat-remove-user-3142 (ELITEA-2170) — 2026-12-04
- Landed 1 case; gate 3/3 on STAGE2. batch-build merge/triage/report agents failed with 403 (haiku model not allowed for team) — lead merged unit branch by hand and wrote report.json. Expect this on any batch-build run until the model tiering is changed.
- Case-text drift (TMS case needs amending): dialog says "from chat" not "from conversation"; control only exists on an UNSENT team chat.
