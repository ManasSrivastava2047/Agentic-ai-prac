import re
import time
import random

import streamlit as st
import markdown as md

from yt_analyzer import analyze_youtube_video

# ──────────────────────────────────────────────────────────────────
# PAGE CONFIG
# ──────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="YT Deep Dive | Agentic Video Analyst",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────────────────────────
# THEME: colors / icons per phase, matched by keyword against
# whatever header text the agent actually produces.
# ──────────────────────────────────────────────────────────────────
PHASE_THEMES = [
    (r"overview",                       "#818cf8", "🎬", "Overview"),
    (r"breakdown|content breakdown",    "#2dd4bf", "🧩", "Breakdown"),
    (r"key insight|insight",            "#fbbf24", "💡", "Insights"),
    (r"technical",                      "#a78bfa", "⚙️", "Technical"),
    (r"resource",                       "#34d399", "📚", "Resources"),
    (r"learning note|notes",            "#60a5fa", "📝", "Notes"),
    (r"interview",                      "#fb7185", "🎯", "Interview Prep"),
    (r"quiz",                           "#fb923c", "❓", "Quiz"),
    (r"flashcard",                      "#f472b6", "🃏", "Flashcards"),
    (r"summary",                        "#22d3ee", "🔎", "Summary"),
    (r"content creation|linkedin|thread|blog", "#e879f9", "✍️", "Content Kit"),
    (r"action plan|roadmap",            "#a3e635", "🚀", "Action Plan"),
]
DEFAULT_THEME = ("#94a3b8", "📄", "Section")

FUN_LOADING_LINES = [
    "Waking up the research agent…",
    "Pulling transcript & metadata…",
    "Skimming the video like a caffeinated intern…",
    "Cross-referencing frameworks and tools mentioned…",
    "Drafting quiz questions nobody asked for (but you'll thank us)…",
    "Building the cheat sheet…",
    "Packaging flashcards…",
    "Almost there — polishing the markdown…",
]

