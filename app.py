import os
import json
import streamlit as st
from dotenv import load_dotenv

from pipeline.orchestrator import PipelineOrchestrator
from utils.helpers import (
    load_sample,
    get_api_key,
    get_model,
    format_fit_score_label,
    fit_score_color,
    pretty_json,
)

load_dotenv()

st.set_page_config(
    page_title="JobFit Intelligence",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Sidebar ────────────────────────────────────────────────────────────────────

with st.sidebar:
    st.title("🎯 JobFit Intelligence")
    st.caption("Multi-Agent AI Career Analysis")
    st.divider()

    api_key_input = st.text_input(
        "Anthropic API Key",
        type="password",
        value=os.getenv("ANTHROPIC_API_KEY", ""),
        help="Your key is used only for this session and never stored.",
    )

    model_input = st.text_input(
        "Model",
        value=os.getenv("MODEL_NAME", "claude-sonnet-4-6"),
        help="Anthropic model ID to use for all agents.",
    )

    st.divider()
    st.markdown("**Agent Pipeline**")
    stages = [
        ("1", "JD Parser", "Extracts requirements from the JD"),
        ("2", "Profile Analyzer", "Maps candidate experience"),
        ("3", "Gap Analyzer", "Scores fit & identifies gaps"),
        ("4", "Resume Optimizer", "Rewrites resume bullets"),
        ("5", "Interview Prep", "Generates Q&A frameworks"),
        ("6", "Report Generator", "Compiles the full report"),
    ]
    for num, name, desc in stages:
        st.markdown(f"**{num}. {name}**  \n*{desc}*")
    st.divider()
    st.caption("Built with Anthropic Claude · Streamlit")

# ── Main header ────────────────────────────────────────────────────────────────

st.title("🎯 JobFit Intelligence")
st.markdown(
    "Paste a job description and your profile below, then click **Run Analysis** to get "
    "a comprehensive AI-powered career match report."
)
st.divider()

# ── Sample loader ──────────────────────────────────────────────────────────────

col_load_jd, col_load_profile, col_spacer = st.columns([1, 1, 3])

with col_load_jd:
    if st.button("📄 Load Sample JD", use_container_width=True):
        try:
            st.session_state["jd_text"] = load_sample("sample_jd.txt")
        except FileNotFoundError as e:
            st.error(str(e))

with col_load_profile:
    if st.button("👤 Load Sample Profile", use_container_width=True):
        try:
            st.session_state["profile_text"] = load_sample("sample_profile.txt")
        except FileNotFoundError as e:
            st.error(str(e))

# ── Input areas ────────────────────────────────────────────────────────────────

col_jd, col_profile = st.columns(2)

with col_jd:
    st.subheader("Job Description")
    jd_text = st.text_area(
        "Paste the full job description here",
        value=st.session_state.get("jd_text", ""),
        height=380,
        placeholder="Paste the complete job description, including responsibilities, requirements, and company context…",
        label_visibility="collapsed",
        key="jd_input",
    )

with col_profile:
    st.subheader("Your Profile / Resume")
    profile_text = st.text_area(
        "Paste your resume or professional profile here",
        value=st.session_state.get("profile_text", ""),
        height=380,
        placeholder="Paste your resume, LinkedIn profile, or a plain-text summary of your experience and skills…",
        label_visibility="collapsed",
        key="profile_input",
    )

st.divider()

# ── Run button ─────────────────────────────────────────────────────────────────

run_col, _ = st.columns([1, 4])
with run_col:
    run_clicked = st.button("🚀 Run Analysis", type="primary", use_container_width=True)

# ── Pipeline execution ─────────────────────────────────────────────────────────

if run_clicked:
    # Validate inputs
    api_key = api_key_input.strip()
    if not api_key:
        st.error("Please enter your Anthropic API key in the sidebar.")
        st.stop()

    if not jd_text.strip():
        st.error("Please paste a job description before running the analysis.")
        st.stop()

    if not profile_text.strip():
        st.error("Please paste your profile or resume before running the analysis.")
        st.stop()

    orchestrator = PipelineOrchestrator(api_key=api_key, model=model_input.strip())

    # Progress UI
    st.subheader("Running Pipeline…")
    overall_progress = st.progress(0, text="Initialising…")
    status_box = st.empty()
    agent_indicators = st.empty()

    stage_labels = {
        "jd_parser": "JD Parser",
        "profile_analyzer": "Profile Analyzer",
        "gap_analyzer": "Gap Analyzer",
        "resume_optimizer": "Resume Optimizer",
        "interview_prep": "Interview Prep",
        "report_generator": "Report Generator",
    }
    total_stages = len(stage_labels)
    completed_stages: list[str] = []

    def progress_callback(stage_key: str, description: str, step: int, total: int):
        pct = int((step - 1) / total * 100)
        overall_progress.progress(pct, text=f"Step {step}/{total}: {stage_labels[stage_key]}")
        status_box.info(f"**{stage_labels[stage_key]}** — {description}")

        done_str = "  ".join(
            [f"✅ {stage_labels[k]}" for k in completed_stages]
            + [f"⏳ **{stage_labels[stage_key]}**"]
            + [
                f"⬜ {v}"
                for k, v in stage_labels.items()
                if k not in completed_stages and k != stage_key
            ]
        )
        agent_indicators.markdown(done_str)
        completed_stages.append(stage_key)

    try:
        results = orchestrator.run(
            jd_text=jd_text,
            profile_text=profile_text,
            progress_callback=progress_callback,
        )

        overall_progress.progress(100, text="Analysis complete!")
        status_box.success("All 6 agents completed successfully.")
        agent_indicators.markdown(
            "  ".join([f"✅ {v}" for v in stage_labels.values()])
        )

        # Persist to session state so the report survives re-renders
        st.session_state["results"] = results
        st.session_state["analysis_complete"] = True

    except Exception as e:
        overall_progress.empty()
        status_box.empty()
        agent_indicators.empty()
        st.error(f"Pipeline error: {e}")
        st.stop()

# ── Results display ────────────────────────────────────────────────────────────

if st.session_state.get("analysis_complete") and "results" in st.session_state:
    results = st.session_state["results"]
    st.divider()
    st.subheader("📊 Analysis Results")

    # Fit score hero card
    gap = results.get("gap_analyzer", {})
    fit_score = gap.get("fit_score", 0)
    fit_label = format_fit_score_label(fit_score)
    fit_color = fit_score_color(fit_score)

    score_col, rationale_col = st.columns([1, 3])
    with score_col:
        st.markdown(
            f"""
            <div style="
                background: {fit_color}22;
                border: 2px solid {fit_color};
                border-radius: 12px;
                padding: 24px 16px;
                text-align: center;
            ">
                <div style="font-size: 3rem; font-weight: 800; color: {fit_color};">{fit_score}</div>
                <div style="font-size: 0.9rem; font-weight: 600; color: {fit_color};">/ 100</div>
                <div style="font-size: 1rem; font-weight: 600; margin-top: 6px;">{fit_label}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.progress(fit_score / 100)

    with rationale_col:
        st.markdown("**Fit Score Rationale**")
        st.markdown(gap.get("fit_score_rationale", ""))
        biggest_strength = gap.get("biggest_strength", "")
        biggest_risk = gap.get("biggest_risk", "")
        if biggest_strength:
            st.success(f"**Top Strength:** {biggest_strength}")
        if biggest_risk:
            st.warning(f"**Top Risk:** {biggest_risk}")

    st.divider()

    # Tabbed report
    tab_jd, tab_profile, tab_gap, tab_resume, tab_interview, tab_report = st.tabs(
        [
            "📋 JD Analysis",
            "👤 Profile Analysis",
            "🎯 Gap Analysis",
            "✏️ Resume Bullets",
            "💬 Interview Prep",
            "📄 Full Report",
        ]
    )

    # Tab 1: JD Analysis
    with tab_jd:
        jd = results.get("jd_parser", {})
        st.subheader(f"Role: {jd.get('role_title', 'N/A')}")
        st.caption(
            f"Seniority: {jd.get('seniority_level', 'N/A')}  |  "
            f"Experience: {jd.get('experience_years', 'N/A')}  |  "
            f"Domain: {jd.get('domain_context', 'N/A')}"
        )
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Required Skills**")
            for s in jd.get("required_skills", []):
                st.markdown(f"- {s}")
            st.markdown("**Core Responsibilities**")
            for r in jd.get("core_responsibilities", []):
                st.markdown(f"- {r}")
        with c2:
            st.markdown("**Nice-to-Have Skills**")
            for s in jd.get("nice_to_have_skills", []):
                st.markdown(f"- {s}")
            st.markdown("**Seniority Signals**")
            for sig in jd.get("seniority_signals", []):
                st.markdown(f"- {sig}")
            st.markdown("**Culture Indicators**")
            for c in jd.get("culture_indicators", []):
                st.markdown(f"- {c}")
        if jd.get("red_flags"):
            st.warning("**Red Flags / Notes**")
            for f in jd.get("red_flags", []):
                st.markdown(f"- {f}")
        with st.expander("Raw JSON"):
            st.code(pretty_json(jd), language="json")

    # Tab 2: Profile Analysis
    with tab_profile:
        prof = results.get("profile_analyzer", {})
        st.subheader("Candidate Profile Analysis")
        st.markdown(f"**Summary:** {prof.get('candidate_summary', '')}")
        st.caption(
            f"Experience: {prof.get('total_experience_years', 'N/A')}  |  "
            f"Current: {prof.get('current_role', 'N/A')}"
        )
        st.markdown(f"**Career Trajectory:** {prof.get('career_trajectory', '')}")
        st.markdown(f"**AI / ML Exposure:** {prof.get('ai_ml_exposure', '')}")
        st.markdown(f"**Leadership Scope:** {prof.get('leadership_scope', '')}")

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Technical Skills**")
            for s in prof.get("technical_skills", []):
                st.markdown(f"- {s}")
            st.markdown("**Domain Expertise**")
            for d in prof.get("domain_expertise", []):
                st.markdown(f"- {d}")
        with c2:
            st.markdown("**Delivery Highlights**")
            for h in prof.get("delivery_highlights", []):
                st.markdown(f"- {h}")
            st.markdown("**Certifications & Education**")
            for c in prof.get("certifications_and_education", []):
                st.markdown(f"- {c}")

        st.markdown("**Strongest Recurring Themes**")
        for t in prof.get("strongest_themes", []):
            st.markdown(f"- {t}")

        if prof.get("potential_weaknesses"):
            with st.expander("Potential Weaknesses (for honest self-assessment)"):
                for w in prof.get("potential_weaknesses", []):
                    st.markdown(f"- {w}")

        with st.expander("Raw JSON"):
            st.code(pretty_json(prof), language="json")

    # Tab 3: Gap Analysis
    with tab_gap:
        gap = results.get("gap_analyzer", {})
        st.subheader("Gap Analysis")
        st.markdown(f"**Transition Narrative:** {gap.get('transition_narrative', '')}")

        c1, c2 = st.columns(2)
        with c1:
            st.success("**Strong Matches**")
            for m in gap.get("strong_matches", []):
                st.markdown(f"✅ {m}")
            st.info("**Partial Matches**")
            for m in gap.get("partial_matches", []):
                st.markdown(f"🔶 {m}")
        with c2:
            st.error("**Genuine Gaps**")
            for g in gap.get("genuine_gaps", []):
                st.markdown(f"❌ {g}")
            st.markdown("**Positioning Opportunities**")
            for p in gap.get("positioning_opportunities", []):
                st.markdown(f"💡 {p}")

        if gap.get("interview_risk_areas"):
            st.warning("**Interview Risk Areas — Prepare These Carefully**")
            for r in gap.get("interview_risk_areas", []):
                st.markdown(f"- {r}")

        with st.expander("Raw JSON"):
            st.code(pretty_json(gap), language="json")

    # Tab 4: Resume Bullets
    with tab_resume:
        st.subheader("Optimised Resume Bullets")
        st.info(
            "These bullets are rewritten to align with this specific JD, "
            "using only your genuine experience. Never use a bullet that doesn't reflect real work."
        )
        st.markdown(results.get("resume_optimizer", ""))

    # Tab 5: Interview Prep
    with tab_interview:
        st.subheader("Interview Preparation Guide")
        st.markdown(results.get("interview_prep", ""))

    # Tab 6: Full Report
    with tab_report:
        st.subheader("Full Intelligence Report")
        report_md = results.get("report_generator", "")
        st.markdown(report_md)
        st.divider()
        st.download_button(
            label="⬇️ Download Report as Markdown",
            data=report_md,
            file_name="jobfit_intelligence_report.md",
            mime="text/markdown",
            use_container_width=True,
        )
