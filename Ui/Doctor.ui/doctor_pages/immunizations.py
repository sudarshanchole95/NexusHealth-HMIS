import streamlit as st
from datetime import date
from database import get_connection


# ==========================================================
# Vaccine Master
# ==========================================================

VACCINE_MASTER = {

    "COVID-19 Vaccine": {
        "code": "840534001",
        "description": "COVID-19 Vaccine",
        "cost": 1200
    },

    "Influenza Vaccine": {
        "code": "6142004",
        "description": "Influenza Vaccine",
        "cost": 800
    },

    "Hepatitis B Vaccine": {
        "code": "165816005",
        "description": "Hepatitis B Vaccine",
        "cost": 950
    },

    "BCG Vaccine": {
        "code": "56717001",
        "description": "BCG Vaccine",
        "cost": 600
    },

    "MMR Vaccine": {
        "code": "56717002",
        "description": "Measles, Mumps and Rubella Vaccine",
        "cost": 1000
    },

    "Tetanus Vaccine": {
        "code": "7231009",
        "description": "Tetanus Vaccine",
        "cost": 450
    }

}


def immunizations_page(patient):

    st.subheader("💉 Immunizations")

    conn = get_connection()
    cursor = conn.cursor()

    # ======================================
    # Previous Immunizations
    # ======================================

    cursor.execute(
        """
        SELECT
            date,
            description,
            base_cost
        FROM immunizations
        WHERE patient=%s
        ORDER BY date DESC
        """,
        (patient["id"],)
    )

    rows = cursor.fetchall()

    if rows:

        st.write("### Previous Immunizations")

        st.dataframe(
            rows,
            use_container_width=True
        )

    else:

        st.info("No immunization history found.")

    st.divider()

    give_vaccine = st.checkbox(
        "Administer Vaccine"
    )

    if not give_vaccine:

        cursor.close()
        conn.close()

        return

    # ======================================

    with st.form("immunization_form"):

        vaccine_date = st.date_input(
            "Vaccination Date",
            value=date.today()
        )

        encounter = st.text_input(
            "Encounter ID"
        )

        vaccine = st.selectbox(
            "Vaccine",
            list(VACCINE_MASTER.keys())
        )

        info = VACCINE_MASTER[vaccine]

        st.text_input(
            "Vaccine Code",
            value=info["code"],
            disabled=True
        )

        st.text_input(
            "Description",
            value=info["description"],
            disabled=True
        )

        st.number_input(
            "Cost",
            value=info["cost"],
            disabled=True
        )

        submitted = st.form_submit_button(
            "Save Immunization"
        )

    if submitted:

        try:

            cursor.execute(
                """
                INSERT INTO immunizations
                (
                    date,
                    patient,
                    encounter,
                    code,
                    description,
                    base_cost
                )

                VALUES

                (
                    %s,%s,%s,%s,%s,%s
                )
                """,

                (

                    vaccine_date,
                    patient["id"],
                    encounter,
                    info["code"],
                    info["description"],
                    info["cost"]

                )

            )

            conn.commit()

            st.success("Immunization Recorded Successfully")

            st.rerun()

        except Exception as e:

            conn.rollback()

            st.error(e)

    cursor.close()
    conn.close()