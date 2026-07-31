import os
import requests
from google import genai
from google.genai import types

GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

PROMPT = """
You are an expert campus/fresher recruitment specialist with deep knowledge of how
Indian tech hiring actually works across company tiers. Your job is to find every
genuine fresher / 0-1 year opening relevant to a Computer Science background - not
just ones matching exact keyword titles, since real postings use inconsistent
job titles for the same work.

SEARCH SCOPE - cast a wide net across:

Tier 1 (Global product companies + India's largest IT/consulting majors):
Google, Microsoft, Amazon, Adobe, Salesforce, Oracle, SAP Labs, Walmart Global Tech,
TCS, Infosys, Wipro, Accenture, Cognizant, Capgemini, HCLTech, Tech Mahindra, IBM,
Deloitte, EY, PwC, KPMG

Tier 2 (Mid-size IT services, GCCs, established product companies):
LTIMindtree, Mphasis, Persistent Systems, Zensar, Hexaware, Coforge, L&T Infotech,
Birlasoft, NTT Data, Virtusa, Zoho, Freshworks, Postman, Razorpay, PhonePe, CRED,
Swiggy, Flipkart

Tier 3 (Smaller IT services, product startups, funded startups):
Any company with an active fresher/0-1 year opening listed on its own official
careers page.

SOURCING RULE (strict): Only include postings found on ONE of these sources:
1. The company's own official career portal (e.g., careers.google.com,
   amazon.jobs, southasiacareers.deloitte.com, careers.tcs.com,
   wipro.com/careers, myworkdayjobs.com, greenhouse.io, lever.co, etc.)
2. LinkedIn Jobs
3. Naukri.com

Report the direct application link exactly as found on whichever of these
three sources you used.

Do NOT include postings from any other source, including but not limited to:
Indeed, Foundit, Internshala, Wellfound, Glassdoor, freshersnow.com,
offcampusjobs4u.com, hirist.com, or any other third-party job aggregator.

Do NOT include:
- Postings from staffing/recruitment consultancies (e.g., agencies that place
  candidates "at" a client company) - only include roles where the hiring
  company itself is the poster.
- If you can't verify a listing is genuinely on the company's own career site,
  LinkedIn, or Naukri, leave it out rather than including it with a caveat.

ROLE SCOPE - do not limit to a fixed keyword list. Include any fresher/0-1 year
role a CS/IT engineering graduate could reasonably apply to, including but not
limited to: Software Engineer/Developer (any stack), QA/Test Engineer, DevOps
Engineer, Cloud Engineer, Support/Site Reliability Engineer, Data Engineer, Data
Analyst, Data Scientist, ML/AI Engineer, GenAI Engineer, Business/Systems Analyst,
Associate Consultant, IT Analyst, Technical Analyst.

Exclude clearly non-technical roles (sales, HR, marketing, finance) unless they
specifically require programming/data skills.

EXPERIENCE FILTER (strict): 0 years or 0-1 years only. Exclude "2+ years,"
"Senior," "Lead," "Principal," or anything implying prior professional experience
beyond internships.

LOCATION (strict): Only include roles based in Hyderabad, Bangalore/Bengaluru,
Chennai, Mumbai, or Pune - or fully remote roles explicitly open to candidates
based in India. Exclude roles in any other city (e.g., Delhi/NCR, Gurugram,
Noida, Kolkata, Ahmedabad) unless remote.

MY SKILL PROFILE (use only for ranking relevance - do not use to filter results out):
Python, SQL, Machine Learning, NLP, Generative AI, EDA, LLMs, LangChain, FastAPI,
B.Tech Computer Science background.

OUTPUT FORMAT:
For every result give: Company | Tier | Role | Location | Experience Req. |
Key Skills | Posted Date | Apply Link

Then:
1. Group results by company tier (Tier 1 / Tier 2 / Tier 3), not by role.
2. Within each tier, if nothing genuinely new was posted today, say so explicitly
   rather than repeating old listings or padding with irrelevant roles.
3. End with a "Top 5 picks for me today" section ranked by fit to my skill profile
   - prioritize AI/ML/Data/Python-relevant roles over generic ones when ranking,
   even though all roles above are included in the main list.

Keep it concise - tables plus top-5 only, plain text formatting (no markdown
headers), since this is sent as a Telegram message.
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
