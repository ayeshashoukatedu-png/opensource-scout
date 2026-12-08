"""Central configuration: reads .env locally and Streamlit secrets in the cloud."""
import os

from dotenv import load_dotenv

load_dotenv()


def _get(key: str):
    """Streamlit secrets first (cloud), then environment (local)."""
    try:
        import streamlit as st

        if key in st.secrets:
            return st.secrets[key]
    except Exception:  # noqa: BLE001, S110
        pass
    return os.getenv(key)


GITHUB_TOKEN = _get("GITHUB_TOKEN")
GROQ_API_KEY = _get("GROQ_API_KEY")

GITHUB_API = "https://api.github.com"
REQUEST_TIMEOUT = 10