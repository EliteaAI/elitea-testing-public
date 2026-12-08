---
name: chat canvas open entity switch needs reload
description: With a chat canvas open, another chip's Open entity does not switch the canvas tab; chip order varies per run
type: reference
---

Live DEV (ELITEA-5210): after opening one generated-entity chip's canvas, clicking "Open entity" on another chip
leaves the first tab active and the new entity's panel at 0x0. Reload the conversation (chips persist) before each
open, or close the canvas first (close only reveals the next tab, it does not reset). Builder multi-entity chip
order varies run to run: compare sorted labels. Pipeline canvas handles: `PipelineCanvasPage.wait_for_open`.
