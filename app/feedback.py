import os
import requests
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

TONE_PROMPTS = {
    "confident": "Be blunt and direct. Skip pleasantries. Point out every flaw with no softening.",
    "neutral":   "Be professional and constructive. Highlight both strengths and weaknesses.",
    "frustrated": "Be extra encouraging. Start with genuine positives. Be gentle about issues.",
    "stressed":   "Be very supportive and kind. Focus on one small win first, then ONE issue max.",
}

def generate_feedback(mood: str, code: str, issues: list, score: float) -> str:
    tone = TONE_PROMPTS.get(mood, TONE_PROMPTS["neutral"])
    issues_text = "\n".join(f"- {i}" for i in issues) or "No major issues found."

    prompt = f"""You are EmotiCode, an emotion-aware code reviewer.
Tone instruction: {tone}

Code quality score: {score}/10
Issues found:
{issues_text}

Code snippet:
{code[:800]}

Write a short code review (4-6 sentences). Follow the tone instruction strictly."""

    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "llama3-8b-8192",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 300,
            },
        )
        data = response.json()
        if "choices" in data:
            return data["choices"][0]["message"]["content"]
        else:
            print("Groq error:", data)
            return f"Code score: {score}/10. Issues found: {issues_text}"
    except Exception as e:
        print("Feedback error:", e)
        return f"Code score: {score}/10. Issues found: {issues_text}"