import re

import streamlit as st

import memory
import styles
from pipeline import run_pipeline, MAX_JDS
from agents.plan_agent import build_plan, check_in
from sample_jds import SAMPLE_JDS

# No layout="wide" here, so Streamlit's own "Wide mode" option stays available in Settings.
st.set_page_config(page_title="PlacementPilot", page_icon="🎯")
memory.init_db()
styles.inject_css()


# ---------- helpers ----------
def load_sample_jds():
    st.session_state["jd_text"] = SAMPLE_JDS


def skill_line(item, main_key, extra_key=None):
    if isinstance(item, dict):
        main = styles.esc(item.get(main_key, ""))
        extra = styles.esc(item.get(extra_key, "")) if extra_key else ""
        return f"<b>{main}</b>" + (f": {extra}" if extra else "")
    return styles.esc(item)


def render_analysis(analysis):
    gaps = analysis.get("gaps", {})
    overall = styles.to_int(gaps.get("overall_readiness"))
    st.markdown(styles.overall_card(overall, gaps.get("top_priorities", [])), unsafe_allow_html=True)

    for role in gaps.get("roles", []):
        score = styles.to_int(role.get("readiness_score"))
        st.markdown(
            styles.role_header(role.get("role", "Role"), score, role.get("reasoning", "")),
            unsafe_allow_html=True,
        )
        c1, c2, c3 = st.columns(3)
        with c1:
            matched = role.get("matched_skills", [])
            st.markdown(
                '<div class="col-title">Matched skills</div>'
                + styles.chips(matched, "green", "Nothing matched yet")
                + styles.details_list("See evidence", [skill_line(s, "skill", "evidence") for s in matched]),
                unsafe_allow_html=True,
            )
        with c2:
            weak = role.get("weak_skills", [])
            st.markdown(
                '<div class="col-title">Needs stronger evidence</div>'
                + styles.chips(weak, "amber", "None")
                + styles.details_list("See why", [skill_line(s, "skill", "issue") for s in weak]),
                unsafe_allow_html=True,
            )
        with c3:
            st.markdown(
                '<div class="col-title">Missing skills</div>'
                + styles.chips(role.get("missing_skills", []), "red", "Nothing missing"),
                unsafe_allow_html=True,
            )
        improvements = role.get("resume_improvements", [])
        if improvements:
            st.markdown(
                styles.details_list(
                    "Resume improvements for this role",
                    [styles.esc(i) for i in improvements],
                ),
                unsafe_allow_html=True,
            )
        st.write("")


def render_plan(plan):
    if plan.get("summary"):
        st.markdown(
            f'<div class="pp-card"><b>Strategy:</b> {styles.esc(plan["summary"])}</div>',
            unsafe_allow_html=True,
        )
    for w in plan.get("weeks", []):
        st.markdown(styles.week_card(w), unsafe_allow_html=True)


# ---------- header ----------
styles.hero()

tab_student, tab_mentor, tab_progress = st.tabs(["Student", "Mentor review", "My progress"])

# ---------- STUDENT TAB ----------
with tab_student:
    st.markdown('<div class="section-title">Tell us about yourself</div>', unsafe_allow_html=True)

    left, right = st.columns([1, 1.4], gap="large")
    with left:
        name = st.text_input("Your name", key="student_name", placeholder="e.g. Ananya Rao")
        pdf = st.file_uploader("Resume (PDF)", type=["pdf"])
        hours = st.slider("Hours you can study per week", 3, 30, 10)
    with right:
        st.text_area(
            "Target job descriptions (separate multiple JDs with a line containing only ---)",
            height=290,
            key="jd_text",
            placeholder="Paste one or more job descriptions here...",
        )
        st.button(
            "Load sample JDs",
            on_click=load_sample_jds,
            help="Fills the box with two example job descriptions, handy for testing and demos.",
        )

    jd_text = st.session_state.get("jd_text", "")

    if st.button("Analyze and send plan for mentor review", type="primary"):
        if not name.strip() or pdf is None or not jd_text.strip():
            st.error("Please enter your name, upload a PDF, and paste at least one job description.")
        else:
            chunks = [j.strip() for j in re.split(r"\n\s*---\s*\n", jd_text) if j.strip()]
            if len(chunks) > MAX_JDS:
                st.info(f"Using the first {MAX_JDS} job descriptions to keep things fast.")
            try:
                with st.status("PlacementPilot is working...", expanded=True) as status:
                    result = run_pipeline(pdf, chunks, hours, on_step=st.write)
                    status.update(
                        label=f"Done in {result['seconds']} seconds. Sent to your mentor for review.",
                        state="complete",
                    )

                analysis = {
                    "profile": result["profile"],
                    "jds": result["jds"],
                    "gaps": result["gaps"],
                    "hours": hours,
                }
                st.session_state["last_plan_id"] = memory.save_plan(name.strip(), analysis, result["plan"])
            except Exception as e:
                st.error(f"Something went wrong: {e}")

    plan_id = st.session_state.get("last_plan_id")
    if plan_id:
        record = memory.get_plan(plan_id)
        st.divider()
        st.markdown(
            f'<div class="section-title">Results for {styles.esc(record["student"])} '
            f'&nbsp; {styles.status_badge(record["status"])}</div>',
            unsafe_allow_html=True,
        )
        if record["status"] == "APPROVED":
            st.success("Your mentor approved your plan. Open the 'My progress' tab to start.")
        elif record["status"] == "CHANGES_REQUESTED":
            st.warning(f"Your mentor requested changes: {record['mentor_comment']}")
        else:
            st.info("Your 4-week plan is ready and will be shared with you once your mentor approves it.")
        render_analysis(record["analysis"])

