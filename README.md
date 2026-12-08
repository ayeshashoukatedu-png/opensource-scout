# 🔎 OpenSource Scout

**Discover open-source projects. Understand them. Make your first contribution.**

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://opensource-scout-ai.streamlit.app/)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Tests](https://img.shields.io/badge/tests-8%20passed-brightgreen)
![License](https://img.shields.io/badge/license-MIT-green)

OpenSource Scout is an AI-powered tool that helps beginner developers find open-source projects and make their first contribution. It searches GitHub for active repositories, verifies real `good first issue` tickets, and uses AI to explain what each project does and which issues are best for beginners.

## ✨ Live Demo

Try it now: **[opensource-scout-ai.streamlit.app](https://opensource-scout-ai.streamlit.app/)**

## 🚀 Features

- **🔍 Smart GitHub Search**: Finds active, non-archived repositories by topic and language.
- **✅ Verified Beginner Issues**: Fetches real, open `good first issue` tickets — no AI hallucination.
- **🤖 AI-Powered Summaries**: Uses Groq's `openai/gpt-oss-120b` to explain each repo and rank issues by difficulty.
- **💾 Saved Repositories**: Bookmark interesting projects with persistent SQLite storage.
- **🛡️ Error Handling**: Gracefully handles rate limits, expired tokens, and API failures.
- **🧪 Tested**: 8 automated tests with CI on every push.

## 🏗️ Architecture
