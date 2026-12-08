# Test Case: Chat – Drag and Drop Conversation to a Folder

## Metadata
- **TMS ID**: ELITEA-2142
- **Priority**: l3 (case `priority: medium` -> `@pytest.mark.p2`)
- **Environment Explored**: STAGE2 (`https://stage2.elitea.ai/app`, project 100), 2026-12-04; frontend read at `origin/release/2.0.9`
- **User set**: `${TEST_USER}`
- **Analyst**: qa-engineer (agent)
- **Status**: ready-for-automation
- **surface_key**: `chat-conversation-list-folders`

## Neighbour check (reuse, not coverage)
`test_chat_move_conversation_to_existing_folder.py` (ELITEA-2135) covers the 3-dot "Move to" route, never a drag. No spec on main drags a conversation (only composer file drop in `chat_page.py:7773`). Same end state, different gesture and different toast behaviour -> not already-covered; no page-object work needed for seeding/assertions (`create_folder_via_api`, `is_conversation_in_group`, `is_conversation_in_folder`, `is_folder_expanded`, `delete_folder_via_api`, `delete_conversation_via_api`).

## Preconditions / Test Data
Test seeds its own data (API): folder `autotest_2142_<ts>` via `chat.create_folder_via_api`, conversation via `conversation_api.create_conversation(...)`; reload so both render. Conversation is not pinned, not in a folder (pinned conversations are not droppable: source skips `isPinned`). Cleanup in `finally` via API.

## Handles Reference
| rung | handle | suggested_testid | provenance |
|---|---|---|---|
| 1 | `[data-testid="chat-conversation-item-{id}"]` (an `<a>`; its parent is the dnd-kit drag wrapper `div[role=button][aria-roledescription=draggable]`) | - | testid on STAGE2 ✓ (`CONVERSATION_ITEM`, existing) |
| 1 | `[data-testid="chat-folder-item-{id}"]` (MUI Paper = dnd-kit droppable `folder-{id}` content; `data-expanded`) | - | testid on STAGE2 ✓ (`FOLDER_ITEM`, existing) |
| 1 | `toast-message` | - | testid ✓ (existing `toast_message`) - see Step 6 |
| (none) | drop-target highlight overlay: absolutely-positioned sibling of the folder's wrapper, 2px border + `box-shadow rgba(106,232,250,.19)` while over | `chat-folder-drop-active-overlay` | ladder - no testid on STAGE2; no unique stable rung (DroppableFolderItem.jsx `activeDropBorder`, MUI css-* only) -> see Step 3 |

## Test Steps (all executed live)
Gesture that works (dnd-kit `PointerSensor`, `activationConstraint.distance: 8` per `useDragAndDrop.js:150`): real mouse - move to centre of the conversation item, `mouse.down()`, move >= 8px (a 15px step, 5 steps) to start the drag, then `mouse.move(folder centre, steps=15)`, short wait (~400ms), `mouse.up()`. HTML5 `dragTo`/synthetic DragEvents are NOT what dnd-kit listens to; use `page.mouse`.

1. Chats page: conversation visible in Today group (`is_conversation_in_group(cid,"today")`) and folder visible. **Verify** both visible. Folder `data-expanded="false"` (empty).
2. Press and move the conversation >= 8px (drag starts; source row goes opacity .5, `cursor: grab`). **Verify**: drag active - covered implicitly by step 3/4 (no stable drag-active handle; wrapper `aria-pressed`/`aria-describedby` only, not asserted).
3. Move onto the folder. **Observed**: the folder's drop zone renders an absolute overlay with a cyan glow (`box-shadow rgba(106,232,250,0.19) 0 ...`, 2px border) only while hovered. Implementer: assert it only if a declared rung can be made unique+non-positional (suggested hint above); otherwise record as a coverage-map `clarification` (highlight is visual, no handle) and do NOT use nth/sibling-index. Do not block the case on it.
4. Release (`mouse.up`). **Verify**: `is_conversation_in_group(cid,"today")` False (scoped to the date-group container, never page-wide - collapsed folders keep children mounted). Backing call is `PATCH`-style edit of conversation `folder_id` (same hook as menu move).
5. **Verify**: folder `data-expanded="true"` after the drop (auto-expands, confirmed live; guard `expand_folder` only if not expanded) and `is_conversation_in_folder(fid, cid)` True. Persistence: after `page.reload()` conversation still in folder, not in Today (confirmed live).
6. **Toast - case-text drift (CLARIFICATION)**: live, a single-conversation drag-drop shows **NO success toast** (polled 2s, 3 runs, body text and `toast-message` both empty; console clean). Source agrees: `useDragAndDrop.js` `handleDragEnd` only toasts when `currentDraggedItems.length > 1` ("N chats moved to ... successfully"); the "Chat moved to \"X\" folder successfully" toast belongs to the 3-dot Move-to route (`useMoveToFolderConversation.hooks.js:195`), whose drag-path caller does not surface it for a single item. Implementer: assert the toast is absent is NOT required; assert the persisted move (step 5 + reload) as the proof of success, and note the drift. Whether the missing toast is an intended UX difference or a bug is a `question` for the lead (not filed: source shows it is by design of the drag handler).

## Expected Results
Conversation leaves Today and lives inside the target folder (folder expanded), persisted across reload; no console errors.

## Coverage Map
### Axis 1
| Case element | Expected | Covered by | Asserted where | Disposition |
|---|---|---|---|---|
| Precondition conversation in date group + folder exists | seeded | Setup | step 1 asserts both visible | asserted |
| 1 Navigate, conversation + folder visible | Both visible | step 1 | visibility expects | asserted |
| 2 Click-and-hold drag conversation | Drag started | step 2 | implicit in 4/5 (no handle for drag-active) | clarification |
| 3 Drag toward folder | Folder highlighted | step 3 | highlight overlay computed style, only if a unique declared rung exists | clarification (no testid; hint `chat-folder-drop-active-overlay`) |
| 4 Drop on folder | Removed from date group | step 4 | scoped not-in-group | asserted |
| 5 Folder contains conversation when expanded | Inside folder | step 5 | `is_conversation_in_folder` + data-expanded + reload | asserted |
| 6 Success toast | Toast shown | step 6 | not asserted as present: absent live (by source design for single-item drag) | clarification |
### Axis 2
- Persistence after reload - added: the toast is absent, so server-side persistence is the only success proof.
- Folder auto-expands after drop - added: observed live, guards the later `expand_folder` call.

## Automation Hints
- Spec file `automation/tests/ui/chat/test_chat_drag_drop_conversation_to_folder.py`; add a `ChatPage.drag_conversation_to_folder(cid, fid)` action using the two class-level declared handles + `page.mouse` (no raw locators in the method body: use `get_conversation_item`/`get_folder_item`).
- Mouse steps must exceed 8px before heading to the target; drop only after folder reports hover (short condition wait, then `mouse.up`).
- Markers: `@pytest.mark.tms("ELITEA-2142")` + `@allure.issue(<case blob URL>)`, p2, chat, regression.
