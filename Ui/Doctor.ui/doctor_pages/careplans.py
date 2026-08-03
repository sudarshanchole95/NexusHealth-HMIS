import streamlit as st
import uuid
from datetime import date
from database import get_connection


# ======================================================
# Care Plan Master
# ======================================================

CAREPLAN_MASTER = {

    "Diabetes Management": {
        "code": "698360004",
        "description": "Diabetes self-management plan",
        "reasoncode": "44054006",
        "reasondescription": "Diabetes mellitus"
    },

    "Hypertension Management": {
        "code": "698358001",
        "description": "Hypertension management plan",
        "reasoncode": "38341003",
        "reasondescription": "Hypertensive disorder"
    },

    "Asthma Management": {
        "code": "698360004",
        "description": "Asthma management plan",
        "reasoncode": "195967001",
        "reasondescription": "Asthma"
    },

    "Weight Loss Program": {
        "code": "390906007",
        "description": "Weight reduction programme",
        "reasoncode": "162864005",
        "reasondescription": "Obesity"
    },

    "Physical Therapy": {
        "code": "91251008",
        "description": "Physical therapy",
        "reasoncode": "",
        "reasondescription": ""
    }

}


def careplans_page(patient):

    st.subheader("📋 Care Plans")

    conn = get_connection()
    cursor = conn.cursor()

    # ==========================================
    # Existing Care Plans
    # ==========================================

    cursor.execute(
        """
        SELECT
            start,
            stop,
            description
        FROM careplans
        WHERE patient=%s
        ORDER BY start DESC
        """,
        (patient["id"],)
    )

    rows = cursor.fetchall()

    if rows:

        st.write("### Previous Care Plans")
        st.dataframe(rows, use_container_width=True)

    else:

        st.info("No care plans found.")

    st.divider()

    # ==========================================

    give_plan = st.checkbox("Create Care Plan")

    if not give_plan:
        cursor.close()
        conn.close()
        return

    # ==========================================

    with st.form("careplan_form"):

        col1, col2 = st.columns(2)

        with col1:
            start = st.date_input(
                "Start Date",
                value=date.today()
            )

        with col2:
            stop = st.date_input(
                "End Date"
            )

        encounter = st.text_input(
            "Encounter ID"
        )

        plan = st.selectbox(
            "Care Plan",
            list(CAREPLAN_MASTER.keys())
        )

        info = CAREPLAN_MASTER[plan]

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

        st.text_input(
            "Reason Code",
            value=info["reasoncode"],
            disabled=True
        )

        st.text_input(
            "Reason Description",
            value=info["reasondescription"],
            disabled=True
        )

        submitted = st.form_submit_button(
            "Save Care Plan"
        )

    if submitted:

        try:

            cursor.execute(
                """
                INSERT INTO careplans
                (
                    id,
                    start,
                    stop,
                    patient,
                    encounter,
                    code,
                    description,
                    reasoncode,
                    reasondescription
                )

                VALUES

                (
                    %s,%s,%s,%s,%s,%s,%s,%s,%s
                )
                """,

                (

                    str(uuid.uuid4()),
                    start,
                    stop,
                    patient["id"],
                    encounter,
                    info["code"],
                    info["description"],
                    info["reasoncode"],
                    info["reasondescription"]

                )

            )

            conn.commit()

            st.success("Care Plan Saved Successfully")

            st.rerun()

        except Exception as e:

            conn.rollback()
            st.error(e)

    cursor.close()
    conn.close()