# 🔎 OpenSource Scout

**Discover open-source projects. Understand them. Make your first contribution.**

[![CI](https://github.com/ayeshashoukatedu-png/opensource-scout/actions/workflows/ci.yml/badge.svg)](https://github.com/ayeshashoukatedu-png/opensource-scout/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/streamlit-1.42%2B-red)](https://streamlit.io/)
[![Tests](https://img.shields.io/badge/tests-21%20passed-brightgreen)](#testing)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

OpenSource Scout is an AI-powered tool that helps beginner developers find open-source projects and make their first contribution. It searches GitHub for **active, non-archived** repositories, fetches **real, verified** issues labeled `good first issue`, and uses AI to explain each project and rank the issues — **without inventing anything**.

---

## ✨ Features

| | Feature |
|---|---|
| 🔍 | **Smart GitHub search** — Finds active, non-archived repos by topic and language |
| ✅ | **Verified beginner issues** — Fetches real, open `good first issue` tickets (no AI guessing) |
| 🤖 | **AI-powered summaries** — Groq `openai/gpt-oss-120b` explains each repo, grounded in real metadata |
| 🛡️ | **AI grounding** — AI says "no description provided" instead of hallucinating |
| 🔐 | **Google login** — Users sign in with Google OAuth |
| 💾 | **Private saved repos** — Each user's saved repos are isolated in Supabase (RLS-verified) |
| ⚡ | **Caching** — 10-min search cache, 1-hour summary cache (avoids ~10 API calls per click) |
| 🛡️ | **Graceful errors** — Rate limits, expired tokens, and network failures show friendly messages |
| ✅ | **Tested** — 21 tests passing, CI on every push |

---

## 🚀 Live Demo

**[opensource-scout-ghp2evgbxkpbdzbmy7mnxq.streamlit.app](https://opensource-scout-ghp2evgbxkpbdzbmy7mnxq.streamlit.app/)**

---

## 🏗️ Architecture

```
opensource-scout/
│
├── ui/
│   └── app.py                    ← Streamlit UI (login, search, save, display)
│
├── scout/                        ← Core logic (importable, testable)
│   ├── auth.py                   ← Google OAuth wrapper
│   ├── config.py                 ← .env + Streamlit secrets loader
│   ├── db.py                     ← Supabase CRUD (user-scoped)
│   │
│   ├── clients/
│   │   ├── base.py               ← HttpClient + ApiError
│   │   └── github.py             ← search_repositories, get_good_first_issues
│   │
│   ├── services/
│   │   ├── search_service.py     ← find_repositories
│   │   ├── issue_service.py      ← attach_issues
│   │   └── summary_service.py    ← summarize_repo (Groq + grounding)
│   │
│   └── models/
│       └── repository.py         ← Repository, Issue, ScoutResult
│
├── tests/                        ← 21 passing tests
├── docs/                         ← Architecture, roadmap
├── .github/workflows/ci.yml      ← GitHub Actions
└── requirements.txt
```

**Data flow:**

```
User search
  → ui/app.py
    → scout/services/search_service.find_repositories
      → scout/clients/github.search_repositories
        → GitHub API
  → for each repo: attach_issues → GitHub API
  → summarize_repo → Groq API
  → render + save (Supabase)
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | Streamlit 1.42+ |
| **AI** | Groq (`openai/gpt-oss-120b`) |
| **Auth** | Google OAuth via Streamlit `st.login` + `authlib` |
| **Database** | Supabase (PostgreSQL) with Row-Level Security |
| **External APIs** | GitHub REST API v3 |
| **Testing** | pytest + responses + Streamlit AppTest |
| **Linting** | ruff |
| **CI/CD** | GitHub Actions |
| **Deployment** | Streamlit Community Cloud |

---

## 🚀 Local Development

### 1. Clone the repo

```bash
git clone https://github.com/ayeshashoukatedu-png/opensource-scout.git
cd opensource-scout
```

### 2. Create a virtual environment

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux
```

### 3. Install dependencies

```bash
pip install -e ".[dev]"
```

### 4. Configure secrets

Create `.env` in the project root:

```env
GITHUB_TOKEN=github_pat_your_token_here
GROQ_API_KEY=gsk_your_groq_key_here
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_service_role_key_here
```

**Get the keys:**

- **GitHub Token**: [github.com/settings/tokens](https://github.com/settings/tokens) — Fine-grained, Public repos read-only
- **Groq API Key**: [console.groq.com/keys](https://console.groq.com/keys) — free tier
- **Supabase**: [supabase.com/dashboard](https://supabase.com/dashboard) — create a project, then Settings → API

### 5. Set up the database

In Supabase → SQL Editor:

```sql
create table saved_repos (
  user_id text not null,
  full_name text not null,
  url text not null,
  description text,
  language text,
  stars integer,
  primary key (user_id, full_name)
);

alter table saved_repos enable row level security;
```

### 6. Run the app

```bash
streamlit run ui/app.py
```

Open http://localhost:8501.

---

## 🧪 Testing

```bash
ruff check .
pytest -v
```

**Expected:** `All checks passed!` and `21 passed`.

---

## 🔐 Security

- **Row-Level Security (RLS)** — Supabase table is locked down; the public `anon` key cannot read, insert, or delete.
- **Server-side key** — Streamlit uses the `service_role` key (never exposed to the browser).
- **User isolation** — Every query filters by `user_id`, verified by `tests/unit/test_db_scoping.py`.
- **Untrusted text** — Markdown is escaped with `_escape_md()` and URLs validated with `_safe_http_url()`.
- **No raw errors** — Users see friendly messages; real errors go to server logs via `log.exception()`.

---

## 📋 Roadmap

See [docs/ROADMAP.md](docs/ROADMAP.md).

**Planned for v2.1:**

- Contributor friendliness score
- Language filter in the search UI
- Full README display in the summary
- Multi-source support (GitLab, Codeberg)

---

## 🤝 Contributing

See [.github/pull_request_template.md](.github/pull_request_template.md) for PR guidelines.

1. Fork the repo
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Run `ruff check .` and `pytest -v`
4. Open a pull request

---

## 📄 License

MIT — see [LICENSE](LICENSE).
