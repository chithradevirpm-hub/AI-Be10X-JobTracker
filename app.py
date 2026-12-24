from datetime import date

import streamlit as st

import database

STAGES = ["Applied", "Interview", "Offer", "Rejected"]

st.set_page_config(page_title="Job Application Tracker")
st.title("Job Application Tracker")
database.create_table()

# Collect a new application in the sidebar.
with st.sidebar:
    st.header("Add an application")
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

# Show applications and controls to update or delete each one.
applications = database.get_all_applications()
if applications:
    for application in applications:
        with st.container(border=True):
            st.subheader(f"{application['company']} - {application['role']}")
            st.write(
                f"Salary: {application['salary']} | Stage: {application['stage']} "
                f"| Applied: {application['applied_on']}"
            )
            if application["link"]:
                st.link_button("Job posting", application["link"])

            stage_column, update_column, delete_column = st.columns([3, 1, 1])
            with stage_column:
                stage = st.selectbox(
                    "Stage",
                    STAGES,
                    index=STAGES.index(application["stage"]),
                    key=f"stage_{application['id']}",
                )
            with update_column:
                st.write("")
                if st.button("Update", key=f"update_{application['id']}"):
                    database.update_stage(application["id"], stage)
                    st.rerun()
            with delete_column:
                st.write("")
                if st.button("Delete", key=f"delete_{application['id']}"):
                    database.delete_application(application["id"])
                    st.rerun()
else:
    st.info("No applications yet. Add one using the form in the sidebar.")
