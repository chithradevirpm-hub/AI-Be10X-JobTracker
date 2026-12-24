from datetime import date

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

import analyzer
import database

STAGES = ["Applied", "OA", "Interview", "Offer", "Rejected"]


def save_application_stage(application_id: int) -> None:
    stage = st.session_state[f"stage_{application_id}"]
    database.update_stage(application_id, stage)


def get_groq_api_key(api_key_override: str | None = None) -> str | None:
    if isinstance(api_key_override, str):
        api_key = api_key_override.strip()
        if api_key and api_key != "your_groq_api_key_here":
            return api_key

    try:
        api_key = st.secrets["GROQ_API_KEY"]
    except (KeyError, StreamlitSecretNotFoundError):
        return None
    if not isinstance(api_key, str):
        return None
    api_key = api_key.strip()
    if not api_key or api_key == "your_groq_api_key_here":
        return None
    return api_key


st.set_page_config(page_title="Job Application Tracker", page_icon="💼", layout="wide")
database.create_table()

# Collect the user's skills and optional Groq API key in the sidebar.
with st.sidebar:
    user_skills = st.text_area(
        "List your skills (comma or line separated)",
        placeholder="Python, SQL, Docker, AWS, React, Git, REST APIs",
        key="user_skills",
    )
    st.divider()
    st.header("🔑 API Settings")
    api_key_override = st.text_input(
        "API Key (Optional override)",
        type="password",
        help="Leave blank to use GROQ_API_KEY from Streamlit secrets.",
    )

application_tab, analyzer_tab = st.tabs(
    ["📋 Application Tracker", "🔍 AI Job Analyzer"],
    default="🔍 AI Job Analyzer",
)

with application_tab:
    st.title("💼 Job Application Tracker")

    with st.expander("Add an application"):
        with st.form("application_form", clear_on_submit=True):
            company = st.text_input("Company")
            role = st.text_input("Role")
            salary = st.text_input("Salary")
            stage = st.selectbox("Stage", STAGES)
            date_applied = st.date_input("Date applied", value=date.today())
            job_link = st.text_input("Job link")
            submitted = st.form_submit_button("Add application")

    if submitted:
        if not company.strip() or not role.strip():
            st.error("Company and role are required.")
        else:
            database.add_application(
                company.strip(),
                role.strip(),
                salary.strip(),
                stage,
                date_applied,
                job_link.strip(),
            )
            st.success("Application added.")

    filter_column, search_column = st.columns([1, 2])
    with filter_column:
        stage_filter = st.selectbox("Filter applications", ["All", *STAGES])
    with search_column:
        search_query = st.text_input("Search by company or role")

    # Show application metrics across the full database.
    stats = database.get_dashboard_stats()
    metric_columns = st.columns(4)
    metric_columns[0].metric("Total applications", stats["total_applications"])
    metric_columns[1].metric("Interviews", stats["interviews"])
    metric_columns[2].metric("Offers", stats["offers"])
    metric_columns[3].metric("Response rate", f"{stats['response_rate']:.1f}%")

    # Show matching applications and controls to update or delete each one.
    applications = database.get_all_applications()
    filtered_applications = applications
    if stage_filter != "All":
        filtered_applications = [
            application
            for application in filtered_applications
            if application["stage"] == stage_filter
        ]
    if search_query.strip():
        query = search_query.strip().casefold()
        filtered_applications = [
            application
            for application in filtered_applications
            if query in application["company"].casefold()
            or query in application["role"].casefold()
        ]

    if filtered_applications:
        for application in filtered_applications:
            with st.container(border=True):
                st.subheader(f"{application['company']} - {application['role']}")
                st.write(
                    f"Salary: {application['salary']} | Stage: {application['stage']} "
                    f"| Applied: {application['applied_on']}"
                )
                if application["link"]:
                    st.link_button("Job posting", application["link"])

                stage_column, delete_column = st.columns([3, 1])
                with stage_column:
                    st.selectbox(
                        "Stage",
                        STAGES,
                        index=STAGES.index(application["stage"]),
                        key=f"stage_{application['id']}",
                        on_change=save_application_stage,
                        args=(application["id"],),
                    )
                with delete_column:
                    st.write("")
                    if st.button("Delete", key=f"delete_{application['id']}"):
                        database.delete_application(application["id"])
                        st.rerun()
    elif applications:
        st.info("No applications match your filters.")
    else:
        st.info("No applications yet. Add one using the form in the sidebar.")

with analyzer_tab:
    st.title("AI Job Analyzer")
    st.write(
        "Paste a job description below to analyze required skills against your skill profile."
    )

    mode_column, provider_column = st.columns([1, 1])
    with mode_column:
        ai_mode_enabled = st.toggle("Enable AI Mode", value=True)
    with provider_column:
        st.selectbox(
            "AI Model Provider",
            ["Groq (GPT-OSS 120B)"],
        )

    if ai_mode_enabled:
        st.caption(
            "Groq mode sends the pasted job description and your skills to Groq."
        )
    else:
        st.caption("Keyword matching runs locally without an external API.")

    with st.form("skills_analyzer_form"):
        job_description = st.text_area("Paste the job description")
        analyze_submitted = st.form_submit_button("Analyze skills")

    if analyze_submitted:
        if not job_description.strip():
            st.error("Paste a job description to analyze.")
        else:
            if ai_mode_enabled:
                analysis = analyzer.analyze_job_description_with_groq(
                    job_description,
                    user_skills,
                    get_groq_api_key(api_key_override),
                )
            else:
                analysis = analyzer.analyze_job_description(
                    job_description,
                    user_skills,
                )
            if analysis["fallback_message"]:
                st.warning(analysis["fallback_message"])
            st.metric("Skill match score", f"{analysis['match_score']:.1f}%")
            st.write("Summary:", analysis["summary"])
            st.write(
                "Skills found:",
                ", ".join(analysis["required_skills"]) or "No supported skills found.",
            )
            st.write(
                "Skills you have:",
                ", ".join(analysis["matched_skills"]) or "None",
            )
            st.write(
                "Skills missing:",
                ", ".join(analysis["missing_skills"]) or "None",
            )
