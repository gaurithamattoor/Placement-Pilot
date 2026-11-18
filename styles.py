import html
import streamlit as st

# Palette: navy header, blue accent, neutral cards. Green/amber/red are used only for skill status.
CSS = """
<style>
.block-container, [data-testid="stMainBlockContainer"] { max-width: 1100px !important; padding-top: 2.5rem; }
footer { visibility: hidden; }

/* ---------- Hero ---------- */
.hero {
  background: linear-gradient(135deg, #0B1F3A 0%, #17365D 100%);
  border-radius: 16px; padding: 1.8rem 2rem; margin-bottom: 1.2rem;
  border-bottom: 4px solid #2563EB;
}
.hero-title { font-size: 2.1rem; font-weight: 800; letter-spacing: -0.01em; color: #FFFFFF; line-height: 1.15; }
.hero-sub { margin-top: 0.45rem; font-size: 1rem; color: #CBD5E1; }
.pipeline { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-top: 1.1rem; }
.pipe-step {
  background: rgba(255,255,255,0.10); border: 1px solid rgba(255,255,255,0.22); color: #E2E8F0;
  padding: 0.28rem 0.8rem; border-radius: 999px; font-size: 0.8rem; font-weight: 600;
}

/* ---------- Cards (work in light and dark mode) ---------- */
.pp-card {
  background: rgba(148,163,184,0.10); border: 1px solid rgba(148,163,184,0.35);
  border-radius: 14px; padding: 1.1rem 1.3rem; margin-bottom: 0.9rem; color: inherit;
}
.pp-card-title { font-weight: 700; font-size: 1.1rem; }
.muted { opacity: 0.72; font-size: 0.9rem; }
.col-title { font-weight: 700; font-size: 0.95rem; margin-bottom: 0.4rem; }
.section-title { font-size: 1.3rem; font-weight: 800; margin: 0.6rem 0 0.6rem 0; }

/* ---------- Overall score ---------- */
.overall { display: flex; align-items: center; gap: 1.6rem; flex-wrap: wrap; }
.overall-num { font-size: 3rem; font-weight: 800; line-height: 1; }
.overall-label { font-size: 0.8rem; opacity: 0.72; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; }
.priorities { flex: 1; min-width: 240px; }
.priorities ul { margin: 0.3rem 0 0 1.1rem; padding: 0; }
.priorities li { margin-bottom: 0.2rem; }

/* ---------- Score bars ---------- */
.score-head { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 0.4rem; }
.score-num { font-weight: 800; font-size: 1.15rem; }
.bar { background: rgba(148,163,184,0.35); border-radius: 999px; height: 10px; overflow: hidden; }
.bar-fill { height: 100%; border-radius: 999px; }

/* ---------- Chips and badges ---------- */
.chip {
  display: inline-block; padding: 0.22rem 0.7rem; border-radius: 999px;
  font-size: 0.82rem; font-weight: 600; margin: 0.15rem 0.3rem 0.15rem 0;
}
.chip-green { background: #DCFCE7; color: #166534; }
.chip-amber { background: #FEF3C7; color: #92400E; }
.chip-red { background: #FEE2E2; color: #991B1B; }
.chip-blue { background: #DBEAFE; color: #1E40AF; }

.badge { display: inline-block; padding: 0.28rem 0.85rem; border-radius: 999px; font-weight: 700; font-size: 0.82rem; }
.badge-amber { background: #FEF3C7; color: #92400E; }
.badge-green { background: #DCFCE7; color: #166534; }
.badge-red { background: #FEE2E2; color: #991B1B; }

/* ---------- Plan weeks ---------- */
.week-head { display: flex; align-items: center; gap: 0.8rem; margin-bottom: 0.6rem; }
.week-num {
  width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center; justify-content: center;
  background: #2563EB; color: #FFFFFF; font-weight: 800;
}
.week-theme { font-weight: 700; font-size: 1.05rem; }
.week-goals { margin: 0 0 0.6rem 1.1rem; padding: 0; }
.week-goals li { margin-bottom: 0.55rem; }
.goal-meta { font-size: 0.85rem; opacity: 0.72; }
.deliverable {
  background: rgba(37,99,235,0.10); border-left: 4px solid #2563EB;
  padding: 0.5rem 0.8rem; border-radius: 8px; font-size: 0.92rem;
}
details { margin-top: 0.5rem; }
details summary { cursor: pointer; font-weight: 600; color: #2563EB; }
details ul { margin: 0.4rem 0 0 1.1rem; }

/* ---------- Streamlit widget polish (kept minimal on purpose) ---------- */
.stTabs [data-baseweb="tab"] p { font-weight: 600; }
.stTabs [aria-selected="true"] p { color: #2563EB !important; }
.stTabs [data-baseweb="tab-highlight"] { background-color: #2563EB !important; }

.stButton > button, [data-testid="stBaseButton-primary"], [data-testid="stBaseButton-secondary"] {
  border-radius: 10px; font-weight: 600;
}
.stButton > button[kind="primary"], [data-testid="stBaseButton-primary"] {
  background-color: #2563EB; border-color: #2563EB; color: #FFFFFF; padding: 0.55rem 1.3rem;
}
.stButton > button[kind="primary"]:hover, [data-testid="stBaseButton-primary"]:hover {
  background-color: #1D4ED8; border-color: #1D4ED8; color: #FFFFFF;
}
[data-testid="stFileUploader"] section { border: 2px dashed rgba(37,99,235,0.5); border-radius: 12px; }
.stTextInput input, .stTextArea textarea { border-radius: 10px; }
</style>
"""

