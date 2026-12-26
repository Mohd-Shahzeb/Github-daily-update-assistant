import streamlit as st
from datetime import datetime
from git_helper import get_repo_changes, commit_and_push
from safety_checker import run_safety_checks
from ai_summarizer import generate_commit_summary

st.set_page_config(
    page_title="GitHub Daily Update Assistant",
    page_icon="🚀",
    layout="centered"
)

st.title("🚀 GitHub Daily Update Assistant")
st.caption("Detect changes • Local safety checks • AI commit summary • Human-approved push")

# Repo path input (default: your safe demo repo)
repo_path = st.text_input(
    "Local Git Repository Path:",
    value=r"C:\Users\LENOVO\OneDrive\Desktop\Agentathon26_Dec\agentathon-demo-repo"
)

if st.button("🔍 Scan Repository", type="primary"):
    changes = get_repo_changes(repo_path)
    st.session_state["changes"] = changes

    if changes["has_changes"]:
        safety = run_safety_checks(repo_path, changes["files"], changes["diff"])
        st.session_state["safety"] = safety

        # Design Decision: Run local safety gate BEFORE calling the cloud AI API
        if safety["passed"]:
            with st.spinner("Generating AI commit summary..."):
                ai_result = generate_commit_summary(changes["diff"], changes["files"])
                st.session_state["ai_result"] = ai_result
        else:
            st.session_state["ai_result"] = None
    else:
        st.session_state["safety"] = None
        st.session_state["ai_result"] = None

# Display scan results
if "changes" in st.session_state:
    changes = st.session_state["changes"]

    if not changes["has_changes"]:
        st.info("✅ Working tree is clean. No local changes detected.")
    else:
        st.subheader("1. Detected Changes")
        for f in changes["files"]:
            st.write(f"- `{f['status']}` **{f['name']}**")

        with st.expander("View Raw Git Diff"):
            st.code(changes["diff"], language="diff")

        st.subheader("2. Automated Safety Checks")
        safety = st.session_state.get("safety")

        if safety and safety["passed"]:
            st.success("✅ All safety checks passed! (No secrets or Python syntax errors found)")

            st.subheader("3. AI Drafted Commit Message & Human Approval")
            ai_result = st.session_state.get("ai_result") or {}
            commit_title = st.text_input("Commit Title (editable):", value=ai_result.get("title", ""))

            st.markdown("**Change Summary:**")
            st.write(ai_result.get("summary", ""))

            col1, col2 = st.columns(2)
            with col1:
                if st.button("✅ Approve & Push to GitHub", type="primary"):
                    if not commit_title.strip():
                        st.warning("Please enter a commit message.")
                    else:
                        with st.spinner("Committing and pushing to GitHub..."):
                            ok, msg = commit_and_push(repo_path, commit_title.strip())
                        if ok:
                            st.success("🎉 Successfully committed and pushed to GitHub!")
                            st.code(msg)

                            # Save to Daily Update Log
                            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
                            log_entry = f"\n### {timestamp} — `{commit_title.strip()}`\n{ai_result.get('summary', '')}\n"
                            with open("daily_log.md", "a", encoding="utf-8") as log_file:
                                log_file.write(log_entry)
                        else:
                            st.error(f"Push failed: {msg}")
            with col2:
                if st.button("❌ Cancel / Reject Draft"):
                    for key in ["changes", "safety", "ai_result"]:
                        st.session_state.pop(key, None)
                    st.rerun()
        else:
            st.error("🛑 Safety Checks Failed — Push & AI Call Blocked!")
            for issue in safety["issues"]:
                st.write(issue)
            st.warning("Fix the issues above and click 'Scan Repository' again.")

# Daily Update History Viewer
st.divider()
with st.expander("📅 View Daily Update Log"):
    try:
        with open("daily_log.md", "r", encoding="utf-8") as log_file:
            content = log_file.read().strip()
            if content:
                st.markdown(content)
            else:
                st.caption("No commits logged yet.")
    except FileNotFoundError:
        st.caption("No commits logged yet.")