# OpenSource Scout

**Discover open-source projects. Understand them. Make your first contribution.**

> This is v2 (in development). v1 prototype: [tag v1.0-prototype](https://github.com/ayeshashoukatedu-png/opensource-scout/releases/tag/v1.0-prototype).

## What it does

1. Search a topic.
2. Find active, non-archived GitHub repositories.
3. Fetch real open issues labeled `good first issue`.
4. Use Gemini to explain each repo and rank the real issues for a beginner.

## Local development

Install dependencies, copy `.env.example` to `.env` and fill in your keys, then run:

    pip install -e ".[dev]"
    streamlit run ui/app.py

## License

MIT