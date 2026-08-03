import streamlit as st
from datetime import date
from database import get_connection


# ==========================================
# Diagnosis Master
# ==========================================

DIAGNOSIS_MASTER = {
    "Diabetes Mellitus": {
        "system": "SNOMED-CT",
        "code": "44054006",
        "description": "Diabetes mellitus"
    },
    "Hypertension": {
        "system": "SNOMED-CT",
        "code": "38341003",
        "description": "Hypertensive disorder"
    },
    "Asthma": {
        "system": "SNOMED-CT",
        "code": "195967001",
        "description": "Asthma"
    },
    "Migraine": {
        "system": "SNOMED-CT",
        "code": "37796009",
        "description": "Migraine"
    },
    "COVID-19": {
        "system": "SNOMED-CT",
        "code": "840539006",
        "description": "COVID-19"
    },
    "Typhoid": {
        "system": "SNOMED-CT",
        "code": "4834000",
        "description": "Typhoid fever"
    },
    "Pneumonia": {
        "system": "SNOMED-CT",
        "code": "233604007",
        "description": "Pneumonia"
    },
    "Tuberculosis": {
        "system": "SNOMED-CT",
        "code": "56717001",
        "description": "Tuberculosis"
    },
    "Dengue": {
        "system": "SNOMED-CT",
        "code": "38362002",
        "description": "Dengue fever"
    },
    "Chronic Kidney Disease": {
        "system": "SNOMED-CT",
        "code": "709044004",
        "description": "Chronic kidney disease"
    }
}


def conditions_page(patient):

    st.subheader("🩺 Conditions")

    conn = get_connection()
    cursor = conn.cursor()

    # =====================================
    # Existing Conditions
    # =====================================

    cursor.execute(
        """
        SELECT
            start,
            stop,
            code,
            description
        FROM conditions
        WHERE patient=%s
        ORDER BY start DESC
        """,
        (patient["id"],)
    )

    rows = cursor.fetchall()

    if rows:
        st.dataframe(
            rows,
            use_container_width=True
        )
    else:
        st.info("No previous conditions.")

    st.divider()

    # =====================================
    # New Condition
    # =====================================

    with st.form("condition_form"):

        c1, c2 = st.columns(2)

        with c1:
            start = st.date_input(
                "Start Date",
                value=date.today()
            )

        with c2:
            stop = st.date_input(
                "Stop Date"
            )

        encounter = st.text_input(
            "Encounter ID"
        )

        diagnosis = st.selectbox(
            "Diagnosis",
            list(DIAGNOSIS_MASTER.keys())
        )

        system = DIAGNOSIS_MASTER[diagnosis]["system"]
        code = DIAGNOSIS_MASTER[diagnosis]["code"]
        description = DIAGNOSIS_MASTER[diagnosis]["description"]

        st.text_input(
            "Coding System",
            value=system,
            disabled=True
        )

        st.text_input(
            "Condition Code",
            value=code,
            disabled=True
        )

        st.text_area(
            "Description",
            value=description,
            disabled=True
        )

        doctor_notes = st.text_area(
            "Doctor Notes"
        )

        submitted = st.form_submit_button(
            "Save Condition"
        )

    if submitted:

        try:

            cursor.execute(
                """
                INSERT INTO conditions
                (
                    start,
                    stop,
                    patient,
                    encounter,
                    system,
                    code,
                    description
                )
                VALUES
                (
                    %s,%s,%s,%s,%s,%s,%s
                )
                """,
                (
                    start,
                    stop,
                    patient["id"],
                    encounter,
                    system,
                    code,
                    description
                )
            )

            conn.commit()

            st.success("Condition Added Successfully")

            st.rerun()

        except Exception as e:

            conn.rollback()

            st.error(e)

    cursor.close()
    conn.close()