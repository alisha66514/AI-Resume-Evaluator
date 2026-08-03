"""
ai_analyzer.py
Runs the resume text through an LLM (via LangChain) and returns
structured feedback: overall score, strengths, weaknesses,
missing sections, and rewrite suggestions.
"""

import os
import json
import re
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate

# --- Provider config -------------------------------------------------
API_PROVIDER = os.getenv("API_PROVIDER", "openai").lower()

BASE_URL = None
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")

if API_PROVIDER == "openrouter":
    API_KEY = os.getenv("OPENROUTER_API_KEY")
    BASE_URL = "https://openrouter.ai/api/v1"
    if MODEL_NAME == "gpt-4o-mini":
        MODEL_NAME = "openai/gpt-4o-mini"
elif API_PROVIDER == "groq":
    API_KEY = os.getenv("GROQ_API_KEY")
    BASE_URL = "https://api.groq.com/openai/v1"
    if MODEL_NAME == "gpt-4o-mini":
        MODEL_NAME = "llama-3.3-70b-versatile"
else:
    API_KEY = os.getenv("OPENAI_API_KEY")


PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You are a strict but constructive senior technical recruiter. "
     "You review resumes and give specific, actionable feedback. "
     "Always respond with ONLY valid JSON, no markdown fences, no preamble, no extra text before or after the JSON."),
    ("human", """Analyze this resume text and return a JSON object with exactly these keys:

- "overall_score": integer 0-100
- "summary": one short paragraph (2-3 sentences) overall impression
- "strengths": array of 3-5 short strings
- "weaknesses": array of 3-5 short strings
- "missing_sections": array of strings naming any standard resume sections that seem missing or thin (e.g. "Quantified achievements", "Contact info", "Skills section")
- "improvement_suggestions": array of 4-6 short, specific, actionable strings
- "ats_keywords_to_add": array of 5-8 relevant keywords/skills this resume's field likely needs but doesn't clearly show

Return ONLY the JSON object, nothing else.

Resume text:
---
{resume_text}
---
""")
])


def _get_llm():
    if not API_KEY:
        raise RuntimeError(
            "No API key found. Set OPENAI_API_KEY, OPENROUTER_API_KEY, or GROQ_API_KEY in your .env.local file."
        )
    kwargs = {
        "model": MODEL_NAME,
        "api_key": API_KEY,
        "temperature": 0.3,
        "max_tokens": 2000,
    }
    if BASE_URL:
        kwargs["base_url"] = BASE_URL
    return ChatOpenAI(**kwargs)


def _strip_code_fences(text: str) -> str:
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


def analyze_resume(resume_text: str) -> dict:
    """
    Sends resume_text to the LLM and returns a parsed feedback dict.
    Truncates very long resumes to keep token usage sane.
    """
    if not resume_text or len(resume_text.strip()) < 30:
        raise ValueError("Couldn't find enough readable text in this file. Try a different export of the resume.")

    max_chars = 12000
    if len(resume_text) > max_chars:
        resume_text = resume_text[:max_chars]

    llm = _get_llm()
    chain = PROMPT | llm

    response = chain.invoke({"resume_text": resume_text})
    raw = _strip_code_fences(response.content)

    print("---- RAW LLM OUTPUT ----")
    print(raw)
    print("-------------------------")

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if not match:
            raise ValueError("The AI didn't return valid JSON. Try again.")
        data = json.loads(match.group(0))

    return data