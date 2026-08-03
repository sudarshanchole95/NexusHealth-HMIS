import streamlit as st
from datetime import date, timedelta
from database import get_connection


# ==========================================================
# Medicine Master
# ==========================================================

MEDICATION_MASTER = {

    "Paracetamol 500mg": {
        "code": "387517004",
        "description": "Paracetamol 500 MG Oral Tablet",
        "base_cost": 5.50
    },

    "Metformin 500mg": {
        "code": "860975",
        "description": "Metformin Hydrochloride 500 MG Tablet",
        "base_cost": 8.25
    },

    "Amoxicillin 500mg": {
        "code": "723",
        "description": "Amoxicillin 500 MG Capsule",
        "base_cost": 15.75
    },

    "Atorvastatin 10mg": {
        "code": "83367",
        "description": "Atorvastatin 10 MG Tablet",
        "base_cost": 12.50
    },

    "Losartan 50mg": {
        "code": "979467",
        "description": "Losartan Potassium 50 MG Tablet",
        "base_cost": 11.00
    }

}


def medications_page(patient):

    st.subheader("💊 Medications")

    conn = get_connection()
    cursor = conn.cursor()

    # ==========================================================
    # Previous Medications
    # ==========================================================

    cursor.execute("""
        SELECT
            start,
            stop,
            description,
            totalcost
        FROM medications
        WHERE patient=%s
        ORDER BY start DESC
    """, (patient["id"],))

    rows = cursor.fetchall()

    if rows:
        st.write("### Previous Medications")
        st.dataframe(
            rows,
            use_container_width=True
        )
    else:
        st.info("No medications prescribed.")

    st.divider()

    prescribe = st.checkbox("Prescribe Medication")

    if not prescribe:
        cursor.close()
        conn.close()
        return

    with st.form("medicine_form"):

        col1, col2 = st.columns(2)

        with col1:
            start = st.date_input(
                "Start Date",
                value=date.today()
            )

        with col2:

            duration = st.selectbox(
                "Duration",
                [3,5,7,10,15,30]
            )

        stop = start + timedelta(days=duration)

        encounter = st.text_input(
            "Encounter ID"
        )

        payer = st.text_input(
            "Payer"
        )

        medicine = st.selectbox(
            "Medicine",
            list(MEDICATION_MASTER.keys())
        )

        info = MEDICATION_MASTER[medicine]

        st.text_input(
            "Medicine Code",
            value=info["code"],
            disabled=True
        )

        st.text_input(
            "Medicine Description",
            value=info["description"],
            disabled=True
        )

        quantity = st.number_input(
            "Dispenses",
            min_value=1,
            value=1
        )

        coverage = st.slider(
            "Insurance Coverage (%)",
            0,
            100,
            80
        )

        total_cost = info["base_cost"] * quantity

        payer_coverage = (coverage / 100) * total_cost

        st.metric(
            "Base Cost",
            f"${info['base_cost']:.2f}"
        )

        st.metric(
            "Total Cost",
            f"${total_cost:.2f}"
        )

        st.metric(
            "Insurance Pays",
            f"${payer_coverage:.2f}"
        )

        submitted = st.form_submit_button(
            "Save Medication"
        )

    if submitted:

        try:

            cursor.execute("""
                INSERT INTO medications
                (
                    start,
                    stop,
                    patient,
                    payer,
                    encounter,
                    code,
                    description,
                    base_cost,
                    payer_coverage,
                    dispenses,
                    totalcost,
                    reasoncode,
                    reasondescription
                )

                VALUES
                (
                    %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s
                )
            """,

            (

                start,
                stop,
                patient["id"],
                payer,
                encounter,
                info["code"],
                info["description"],
                info["base_cost"],
                payer_coverage,
                quantity,
                total_cost,
                "",
                ""

            ))

            conn.commit()

            st.success("Medication Prescribed Successfully")

            st.rerun()

        except Exception as e:

            conn.rollback()
            st.error(e)

    cursor.close()
    conn.close()