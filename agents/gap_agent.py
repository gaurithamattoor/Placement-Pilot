import json

from agents.llm import call_llm_json

PROMPT = """You are a placement coach. Compare the candidate's resume profile against EACH job role.

CANDIDATE PROFILE (JSON):
<<PROFILE>>

TARGET ROLES (JSON list):
<<JDS>>

Return ONLY JSON in exactly this shape:
{
  "overall_readiness": 0-100 integer (average across roles),
  "roles": [
    {
      "role": "role title",
      "readiness_score": 0-100 integer,
      "matched_skills": [{"skill": "name", "evidence": "where the resume shows it"}],
      "weak_skills": [{"skill": "name", "issue": "why the evidence is thin"}],
      "missing_skills": ["skill the role needs but the resume does not show"],
      "resume_improvements": ["specific fix to the resume for this role"],
      "reasoning": "2-3 sentences explaining the score"
    }
  ],
  "top_priorities": ["the 3-5 most important things to fix across all roles"]
}

Rules:
- Base every judgement on the profile data above. Do not invent evidence.
- Be honest: a low score with useful explanation is better than a flattering one.
- Each skill must appear in exactly ONE of matched_skills, weak_skills or missing_skills for a role. Never list the same skill in two groups.
- A skill with clear evidence in the profile skills or projects goes in matched_skills.
- A subject that appears only in the profile "coursework" (listed, but no project proves it) goes in weak_skills with the issue "listed in coursework but no project shows it". It is NOT missing.
- Only skills that appear nowhere in the profile go in missing_skills.
- Treat similar names as the same skill (for example Pandas and NumPy count as Python data libraries, Scikit-learn counts as machine learning).
- Keep missing_skills names short and specific.
"""


def analyze_gaps(profile: dict, jds: list) -> dict:
    prompt = (
        PROMPT.replace("<<PROFILE>>", json.dumps(profile, indent=1))
        .replace("<<JDS>>", json.dumps(jds, indent=1))
    )
    return call_llm_json(prompt)