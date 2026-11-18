import json

from agents.llm import call_llm_json

PLAN_PROMPT = """You are a placement coach creating a 4-week improvement plan for an engineering student.

GAP REPORT (JSON):
<<GAPS>>

The student can study about <<HOURS>> hours per week.

MENTOR FEEDBACK TO ADDRESS (may be empty):
<<FEEDBACK>>

Return ONLY JSON in exactly this shape:
{
  "summary": "2-3 sentence overview of the plan strategy",
  "weeks": [
    {
      "week": 1,
      "theme": "short theme",
      "goals": [
        {"goal": "specific, measurable goal", "why": "which gap it closes", "resource": "free resource or practice platform"}
      ],
      "deliverable": "something concrete the student produces this week"
    }
  ]
}

Rules:
- Exactly 4 weeks, numbered 1 to 4, each with 3 or 4 goals.
- Goals must be specific and measurable. Good: "Solve 15 array and string problems on LeetCode and note the patterns used".
  Bad: "Learn DSA".
- Prioritise the top_priorities and the most common missing skills across roles.
- Stay realistic for the available hours.
- Include resume fixes in week 1 or 2.
"""

CHECKIN_PROMPT = """You are a supportive placement coach doing a weekly check-in.

THE APPROVED PLAN (JSON):
<<PLAN>>

PROGRESS (list of goals with done true/false):
<<PROGRESS>>

Return ONLY JSON in exactly this shape:
{
  "message": "encouraging 2-3 sentence message that reflects the actual progress",
  "completed_summary": "one sentence on what has been achieved",
  "adjustments": ["specific change to the remaining plan, e.g. move an unfinished goal, reduce load, add practice"],
  "next_week_focus": "the single most important focus now"
}

Be honest. If little is done, be kind but direct about what to prioritise.
"""


def build_plan(gap_report: dict, hours_per_week: int = 10, mentor_feedback: str = "") -> dict:
    prompt = (
        PLAN_PROMPT.replace("<<GAPS>>", json.dumps(gap_report, indent=1))
        .replace("<<HOURS>>", str(hours_per_week))
        .replace("<<FEEDBACK>>", mentor_feedback or "None")
    )
    return call_llm_json(prompt)


def check_in(plan: dict, goals: list) -> dict:
    progress = [
        {"week": g["week"], "goal": g["goal"], "done": bool(g["done"])} for g in goals
    ]
    prompt = (
        CHECKIN_PROMPT.replace("<<PLAN>>", json.dumps(plan, indent=1))
        .replace("<<PROGRESS>>", json.dumps(progress, indent=1))
    )
    return call_llm_json(prompt)