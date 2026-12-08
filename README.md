# OpenSource Scout

**Discover open-source projects. Understand them. Make your first contribution.**

## What it does

1. Search a topic.
2. Find active, non-archived GitHub repositories.
3. Fetch real open issues labeled `good first issue`.
4. Use Groq AI to explain each repo and rank the real issues for a beginner.

## Local development

1. Clone the repo:
   `git clone https://github.com/ayeshashoukatedu-png/opensource-scout.git`
2. Create a virtual environment:
   `python -m venv .venv`
   `.venv\Scripts\activate` (Windows)
3. Install dependencies:
   `pip install -e ".[dev]"`
4. Copy `.env.example` to `.env` and add your `GITHUB_TOKEN` and `GROQ_API_KEY`.
5. Run the app:
   `streamlit run ui/app.py`

## License

MIT