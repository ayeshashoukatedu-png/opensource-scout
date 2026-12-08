"""Central configuration: reads .env locally and Streamlit secrets in the cloud."""
import os

from dotenv import load_dotenv

load_dotenv()


def get_secret(key: str, default: str | None = None) -> str | None:
    """Resolve configuration dynamically: Streamlit secrets first, then env vars."""
    try:
        import streamlit as st
        if key in st.secrets:
            return st.secrets[key]
    except Exception:  # noqa: BLE001, S110
        pass
    return os.getenv(key, default)


GITHUB_TOKEN = get_secret("GITHUB_TOKEN")
GROQ_API_KEY = get_secret("GROQ_API_KEY")
DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"

GITHUB_API = "https://api.github.com"
REQUEST_TIMEOUT = 10
