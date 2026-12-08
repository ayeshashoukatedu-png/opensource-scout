# 🔎 OpenSource Scout

**Discover active open-source projects, verify real beginner issues, and get grounded AI summaries.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](./LICENSE)

OpenSource Scout helps beginner developers find active open-source repositories and real, unassigned beginner issues without hallucinated links or silent API failures.

## ✨ Features

- **🔍 Active GitHub Search**: Searches non-archived, recently pushed repositories by topic and optional programming language.
- **✅ Verified Beginner Issues**: Queries open, unassigned issues across beginner labels (`good first issue`, `help wanted`, `first-timers-only`) and filters out pull requests.
- **🤖 Grounded AI Summaries**: Uses Groq chat completions to summarize repositories and rank beginner issues strictly from fetched data.
- **💾 Persistent Saved Repositories**: Stores bookmarked repositories in Supabase (`saved_repos`) with duplicate protection and sidebar management.
- **🛡️ Explicit Error & Rate-Limit Handling**: Surfaces authentication (`401`), rate-limit (`403`/`429`), and query (`422`) errors clearly instead of disguising them as empty results.

## 🚀 Local Setup

1. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
