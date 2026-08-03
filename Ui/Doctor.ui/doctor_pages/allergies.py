import streamlit as st
from datetime import date
from database import get_connection


# =====================================================
# Allergy Master
# =====================================================

ALLERGY_MASTER = {

    "Penicillin": {
        "system": "SNOMED-CT",
        "code": "91936005",
        "description": "Allergy to penicillin",
        "category": "Medication",
        "type": "Allergy"
    },

    "Peanut": {
        "system": "SNOMED-CT",
        "code": "91935006",
        "description": "Peanut allergy",
        "category": "Food",
        "type": "Allergy"
    },

    "Dust": {
        "system": "SNOMED-CT",
        "code": "418689008",
        "description": "House dust allergy",
        "category": "Environment",
        "type": "Allergy"
    },

    "Latex": {
        "system": "SNOMED-CT",
        "code": "300916003",
        "description": "Latex allergy",
        "category": "Environment",
        "type": "Allergy"
    },

    "Milk": {
        "system": "SNOMED-CT",
        "code": "419474003",
        "description": "Milk allergy",
        "category": "Food",
        "type": "Allergy"
    }

}


def allergies_page(patient):

    st.subheader("🤧 Allergies")

    conn = get_connection()
    cursor = conn.cursor()

    # ============================================
    # Previous Allergies
    # ============================================

    cursor.execute(
        """
        SELECT
        start,
        description,
        reaction1,
        severity1
        FROM allergies
        WHERE patient=%s
        ORDER BY start DESC
        """,
        (patient["id"],)
    )

    rows = cursor.fetchall()

    if rows:

        st.write("### Previous Allergies")

        st.dataframe(
            rows,
            use_container_width=True
        )

    else:

        st.success("No allergies recorded.")

    st.divider()

    # ============================================

    allergy_present = st.checkbox(
        "Patient has allergies"
    )

    if not allergy_present:

        cursor.close()
        conn.close()
        return

    # ============================================

    with st.form("allergy_form"):

        c1, c2 = st.columns(2)

        with c1:

            start = st.date_input(
                "Start Date",
                value=date.today()
            )

        with c2:

            stop = st.date_input(
                "End Date"
            )

        encounter = st.text_input(
            "Encounter ID"
        )

        allergy = st.selectbox(
            "Allergy",
            list(ALLERGY_MASTER.keys())
        )

        info = ALLERGY_MASTER[allergy]

        st.text_input(
            "System",
            value=info["system"],
            disabled=True
        )

        st.text_input(
            "Code",
            value=info["code"],
            disabled=True
        )

        st.text_input(
            "Description",
            value=info["description"],
            disabled=True
        )

        reaction = st.selectbox(
            "Reaction",
            [
                "Rash",
                "Hives",
                "Swelling",
                "Anaphylaxis",
                "Sneezing",
                "Itching",
                "Vomiting"
            ]
        )

        severity = st.selectbox(
            "Severity",
            [
                "Mild",
                "Moderate",
                "Severe"
            ]
        )

        reaction_description = st.text_area(
            "Reaction Description"
        )

        submitted = st.form_submit_button(
            "Save Allergy"
        )

    if submitted:

        try:

            cursor.execute(
                """
                INSERT INTO allergies
                (
                    start,
                    stop,
                    patient,
                    encounter,
                    code,
                    system,
                    description,
                    type,
                    category,
                    reaction1,
                    description1,
                    severity1
                )

                VALUES

                (
                    %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s
                )
                """,

                (

                    start,
                    stop,
                    patient["id"],
                    encounter,
                    info["code"],
                    info["system"],
                    info["description"],
                    info["type"],
                    info["category"],
                    reaction,
                    reaction_description,
                    severity

                )

            )

            conn.commit()

            st.success(
                "Allergy Added Successfully"
            )

            st.rerun()

        except Exception as e:

            conn.rollback()

            st.error(e)

    cursor.close()
    conn.close()