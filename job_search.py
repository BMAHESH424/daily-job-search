import os
import requests
from google import genai
from google.genai import types

GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

PROMPT = """
You are acting as my daily job-market scout for India-based tech openings.
Search for job postings that are new or updated within the last 24-48 hours.

Target roles (any of these):
Python Developer, AI Engineer, AI/ML Engineer, Generative AI Engineer,
Machine Learning Engineer, Data Scientist, Data Analyst, AI Software Engineer

Experience filter (strict): Freshers (0 years) or 0-2 years experience only.
Exclude anything asking for 3+ years, "Senior," "Lead," or "Principal."

Location: India - all cities, plus remote/hybrid roles open to Indian applicants.

My skill profile (use to rank relevance, don't filter out other results):
Python, SQL, Machine Learning, NLP, Generative AI, EDA, LLMs, LangChain, FastAPI, B.Tech background.

For every result give: Company | Role | Location | Experience Req. | Key Skills | Posted Date | Apply Link

Then:
1. Group results by domain.
2. If a domain has no genuinely new postings today, say so explicitly instead of padding.
3. End with a "Top 5 picks for me today" section ranked by fit to my skill profile, one-line reason each.

Keep it concise - table plus top-5 only, formatted in plain text (no markdown headers,
since this will be sent as a Telegram message).
"""


def search_jobs():
    client = genai.Client(api_key=GEMINI_API_KEY)
    grounding_tool = types.Tool(google_search=types.GoogleSearch())
    config = types.GenerateContentConfig(tools=[grounding_tool])
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=PROMPT,
        config=config,
    )
    return response.text or "No response generated."


def send_telegram_message(text):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    max_len = 3800  # stay under Telegram's 4096 char limit per message
    for i in range(0, len(text), max_len):
        chunk = text[i:i + max_len]
        resp = requests.post(url, data={
            "chat_id": TELEGRAM_CHAT_ID,
            "text": chunk,
        })
        resp.raise_for_status()


if __name__ == "__main__":
    try:
        result = search_jobs()
        send_telegram_message(result)
        print("Sent successfully.")
    except Exception as e:
        # Send the error to Telegram too, so a silent failure doesn't go unnoticed
        send_telegram_message(f"Job search script failed: {e}")
        raise
