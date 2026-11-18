import time
from concurrent.futures import ThreadPoolExecutor

from agents.llm import get_client
from agents.resume_agent import read_resume, analyze_resume_text
from agents.jd_agent import analyze_jd
from agents.gap_agent import analyze_gaps
from agents.plan_agent import build_plan

MAX_JDS = 3  # keeps us inside the free-tier rate limits


def run_pipeline(pdf_file, jd_chunks, hours, on_step=None):
    """Runs the whole agent. Resume + JD analysis happen in parallel to save time."""

    def say(msg):
        if on_step:
            on_step(msg)

    started = time.time()
    get_client()  # fail fast if the API key is missing
    jd_chunks = jd_chunks[:MAX_JDS]
    resume_text = read_resume(pdf_file)

    say("Step 1/3: Analysing your resume and the job descriptions (in parallel)...")
    with ThreadPoolExecutor(max_workers=1 + len(jd_chunks)) as pool:
        resume_future = pool.submit(analyze_resume_text, resume_text)
        jd_futures = [pool.submit(analyze_jd, j) for j in jd_chunks]
        profile = resume_future.result()
        jds = [f.result() for f in jd_futures]

    say("Step 2/3: Finding skill gaps...")
    gaps = analyze_gaps(profile, jds)

    say("Step 3/3: Building your 4-week plan...")
    plan = build_plan(gaps, hours)

    return {
        "profile": profile,
        "jds": jds,
        "gaps": gaps,
        "plan": plan,
        "seconds": round(time.time() - started, 1),
    }