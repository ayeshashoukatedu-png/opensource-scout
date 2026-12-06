.PHONY: install run test lint format clean

install:
	pip install -e ".[dev]"

run:
	streamlit run ui/app.py

test:
	pytest -q

lint:
	ruff check .

format:
	ruff check --fix .
	black .

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