# ──────────────────────────────────────────────────────────────────
# CSS
# ──────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700;800&family=Inter:wght@400;500;600&display=swap');

    html, body, [class*="css"]  {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: radial-gradient(circle at 15% 0%, #1b1030 0%, #0b0f1a 45%, #060810 100%);
    }

    #MainMenu, footer, header {visibility: hidden;}

    /* ── LOGO ────────────────────────────────────────────────── */
    .brand-wrap {
        max-width: 900px;
        margin: 3.2rem auto 2.6rem auto;
        text-align: center;
    }
    .brand-mark {
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 800;
        font-size: clamp(3.2rem, 7vw, 5.2rem);
        line-height: 1;
        letter-spacing: -0.03em;
        margin: 0;
        color: #e2e8f0;
    }
    .brand-mark .accent {
        color: #fb7185;
    }
    .brand-caption {
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.32em;
        text-transform: uppercase;
        color: #64748b;
        margin: 0.6rem 0 1rem 0;
    }
    .brand-dots {
        display: flex;
        justify-content: center;
        gap: 0.4rem;
    }
    .brand-dots span {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        display: inline-block;
    }
    .brand-dots span:nth-child(1) { background: #818cf8; }
    .brand-dots span:nth-child(2) { background: #fb7185; }
    .brand-dots span:nth-child(3) { background: #fbbf24; }
    .brand-dots span:nth-child(4) { background: #34d399; }

    @media (max-width: 640px) {
        .brand-mark { font-size: 2.6rem; }
    }

    /* ── SEARCH BAR ─────────────────────────────────────────── */
    .search-shell {
        max-width: 820px;
        margin: 0 auto;
    }

    div.stButton > button, div.stFormSubmitButton > button {
        background: linear-gradient(90deg, #6366f1, #06b6d4);
        color: white;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        padding: 0.55rem 1.4rem;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
        background-size: 200% auto;
    }
    div.stButton > button:hover, div.stFormSubmitButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 22px rgba(99,102,241,0.35);
        background-position: right center;
    }

    .stTextInput input {
        border-radius: 10px !important;
        border: 1px solid rgba(255,255,255,0.12) !important;
        background: rgba(255,255,255,0.03) !important;
        color: #e2e8f0 !important;
        padding-top: 0.65rem !important;
        padding-bottom: 0.65rem !important;
    }

    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(18px); }
        to   { opacity: 1; transform: translateY(0); }
    }

    .section-card {
        border-radius: 14px;
        padding: 1.1rem 1.4rem 1.3rem 1.4rem;
        margin-bottom: 1.15rem;
        background: rgba(255,255,255,0.035);
        border: 1px solid rgba(255,255,255,0.07);
        border-left: 4px solid var(--accent);
        animation: fadeInUp 0.55s ease both;
        box-shadow: 0 4px 18px rgba(0,0,0,0.25);
    }
    .section-header {
        display: flex;
        align-items: center;
        gap: 0.55rem;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.18rem;
        font-weight: 600;
        color: var(--accent);
        margin-bottom: 0.55rem;
    }
    .section-badge {
        font-size: 0.68rem;
        font-weight: 600;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        color: #0b0f1a;
        background: var(--accent);
        padding: 0.12rem 0.55rem;
        border-radius: 999px;
        margin-left: auto;
    }
    .section-body {
        color: #cbd5e1;
        line-height: 1.65;
        font-size: 0.96rem;
    }
    .section-body table {
        width: 100%;
        border-collapse: collapse;
        margin: 0.7rem 0;
        font-size: 0.9rem;
    }
    .section-body th, .section-body td {
        border: 1px solid rgba(255,255,255,0.12);
        padding: 0.4rem 0.6rem;
        text-align: left;
    }
    .section-body th {
        background: rgba(255,255,255,0.06);
        color: #e2e8f0;
    }
    .section-body code {
        background: rgba(255,255,255,0.08);
        padding: 0.1rem 0.35rem;
        border-radius: 5px;
        font-size: 0.85rem;
    }
    .section-body pre {
        background: rgba(0,0,0,0.35);
        padding: 0.8rem;
        border-radius: 8px;
        overflow-x: auto;
    }
    .section-body a { color: #67e8f9; }

    .footer-note {
        text-align: center;
        color: #475569;
        font-size: 0.78rem;
        margin-top: 2.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ──────────────────────────────────────────────────────────────────
# SIDEBAR
# ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🎬 YT Deep Dive")
    st.markdown(
        "An agentic research assistant that watches a YouTube video "
        "(via its transcript/metadata) and turns it into a full study kit — "
        "breakdowns, insights, quizzes, flashcards, and a content-creation pack."
    )
    st.markdown("---")
    st.markdown("**Powered by**")
    st.markdown("- 🧠 Agno Agent framework\n- ⚡ Groq (`qwen/qwen3-32b`)\n- 📺 YouTube tools")
    st.markdown("---")
    st.caption("Part of the *Agentic AI* practice repo. This is the one deployed component.")

# ──────────────────────────────────────────────────────────────────
# SESSION STATE
# ──────────────────────────────────────────────────────────────────
if "report" not in st.session_state:
    st.session_state.report = None
if "video_url" not in st.session_state:
    st.session_state.video_url = ""

# ──────────────────────────────────────────────────────────────────
# HERO / INPUT
# ──────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="brand-wrap">
        <p class="brand-mark">YT Deep<span class="accent">Dive</span></p>
        <p class="brand-caption">VIDEO INTELLIGENCE</p>
        <div class="brand-dots"><span></span><span></span><span></span><span></span></div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="search-shell">', unsafe_allow_html=True)
col1, col2 = st.columns([5, 1])
with col1:
    url = st.text_input(
        "YouTube URL",
        placeholder="https://youtu.be/…  or  https://www.youtube.com/watch?v=…",
        label_visibility="collapsed",
    )
with col2:
    analyze_clicked = st.button("Analyze ✨", use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────────
# PARSING HELPERS
# ──────────────────────────────────────────────────────────────────
def _normalize_headers(text: str) -> str:
    """Turn ═-separator / 'PHASE n : NAME' style lines into real
    markdown headers, and strip pure decorative separator lines,
    so the splitter below has a single consistent format to work with."""
    lines = text.split("\n")
    out = []
    for line in lines:
        stripped = line.strip()
        if stripped and set(stripped) <= set("═=–—-_• "):
            continue
        phase_match = re.match(
            r"^\**\s*PHASE\s*\d+\s*[:\-]?\s*(.*?)\**\s*$", stripped, re.IGNORECASE
        )
        if phase_match and not stripped.startswith("#"):
            label = phase_match.group(1).strip() or stripped
            out.append(f"## {label}")
            continue
        out.append(line)
    return "\n".join(out)


def split_sections(raw_text: str):
    """Split the agent's markdown response into (title, body) chunks
    based on markdown headers, after normalizing the header style."""
    text = _normalize_headers(raw_text)
    parts = re.split(r"(?=^#{1,6}\s)", text, flags=re.MULTILINE)
    sections = []
    for part in parts:
        part = part.strip("\n")
        if not part.strip():
            continue
        header_match = re.match(r"^(#{1,6})\s+(.*)", part)
        if header_match:
            title = header_match.group(2).strip()
            body = part[header_match.end():].strip("\n")
        else:
            title = "Overview"
            body = part
        if body.strip():
            sections.append((title, body))
    return sections


def theme_for(title: str):
    low = title.lower()
    for pattern, color, icon, label in PHASE_THEMES:
        if re.search(pattern, low):
            return color, icon, label
    color, icon = DEFAULT_THEME[0], DEFAULT_THEME[1]
    return color, icon, title


def render_section(title: str, body_md: str, delay: float):
    color, icon, badge = theme_for(title)
    body_html = md.markdown(body_md, extensions=["tables", "fenced_code", "nl2br"])
    st.markdown(
        f"""
        <div class="section-card" style="--accent:{color}; animation-delay:{delay}s;">
            <div class="section-header">
                <span>{icon}</span><span>{title}</span>
                <span class="section-badge">{badge}</span>
            </div>
            <div class="section-body">{body_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ──────────────────────────────────────────────────────────────────
# RUN ANALYSIS
# ──────────────────────────────────────────────────────────────────
if analyze_clicked:
    if not url or not re.search(r"(youtube\.com|youtu\.be)", url):
        st.error("That doesn't look like a YouTube URL — double-check and try again.")
    else:
        placeholder = st.empty()
        try:
            with st.spinner(random.choice(FUN_LOADING_LINES)):
                lines_cycle = random.sample(FUN_LOADING_LINES, len(FUN_LOADING_LINES))
                for line in lines_cycle[:3]:
                    placeholder.caption(f"🤖 {line}")
                    time.sleep(0.4)
                report = analyze_youtube_video(url)
            placeholder.empty()
            st.session_state.report = report
            st.session_state.video_url = url
        except Exception as e:
            placeholder.empty()
            st.error(f"Something went wrong while analyzing the video: {e}")
            st.session_state.report = None

# ──────────────────────────────────────────────────────────────────
# RENDER REPORT
# ──────────────────────────────────────────────────────────────────
if st.session_state.report:
    sections = split_sections(st.session_state.report)

    if not sections:
        st.markdown(st.session_state.report)
    else:
        progress = st.progress(0)
        total = len(sections)
        for i, (title, body) in enumerate(sections):
            render_section(title, body, delay=min(i * 0.05, 0.6))
            progress.progress((i + 1) / total)
            time.sleep(0.05)
        progress.empty()
        st.balloons()

    st.download_button(
        "⬇️ Download full report (.md)",
        data=st.session_state.report,
        file_name="youtube_analysis_report.md",
        mime="text/markdown",
        use_container_width=False,
    )

st.markdown(
    '<p class="footer-note">Agentic AI practice repo · YouTube Deep Dive Analyst</p>',
    unsafe_allow_html=True,
)