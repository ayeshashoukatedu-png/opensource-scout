---
name: Feature Request
about: Propose a new feature, UI improvement, or workflow enhancement for OpenSource Scout
title: "[Feature]: "
labels: ["enhancement"]
assignees: ""
---

## Problem Statement
What user problem or workflow gap does this feature solve?

## Proposed Solution
Describe how the feature should work across the UI (`ui/`), core services/clients (`scout/`), configuration, or tests (`tests/`).

## Alternatives Considered
Any alternative approaches you thought about and why you prefer this one.

## Impact on Quotas, Performance & Security
- **External API calls (GitHub / Groq / Supabase):** Does this increase request count or token usage?
- **Caching / Session state:** How does this interact with `@st.cache_data`, `st.session_state`, or search cooldowns?
- **Data & safety:** Does it touch user secrets, database tables (`saved_repos`), or untrusted text rendering?

## Additional Context
Add examples, mockups, or references if helpful.