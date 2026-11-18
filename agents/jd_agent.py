from agents.llm import call_llm_json

MAX_CHARS = 6000

PROMPT = """You are a hiring manager. Analyse this job description and return ONLY JSON in exactly this shape:
{
  "role": "job title (add company if mentioned)",
  "must_have_skills": ["skill1", "skill2"],
  "good_to_have_skills": ["skill1"],
  "responsibilities": ["short responsibility"],
  "experience_expected": "one line, e.g. 0-1 years / freshers"
}

Keep skill names short and specific (e.g. "SQL", "Data Structures", "REST APIs").

JOB DESCRIPTION:
<<JD>>
"""


def analyze_jd(jd_text: str) -> dict:
    prompt = PROMPT.replace("<<JD>>", jd_text[:MAX_CHARS])
    return call_llm_json(prompt)