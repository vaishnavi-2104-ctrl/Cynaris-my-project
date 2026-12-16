"""Career Guidance panel — CIA integration frontend."""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from frontend.api_client import (
    get_career_guidance, get_career_paths, get_internships, get_cia_status
)


def render_career_panel():
    st.markdown("## 🎯 Career Guidance")

    # CIA status
    status = get_cia_status()
    mode = status.get("mode", "unknown")
    if mode == "mock":
        st.markdown(
            '<span class="status-mock">⚠️ DEMO MODE — Simulated Career Data</span>',
            unsafe_allow_html=True,
        )
        st.caption("Set CIA_MODE=live and CIA_API_KEY in .env to connect to a real CIA service.")
    elif mode == "live" and status.get("is_live"):
        st.markdown('<span class="status-online">● CIA LIVE</span>', unsafe_allow_html=True)
    else:
        st.markdown('<span class="status-offline">● CIA UNAVAILABLE</span>', unsafe_allow_html=True)

    st.divider()

    tab1, tab2, tab3, tab4 = st.tabs([
        "🗺️ Career Paths", "🔍 Skill Gap", "💼 Internships", "📄 Resume Review"
    ])

    # ---- Career Paths ----
    with tab1:
        st.markdown("### Available Career Paths")
        if st.button("🔄 Load Career Paths"):
            paths_data = get_career_paths()
            if paths_data.get("success"):
                for path in paths_data.get("paths", []):
                    with st.expander(f"🎯 {path['title']} — {path['demand']} Demand"):
                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric("Avg Salary", f"${path.get('avg_salary', 0):,}/yr")
                        with col2:
                            st.metric("Growth Rate", path.get("growth", "N/A"))
                        st.write(f"**Industry:** {path['industry']}")
                        st.write("**Key Skills:**")
                        st.write(", ".join(path.get("skills", [])))
            else:
                st.error(paths_data.get("error", "Failed to load career paths"))

    # ---- Skill Gap ----
    with tab2:
        st.markdown("### Skill Gap Analysis")
        with st.form("skill_gap_form"):
            current_skills_input = st.text_input(
                "Your Current Skills (comma-separated)",
                placeholder="Python, SQL, Pandas",
            )
            target_role = st.selectbox(
                "Target Role",
                ["AI/ML Engineer", "Python Developer", "Data Scientist", "DevOps Engineer"],
            )
            q_submitted = st.form_submit_button("Analyse Skill Gap", type="primary")

        if q_submitted:
            skills = [s.strip() for s in current_skills_input.split(",") if s.strip()]
            with st.spinner("Analysing..."):
                result = get_career_guidance(
                    question=f"Skill gap for {target_role}",
                    current_skills=skills,
                    target_role=target_role,
                )
            if result.get("success"):
                data = result.get("data") or {}
                sections = data.get("sections", [])
                for section in sections:
                    if "Skill Gap" in section.get("title", ""):
                        gap_data = section.get("data", {})
                        st.markdown(f"**Gaps in:** {', '.join(gap_data.get('gaps', []))}")
                        st.markdown("**Recommendations:**")
                        for rec in gap_data.get("recommendations", []):
                            st.write(f"• {rec}")
                st.markdown(result.get("answer", ""))
            else:
                st.error(result.get("error", "Analysis failed"))

    # ---- Internships ----
    with tab3:
        st.markdown("### Internship Opportunities")
        role_filter = st.text_input("Filter by role (optional)", placeholder="ML, Data, Python")
        if st.button("🔍 Find Internships"):
            data = get_internships(role=role_filter or None)
            if data.get("success"):
                internships = data.get("internships", [])
                if not internships:
                    st.info("No internships found for that filter.")
                for i in internships:
                    with st.expander(f"🏢 {i['company']} — {i['role']}"):
                        st.write(f"**Duration:** {i['duration']}")
                        st.write(f"**Skills:** {', '.join(i['skills_required'])}")
                        st.info(f"💡 Tip: {i['application_tips']}")
            else:
                st.error(data.get("error", "Failed to load internships"))

    # ---- Resume Review ----
    with tab4:
        st.markdown("### Resume Review")
        st.caption("Paste your resume text for AI-powered feedback (Demo analysis)")
        with st.form("resume_form"):
            target_role_resume = st.selectbox(
                "Target Role",
                ["AI/ML Engineer", "Python Developer", "Data Scientist"],
                key="resume_role",
            )
            resume_text = st.text_area(
                "Resume Text",
                height=200,
                placeholder="Paste your resume content here...",
            )
            r_submitted = st.form_submit_button("📊 Analyse Resume", type="primary")

        if r_submitted and resume_text.strip():
            with st.spinner("Analysing resume..."):
                result = get_career_guidance(
                    question="Resume analysis",
                    target_role=target_role_resume,
                    resume_text=resume_text,
                )
            if result.get("success"):
                st.markdown(result.get("answer", ""))
                data = result.get("data", {})
                if data.get("score"):
                    st.progress(data["score"] / 100)
                    st.caption(f"Resume Score: {data['score']}/100")
            else:
                st.error(result.get("error", "Analysis failed"))
        elif r_submitted:
            st.warning("Please paste your resume text first.")
