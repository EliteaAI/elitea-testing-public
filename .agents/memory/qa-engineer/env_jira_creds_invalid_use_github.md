---
name: env_jira_creds_invalid_use_github
description: DEV .env.test Jira key returns 401 at Jira (2026-12-28); credential-indicator tests must use GitHub credential instead
type: project
---

JIRA_USERNAME/JIRA_API_KEY in `.env.test` get 401 directly from Atlassian, so a "valid" Jira credential is never valid in Elitea (`status_ok:false`, banner persists). GIT_HUB_TOKEN works (200) — use `create_github_credential` / `create_github_toolkit` for valid/invalid credential-indicator flows. Fixing a GitHub credential: PUT with `data.access_token`. Also: pipeline LLM-node `pipeline-llm-node-toolkits-select` is hidden until the panel's ADVANCED accordion is expanded.
