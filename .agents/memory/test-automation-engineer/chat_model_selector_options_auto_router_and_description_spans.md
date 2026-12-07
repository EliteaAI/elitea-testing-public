---
name: Chat model selector options - Auto router and description spans
description: model-selector-option-* prefix also matches description spans (no aria-selected); first unselected option may be "Auto" (router) whose footer shows the routed model.
type: feedback
---

On STAGE2 the model listbox has real options (`model-selector-option-{id}`, role=option, `aria-selected`) AND sibling `model-selector-option-description-{id}` spans. Filter with `[aria-selected]`.
"Auto" is a router option: its closed-selector label is "Auto" (no description line) and the AI footer shows whichever model it routed to, so pick a concrete model to assert attribution.
Option inner_text is "Name\nDescription" - take the first line. Attachment-bearing prompts may end the agent turn on an ask_user card, so `wait_for_ai_response` can time out as "transient"; assert on the AI message containing the model name instead.
Local venv here lacks pytest-rerunfailures: run with `-o addopts="--tb=short --alluredir=reports/allure-results"`.
