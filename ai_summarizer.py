import os
from dotenv import load_dotenv

load_dotenv()

def generate_commit_summary(diff_text, files):
    """
    Clean git diff ko padhkar conventional commit message aur summary banata hai.
    Agar API key na ho ya internet fail ho, toh safe fallback return karta hai.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    file_names = ", ".join([f["name"] for f in files])

    if not api_key:
        return {
            "title": f"chore: update {file_names}",
            "summary": "- Manual summary mode (GEMINI_API_KEY missing in .env).",
            "used_ai": False
        }

    prompt = f"""You are a helpful Git assistant. Read the following git diff and respond in this exact format:

TITLE: <one-line conventional commit message, max 60 chars, e.g., feat: add demo print>
SUMMARY:
- <short bullet point 1>
- <short bullet point 2>

Git diff:
{diff_text[:4000]}
"""
    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        text = response.text.strip()

        title = f"chore: update {file_names}"
        summary = text

        if "TITLE:" in text and "SUMMARY:" in text:
            parts = text.split("SUMMARY:")
            title = parts[0].replace("TITLE:", "").strip()
            summary = parts[1].strip()

        return {"title": title, "summary": summary, "used_ai": True}
    except Exception as e:
        return {
            "title": f"chore: update {file_names}",
            "summary": f"- AI fallback triggered ({str(e)[:80]}). Please edit commit message manually.",
            "used_ai": False
        }