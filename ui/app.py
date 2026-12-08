"""OpenSource Scout — Simple Direct UI."""
import sys
import requests
import streamlit as st
from pathlib import Path

# Add project root to sys.path
sys.path.append(str(Path(__file__).resolve().parent.parent))

# Import only the config for keys
from scout.config import GITHUB_TOKEN, GROQ_API_KEY, GITHUB_API

# Initialize session state for saved repos
if "saved" not in st.session_state:
    st.session_state.saved = []

st.set_page_config(page_title="OpenSource Scout", page_icon="🔎", layout="wide")
st.title("🔎 OpenSource Scout")
st.caption("Find open-source projects and verified beginner issues.")

# --- SEARCH FORM ---
with st.form("search_form"):
    topic = st.text_input("Topic", placeholder="e.g. python, machine learning")
    submitted = st.form_submit_button("Search", type="primary")

if submitted and topic:
    with st.spinner("Searching GitHub..."):
        headers = {"Accept": "application/vnd.github+json"}
        if GITHUB_TOKEN:
            headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"
        
        # 1. Search Repos
        search_url = f"{GITHUB_API}/search/repositories"
        params = {"q": f"{topic} archived:false pushed:>2025-01-01", "sort": "stars", "per_page": 5}
        
        try:
            res = requests.get(search_url, headers=headers, params=params)
            if res.status_code != 200:
                st.error(f"GitHub API Error: {res.status_code} - {res.text[:100]}")
                st.stop()
            items = res.json().get("items", [])
        except Exception as e:
            st.error(f"Request failed: {e}")
            st.stop()

    if not items:
        st.warning("No repositories found. Try another topic.")
    else:
        st.success(f"Found {len(items)} repositories")
        
        for item in items:
            repo_name = item["full_name"]
            repo_url = item["html_url"]
            repo_desc = item.get("description") or "_No description._"
            repo_lang = item.get("language") or "Unknown"
            repo_stars = item["stargazers_count"]

            st.subheader(f"⭐ {repo_stars:,} · {repo_name} · {repo_lang}")
            st.write(repo_desc)
            st.markdown(f"[Open on GitHub]({repo_url})")

            # --- SAVE BUTTON ---
            if st.button("💾 Save", key=f"save_{repo_name}"):
                if any(r["name"] == repo_name for r in st.session_state.saved):
                    st.info("Already saved!")
                else:
                    st.session_state.saved.append({
                        "name": repo_name,
                        "url": repo_url,
                        "desc": repo_desc,
                        "lang": repo_lang,
                        "stars": repo_stars
                    })
                    st.success("Saved!")

            # --- ISSUES ---
            issues_url = f"{GITHUB_API}/repos/{repo_name}/issues"
            issues_params = {"state": "open", "labels": "good first issue", "per_page": 5}
            try:
                iss_res = requests.get(issues_url, headers=headers, params=issues_params)
                issues = iss_res.json() if iss_res.status_code == 200 else []
            except:
                issues = []

            issues = [i for i in issues if "pull_request" not in i]

            if issues:
                st.markdown(f"**Verified beginner issues ({len(issues)})**")
                for issue in issues:
                    st.markdown(f"- [{issue['title']}]({issue['html_url']})")
            else:
                st.info("No open beginner issues found.")

            # --- AI SUMMARY ---
            st.markdown("### 🤖 AI Summary")
            if not GROQ_API_KEY:
                st.error("Missing GROQ_API_KEY in Streamlit Secrets.")
            else:
                with st.spinner("Generating AI summary..."):
                    try:
                        from groq import Groq
                        client = Groq(api_key=GROQ_API_KEY)
                        
                        issue_titles = "\n".join([f"- {i['title']}" for i in issues]) if issues else "None found."
                        
                        prompt = f"""Explain in 2 sentences what {repo_name} does.
                        Here are the open beginner issues:
                        {issue_titles}
                        Pick the best one for a beginner and explain why.
                        """
                        
                        chat = client.chat.completions.create(
                            model="openai/gpt-oss-120b",
                            messages=[{"role": "user", "content": prompt}]
                        )
                        st.write(chat.choices[0].message.content)
                    except Exception as e:
                        st.error(f"AI Error: {e}")

            st.divider()

# --- SAVED SECTION ---
st.markdown("---")
st.header("💾 Saved Repositories")
if not st.session_state.saved:
    st.info("No saved repositories yet. Click 'Save' above.")
else:
    for r in st.session_state.saved:
        st.write(f"**{r['name']}** ({r['stars']:,} stars)")
        st.write(r['desc'])
        st.markdown(f"[Open on GitHub]({r['url']})")
        if st.button("❌ Remove", key=f"del_{r['name']}"):
            st.session_state.saved = [x for x in st.session_state.saved if x["name"] != r["name"]]
            st.rerun()