STATUS = {
    "DRAFT": ("Awaiting mentor review", "badge-amber"),
    "APPROVED": ("Approved by mentor", "badge-green"),
    "CHANGES_REQUESTED": ("Changes requested", "badge-red"),
}

PIPELINE_STEPS = [
    "1  Resume Analyzer",
    "2  JD Analyzer",
    "3  Gap Analyzer",
    "4  Plan Builder",
    "5  Mentor Review",
    "6  Progress Memory",
]


def esc(x):
    return html.escape("" if x is None else str(x))


def to_int(x, default=0):
    try:
        return max(0, min(100, int(float(x))))
    except (TypeError, ValueError):
        return default


def score_color(score):
    if score >= 75:
        return "#15803D"
    if score >= 50:
        return "#B45309"
    return "#B91C1C"


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def hero():
    pills = "".join(f'<span class="pipe-step">{s}</span>' for s in PIPELINE_STEPS)
    st.markdown(
        '<div class="hero">'
        '<div class="hero-title">PlacementPilot</div>'
        '<div class="hero-sub">Your AI placement coach: analyse your resume against target roles, '
        "get a mentor-approved 4-week plan, and track your progress.</div>"
        f'<div class="pipeline">{pills}</div>'
        "</div>",
        unsafe_allow_html=True,
    )


def chips(items, kind="blue", empty="None"):
    out = []
    for it in items or []:
        label = (it.get("skill") or it.get("name") or "") if isinstance(it, dict) else it
        if label:
            out.append(f'<span class="chip chip-{kind}">{esc(label)}</span>')
    return "".join(out) or f'<span class="muted">{esc(empty)}</span>'


def details_list(summary, lines):
    lines = [l for l in lines if l]
    if not lines:
        return ""
    li = "".join(f"<li>{l}</li>" for l in lines)
    return f"<details><summary>{esc(summary)}</summary><ul>{li}</ul></details>"


def status_badge(status):
    text, cls = STATUS.get(status, (status, "badge-amber"))
    return f'<span class="badge {cls}">{esc(text)}</span>'


def overall_card(score, priorities):
    color = score_color(score)
    li = "".join(f"<li>{esc(p)}</li>" for p in (priorities or []))
    pri = f"<ul>{li}</ul>" if li else ""
    return (
        '<div class="pp-card overall">'
        "<div>"
        '<div class="overall-label">Overall readiness</div>'
        f'<div class="overall-num" style="color:{color}">{score}<span style="font-size:1.2rem;opacity:0.5">/100</span></div>'
        "</div>"
        f'<div class="priorities"><div class="col-title">Top priorities</div>{pri}</div>'
        "</div>"
    )


def role_header(role, score, reasoning):
    color = score_color(score)
    return (
        '<div class="pp-card">'
        '<div class="score-head">'
        f'<span class="pp-card-title">{esc(role)}</span>'
        f'<span class="score-num" style="color:{color}">{score}/100</span>'
        "</div>"
        f'<div class="bar"><div class="bar-fill" style="width:{score}%;background:{color}"></div></div>'
        f'<div class="muted" style="margin-top:0.6rem">{esc(reasoning)}</div>'
        "</div>"
    )


def week_card(week):
    goals_html = ""
    for g in week.get("goals", []):
        if isinstance(g, dict):
            meta = []
            if g.get("why"):
                meta.append(f"Why: {esc(g['why'])}")
            if g.get("resource"):
                meta.append(f"Resource: {esc(g['resource'])}")
            meta_html = f'<div class="goal-meta">{" | ".join(meta)}</div>' if meta else ""
            goals_html += f"<li><b>{esc(g.get('goal', ''))}</b>{meta_html}</li>"
        else:
            goals_html += f"<li>{esc(g)}</li>"
    deliverable = ""
    if week.get("deliverable"):
        deliverable = f'<div class="deliverable"><b>Deliverable:</b> {esc(week["deliverable"])}</div>'
    return (
        '<div class="pp-card">'
        '<div class="week-head">'
        f'<div class="week-num">{esc(week.get("week", ""))}</div>'
        f'<div class="week-theme">{esc(week.get("theme", ""))}</div>'
        "</div>"
        f'<ul class="week-goals">{goals_html}</ul>'
        f"{deliverable}"
        "</div>"
    )