import pdfplumber

from agents.llm import call_llm_json

MAX_CHARS = 12000

PROMPT = """You are an experienced technical recruiter reviewing an engineering student's resume.

Extract the following and return ONLY JSON in exactly this shape:
{
  "name": "candidate name or empty string",
  "skills": [
    {"skill": "Python", "level": "beginner|intermediate|advanced", "evidence": "the project or line in the resume that proves this skill"}
  ],
  "coursework": ["subjects or topics the resume lists, e.g. Probability and Statistics, Linear Algebra, DBMS, Operating Systems"],
  "projects": [
    {"name": "project name", "tech": ["tech1", "tech2"], "impact": "what it achieved, include numbers if present"}
  ],
  "education": "one line",
  "weak_points": ["things a recruiter would criticise: vague bullets, missing metrics, no links, etc."]
}

Rules:
- Only list a skill in "skills" if the resume contains evidence for it. Never invent skills.
- Put academic subjects that the resume lists (for example under core subjects or coursework) in "coursework", even if no project proves them.
- If level is unclear, use "beginner".
- Be concise: keep each evidence field under 25 words.

RESUME TEXT:
<<RESUME>>
"""


def extract_text(pdf_file) -> str:
    text = ""
    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages:
            text += (page.extract_text() or "") + "\n"
    return text.strip()


def read_resume(pdf_file) -> str:
    text = extract_text(pdf_file)
    if len(text) < 50:
        raise ValueError(
            "Could not read text from this PDF. It may be a scanned image. "
            "Please upload a text-based PDF."
        )
    return text


def analyze_resume_text(text: str) -> dict:
    prompt = PROMPT.replace("<<RESUME>>", text[:MAX_CHARS])
    return call_llm_json(prompt)


def analyze_resume(pdf_file) -> dict:
    return analyze_resume_text(read_resume(pdf_file))