"""OpenSource Scout — Streamlit UI."""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st

from scout.services.issue_service import attach_issues
from scout.services.search_service import find_repositories
from scout.services.summary_service import summarize_repo

st.set_page_config(page_title="OpenSource Scout", page_icon="🔎", layout="wide")
st.title("🔎 OpenSource Scout")

# --- TEST GROQ DIRECTLY AT THE TOP OF THE APP ---
st.markdown("### 🚦 System Status")
try:
    from scout.config import GROQ_API_KEY
    if not GROQ_API_KEY:
        st.error("❌ GROQ_API_KEY is missing from Streamlit Secrets!")
    else:
        from groq import Groq
        client = Groq(api_key=GROQ_API_KEY)
        test_res = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[{"role": "user", "content": "Say 'System OK'"}]
        )
        st.success(f"✅ Groq API is working: {test_res.choices[0].message.content}")
except Exception as e:
    st.error(f"❌ Groq connection failed: {e}")

st.divider()

# --- SEARCH FORM ---
with st.form("search_form"):
    topic = st.text_input("Topic", placeholder="e.g. artificial intelligence, python")
    submitted = st.form_submit_button("Search", type="primary")

if submitted and topic:
    with st.spinner("Searching GitHub…"):
        repos = find_repositories(topic, language=None, limit=5)

    if not repos:
        st.warning("No repositories found.")
    else:
        st.success(f"Found {len(repos)} repositories")
        
        for repo in repos:
            st.subheader(f"⭐ {repo.stars:,} · {repo.full_name}")
            repo = attach_issues(repo)
            
            st.markdown("### 🤖 AI Summary")
            with st.spinner("Generating AI summary…"):
                try:
                    result = summarize_repo(repo)
                    st.write(result.summary)
                except Exception as e:
                    st.error(f"❌ AI Error: {e}")
            
            st.divider()