# ---------- MENTOR TAB ----------
with tab_mentor:
    st.markdown('<div class="section-title">Mentor dashboard</div>', unsafe_allow_html=True)
    plans = memory.list_plans()
    if not plans:
        st.info("No student submissions yet.")
    else:
        options = {p["id"]: f"#{p['id']} · {p['student']} · {p['status']} · {p['created_at']}" for p in plans}
        pid = st.selectbox(
            "Select a submission",
            list(options.keys()),
            format_func=lambda x: options[x],
            key="mentor_select",
        )
        record = memory.get_plan(pid)
        st.markdown(
            f'<div class="pp-card"><b>{styles.esc(record["student"])}</b> &nbsp; '
            f'{styles.status_badge(record["status"])}'
            f'<div class="muted">Submitted {styles.esc(record["created_at"])}</div></div>',
            unsafe_allow_html=True,
        )

        view_analysis, view_plan = st.tabs(["Student analysis", "Proposed 4-week plan"])
        with view_analysis:
            render_analysis(record["analysis"])
        with view_plan:
            render_plan(record["plan"])

        st.markdown('<div class="section-title">Your decision</div>', unsafe_allow_html=True)
        comment = st.text_area("Mentor comment", value=record["mentor_comment"], key=f"comment_{pid}")
        c1, c2, c3 = st.columns(3)
        if c1.button("Approve", key=f"approve_{pid}", use_container_width=True, type="primary"):
            memory.set_status(pid, "APPROVED", comment)
            st.rerun()
        if c2.button("Request changes", key=f"changes_{pid}", use_container_width=True):
            memory.set_status(pid, "CHANGES_REQUESTED", comment)
            st.rerun()
        if c3.button("Regenerate using my comment", key=f"regen_{pid}", use_container_width=True):
            try:
                with st.spinner("Regenerating plan..."):
                    new_plan = build_plan(
                        record["analysis"].get("gaps", {}),
                        record["analysis"].get("hours", 10),
                        mentor_feedback=comment,
                    )
                memory.update_plan(pid, new_plan, comment)
                st.rerun()
            except Exception as e:
                st.error(f"Could not regenerate: {e}")

# ---------- PROGRESS TAB ----------
with tab_progress:
    st.markdown('<div class="section-title">My progress</div>', unsafe_allow_html=True)
    approved = [p for p in memory.list_plans() if p["status"] == "APPROVED"]
    if not approved:
        st.info("No approved plans yet. Your plan appears here after your mentor approves it.")
    else:
        opts = {p["id"]: f"#{p['id']} · {p['student']}" for p in approved}
        pid = st.selectbox(
            "Select your plan",
            list(opts.keys()),
            format_func=lambda x: opts[x],
            key="progress_select",
        )
        record = memory.get_plan(pid)
        note = f": {styles.esc(record['mentor_comment'])}" if record["mentor_comment"] else ""
        st.markdown(
            f'<div class="pp-card">{styles.status_badge("APPROVED")} '
            f'<span class="muted">Mentor note{note}</span><br><br>'
            f'{styles.esc(record["plan"].get("summary", ""))}</div>',
            unsafe_allow_html=True,
        )

        goals = memory.get_goals(pid)
        done_count = sum(1 for g in goals if g["done"])
        total = len(goals)
        st.progress(done_count / total if total else 0.0, text=f"{done_count} of {total} goals completed")

        theme_by_week = {w.get("week"): w.get("theme", "") for w in record["plan"].get("weeks", [])}
        for week in sorted({g["week"] for g in goals}):
            with st.container(border=True):
                st.markdown(f"**Week {week}** · {theme_by_week.get(week, '')}")
                for g in [x for x in goals if x["week"] == week]:
                    checked = st.checkbox(g["goal"], value=bool(g["done"]), key=f"goal_{g['id']}")
                    if checked != bool(g["done"]):
                        memory.set_goal_done(g["id"], checked)
                        st.rerun()

        st.divider()
        if st.button("Run weekly check-in", key=f"checkin_{pid}", type="primary"):
            try:
                with st.spinner("Your coach is reviewing your progress..."):
                    result = check_in(record["plan"], goals)
                memory.save_checkin(pid, result)
            except Exception as e:
                st.error(f"Check-in failed: {e}")

        history = memory.get_checkins(pid)
        if history:
            st.markdown('<div class="section-title">Check-in history</div>', unsafe_allow_html=True)
            for i, h in enumerate(history):
                with st.expander(h["created_at"], expanded=(i == 0)):
                    st.write(h.get("message", ""))
                    if h.get("completed_summary"):
                        st.caption(h["completed_summary"])
                    for a in h.get("adjustments", []):
                        st.markdown(f"- {a}")
                    if h.get("next_week_focus"):
                        st.info(f"Next focus: {h['next_week_focus']}")